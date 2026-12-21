"""Find historical CC0 images in the Cleveland Museum of Art Open Access API.

Only pass public subject keywords, never a brief, a customer name or a transcript.
Catalog results are candidates for visual review, not evidence about an event.
"""

from __future__ import annotations

import hashlib
from http.client import HTTPException
import json
from pathlib import Path
import re
import tempfile
import time
import unicodedata
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener


API = "https://openaccess-api.clevelandart.org/api/artworks/"
POLICY = "https://www.clevelandart.org/open-access"
MAX_IMAGE = 12 * 1024 * 1024
FIELDS = ("id,title,url,images,creation_date,creation_date_latest,creators,type,"
          "share_license_status,copyright")


class ArchiveError(RuntimeError):
    """A provider error. Do not treat it as a successful empty result."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _get(url, mime, cap):
    request = Request(url, headers={"User-Agent": "ReelDNA/1.0 (+https://github.com/ARG-NILLS/reeldna)",
                                    "Accept": mime})
    try:
        with build_opener(_NoRedirect).open(request, timeout=10) as response:
            if response.headers.get_content_type() != mime:
                raise ArchiveError("Unexpected museum media type")
            data = response.read(cap + 1)
            if len(data) > cap:
                raise ArchiveError("Museum response exceeds byte limit")
            return data
    except HTTPError as error:
        error.close()
        if error.code == 429:
            raise _RateLimit("Museum rate limit. Retry later.") from None
        raise ArchiveError(f"Museum HTTP {error.code}") from None
    except (OSError, HTTPException):
        raise ArchiveError("Museum connection failed") from None


class _RateLimit(ArchiveError):
    pass


def _words(text):
    plain = unicodedata.normalize("NFKD", text.casefold()).encode("ascii", "ignore").decode()
    return re.findall("[a-z]+", plain)


def _jpeg_size(data):
    """Check JPEG framing, dimensions and a scan header before accepting a download."""
    if not data.startswith(b"\xff\xd8\xff") or not data.endswith(b"\xff\xd9"):
        return None
    pos, size = 2, None
    while pos + 4 < len(data) and data[pos] == 255:
        marker = data[pos + 1]
        length = int.from_bytes(data[pos + 2:pos + 4], "big")
        if length < 2 or pos + length + 2 >= len(data):
            return None
        if marker in (192, 193, 194) and length >= 11:
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            if min(width, height) < 400 or width * height > 24_000_000:
                return None
            size = (width, height)
        if marker == 218 and length >= 8 and pos + length + 4 < len(data):
            return size
        pos += 2 + length
    return None


def _candidate(item, words):
    if not isinstance(item, dict) or item.get("share_license_status") != "CC0" or item.get("copyright"):
        return None
    end, number = item.get("creation_date_latest"), item.get("id")
    if type(end) is not int or not 1 <= end <= 1930 or type(number) is not int or number <= 0:
        return None
    title, source = item.get("title"), item.get("url")
    if not isinstance(title, str) or not isinstance(source, str):
        return None
    if not re.fullmatch(r"https://(?:www\.)?clevelandart\.org/art/[A-Za-z0-9][A-Za-z0-9_.-]*", source):
        return None
    terms = _words(title)
    if not set(words).issubset(terms):
        return None
    images = item.get("images")
    if not isinstance(images, dict):
        return None
    urls = []
    for kind in ("print", "web"):
        image = images.get(kind)
        if not isinstance(image, dict) or not isinstance(image.get("url"), str):
            continue
        link = image["url"]
        if re.fullmatch(r"https://openaccess-cdn\.clevelandart\.org/[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+\.jpg", link):
            if ".." not in link:
                urls.append(link)
    if not urls:
        return None
    creators = item.get("creators")
    names = [row["name"] for row in creators if isinstance(row, dict)
             and isinstance(row.get("name"), str)] if isinstance(creators, list) else []
    record = dict(title=title.strip(), source=source, artist=", ".join(names[:3]) or "Unknown",
                  year=str(item.get("creation_date") or end), license="CC0", rights_url=POLICY,
                  provider="Cleveland Museum of Art", catalog_id=number,
                  evidence=f"{API}{number}", date_end=end)
    # Prefer a short, specific illustration, then the museum's own ranking.
    rank = (item.get("type") not in ("Print", "Drawing", "Painting", "Photograph", "Manuscript"),
            len(terms) > 9, any(len(word) == 1 for word in terms), len(terms))
    return rank, record, urls


def search(query: str, dest: Path, limit=3) -> list[dict]:
    """Download up to five dated works. Return an empty list for no safe match."""
    if (not isinstance(query, str) or len(query) > 60
            or not re.fullmatch(r"[a-zA-Z]+(?:[ -][a-zA-Z]+){0,4}", query)):
        raise ValueError("Use one to five public English subject words")
    if type(limit) is not int or not 1 <= limit <= 5:
        raise ValueError("Use a limit from 1 to 5")
    params = urlencode(dict(q=query, has_image=1, cc0=1, limit=30, fields=FIELDS))
    try:
        rows = json.loads(_get(API + "?" + params, "application/json", 4 * 1024 * 1024))["data"]
        if not isinstance(rows, list):
            raise ValueError
    except (ValueError, TypeError, KeyError):
        raise ArchiveError("Invalid museum response") from None
    words = _words(query)
    candidates = [_candidate(row, words) for row in rows[:30]]
    candidates = sorted(filter(None, candidates), key=lambda x: x[0])
    out, seen, attempts, last_error = [], set(), 0, None
    folder = Path(dest).resolve()
    for _, record, urls in candidates:
        if len(out) >= limit or attempts >= limit * 2:
            break
        for url in urls:
            if attempts >= limit * 2:
                break
            attempts += 1
            time.sleep(0.3)
            try:
                data = _get(url, "image/jpeg", MAX_IMAGE)
            except _RateLimit:
                raise
            except ArchiveError as error:
                last_error = error
                continue
            size = _jpeg_size(data)
            if not size:
                last_error = ArchiveError("Invalid or undersized museum JPEG")
                continue
            digest = hashlib.sha256(data).hexdigest()
            if digest in seen:
                break
            folder.mkdir(parents=True, exist_ok=True)
            target = folder / f"cma-{record['catalog_id']}-{digest[:16]}.jpg"
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as stream:
                temp = Path(stream.name)
                stream.write(data)
            try:
                temp.replace(target)
            finally:
                temp.unlink(missing_ok=True)
            seen.add(digest)
            out.append(dict(record, path=str(target), query=query, image_url=url, sha256=digest,
                            width=size[0], height=size[1]))
            break
    if not out and last_error:
        raise last_error
    return out
