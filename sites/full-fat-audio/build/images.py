"""One-off image pipeline: legacy site images + Instagram picks -> optimised WebP in public/img.
Usage: python3 build/images.py <legacy_site_root>
(legacy_site_root = a wget mirror of www.fullfataudio.com; Instagram picks live in build/insta/)"""
import json, os, re, sys
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, '..', 'public', 'img')
SRC = sys.argv[1]
C = json.load(open(os.path.join(HERE, 'content.json')))


def slugify(path):
    b = os.path.splitext(os.path.basename(path))[0]
    return re.sub(r'[^a-z0-9]+', '-', b.lower()).strip('-')


def save(im, out, width, q=80):
    im = ImageOps.exif_transpose(im).convert('RGB')
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, 'WEBP', quality=q, method=6)
    return im.size


sizes = {}

def put(src, rel, widths):
    im = Image.open(src)
    for w, suffix in widths:
        out = os.path.join(PUB, rel + suffix + '.webp')
        sizes['/img/' + rel + suffix + '.webp'] = save(im, out, w)

# product photography
for p in C['products']:
    for src in p['images']:
        src = src.strip()
        rel = 'products/' + slugify(src)
        put(os.path.join(SRC, src.lstrip('/')), rel, [(1600, ''), (720, '-sm')])

# hero / stage photography (legacy banners)
for f in ['FFA_ZION_FARRFESTIVAL.jpg', 'glasto.jpg', 'FFA_boomfestival1.jpg', 'FFA_space_projectaudio.jpg',
          'FFA_SGP2015_vortex2.jpg', 'glasto2.jpg', 'FFA_heartbeat1.jpg', 'FFA_heartbeat3.jpg', 'FFA_heartbeat4.jpg',
          'FFA_glastonbury_PFevents1.jpg', 'FFA_jersey_live_production-hire.jpg', 'FFA_nilerogerslive1.jpg',
          'FFA_bestival_backstage_humnleaguelive.jpg', 'sgp_FFAVortex-Events3.jpg', 'FFA_HD-2025hero_imagerefresh.jpg',
          'FFA_HD-2025hero_imagerefresh2.jpg', 'FFA_HD_bannerwebsite.jpg']:
    put(os.path.join(SRC, 'ffa/files', f), 'stage/' + slugify(f), [(2000, ''), (900, '-sm')])

# news thumbnails
for n in C['news']:
    if n.get('image'):
        put(os.path.join(SRC, n['image'].lstrip('/')), 'news/' + slugify(n['image']), [(900, '')])
for n in C['news']:
    for im in n.get('images', []):
        put(os.path.join(SRC, im.lstrip('/')), 'news/' + slugify(im), [(1400, '')])

# about
put(os.path.join(SRC, 'view/img/about-bg.jpg'), 'about-amp', [(1400, ''), (700, '-sm')])
put(os.path.join(SRC, 'view/img/comply_direct.jpg'), 'comply-direct', [(320, '')])

# instagram picks
for f in sorted(os.listdir(os.path.join(HERE, 'insta'))):
    put(os.path.join(HERE, 'insta', f), 'road/' + slugify(f), [(1000, ''), (520, '-sm')])

json.dump(sizes, open(os.path.join(HERE, 'image-sizes.json'), 'w'), indent=0, sort_keys=True)
print(len(sizes), 'images')
