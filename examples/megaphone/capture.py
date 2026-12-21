"""Offline capture. Use an empty build directory and original or licensed media."""
import argparse
import base64
import json
import shutil
import subprocess
import threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KIT = ROOT / 'skills/reeldna/kit/studio3d'


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def prepare(d, sources, modules):
    fonts = ROOT / 'demo/film/assets/fonts'
    (d/'demo').mkdir(parents=True,exist_ok=True)
    subprocess.run(['node', KIT/'build.mjs', HERE/'stage.mjs', d/'stage.js', modules],check=True)
    for font in ['BricolageGrotesque-Bold.ttf','GeistMono-Regular.ttf']:
        shutil.copyfile(fonts/font,d/font)
    shutil.copyfile(HERE/'story.js', d/'story.js')
    shutil.copyfile(ROOT/'BRAND/logo/mark-gradient.svg',d/'brand.svg')
    for name in ['pulso','nacar','cumbre']:
        shutil.copyfile(ROOT/f'assets/collection/{name}.jpg',d/f'{name}.jpg')
    for prefix,source,offset in [('p','pulso',1.6),('x','cumbre',0),('y','cumbre-b',0)]:
        subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(offset),'-i',sources/(source+'.mp4'),'-frames:v','90',
                        '-vf','scale=720:1280:flags=lanczos','-q:v','1','-start_number','0',d/'demo'/f'{prefix}%d.jpg'],check=True)


def main():
    p=argparse.ArgumentParser()
    for name in ['build','sources','modules','audio']:
        p.add_argument(name,type=Path)
    p.add_argument('--quick',action='store_true')
    p.add_argument('--skip-prepare',action='store_true')
    p.add_argument('--browser',default='chrome')
    a=p.parse_args()
    d=a.build.resolve()
    if not a.skip_prepare:
        prepare(d,a.sources,a.modules)
    else:
        shutil.copyfile(HERE/'story.js', d/'story.js')
        subprocess.run(['node', KIT/'build.mjs', HERE/'stage.mjs', d/'stage.js', a.modules],check=True)
    w=540 if a.quick else 1440
    (d/'index.html').write_text(f"""<!doctype html><meta charset="utf-8">
<style>@font-face{{font-family:Display;src:url(BricolageGrotesque-Bold.ttf);font-weight:700}}
@font-face{{font-family:Mono;src:url(GeistMono-Regular.ttf)}}</style>
<canvas id="movie" width="{w}" height="{w*16//9}"></canvas>
<canvas id="gpu" width="{w}" height="{w*16//9}"></canvas>
<script src="stage.js"></script><script src="story.js"></script>""",encoding='utf8')
    http=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(d)))
    threading.Thread(target=http.serve_forever,daemon=True).start()
    amp=json.loads((a.audio/'A-mouth.json').read_text())
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel=a.browser,headless=True)
        page=b.new_page()
        page.on('pageerror',lambda e:print('ERROR',e,flush=True))
        page.goto('http://127.0.0.1:'+str(http.server_port)+'/')
        print('renderer',page.evaluate('window.ready'),flush=True)
        for version in ('A','B'):
            target=d/('draft' if a.quick else 'master')/version
            target.mkdir(exist_ok=True,parents=True)
            for i in range(450 if version=='A' else 90):
                value=page.evaluate('args=>window.frame(...args)',[i,version,amp[i],.96 if a.quick else 1])
                (target/f'{i:03d}.jpg').write_bytes(base64.b64decode(value))
                if i%90==0: print(version,i,flush=True)
        b.close()
    http.shutdown()
    folder=target.parent
    for i in range(90,450):
        name=f'{i:03d}.jpg'
        shutil.copyfile(folder/'A'/name,folder/'B'/name)
    for version in ('A','B'):
        subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i',folder/version/'%03d.jpg','-itsoffset','0.021333','-i',a.audio/f'{version}.wav','-af','atrim=end_sample=718976','-bf','0',
                        '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-colorspace','bt709',
                        '-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-pix_fmt','yuv420p',
                        '-preset','fast','-crf','15','-maxrate','23M','-bufsize','32M','-threads','7',
                        '-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-use_editlist','0',
                        folder/f'{version}.mp4'],check=True)
        print(version,'ready',flush=True)


if __name__=='__main__':
    main()
