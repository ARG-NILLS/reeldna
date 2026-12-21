"""Optional opening test. Reuse the first 90 frames and audio from the master."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont


def alternate(master, output, serif):
    with TemporaryDirectory() as temp:
        overlay = Path(temp)/'type.png'
        img = Image.new('RGBA', (1080, 1920))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle((254,1362,826,1492), fill='#FFEADBF2', radius=65)
        draw.text((540,1428),'Tu ritual de luz.', fill='#421B0F',
                  font=ImageFont.truetype(serif, 62), anchor='mm')
        img.save(overlay)
        subprocess.run([
            'ffmpeg','-loglevel','error','-y','-i',str(master),'-i',str(overlay),
            '-filter_complex','[0:v][1:v]overlay=0:0[v]','-map','[v]','-map','0:a',
            '-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p',
            '-t','3','-c:a','copy','-movflags','+faststart',str(output)], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('master', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--serif', default='georgia.ttf')
    args = parser.parse_args()
    alternate(args.master, args.output, args.serif)
