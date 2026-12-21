"""Build simple rigid fits with Sculta 0.4.7, keeping a drawing and the source."""
import argparse
import json
import subprocess
from pathlib import Path


def build(exe, out):
    out.mkdir(parents=True, exist_ok=True)
    entries = {}
    for size in (1, 2):
        parts = {
            "plate": f"box({4*size}, {3.2*size}, {0.62*size}) | cut(cyl({1.12*size}, {2*size}, segs=6))",
            "key": f"cyl({1.06*size}, {0.9*size}, segs=6)",
            "disc": f"cyl({1.06*size}, {0.9*size}, segs=48)",
        }
        for role, body in parts.items():
            target = out / f"{role}{size}"
            src = target.with_suffix(".sculta")
            src.write_text(f"{role} = {body}\n", encoding="utf-8")
            glb = target.with_suffix(".glb")
            subprocess.run([exe, "eval", "--strict", "--scene", "--pivot", "center",
                            "--out", glb, "--render", target.with_suffix(".png"),
                            "--view", "quad", "--size", "512", src], check=True,
                           stdout=subprocess.DEVNULL)
            info = subprocess.check_output([exe, "inspect", "--json", glb])
            entries[target.name] = json.loads(info)
    (out / "parts.json").write_text(json.dumps(entries, indent=2), encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--sculta", default="sculta")
    args = cli.parse_args()
    build(args.sculta, args.out)
