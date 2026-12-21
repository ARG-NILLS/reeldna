"""Render NÁCAR 3D plates. No network, stock assets, references or audio libraries."""
import argparse
import math
from pathlib import Path
import subprocess

import moderngl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SANS = HERE.parents[2] / 'demo/film/assets/fonts/InstrumentSans-Regular.ttf'
WIDTH, HEIGHT = 1080, 1920
FPS = 30


def letterspace(draw, x, y, text, font, gap, color):
    x -= (sum(font.getlength(c) for c in text) + (len(text)-1)*gap) / 2
    for c in text:
        draw.text((x, y), c, font=font, anchor='lm', fill=color)
        x += font.getlength(c) + gap


def label(serif):
    label = Image.new('RGB', (2250, 2000), 'white')
    draw = ImageDraw.Draw(label)
    ink, gold = '#080808', '#ff3300'
    # A ridged fan shell stamp. Red channel separates metallic foil from ink.
    for index in range(-10, 11):
        angle = index*.117
        x, y = math.sin(angle), math.cos(angle)
        length = 318 - abs(index)**1.68*2.6
        draw.line((1125+43*x, 505-43*y, 1125+length*x, 505-length*y),
                  gold, width=12)
    draw.arc((1065, 453, 1185, 546), 12, 168, fill=gold, width=12)
    letterspace(draw, 1125, 855, 'NÁCAR', ImageFont.truetype(serif, 307), 34, ink)
    sans = ImageFont.truetype(str(SANS), 85)
    letterspace(draw, 1125, 1186, 'SÉRUM', sans, 29, ink)
    letterspace(draw, 1125, 1311, 'DE LUZ', sans, 29, ink)
    draw.line((1035, 1495, 1215, 1495), gold, width=8)
    letterspace(draw, 1125, 1710, '30 mL', ImageFont.truetype(str(SANS), 71), 7, ink)
    return label


def studio(serif):
    ctx = moderngl.create_standalone_context(require=330)
    print(ctx.info['GL_RENDERER'], flush=True)
    vert = """#version 330
    in vec2 p;
    void main() {gl_Position = vec4(p,0.,1.);}"""
    prog = ctx.program(vertex_shader=vert,
                       fragment_shader=(HERE/'bottle.frag').read_text(encoding='utf-8'))
    buf = ctx.buffer(np.array([-1,-1,3,-1,-1,3], np.float32))
    geom = ctx.simple_vertex_array(prog, buf, 'p')
    plate = label(serif)
    tex = ctx.texture(plate.size, 3, plate.tobytes())
    tex.build_mipmaps()
    tex.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR
    tex.use(location=0)
    prog['label'].value = 0
    fb = ctx.simple_framebuffer((WIDTH, HEIGHT), components=3)
    fb.use()
    prog['size'].value = (WIDTH, HEIGHT)

    def frame(i):
        prog['t'].value = i / FPS
        tex.use(location=0)
        geom.render()
        return fb.read(components=3, alignment=1)
    return frame


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', type=Path)
    parser.add_argument('--serif', default='georgia.ttf')
    parser.add_argument('--proof', action='store_true')
    args = parser.parse_args()
    dest = args.directory.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    frame = studio(args.serif)
    if args.proof:
        sheet = Image.new('RGB', (4*324, 3*576))
        for x in range(4):
            for y, offset in enumerate([0, 40, 85]):
                img = Image.frombytes('RGB', (WIDTH, HEIGHT), frame(90*x + offset))
                img.thumbnail((324, 576), Image.Resampling.LANCZOS)
                sheet.paste(img, (324*x, 576*y))
        sheet.save(dest/'proof.jpg', quality=94)
        return
    with subprocess.Popen([
            'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo',
            '-s', f'{WIDTH}x{HEIGHT}', '-pix_fmt', 'rgb24', '-framerate', str(FPS),
            '-i', '-', '-an', '-c:v', 'libx264', '-threads', '6', '-crf', '10',
            '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-g', '30',
            '-movflags', '+faststart', str(dest/'plate.mp4')], stdin=subprocess.PIPE) as enc:
        for i in range(FPS * 12):
            enc.stdin.write(frame(i))
            if i % 90 == 0:
                print('Plate frame', i, flush=True)
    if enc.returncode:
        raise RuntimeError('FFmpeg failed')


if __name__ == '__main__':
    main()
