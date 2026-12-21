"""Prepare one local HyperFrames workspace from the authored sources."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

from score import build


def assemble():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path, help='New directory for the composition')
    parser.add_argument('--gsap', type=Path, required=True, help='Path to gsap.min.js')
    parser.add_argument('--serif', default='georgia.ttf', help='Licensed serif face for the label')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    fonts = root.parents[2]/'demo/film/assets/fonts'
    if not args.gsap.is_file():
        parser.error('Provide a local copy of gsap.min.js')
    dest = args.folder.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(root/'index.html', dest/'index.html')
    shutil.copyfile(args.gsap, dest/'gsap.min.js')
    for name in ('InstrumentSans-Regular.ttf', 'InstrumentSans-OFL.txt'):
        shutil.copyfile(fonts/name, dest/name)
    subprocess.run([sys.executable, '-B', str(root/'bake.py'), str(dest),
                    '--serif', args.serif], check=True)
    build(dest)


if __name__ == '__main__':
    assemble()
