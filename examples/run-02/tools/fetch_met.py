"""Fetch CC0 (public domain) images from The Met Open Access API for run-02. Records full attribution."""
import json, os, sys, time, urllib.request, urllib.parse

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "motion", "assets", "candidates")
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (ReelDNA run-02 asset research)"}
QUERIES2 = {"durer": "Dürer engraving", "eyes": "studies of eyes", "anatomy2": "anatomical study skeleton", "rose": "rose window engraving",
    "geom2": "perspective geometry engraving", "head": "study of a head engraving", "hand2": "study of hands drawing", "horse": "horse anatomy engraving",
    "plant": "botanical print leaf", "ornament": "ornament engraving circle", "astro2": "celestial sphere engraving", "machine": "machine engraving diagram"}
QUERIES = {
    "eye": "eye engraving", "hand": "hand study engraving", "anatomy": "anatomy engraving figure",
    "skull": "skull engraving", "bust": "marble bust head", "shell": "nautilus shell",
    "flower": "botanical engraving flower", "insect": "butterfly engraving", "clock": "clock engraving",
    "astro": "astronomical diagram engraving", "geometry": "geometric solid engraving", "wing": "bird wing engraving",
    "lens": "optics engraving", "music": "musical notation engraving", "crystal": "crystal mineral engraving",
}
PER = int(sys.argv[1]) if len(sys.argv) > 1 else 3

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

ledger = []
QUERIES3 = {"obscura": "camera obscura", "telescope": "telescope engraving", "clockwork": "clockwork engraving", "hourglass": "hourglass engraving",
    "optics": "optics diagram", "lantern": "magic lantern", "gears": "machine gears engraving", "eyeanat": "anatomy of the eye", "runner": "running figure engraving",
    "sundial": "sundial engraving", "prism": "prism light engraving", "astroclock": "astronomical instrument engraving"}
QUERIES = QUERIES3 if (len(sys.argv) > 2 and sys.argv[2] == "v3") else (QUERIES2 if len(sys.argv) > 2 else QUERIES)
for key, q in QUERIES.items():
    url = "https://collectionapi.metmuseum.org/public/collection/v1.1/search?" + urllib.parse.urlencode(
        {"isPublicDomain": "true", "hasImages": "true", "q": q, "limit": 40})
    try:
        ids = json.loads(get(url)).get("objectIDs") or []
    except Exception as e:
        print(key, "search failed", e); continue
    got = 0
    for oid in ids:
        if got >= PER:
            break
        try:
            o = json.loads(get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}"))
        except Exception:
            continue
        img = o.get("primaryImageSmall") or o.get("primaryImage")
        if not o.get("isPublicDomain") or not img:
            continue
        if len(sys.argv) > 2 and o.get("classification") not in ("Prints", "Drawings"):
            continue
        fn = f"{key}_{oid}.jpg"
        try:
            open(os.path.join(OUT, fn), "wb").write(get(img))
        except Exception:
            continue
        ledger.append({"file": fn, "theme": key, "objectID": oid, "title": o.get("title"), "artist": o.get("artistDisplayName"),
                       "date": o.get("objectDate"), "license": "CC0 (The Met Open Access)", "url": o.get("objectURL")})
        got += 1
        time.sleep(0.6)
    print(key, got)
json.dump(ledger, open(os.path.join(OUT, ("ledger3.json" if sys.argv[2] == "v3" else "ledger2.json") if len(sys.argv) > 2 else "ledger.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", len(ledger))
