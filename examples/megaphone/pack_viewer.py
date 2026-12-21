"""Embed a trusted stage bundle, local font files, artwork and notices in one HTML."""
import argparse
import base64
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def pack(stage, out):
    source = (HERE / 'viewer.html').read_text(encoding='utf8')
    bundle = stage.read_text(encoding='utf8')
    if '</script' in bundle.lower() or 'makeReelDNAStage' not in bundle:
        raise ValueError('Use the local ReelDNA stage.js produced by the studio builder')
    source = source.replace('<script src="stage.js"></script>', '<script>\n' + bundle + '\n</script>')
    fonts = ROOT / 'demo/film/assets/fonts'
    files = [ROOT / 'BRAND/logo/mark-gradient.svg', *sorted(fonts.glob('*.ttf'))]
    for path in files:
        marker = '../../' + path.relative_to(ROOT).as_posix()
        mime = 'image/svg+xml' if path.suffix == '.svg' else 'font/ttf'
        content = base64.b64encode(path.read_bytes()).decode('ascii')
        source = source.replace(marker, 'data:' + mime + ';base64,' + content)
    notices = [ROOT / 'LICENSE', *sorted(fonts.glob('*OFL.txt'))]
    text = '\n\n'.join(f.read_text(encoding='utf8') for f in notices)
    if '</script' in text.lower():
        raise ValueError('Unexpected notice contents')
    source = source.replace('</body>', '<script type="text/plain" id="licenses">\n' + text + '\n</script>\n</body>')
    with out.open('x', encoding='utf8', newline='\n') as stream:
        stream.write(source)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=Path, help='Local compiled stage.js')
    parser.add_argument('out', type=Path, help='New HTML path')
    args = parser.parse_args()
    pack(args.stage, args.out)
