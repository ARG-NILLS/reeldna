"""Resolve a private brand and find historical illustrations for each beat.

A planning pass is local. Only curated, non-identifying object labels are
sent to the museum on fetch. Images and provenance stay in the project.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import unicodedata

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from archive_search import ArchiveError, search

# The model can also supply a noun from this vocabulary per shot. Never
# interpolate a caption, person, brand name or client identifier in a URL.
THEMES = (
    ("parrot", "repeat repeated repetition repite repetis repetir repitiendo repetida loro insisten"),
    ("coffee", "cafe coffee taza cafetera cafeterias"),
    ("cafe", "mozo waiter cafeteria cliente clientes customer atencion servicio restaurant charla order pedido pedidos"),
    ("library", "memoria contexto recordar recorda recuerda acordas acuerda archivo fichas memory remember library"),
    ("letter", "consulta consultas chat chats mensajes mensaje correo carta escribir escribis community conversation comunidad letter"),
    ("printing press", "publicacion impresion imprenta printed print"),
    ("poster", "publicidad anuncio anuncios publicidad campana campanas ads marketing diseno marca design poster redes"),
    ("book", "datos data medir medimos ventas informe libro libros estudio estudiar lectura aprender schools"),
    ("clock", "reloj tiempo tarde rapidez rapidez rapido minutos horas demora time clock"),
    ("telescope", "telescopio ciencia astronomia research observacion"),
    ("moon", "luna orbitas orbita universo planetas moon estrellas"),
    ("train", "tren trenes ferrocarril viaje viajes railway train transporte"),
    ("market", "mercado tienda vender comercio ventas comprar shopping business market"),
    ("ship", "barco mar puerto navegacion ocean boat ship sailing"),
    ("bridge", "puente conexion conectar union bridge"),
    ("house", "hogar casa arquitectura alquiler vivienda home house"),
    ("garden", "crece crecer crecimiento jardin naturaleza garden plantas"),
    ("horse", "caballo carrera fuerza caballo horse racing"),
    ("piano", "piano musica concierto music"),
    ("camera", "camara fotografia fotos camera photography"),
    ("city", "ciudad urbana calle city"),
    ("flowers", "flores primavera flor flores flowers"),
    ("mountain", "montana desafio meta mountain"),
    ("bread", "pan comida alimento panaderia bread food"),
    ("weaving", "textil tela ropa moda tejer tejido hilo fashion"),
    ("chess", "ajedrez estrategia decisiones decision chess"),
    ("tools", "herramientas trabajo taller tecnologia automatizacion automatizaciones bots bot software"),
    ("boat", "remo bote river rio"),
    ("map", "mapa direccion camino ruta mapas turismo destino travel"),
)
MOTIONS = ("echo", "focus", "retrieve", "match")
HEX = re.compile(r"#[0-9a-fA-F]{6}")
SLUG = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")
NO_REPO = r"\b(?:github|gitlab|repositorio|repository|repo|reeldna|hindsight)\b|https?://|www\."


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def save(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    temp = p.with_suffix(".writing")
    temp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(p)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def words(text):
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return set(re.findall("[a-z]+", plain))


def profile_path(slug):
    if not isinstance(slug, str) or not SLUG.fullmatch(slug):
        raise ValueError("Choose an explicit brand slug or use --profile")
    home = Path(os.environ.get("REELDNA_BRANDS", Path.home() / ".reeldna" / "brands"))
    slug = read(home / "aliases.json").get(slug, slug) if (home / "aliases.json").exists() else slug
    if not isinstance(slug, str) or not SLUG.fullmatch(slug):
        raise ValueError("Invalid brand alias")
    return home / slug / "profile.json"


def local(root, name, kinds):
    if not isinstance(name, str) or not name or Path(name).is_absolute() or ":" in name:
        raise ValueError("Local relative asset required")
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or path.suffix.lower() not in kinds or not path.is_file():
        raise ValueError("Asset missing or outside its folder")
    return path


def load_brand(path):
    data = read(path)
    if not isinstance(data.get("name"), str) or not data["name"].strip():
        raise ValueError("Brand name required")
    for key in ("paper", "ink", "accent", "muted"):
        if not HEX.fullmatch(data.get(key, "")):
            raise ValueError("Invalid brand color " + key)
    if data["paper"].lower() == data["ink"].lower():
        raise ValueError("Ink and paper must differ")
    for key in ("font", "body_font", "logo"):
        p = local(path.parent, data[key], {".png", ".jpg"} if key == "logo" else {".ttf", ".otf", ".woff2"})
        if data.get("hashes", {}).get(key, sha(p)) != sha(p):
            raise ValueError("Brand asset changed: " + key)
    return data


def public_text(brand, *parts):
    for part in parts:
        if not isinstance(part, str):
            raise ValueError("Display copy must be text")
        if brand.get("brand_only") and re.search(NO_REPO, part, re.I):
            raise ValueError("Brand-only output cannot show software, repositories or links")
        if any(re.search(r"(?<!\w)" + re.escape(x) + r"(?!\w)", part, re.I)
               for x in brand.get("exclude", [])):
            raise ValueError("Retired name or excluded copy")


def themes(shot):
    explicit = shot.get("subject")
    if explicit is not None:
        if explicit not in dict(THEMES):
            raise ValueError("Choose a public noun listed by archive.py subjects")
        return [explicit]
    # Higher weight for words in the visible copy than in the shot notes.
    copy = words(" ".join(shot.get(k, "") for k in ("headline", "caption", "copy")))
    notes = words(" ".join(shot.get(k, "") for k in ("action", "information")))
    if {"siempre", "mismo"} <= copy:
        copy.add("repite")
    rated = []
    for key, hints in THEMES:
        terms = set(hints.split()) | {key}
        score = len(terms & copy) * (1 if key == "tools" else 3) + len(terms & notes)
        if score:
            rated.append((key, score))
    return [k for k, _ in sorted(rated, key=lambda pair: -pair[1])]


def plan(brief, brand):
    fps = brief.get("fps", 30)
    outro = brief.get("outro_frames", fps * 3)
    if fps not in (24, 25, 30, 50, 60) or type(outro) is not int or not fps <= outro <= 10 * fps:
        raise ValueError("Unsupported fps or closing duration")
    public_text(brand, brand["name"], brand["cta"], brand.get("signature", ""))
    expected, seen, shots = 0, set(), []
    for i, shot in enumerate(brief["shots"]):
        lo, hi = shot["start_frame"], shot["end_frame"]
        if type(lo) is not int or type(hi) is not int or lo != expected or hi - lo < fps or hi > 600 * fps:
            raise ValueError("Supply consecutive beats of at least one second")
        expected = hi
        title = shot.get("headline", shot.get("copy", ""))
        caption, kicker = shot.get("caption", ""), shot.get("kicker", "")
        public_text(brand, title, caption, kicker)
        if not title.strip():
            raise ValueError("Missing headline")
        subjects = themes(shot)
        subjects.sort(key=lambda x: x in seen)
        if subjects:
            seen.add(subjects[0])
        focus = shot.get("focus", [.5, .5])
        motion = shot.get("motion", MOTIONS[i % len(MOTIONS)])
        if motion not in MOTIONS or len(focus) != 2 or not all(type(x) in (int, float) and 0 <= x <= 1 for x in focus):
            raise ValueError("Invalid motion or focal point")
        shots.append(dict(start_frame=lo, end_frame=hi, headline=title, caption=caption, kicker=kicker,
                          focus=focus, motion=motion, queries=subjects[:3]))
    if not shots:
        raise ValueError("No shots")
    return dict(fps=fps, width=1080, height=1920, shots=shots, outro_frames=outro, frames=expected+outro)


def valid_record(item, root):
    try:
        p = local(root, item["path"], {".jpg", ".jpeg"})
        return (item["license"] == "CC0" and re.fullmatch(r"https://(?:www\.)?clevelandart\.org/art/[a-zA-Z0-9_.-]+", item["source"])
                and type(item["date_end"]) is int and 1 <= item["date_end"] <= 1930 and sha(p) == item["sha256"])
    except (KeyError, ValueError, OSError, TypeError, AttributeError):
        return False


def fetch(plan_data, root, offline=False, limit=2):
    root.mkdir(exist_ok=True, parents=True)
    bank = root / "archive"
    bank.mkdir(exist_ok=True)
    used, attempts = set(), {}
    for shot in plan_data["shots"]:
        shot.pop("art", None)
        for query in shot["queries"]:
            if query not in attempts:
                cache = bank / (query.replace(" ", "-")+".json")
                rows = read(cache) if cache.is_file() else []
                rows = [r for r in rows if valid_record(r, root) and r.get("query") == query]
                if not rows and not offline:
                    try:
                        for match in search(query, bank, limit=limit):
                            match["path"] = Path(match["path"]).resolve().relative_to(root.resolve()).as_posix()
                            if valid_record(match, root) and match.get("query") == query:
                                rows.append(match)
                    except ArchiveError as error:
                        print(f"Archive unavailable for {query}: {error}", file=sys.stderr)
                    if rows:
                        save(cache, rows)
                attempts[query] = rows
            candidates = [r for r in attempts[query] if r["sha256"] not in used]
            if candidates:
                shot["art"] = candidates[0]
                used.add(candidates[0]["sha256"])
                break
    return all("art" in s for s in plan_data["shots"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["subjects", "plan", "fetch", "render", "build"])
    parser.add_argument("brief", type=Path, nargs="?")
    parser.add_argument("--profile", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--audio", type=Path)
    parser.add_argument("--limit", type=int, choices=range(1, 6), default=2)
    args = parser.parse_args()
    if args.action == "subjects":
        print(", ".join(dict(THEMES)))
        return 0
    if not args.brief or not args.out:
        parser.error("Provide BRIEF.json and --out PROJECT")
    brief = read(args.brief)
    path = args.profile or profile_path(brief.get("brand", {}).get("profile"))
    brand = load_brand(path)
    root = args.out.resolve()
    config = plan(brief, brand)
    binding = {"brief": sha(args.brief), "brand": sha(path)}
    config["inputs"] = binding
    if args.action == "plan":
        save(root / "plan.json", config)
        print([s["queries"] for s in config["shots"]])
        return 0
    proof = root / "sources.json"
    if args.action == "render":
        previous = read(proof)
        if previous.get("inputs") != binding or len(config["shots"]) != len(previous["shots"]):
            raise ValueError("Refresh the selection after a brand or script change")
        for shot, saved in zip(config["shots"], previous["shots"]):
            shot["art"] = saved["art"]
    else:
        complete = fetch(config, root, args.offline, args.limit)
        save(proof, config)
        if not complete:
            missing = [i+1 for i, s in enumerate(config["shots"]) if not s.get("art")]
            raise ValueError(f"No eligible art for beats {missing}. Specify an archive subject or restore cache.")
        if args.action == "fetch":
            print(proof)
            return 0
    for shot in config["shots"]:
        if not valid_record(shot["art"], root) or shot["art"]["query"] not in shot["queries"]:
            raise ValueError("Check rights, query, file or checksum")
    from archive_render import render
    render(config, brand, path.parent, root, args.audio)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, TypeError, RuntimeError, ImportError) as exc:
        sys.exit(f"archive: {exc}")
