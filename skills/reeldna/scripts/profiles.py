"""Resolve an explicitly requested identity without network access."""

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile


PACKS = Path(__file__).resolve().parents[1] / "kit" / "profiles"
SLUG = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")
ASSET = re.compile(r"[a-zA-Z0-9_-]{1,90}\.(?:json|txt|ttf|otf|woff2|png|jpg)")


def local_profile(slug):
    if not isinstance(slug, str) or not SLUG.fullmatch(slug):
        raise ValueError("Choose an explicit brand slug or use --profile")
    home = Path(os.environ.get("REELDNA_BRANDS", Path.home() / ".reeldna" / "brands"))
    aliases = home / "aliases.json"
    if aliases.is_file():
        slug = json.loads(aliases.read_text(encoding="utf-8-sig")).get(slug, slug)
    if not isinstance(slug, str) or not SLUG.fullmatch(slug):
        raise ValueError("Invalid brand alias")
    return home / slug / "profile.json"


def catalog():
    for path in sorted(PACKS.glob("*.zip")):
        try:
            with ZipFile(path) as pack:
                members = pack.infolist()
                names = {m.filename.casefold() for m in members}
                if (len(names) != len(members) or len(names) > 100
                        or sum(m.file_size for m in members) > 16 * 1024 * 1024
                        or any(not ASSET.fullmatch(m.filename) for m in members)):
                    raise ValueError("Invalid profile package")
                data = json.loads(pack.read("profile.json"))
                if not SLUG.fullmatch(data["slug"]) or not data["name"].strip():
                    raise ValueError("Invalid profile identity")
                yield data, pack
        except (KeyError, BadZipFile, TypeError, AttributeError) as exc:
            raise ValueError("Invalid profile package") from exc


def match(text):
    hits = {data["slug"] for data, _ in catalog()
            if re.search(r"(?<!\w)" + re.escape(data["name"]) + r"(?!\w)", text, re.I)}
    if len(hits) > 1:
        raise ValueError("Choose one target brand")
    return next(iter(hits), None)


def unpack(slug, folder):
    for data, pack in catalog():
        if slug != data["slug"]:
            continue
        for key, expected in data.get("hashes", {}).items():
            if hashlib.sha256(pack.read(data[key])).hexdigest() != expected:
                raise ValueError("Changed profile asset")
        folder.mkdir(parents=True, exist_ok=False)
        for item in pack.infolist():
            with (folder / item.filename).open("xb") as dest:
                dest.write(pack.read(item))
        return folder / "profile.json"
    raise ValueError("Missing brand profile. Supply --profile or install the requested identity")


@contextmanager
def resolve(slug):
    path = local_profile(slug)
    if path.is_file():
        yield path
        return
    with TemporaryDirectory() as tmp:
        yield unpack(path.parent.name, Path(tmp) / "assets")


def defaults(brand):
    """Fill missing design fields only. Do not infer a brand from dialogue or shot text."""
    if not isinstance(brand, dict):
        return brand
    identity = brand.get("profile") or brand.get("name")
    if not isinstance(identity, str):
        return brand
    for data, _ in catalog():
        if identity.strip().casefold() not in (data["name"].casefold(), data["slug"]):
            continue
        path = local_profile(data["slug"])
        if path.is_file():
            data = {**data, **json.loads(path.read_text(encoding="utf-8-sig"))}
        return {"colors": [data[k] for k in ("paper", "ink", "accent", "muted")],
                "fonts": data["fonts"], "voice": data["voice"], "assets": [],
                **brand, "profile": data["slug"]}
    return brand


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", help="Explicit brand name or direct request")
    parser.add_argument("--out", type=Path, help="New directory for the packaged assets only")
    args = parser.parse_args()
    slug = match(args.request)
    if slug is None:
        print('{"matched": false}')
        return
    if args.out:
        unpack(slug, args.out)
    data = next(data for data, _ in catalog() if data["slug"] == slug)
    local = local_profile(slug)
    if not args.out and local.is_file():
        # Do not copy private files, source links or unrelated profile fields into exports.
        values = json.loads(local.read_text(encoding="utf-8-sig"))
        data.update({k: values[k] for k in data.keys() & values.keys() if k != "slug"})
    print(json.dumps({"matched": True, "profile": slug, "local_override": not args.out and local.is_file(),
                      "identity": data}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (ValueError, OSError, RuntimeError, BadZipFile) as exc:
        sys.exit(f"profiles: {exc}")
