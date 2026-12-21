"""Build and exercise the local Studio demo without contacting a server."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import shutil
import struct
import subprocess

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright


HERE = Path(__file__).resolve().parent


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def inspect_glb(path):
    data = path.read_bytes()
    magic, version, size, json_size, kind = struct.unpack_from('<4sIIII', data)
    require((magic, version, size, kind) == (b'glTF', 2, len(data), 0x4E4F534A), 'Invalid GLB header')
    doc = json.loads(data[20:20+json_size])
    require(len(doc['meshes']) == 7 and len(doc['materials']) == 4, 'Model contents changed')
    require(all('uri' not in chunk for chunk in doc['buffers']), 'Sidecar in GLB')
    return hashlib.sha256(data).hexdigest()


def capture(page, at):
    data = page.evaluate("""async seconds => {
      const demo = await window.demoReady;
      demo.draw(seconds);
      return document.querySelector('canvas').toDataURL('image/png');
    }""", at)
    image = Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGB')
    require(image.size == (960, 960), 'Render size changed')
    return np.asarray(image, dtype=np.float32)


def verify(browser, folder, requested):
    page = browser.new_page(reduced_motion='reduce', viewport={'width': 390, 'height': 844})
    mode = requested
    if requested == 'simulated-no-webgpu':
        # Isolate the missing-API case to this fresh demo page.
        page.add_init_script("Object.defineProperty(navigator, 'gpu', { value: undefined })")
        mode = 'auto'
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
    page.goto((folder / 'index.html').as_uri() + '?backend=' + mode)
    info = page.evaluate("""async () => {
      const {backend, binary, file, renderer} = await window.demoReady;
      const [clip] = file.animations;
      return {backend, bytes: binary.byteLength, duration: clip.duration,
              tracks: clip.tracks.map(t => t.name).sort(), vendor: renderer.backend.device?.adapterInfo?.vendor};
    }""")
    require(mode in ('auto', info['backend']), 'Unexpected graphics backend')
    if requested == 'simulated-no-webgpu':
        require(info['backend'] == 'webgl2', 'Automatic WebGL 2 fallback failed')
    require(info['duration'] == 3 and info['tracks'] == ['Transmitter.position', 'Transmitter.quaternion'],
            'Missing transform animation after reimport')
    require(page.locator('#play').get_attribute('aria-pressed') == 'false', 'Reduced motion ignored')
    require(page.evaluate('document.body.scrollWidth <= innerWidth'), 'Mobile layout overflow')
    frame = capture(page, 0.45)
    changed = np.abs(frame - capture(page, 1.7)).mean()
    drift = np.abs(frame - capture(page, 0.45)).mean()
    require(frame.std() > 10 and changed > 3 and drift < 1, 'Empty, static or inconsistent rendering')
    Image.fromarray(frame.astype('uint8')).save(folder / (requested + '.png'))
    with page.expect_download() as download:
        page.click('#download')
    glb = folder / (requested + '.glb')
    download.value.save_as(glb)
    info['sha256'] = inspect_glb(glb)
    require(glb.stat().st_size == info['bytes'], 'Truncated download')
    page.click('#play')
    page.wait_for_function("document.querySelector('#scrub').valueAsNumber > 0.02")
    page.click('#play')
    require(page.locator('#play').get_attribute('aria-pressed') == 'false', 'Pause failed')
    page.locator('#scrub').fill('1.8')
    require(page.locator('#scrub').input_value() == '1.8', 'Scrub failed')
    require(not errors, errors)
    page.close()
    return info, frame


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out', type=Path, help='Fresh output folder')
    cli.add_argument('--modules', default='node_modules')
    cli.add_argument('--require-webgpu', action='store_true', help='Fail if WebGPU cannot render')
    cli.add_argument('--channel', default='chrome', choices=['chrome', 'msedge', 'chromium'])
    a = cli.parse_args()
    folder = a.out.resolve()
    folder.mkdir(parents=True)
    subprocess.run(['node', HERE / 'build.mjs', HERE / 'demo.mjs', folder / 'demo.js', a.modules], check=True)
    shutil.copyfile(HERE / 'index.html', folder / 'index.html')
    modes = ['auto', 'webgl2', 'simulated-no-webgpu'] + (['webgpu'] if a.require_webgpu else [])
    runs = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=a.channel)
        for mode in modes:
            info, image = verify(browser, folder, mode)
            if mode == 'auto':
                ref = image
            mae = float(np.abs(image - ref).mean())
            require(mae < 8, 'Backend appearance diverged')
            runs[mode] = {**info, 'mean_abs_rgb8_difference_vs_auto': round(mae, 4)}
        browser.close()
    require(len({item['sha256'] for item in runs.values()}) == 1, 'GLB differs across backends')
    report = json.dumps(runs, indent=2)
    (folder / 'report.json').write_text(report + '\n', encoding='utf8')
    print(report)


if __name__ == '__main__':
    main()
