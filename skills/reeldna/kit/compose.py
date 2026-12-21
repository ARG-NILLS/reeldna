"""Build an editable, offline 15-second HyperFrames project from five beats."""
import argparse
import base64
import html
import json
from pathlib import Path
import re
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
THEMES = {
    "paper": ["#F2F4F8", "#131722", "#08775B", "#AC98FF"],
    "graphite": ["#0B0D12", "#F2F4F8", "#14E39A", "#8B6CFF"],
}


def compose(data, out, mix, fonts, modules, models=None, clean=False):
    beats = data["beats"]
    if len(beats) != 5 or any(len(b["title"].split("|")) != 2 for b in beats):
        raise ValueError("Supply five title pairs separated by |")
    if data["lang"] not in ("es", "en"):
        raise ValueError("Expected es or en")
    if clean and models:
        raise ValueError("Choose a clean plate or a WebGL preview")
    if out.exists() and any(out.iterdir()):
        raise FileExistsError("Choose a new project directory")
    paper, ink, spot, violet = THEMES[data["theme"]]
    files = {
        fonts/"BricolageGrotesque-Bold.ttf": "display.ttf",
        fonts/"GeistMono-Regular.ttf": "mono.ttf",
        fonts/"BricolageGrotesque-OFL.txt": "BricolageGrotesque-OFL.txt",
        fonts/"GeistMono-OFL.txt": "GeistMono-OFL.txt",
        mix: "mix.wav",
        modules/"gsap/dist/gsap.min.js": "gsap.min.js",
        HERE/"scene.js": "scene.js",
    }
    required = list(files)
    if models:
        files[modules/"three/LICENSE"] = "three-LICENSE.txt"
        required.extend([modules/"three/LICENSE", modules/"esbuild/package.json",
                         models/"plate1.glb", models/"key1.glb"])
        if not shutil.which("node"):
            raise FileNotFoundError("WebGL builds need Node.js on PATH")
    for source in required:
        if not source.is_file():
            raise FileNotFoundError(f"Missing project input: {source}")
    assets = out / "assets"
    assets.mkdir(parents=True)
    for source, name in files.items():
        shutil.copyfile(source, assets/name)
    if clean:
        (assets/"plate.css").write_text("#flat{display:none}",encoding="utf8")
    inner = (HERE/"diagram.svg").read_text(encoding="utf8").split(">",1)[1].rsplit("</svg>",1)[0]
    grid = "".join('<use href="#nut" color="var(--%s)"/>' % ("violet" if i%3 else "spot") for i in range(25))
    config = dict(LANG=data["lang"], TITLE=html.escape(beats[0]["title"].replace("|"," ")),
                  SERIES=html.escape(data["series"]), PAPER=paper, INK=ink, SPOT=spot, VIOLET=violet,
                  DATA=json.dumps(beats, ensure_ascii=False).replace("<","\\u003c"),
                  CANVAS="", LIB="", GRID=grid, DIAGRAM='<g transform="translate(-390 -320)">'+inner+'</g>')
    if models:
        parts = {n:base64.b64encode((models/(n+"1.glb")).read_bytes()).decode() for n in ("plate","key")}
        (assets/"parts.js").write_text("window.fitParts="+json.dumps(parts)+";",encoding="utf8")
        # The CLI can be a native executable on Unix and a JS wrapper on Windows.
        bundle = """const [modules, entry, outfile] = process.argv.slice(1);
            require(require('node:path').join(modules, 'esbuild')).buildSync({
                entryPoints: [entry], nodePaths: [modules], bundle: true, minify: true, outfile
            });"""
        subprocess.run(["node", "-e", bundle, modules.resolve(), HERE/"fit3d.js",
                        (assets/"fit3d.js").resolve()], check=True)
        config["CANVAS"]='<canvas id="fit" width="820" height="760"></canvas>'
        config["LIB"]='<script src="assets/parts.js"></script><script src="assets/fit3d.js"></script>'
    doc = (HERE/"index.tpl").read_text(encoding="utf8")
    doc = re.sub(r"@([A-Z]+)@", lambda m: config[m[1]], doc)
    if clean:
        doc = doc.replace("</head>", '<link rel="stylesheet" href="assets/plate.css"></head>')
    (out/"index.html").write_text(doc,encoding="utf8")
    (out/"meta.json").write_text(json.dumps({"name":data["series"],"version":"1.0.0"}),encoding="utf8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("content", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--mix", type=Path,required=True)
    p.add_argument("--fonts", type=Path, default=HERE/"fonts")
    p.add_argument("--modules", type=Path, default=Path("node_modules"))
    p.add_argument("--models", type=Path)
    p.add_argument("--clean", action="store_true", help="Leave frames 180-269 free for the 3D overlay")
    a=p.parse_args()
    compose(json.loads(a.content.read_text(encoding="utf-8-sig")),a.out,a.mix,a.fonts,a.modules,a.models,a.clean)
