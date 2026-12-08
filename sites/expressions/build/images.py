"""Make web-sized WebP images from the original photos.

    python3 build/images.py /path/to/originals

Reads every image named in build/content.json from the originals folder and writes
public/img/<slug>-s.webp (640px wide, grid) and public/img/<slug>-l.webp (up to 1600px
on the long edge, lightbox), plus build/images.json with each image's size.
"""
import json, os, re, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'public', 'img')

def slug(fn):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', re.sub(r'\.\w+$', '', fn).lower())).strip('-')

def one(args):
    src, s = args
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    w, h = im.size
    small = im.resize((640, round(h * 640 / w)), Image.LANCZOS) if w > 640 else im
    small.save(os.path.join(OUT, f'{s}-s.webp'), 'WEBP', quality=74, method=6)
    k = min(1, 1600 / max(w, h))
    large = im.resize((round(w * k), round(h * k)), Image.LANCZOS) if k < 1 else im
    large.save(os.path.join(OUT, f'{s}-l.webp'), 'WEBP', quality=77, method=6)
    return s, large.size

if __name__ == '__main__':
    raw = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    c = json.load(open(os.path.join(HERE, 'content.json')))
    files = [i['file'] for g in c['galleries'].values() for i in g]
    for p in c['posts']:
        files.append(p['hero'])
        files += [f for b in p['blocks'] if b['t'] == 'imgs' for f in b['files']]
    files = list(dict.fromkeys(files))
    with ProcessPoolExecutor() as ex:
        sizes = dict(ex.map(one, [(os.path.join(raw, f), slug(f)) for f in files]))
    json.dump({slug(f): sizes[slug(f)] for f in files}, open(os.path.join(HERE, 'images.json'), 'w'))
    print(len(files), 'images')
