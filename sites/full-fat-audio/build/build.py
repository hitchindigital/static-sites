"""Full Fat Audio site generator.
Reads build/content.json (scraped from the legacy fullfataudio.com) plus the copy and range data below,
and writes every HTML page, sitemap and logo into public/.  Run:  python3 build/build.py"""
import html, json, os, re, shutil
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.normpath(os.path.join(HERE, '..', 'public'))
C = json.load(open(os.path.join(HERE, 'content.json')))
IMGSIZE = json.load(open(os.path.join(HERE, 'image-sizes.json')))

SITE_URL = 'https://ffa.hitchin.build'          # change to https://www.fullfataudio.com at launch
SITE = 'Full Fat Audio'
PHONE_DISPLAY = '+44 (0)1462 790700'
PHONE_TEL = '+441462790700'
SALES_EMAIL = 'dave@fullfataudio.com'
SERVICE_EMAIL = 'support@fullfataudio.com'
ADDRESS = ['Full Fat Audio Ltd', 'Meadow Barn', 'Fairclough Hall Farm', 'Halls Green', 'Hitchin', 'Hertfordshire', 'SG4 7DP']
INSTAGRAM = 'https://www.instagram.com/fullfataudioofficial/'
FACEBOOK = 'https://www.facebook.com/p/Full-Fat-Audio-100043026878184/'
LEGACY = 'https://www.fullfataudio.com'          # big software installers still served from the old host
VERSION = date.today().strftime('%Y%m%d')

e = html.escape

TYPOS = [('proprietry', 'proprietary'), ('precison', 'precision'), ('fully discreet', 'fully discrete'),
         ('ACHEIVEMENTS', 'Achievements'), ('loud speakers', 'loudspeakers'), ('power deliver to', 'power delivery to'),
         ('FFA dual mono power amplifiers is', 'FFA dual mono power amplifiers are'), ('it should returned', 'it should be returned'),
         ('Australiasia', 'Australasia'), ('Heigh ', 'Height ')]

def demoji(s):
    """Repair UTF-8 text that the old site stored double-encoded (e.g. FranÃ§aise -> Française)."""
    if not re.search('[ÃÅÂÄ]', s):
        return s
    for enc in ('cp1252', 'latin-1'):
        try:
            return s.encode(enc).decode('utf-8')
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    # mixed string: fix word by word
    def fix(m):
        w = m.group(0)
        for enc in ('cp1252', 'latin-1'):
            try:
                return w.encode(enc).decode('utf-8')
            except (UnicodeEncodeError, UnicodeDecodeError):
                pass
        return w
    return re.sub(r'\S+', fix, s)

def tidy(s):
    s = demoji(s)
    for a, b in TYPOS:
        s = s.replace(a, b)
    return s

# ---------------------------------------------------------------- range data
FAMILIES = [
    {'id': 'four-channel', 'name': 'Four-channel', 'models': ['ffa-2004', 'ffa-4004', 'ffa-6004'],
     'blurb': 'Compact four-channel amplifiers sharing one high-capacity power supply and chassis. Full-range systems, mids and highs, stage monitors and installs.'},
    {'id': 'bass-engines', 'name': 'Dual-power bass engines', 'models': ['ffa-6000', 'ffa-8000', 'ffa-10000'],
     'blurb': 'Two channels, two completely independent switch-mode power supplies. Built to drive sustained, very high output bass into 2 Ohm loads.'},
    {'id': 'hd', 'name': 'HD', 'models': ['ffa-2004-hd', 'ffa-5004-hd', 'ffa-8004-hd'],
     'blurb': 'High-definition four-channel amplifiers with silent cooling, for premium cinema, theatre, conference and residential systems.'},
    {'id': 'hd-g3-dsp', 'name': 'HD G3 DSP Dante', 'models': ['ffa-2004-hd-g3-dsp', 'ffa-5004-hd-g3-dsp', 'ffa-8004-hd-g3-dsp'],
     'blurb': 'The HD range with a 96kHz DSP engine, Dante / AES67 network audio and FATWARE control from PC, Mac or iPad.'},
    {'id': 'matrix-dsp', 'name': 'Matrix DSP', 'models': ['if48x', 'f48x'],
     'blurb': 'Four-in, eight-out system processors with FIR filtering, PXL limiters and Ethernet or USB-C control.'},
]
# channels, watts per channel at 8/4/2 ohms, weight kg, extras
RANGE = {
    'ffa-2004': (4, 250, 500, 1000, '9'), 'ffa-4004': (4, 600, 1000, None, '9'), 'ffa-6004': (4, 900, 1500, None, '10'),
    'ffa-6000': (2, 1000, 1800, 3000, '12'), 'ffa-8000': (2, 1250, 2400, 4000, '12'), 'ffa-10000': (2, 1500, 3000, 5000, '12'),
    'ffa-2004-hd': (4, 250, 500, 1000, '10'), 'ffa-5004-hd': (4, 625, 1250, None, '10'), 'ffa-8004-hd': (4, 1000, 2000, None, '10'),
    'ffa-2004-hd-g3-dsp': (4, 250, 500, 1000, '10.5'), 'ffa-5004-hd-g3-dsp': (4, 625, 1250, None, '10.5'),
    'ffa-8004-hd-g3-dsp': (4, 1000, 2000, None, '10.5'), 'if48x': None, 'f48x': None,
}
DISPLAY_NAME = {'ffa-2004-hd': 'FFA-2004 HD', 'ffa-4004': 'FFA-4004', 'ffa-5004-hd-g3-dsp': 'FFA-5004 HD G3 DSP', 'f48x': 'F48X'}

PRODUCTS = {}
for p in C['products']:
    p['name'] = DISPLAY_NAME.get(p['slug'], p['name'].strip())
    p['images'] = [i.strip() for i in p['images']]
    PRODUCTS[p['slug']] = p
for f in FAMILIES:
    for s in f['models']:
        PRODUCTS[s]['family'] = f

def headline(slug):
    r = RANGE.get(slug)
    if not r:
        return '4 in × 8 out matrix DSP'
    ch, w8, w4, w2, kg = r
    w, ohm = (w2, 2) if w2 else (w4, 4)
    return f'{ch} × {w:,} W at {ohm} Ω'

def watts(n):
    return f'{n:,} W' if n else '–'

# ---------------------------------------------------------------- helpers
def img_path(src, folder, suffix=''):
    b = os.path.splitext(os.path.basename(src.strip()))[0]
    return f'/img/{folder}/' + re.sub(r'[^a-z0-9]+', '-', b.lower()).strip('-') + suffix + '.webp'

def img(src, alt, cls='', sizes=None, lazy=True, srcset=None, extra=''):
    w, h = IMGSIZE.get(src, (None, None))
    a = [f'src="{src}"', f'alt="{e(alt)}"']
    if w: a += [f'width="{w}"', f'height="{h}"']
    if cls: a.append(f'class="{cls}"')
    if srcset: a.append(f'srcset="{srcset}"')
    if sizes: a.append(f'sizes="{sizes}"')
    a.append('loading="lazy" decoding="async"' if lazy else 'fetchpriority="high"')
    if extra: a.append(extra)
    return '<img ' + ' '.join(a) + '>'

def resp(folder, src, alt, cls='', sizes='100vw', lazy=True, big='', small='-sm'):
    L, S = img_path(src, folder, big), img_path(src, folder, small)
    wl = IMGSIZE.get(L, (0, 0))[0]; ws = IMGSIZE.get(S, (0, 0))[0]
    return img(L, alt, cls, sizes, lazy, f'{S} {ws}w, {L} {wl}w')

def ext_host(url):
    return re.sub(r'^https?://(www\.)?', '', url).split('/')[0]

def file_url(href):
    """Map legacy file links to their new home."""
    if href.startswith('/ffa/files/'):
        return '/files/' + href[len('/ffa/files/'):]
    if href.startswith('https://www.fullfataudio.com/downloads/') or href.startswith('/downloads/'):
        return LEGACY + '/downloads/' + href.rsplit('/', 1)[1]
    if href in ('/archives/', 'https://www.fullfataudio.com/archives/'):
        return '/downloads/'
    return href

def file_size(href):
    p = os.path.join(PUB, href.lstrip('/'))
    from urllib.parse import unquote
    p = unquote(p)
    if os.path.exists(p):
        n = os.path.getsize(p)
        return f'{n / 1048576:.1f} MB' if n > 1048576 else f'{round(n / 1024)} KB'
    return ''

def file_kind(href):
    h = href.lower()
    for ext, k in (('.pdf', 'PDF'), ('.dmg', 'Mac installer'), ('.exe', 'Windows installer'), ('.msi', 'Windows installer'),
                   ('.zip', 'ZIP'), ('.iso', 'Disk image')):
        if h.endswith(ext):
            return k
    return 'Link'

def fix_links(s):
    s = re.sub(r'href="([^"]+)"', lambda m: f'href="{e(file_url(html.unescape(m.group(1))), True)}"', s)
    s = s.replace('&gt;&gt;', '').replace('>>', '')
    return s

# ---------------------------------------------------------------- logo
LOGO_DOTS = [(16, 34.6), (24, 19), (24, 26.9), (24, 34.6), (24, 42.5), (24, 50.5), (24, 58.4), (32, 19), (32, 26.9), (32, 34.6), (32, 42.5), (32, 50.5), (32, 58.4), (40, 19), (40, 34.6), (55, 34.6), (62.75, 19), (62.75, 26.9), (62.75, 34.6), (62.75, 42.5), (62.75, 50.5), (62.75, 58.4), (70.5, 19), (70.5, 26.9), (70.5, 34.6), (70.5, 42.5), (70.5, 50.5), (70.5, 58.4), (78.5, 19), (78.5, 34.6), (93.5, 26.9), (93.5, 42.5), (93.5, 50.5), (93.5, 58.4), (101.25, 26.9), (101.25, 42.5), (101.25, 50.5), (101.25, 58.4), (109.1, 26.9), (109.1, 42.5), (109.1, 58.4), (117, 26.9), (117, 42.5), (117, 58.4), (124.9, 26.9), (124.9, 34.6), (124.9, 42.5), (124.9, 50.5), (124.9, 58.4), (132.8, 34.6), (132.8, 42.5), (132.8, 50.5), (132.8, 58.4)]

def logo_svg(standalone=False, title=True):
    dots = ''.join(f'<circle cx="{x - 1.5:g}" cy="{y - 1.5:g}" r="3.45"/>' for x, y in LOGO_DOTS)
    t = '<title>Full Fat Audio</title>' if title else ''
    ns = ' xmlns="http://www.w3.org/2000/svg"' if standalone else ''
    return (f'<svg{ns} viewBox="0 0 156 75" role="img" aria-label="Full Fat Audio">{t}'
            '<path fill="#AD1C88" d="M0 0H134.5L156 21.5V75H0Z"/>'
            f'<g fill="#fff">{dots}</g></svg>')

def favicon_svg():
    # the dotted "f" on the tab, square
    dots = ''.join(f'<circle cx="{(x - 12) * 1.55:.1f}" cy="{(y - 11) * 1.55:.1f}" r="5.2"/>' for x, y in LOGO_DOTS if x <= 40)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><path fill="#AD1C88" d="M0 0H52L64 12V64H0Z"/>'
            f'<g fill="#fff" transform="translate(4 2)">{dots}</g></svg>')

# ---------------------------------------------------------------- layout
NAV = [('/products/', 'Products'), ('/support/', 'Support'), ('/downloads/', 'Downloads'),
       ('/distributors/', 'Dealers'), ('/news/', 'News'), ('/about/', 'About')]

ICONS = {
    'instagram': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.3" fill="currentColor"/></svg>',
    'facebook': '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M13.5 21v-7.6h2.6l.4-3h-3V8.5c0-.9.3-1.5 1.5-1.5h1.6V4.3c-.3 0-1.2-.1-2.3-.1-2.3 0-3.8 1.4-3.8 3.9v2.3H7.9v3h2.6V21h3z"/></svg>',
    'down': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11m-5-5 5 5 5-5M5 20h14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    'out': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 5h5v5m0-5-8 8M19 14v5H5V5h5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    'phone': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 3.5 9 3l1.6 4.2-2 1.4a11 11 0 0 0 6.8 6.8l1.4-2L21 15l-.5 2.4A2.5 2.5 0 0 1 18 19.5 15.5 15.5 0 0 1 4.5 6 2.5 2.5 0 0 1 6.6 3.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
    'mail': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m4 7 8 6 8-6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
}

def header(path):
    items = ''.join(
        f'<li><a href="{h}"{" aria-current=page" if path == h or (h != "/" and path.startswith(h)) else ""}>{t}</a></li>' for h, t in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
 <div class="wrap head-in">
  <a class="brand" href="/" aria-label="Full Fat Audio home">{logo_svg(title=False)}<span class="brand-name">Full Fat Audio</span></a>
  <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span class="bars" aria-hidden="true"></span>Menu</button>
  <nav id="site-nav" class="site-nav" aria-label="Main">
   <ul>{items}</ul>
   <a class="btn btn-small" href="/contact-us/"{" aria-current=page" if path == "/contact-us/" else ""}>Contact</a>
  </nav>
 </div>
</header>'''

def footer():
    addr = '<br>'.join(e(a) for a in ADDRESS)
    cols = ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV + [('/contact-us/', 'Contact'), ('/opportunities/', 'Careers')])
    return f'''<footer class="site-foot">
 <div class="wrap foot-grid">
  <div class="foot-brand">
   <a class="brand brand-foot" href="/" aria-label="Full Fat Audio home">{logo_svg(title=False)}</a>
   <p>Professional power amplifiers, designed and hand built in Hertfordshire, England, since 2003.</p>
   <ul class="social">
    <li><a href="{INSTAGRAM}" rel="noopener">{ICONS["instagram"]}<span>Instagram</span></a></li>
    <li><a href="{FACEBOOK}" rel="noopener">{ICONS["facebook"]}<span>Facebook</span></a></li>
   </ul>
  </div>
  <div>
   <h2 class="foot-h">Visit or write</h2>
   <address>{addr}</address>
  </div>
  <div>
   <h2 class="foot-h">Talk to us</h2>
   <ul class="plain">
    <li><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></li>
    <li>Sales: <a href="mailto:{SALES_EMAIL}">{SALES_EMAIL}</a></li>
    <li>Service: <a href="mailto:{SERVICE_EMAIL}">{SERVICE_EMAIL}</a></li>
   </ul>
  </div>
  <nav aria-label="Footer"><h2 class="foot-h">Site</h2><ul class="plain foot-nav">{cols}</ul></nav>
 </div>
 <div class="wrap foot-base">
  <p>© {date.today().year} Full Fat Audio Ltd. <a href="/legal/">Legal</a> <a href="/weee/">WEEE</a></p>
  <p class="credit">Website by <a href="https://hitchin.digital" target="_blank" rel="noopener">Hitchin Digital</a></p>
 </div>
</footer>'''

CREDIT = '''<!--
  _   _ _ _       _     _         ____  _       _ _        _
 | | | (_) |_ ___| |__ (_)_ __   |  _ \\(_) __ _(_) |_ __ _| |
 | |_| | | __/ __| '_ \\| | '_ \\  | | | | |/ _` | | __/ _` | |
 |  _  | | || (__| | | | | | | | | |_| | | (_| | | || (_| | |
 |_| |_|_|\\__\\___|_| |_|_|_| |_| |____/|_|\\__, |_|\\__\\__,_|_|
                                          |___/
  Designed and built by Hitchin Digital  ·  https://hitchin.digital
-->'''

def page(path, title, desc, body, og_image='/img/og.jpg', schema=None, body_class=''):
    full_title = title if 'Full Fat Audio' in title else f'{title} | Full Fat Audio'
    canonical = SITE_URL + path
    ld = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>' if schema else ''
    doc = f'''<!DOCTYPE html>
{CREDIT}
<html lang="en-GB" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#AD1C88">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Full Fat Audio">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_URL}{og_image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css?v={VERSION}">
<script>document.documentElement.className='js'</script>
{ld}
</head>
<body class="{body_class}">
{header(path)}
<main id="main">
{body}
</main>
{footer()}
<script src="/js/site.js?v={VERSION}" defer></script>
</body>
</html>
'''
    out = os.path.join(PUB, path.strip('/'), 'index.html') if path != '/404' else os.path.join(PUB, '404.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(doc)
    if path != '/404':
        SITEMAP.append(path)

SITEMAP = []

def page_head(title, lead='', extra=''):
    return f'''<section class="page-head"><div class="wrap">
<h1>{title}</h1>{f'<p class="lead">{lead}</p>' if lead else ''}{extra}
</div></section>'''

# ---------------------------------------------------------------- components
def vents():
    return '<span class="vents" aria-hidden="true"><i></i><i></i></span>'

def unit(slug, heading='h3'):
    p = PRODUCTS[slug]
    return f'''<li class="unit">
 <a class="plate" href="/products/{slug}/">
  <span class="u-name"><{heading} class="u-model">{e(p["name"])}</{heading}><span class="u-fam">{e(p["family"]["name"])}</span></span>
  {vents()}
  <span class="u-spec">{e(headline(slug))}</span>
  <span class="u-go"><span class="led" aria-hidden="true"></span>View</span>
 </a>
</li>'''

def rack(inner, cls=''):
    return f'<div class="rack {cls}"><ul class="rack-units" role="list">{inner}</ul></div>'

def family_plate(f):
    models = ''.join(f'<li><a href="/products/{s}/">{e(PRODUCTS[s]["name"])}</a></li>' for s in f['models'])
    return f'''<li class="unit unit-family">
 <div class="plate">
  <div class="u-name"><h3 class="u-model"><a href="/products/#{f["id"]}">{e(f["name"])}</a></h3><p class="u-blurb">{e(f["blurb"])}</p></div>
  {vents()}
  <ul class="u-models" role="list">{models}</ul>
 </div>
</li>'''

def news_card(n, h='h3'):
    if n['external']:
        href, note = n['href'], f'{ICONS["out"]}<span>{e(ext_host(n["href"]))}</span>'
        attrs = ' rel="noopener"'
    else:
        href, note, attrs = f'/news/{n["slug"]}/', '', ''
        meta = ' '.join(x for x in n.get('info', []) if not x.startswith('http'))
        note = f'<span>{e(meta)}</span>' if meta else ''
    pic = img(img_path(n['image'], 'news'), '', 'card-img') if n.get('image') and 'default.png' not in n['image'] else '<span class="card-img card-img-blank" aria-hidden="true"></span>'
    return f'''<li class="card"><a href="{e(href, True)}"{attrs}>{pic}<{h} class="card-title">{e(tidy(n["title"]))}</{h}><span class="card-meta">{note}</span></a></li>'''

def cta_band():
    return f'''<section class="cta-band"><div class="wrap cta-grid">
 <div><h2>Need amps for a system?</h2><p>Talk to the people who design and build them. We will help you match amplifiers to your loudspeakers, or point you to your nearest dealer.</p></div>
 <div class="cta-actions"><a class="btn" href="/contact-us/">Send an enquiry</a><a class="btn btn-ghost" href="/distributors/">Find a dealer</a><a class="cta-tel" href="tel:{PHONE_TEL}">{ICONS["phone"]}{PHONE_DISPLAY}</a></div>
</div></section>'''

# ---------------------------------------------------------------- pages
def build_home():
    slides = ['ffa-zion-farrfestival', 'glasto', 'ffa-boomfestival1', 'ffa-space-projectaudio', 'ffa-sgp2015-vortex2', 'ffa-heartbeat1']
    alts = ['Crowd at Zion stage, Farr Festival', 'Glastonbury Festival crowd', 'Boom Festival dance floor', 'Space Ibiza installation by Project Audio',
            'Vortex stage at Secret Garden Party', 'Heartbeat stage crowd']
    shots = ''.join(
        f'<figure class="slide{" is-on" if i == 0 else ""}">{img(f"/img/stage/{s}.webp", a, "", "(min-width: 1400px) 1340px, 100vw", i != 0, f"/img/stage/{s}-sm.webp 900w, /img/stage/{s}.webp {IMGSIZE[f"/img/stage/{s}.webp"][0]}w")}</figure>'
        for i, (s, a) in enumerate(zip(slides, alts)))
    fam = ''.join(family_plate(f) for f in FAMILIES)
    road = ['rack-control-app', 'festival-rack-stack', 'harmony-park-stage', 'twin-racks-gazebo', 'venue-rack-tower', 'tent-amp-racks', 'desert-tower', 'racks-05-06']
    road_alt = {'rack-control-app': 'Engineer adjusting a rack of FFA amplifiers from a phone app', 'festival-rack-stack': 'Stacked FFA amp racks at a festival stage',
                'harmony-park-stage': 'Harmony Park stage with FFA-powered system', 'twin-racks-gazebo': 'Two racks of FFA amplifiers under a festival gazebo',
                'venue-rack-tower': 'Installed equipment rack with FFA amplifiers in a venue', 'tent-amp-racks': 'Row of FFA amp racks in a festival tent',
                'desert-tower': 'Loudspeaker tower on a desert festival stage', 'racks-05-06': 'Numbered FFA amp racks backstage'}
    road_html = ''.join(f'<li>{resp("road", n + ".jpg", road_alt[n], sizes="(min-width: 1000px) 25vw, 50vw", small="-sm")}</li>' for n in road)
    latest = [n for n in C['news'] if n['title'].startswith(('FFA power new London club E1', 'Full Fat Audio flies', 'The Monarchy'))]
    news_html = ''.join(news_card(n) for n in latest)
    body = f'''
<section class="hero">
 <div class="wrap">
  <div class="rack rack-hero">
   <div class="screen" aria-roledescription="carousel" aria-label="FFA amplifiers at work">{shots}</div>
   <div class="plate plate-hero">
    <div class="hero-copy">
     <h1>Power amplifiers, hand built in Hertfordshire.</h1>
     <p>Class D amplifiers and DSP for touring, festivals, nightclubs, theatres and cinemas. Designed and made in England since 2003, with a five year factory warranty.</p>
    </div>
    <div class="hero-side">{vents()}<div class="hero-actions"><a class="btn btn-light" href="/products/">See the range</a><a class="btn btn-line" href="/distributors/">Find a dealer</a></div></div>
   </div>
  </div>
 </div>
</section>

<section class="section">
 <div class="wrap split">
  <div class="split-text">
   <h2>Built for the low end, and for the long haul</h2>
   <p>Full Fat Audio is an independent British company. Every amplifier is assembled and tested at our factory and design centre in Halls Green, near Hitchin, using custom components made for us by specialist UK suppliers.</p>
   <p>You will find FFA amplifiers on festival stages across Europe every summer, and installed in nightclubs, theatres and venues from London to Ibiza, Moscow, Miami and Singapore. Our dual-power bass engines are trusted by Funktion-One Research, who use OEM versions of our amplifiers to power their premier installations.</p>
   <p><a class="more" href="/about/">Our story</a></p>
  </div>
  <ul class="facts" role="list">
   <li><strong>Dual mono</strong><span>Our bass engines give each channel its own power supply. If one side has a problem, the other keeps playing.</span></li>
   <li><strong>Class D PWM</strong><span>Efficient output stages that run cool, so the chassis stays compact and light: 9 to 12 kg in 2U.</span></li>
   <li><strong>Five year warranty</strong><span>Hand built and tested in England, and backed for five years from the date of purchase.</span></li>
  </ul>
 </div>
</section>

<section class="section section-rack" aria-labelledby="range-h">
 <div class="wrap">
  <div class="section-head"><h2 id="range-h">The range</h2><p>Five families of 2U amplifiers and 1U processors. Pick a family, or <a href="/products/#compare">compare every model</a>.</p></div>
  {rack(fam, "rack-families")}
 </div>
</section>

<section class="section" aria-labelledby="road-h">
 <div class="wrap">
  <div class="section-head"><h2 id="road-h">On the road this year</h2><p>From racks, rigs and stages around the world. Follow <a href="{INSTAGRAM}" rel="noopener">@fullfataudioofficial</a> for more.</p></div>
  <ul class="road" role="list">{road_html}</ul>
 </div>
</section>

<section class="section section-alt" aria-labelledby="news-h">
 <div class="wrap">
  <div class="section-head"><h2 id="news-h">In the press</h2><p><a href="/news/">All news and articles</a></p></div>
  <ul class="cards" role="list">{news_html}</ul>
  <aside class="note-dsp">
   <div><h3>G3 DSP software for Mac and PC</h3><p>FATWARE v2.3.2 (February 2025) adds V-Remote support for G3 amplifiers and fixes network access on iOS 18 and FIR filter loading on macOS.</p></div>
   <a class="btn" href="/downloads/#software">Get FATWARE</a>
  </aside>
 </div>
</section>
{cta_band()}'''
    schema = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Full Fat Audio Ltd', 'url': SITE_URL + '/',
              'logo': SITE_URL + '/img/logo.svg', 'telephone': PHONE_TEL, 'email': SALES_EMAIL, 'foundingDate': '2003',
              'address': {'@type': 'PostalAddress', 'streetAddress': 'Meadow Barn, Fairclough Hall Farm, Halls Green', 'addressLocality': 'Hitchin',
                          'addressRegion': 'Hertfordshire', 'postalCode': 'SG4 7DP', 'addressCountry': 'GB'},
              'sameAs': [INSTAGRAM, FACEBOOK]}
    page('/', 'Full Fat Audio | Professional power amplifiers, hand built in England',
         'Full Fat Audio design and manufacture high performance Class D power amplifiers and DSP for professional audio: touring, festivals, clubs, theatres and cinemas. Made in Hertfordshire since 2003.',
         body, schema=schema, body_class='home')


def compare_table():
    rows = ''
    for f in FAMILIES[:4]:
        rows += f'<tr class="grp"><th colspan="7" scope="colgroup">{e(f["name"])}</th></tr>'
        for s in f['models']:
            ch, w8, w4, w2, kg = RANGE[s]
            dsp = 'DSP, Dante' if 'g3' in s else ('G2 DSP option' if s in ('ffa-2004', 'ffa-4004', 'ffa-6004') else '–')
            rows += (f'<tr><th scope="row"><a href="/products/{s}/">{e(PRODUCTS[s]["name"])}</a></th><td>{ch}</td>'
                     f'<td>{watts(w8)}</td><td>{watts(w4)}</td><td>{watts(w2)}</td><td>{kg} kg</td><td>{dsp}</td></tr>')
    return f'''<div class="table-scroll" tabindex="0" role="region" aria-labelledby="compare-h">
<table class="compare">
<caption class="sr">Power per channel at 8, 4 and 2 Ohms, weight and DSP for each amplifier</caption>
<thead><tr><th scope="col">Model</th><th scope="col">Channels</th><th scope="col">8 Ω</th><th scope="col">4 Ω</th><th scope="col">2 Ω</th><th scope="col">Weight</th><th scope="col">DSP</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p class="small">Power per channel. Channel pairs on HD and HD G3 DSP models can be bridged to drive very high power 8 Ω subwoofers. All amplifiers are 2U, 19 inch rack mount.</p>'''


def build_products():
    blocks = ''
    for f in FAMILIES:
        fimg = {'four-channel': '/ffa/files/FFA6004-angle.jpg', 'bass-engines': '/ffa/files/FFA10000-angle.jpg', 'hd': '/ffa/files/8004hd2.jpg',
                'hd-g3-dsp': '/ffa/files/FFA_G3HD_DSP8004_front3q.jpg', 'matrix-dsp': '/ffa/files/FFA_HD8004_IF48X_-matrix_front3q.jpg'}[f['id']]
        pics = img(img_path(fimg, 'products', '-sm'), f'{f["name"]} amplifier', 'fam-img')
        blocks += f'''<section class="family" id="{f["id"]}" aria-labelledby="{f["id"]}-h">
 <div class="family-head">
  <div><h2 id="{f["id"]}-h">{e(f["name"])}</h2><p>{e(f["blurb"])}</p></div>
  <div class="fam-pic">{pics}</div>
 </div>
 {rack("".join(unit(s) for s in f["models"]))}
</section>'''
    dl = [d for d in C['product_downloads_sidebar']]
    body = page_head('Products', 'Professional Class D power amplifiers and matrix DSP processors, designed and hand built in Hertfordshire, England. Every amplifier carries a five year factory warranty.',
                     '<nav class="chips" aria-label="Product families">' + ''.join(f'<a href="#{f["id"]}">{e(f["name"])}</a>' for f in FAMILIES) + '<a href="#compare">Compare</a></nav>')
    body += f'''<div class="wrap">{blocks}
<section class="family" id="compare" aria-labelledby="compare-h">
 <h2 id="compare-h">Compare the amplifiers</h2>
 {compare_table()}
</section>
<section class="family prev-models">
 <h2>Looking for an older model?</h2>
 <p>Datasheets for the FFA-2000, FFA-3600, FFA-5000 and the G1 and G2 DSP amplifiers, plus the FFA user manual, are in <a href="/downloads/">downloads</a>.</p>
</section>
</div>{cta_band()}'''
    page('/products/', 'Products: power amplifiers and DSP',
         'The Full Fat Audio range: four-channel amplifiers, dual-power bass engines, HD and HD G3 DSP Dante amplifiers and matrix DSP processors. Compare power, weight and features.', body)


def parse_extra(x):
    """Turn the free-form DSP/technical blob into titled lists."""
    if not x:
        return []
    t = re.sub(r'<br/?>|</p>|<p>|</?strong>', '\n', x)
    t = html.unescape(re.sub(r'<[^>]+>', '', t))
    lines = [l.strip() for l in t.split('\n') if l.strip()]
    heads = {'DSP Software Functions': 'DSP software functions', 'Technical specifications': 'Technical specifications',
             'Performance & Mechanical': 'Performance and mechanical', 'Audio I/O:': 'Audio I/O', 'Input Processing Features:': 'Input processing',
             'Routing Matrix Modes:': 'Routing matrix modes', 'Output Processing Features:': 'Output processing'}
    sections, cur = [], None
    for l in lines:
        if l in heads:
            cur = {'title': heads[l], 'items': []}
            sections.append(cur)
            continue
        if cur is None:
            cur = {'title': 'More detail', 'items': []}
            sections.append(cur)
        if l.startswith('•'):
            cur['items'].append(l.lstrip('• ').strip())
        elif cur['items'] and (cur['items'][-1].endswith((',', '-', '/below')) or l[0].islower()):
            cur['items'][-1] += ' ' + l
        elif l.startswith('Remote control') or l.startswith('USB Type C') or l.startswith('for offline'):
            if cur['title'] != 'Remote control':
                cur = {'title': 'Remote control', 'items': []}
                sections.append(cur)
            if cur['items'] and not l.startswith('Remote'):
                cur['items'][-1] += ' ' + l
            else:
                cur['items'].append(l)
        else:
            cur['items'].append(l)
    for s in sections:  # join wrapped lines like "Full Mix Matrix, Routing Matrix, Preset" + "Configurations (...)"
        merged = []
        for it in s['items']:
            if merged and (merged[-1].endswith((',', 'Preset', '-')) or it.startswith(('Configurations', '256 Taps'))):
                merged[-1] += ' ' + it
            else:
                merged.append(it)
        s['items'] = merged
    return sections


def spec_rows(p):
    rows, seen = '', {}
    for s in p['specs']:
        lab = s['label'].replace('Audio Signal Inputs', 'Audio inputs').replace('Audio Signal Outputs', 'Audio outputs').replace('Audio Power Outputs', 'Audio outputs')
        lab = tidy(lab).strip()
        val = re.sub(r'^FFA\s*-\s*\d+\s*-\s*', '', s['value']).strip()
        val = tidy(val)
        if lab in ('Power Operational Range',) and val == seen.get('Cooling'):
            continue                                        # legacy data error (duplicated cooling text)
        seen[lab] = val
        val_html = e(val).replace(' Note: ', '<br><span class="small">Note: ').replace('subwoofers', 'subwoofers</span>') if 'Note:' in val else e(val)
        rows += f'<tr><th scope="row">{e(lab[0].upper() + lab[1:].lower() if lab.isupper() and len(lab) > 4 else lab)}</th><td>{val_html}</td></tr>'
    return rows


def build_product(p):
    slug = p['slug']
    fam = p['family']
    imgs = p['images']
    main = imgs[0]
    gallery = ''.join(
        f'<li><button type="button" class="thumb{" is-on" if i == 0 else ""}" data-full="{img_path(s, "products")}" aria-label="Show image {i + 1} of {len(imgs)}"{" aria-pressed=true" if i == 0 else " aria-pressed=false"}>{img(img_path(s, "products", "-sm"), "")}</button></li>'
        for i, s in enumerate(imgs))
    intro = fix_links(tidy(p['intro_html']))
    intro = re.sub(r'<p>(?:(?!</p>).)*DOWNLOAD DATASHEET(?:(?!</p>).)*</p>', '', intro, flags=re.S)
    intro = re.sub(r'<a[^>]*>\s*DOWNLOAD DATASHEET[^<]*</a>', '', intro)
    feats = ''.join(f'<li>{e(tidy(f))}</li>' for f in p['features'])
    apps = fix_links(tidy(p['apps_html']))
    apps = re.sub(r'<p>(?:(?!</p>).)*DOWNLOAD DATASHEET(?:(?!</p>).)*</p>', '', apps, flags=re.S)
    # application lines -> list when they are a <br> run
    if apps.count('<br/>') >= 3:
        lines = [re.sub(r'<[^>]+>', '', l).strip() for l in re.split(r'<br/?>', apps)]
        apps = '<ul class="ticks">' + ''.join(f'<li>{l}</li>' for l in lines if l) + '</ul>'
    specs = spec_rows(p)
    extra = parse_extra(p['extra_html'])
    extra_html = ''
    for s in extra:
        if s['title'] in ('Technical specifications', 'Performance and mechanical'):
            rows = ''
            for it in s['items']:
                if ':' in it:
                    k, v = it.split(':', 1)
                    rows += f'<tr><th scope="row">{e(k.strip())}</th><td>{e(v.strip())}</td></tr>'
                else:
                    rows += f'<tr><td colspan="2">{e(it)}</td></tr>'
            extra_html += f'<div class="spec-block"><h3>{e(s["title"])}</h3><table class="specs">{rows}</table></div>'
        else:
            extra_html += f'<div class="spec-block"><h3>{e(s["title"])}</h3><ul class="ticks">' + ''.join(f'<li>{e(i)}</li>' for i in s['items']) + '</ul></div>'
    # downloads: product's own + shared
    dls = []
    for t, h in p['downloads']:
        h = file_url(h)
        if h == '/downloads/':
            continue
        if any(x in t for x in ('IF48X', 'F48X', 'MATRIX')) and fam['id'] not in ('matrix-dsp',) and 'Users Manual' not in t:
            continue                                           # keep processor datasheets on processor pages
        dls.append((tidy(t), h))
    if fam['id'] in ('hd-g3-dsp', 'matrix-dsp') or slug in ('ffa-6004', 'ffa-2004-hd'):
        dls.append(('FATWARE DSP control software', '/downloads/#software'))
    dl_html = ''.join(
        f'<li><a href="{e(h, True)}">{ICONS["down"] if h.endswith(".pdf") else ICONS["out"]}<span>{e(t)}</span><span class="dl-meta">{file_kind(h) if h.endswith(".pdf") else "Downloads page"}{(" " + file_size(h)) if h.endswith(".pdf") else ""}</span></a></li>'
        for t, h in dls)
    siblings = ''.join(unit(s) for s in fam['models'] if s != slug)
    r = RANGE.get(slug)
    keyspecs = ''
    if r:
        ch, w8, w4, w2, kg = r
        keyspecs = f'''<dl class="keyspecs">
<div><dt>Channels</dt><dd>{ch}</dd></div>
<div><dt>8 Ω</dt><dd>{watts(w8)}</dd></div>
<div><dt>4 Ω</dt><dd>{watts(w4)}</dd></div>
{f"<div><dt>2 Ω</dt><dd>{watts(w2)}</dd></div>" if w2 else ""}
<div><dt>Weight</dt><dd>{kg} kg</dd></div>
</dl>'''
    else:
        keyspecs = '''<dl class="keyspecs">
<div><dt>Inputs</dt><dd>4 analogue + AES</dd></div><div><dt>Outputs</dt><dd>8 analogue + AES</dd></div>
<div><dt>Processing</dt><dd>96kHz, FIR</dd></div><div><dt>Size</dt><dd>1U, 2.5 kg</dd></div></dl>'''
    sub = tidy(p['subtitle']) or fam['name']
    body = f'''<article class="product">
<section class="prod-hero">
 <div class="wrap prod-grid">
  <div class="prod-intro">
   <p class="crumb"><a href="/products/">Products</a> <span aria-hidden="true">/</span> <a href="/products/#{fam["id"]}">{e(fam["name"])}</a></p>
   <h1{' class="long"' if len(p["name"]) > 11 else ''}>{e(p["name"])}</h1>
   <p class="prod-sub">{e(sub)}</p>
   {keyspecs}
   <div class="prod-actions"><a class="btn" href="/contact-us/?model={slug}">Ask about the {e(p["name"])}</a><a class="btn btn-ghost" href="/distributors/">Find a dealer</a></div>
  </div>
  <div class="viewer">
   <div class="viewer-main">{img(img_path(main, "products"), p["name"] + " amplifier", "viewer-img", "(min-width: 1000px) 50vw, 100vw", False, f"{img_path(main, 'products', '-sm')} 720w, {img_path(main, 'products')} {IMGSIZE[img_path(main, 'products')][0]}w")}</div>
   <ul class="viewer-thumbs" role="list">{gallery}</ul>
  </div>
 </div>
</section>
<div class="wrap prod-body">
 <section class="prod-copy">{intro}</section>
 <div class="prod-cols">
  <section><h2>{e(p["features_title"] or "Features at a glance")}</h2><ul class="ticks">{feats}</ul></section>
  <section><h2>Suitable applications</h2>{apps}</section>
 </div>
 {f'<section class="prod-specs" aria-labelledby="spec-h"><h2 id="spec-h">Specifications</h2><table class="specs">{specs}</table></section>' if specs else ''}
 {f'<section class="prod-extra">{extra_html}</section>' if extra_html else ''}
 <section class="prod-dl" aria-labelledby="dl-h"><h2 id="dl-h">Downloads</h2><ul class="dl-list" role="list">{dl_html}</ul></section>
</div>
<section class="section section-rack" aria-labelledby="sib-h"><div class="wrap">
 <div class="section-head"><h2 id="sib-h">More {e(fam["name"])}</h2><p>{e(fam["blurb"])}</p></div>
 {rack(siblings)}
</div></section>
</article>{cta_band()}'''
    desc = f'{p["name"]}: {headline(slug)}. {re.sub("<[^>]+>", " ", intro)}'
    desc = re.sub(r'\s+', ' ', desc).strip()
    desc = desc[:155].rsplit(' ', 1)[0] + '…' if len(desc) > 158 else desc
    schema = {'@context': 'https://schema.org', '@type': 'Product', 'name': p['name'], 'brand': {'@type': 'Brand', 'name': 'Full Fat Audio'},
              'manufacturer': {'@type': 'Organization', 'name': 'Full Fat Audio Ltd'}, 'category': 'Professional audio power amplifier' if r else 'Audio signal processor',
              'image': [SITE_URL + img_path(s, 'products') for s in imgs], 'description': desc, 'url': SITE_URL + f'/products/{slug}/'}
    og = img_path(main, 'products')
    page(f'/products/{slug}/', f'{p["name"]} {headline(slug) if r else "matrix DSP"}', desc, body, og_image=og, schema=schema)


def build_news():
    cards = ''.join(news_card(n, 'h2') for n in C['news'])
    body = page_head('News and press', 'Installs, festivals, trade shows and magazine features from twenty years of Full Fat Audio. For the latest, follow us on <a href="' + INSTAGRAM + '" rel="noopener">Instagram</a>.')
    body += f'<div class="wrap section-tight"><ul class="cards cards-all" role="list">{cards}</ul></div>'
    page('/news/', 'News and press', 'News, installs, festivals and press articles featuring Full Fat Audio amplifiers: Space Ibiza, E11EVEN Miami, Secret Garden Party, Stereophonics and more.', body)
    for n in C['news']:
        if n['external']:
            continue
        info = [x for x in n.get('info', []) if x]
        source = [x for x in info if not x.startswith('http') and not re.match(r'^(January|February|March|April|May|June|July|August|September|October|November|December)\b', x) and not re.match(r'^\d{4}$', x)]
        when = [x for x in info if re.match(r'^(January|February|March|April|May|June|July|August|September|October|November|December)\b', x)]
        site = [x for x in info if x.startswith('http')]
        bits = []
        if source: bits.append(f'<span>{e(source[0])}</span>')
        if when: bits.append(f'<span>{e(when[0])}</span>')
        if site: bits.append(f'<a href="{e(site[0], True)}" rel="noopener">{e(ext_host(site[0]))}</a>')
        meta = f'<p class="article-meta">{"".join(bits)}</p>' if bits else ''
        body_html = fix_links(tidy(n.get('body_html', '')))
        body_html = re.sub(r'^(<br/>\s*)+', '', body_html)
        # magazine text was hard-wrapped with <br>: unwrap inside paragraphs
        body_html = re.sub(r'<br/>\s*\n?(?=[a-z])', ' ', body_html)
        body_html = re.sub(r'<br/>\s*\n?(?=[A-Z][a-z])', ' ', body_html) if n['slug'] in ('e11even-miami-night-club-ffa-amps-used', 'space-ibiza-25-years-anniversary', 'stereophonics-live-sound-by-ffa-amps') else body_html
        pics = ''.join(f'<figure>{img(img_path(i, "news"), "")}</figure>' for i in n.get('images', []))
        embeds = ''
        for u in n.get('embeds', []):
            if 'youtube' in u:
                vid = u.rstrip('/').split('/')[-1]
                embeds += f'<a class="video-link" href="https://www.youtube.com/watch?v={e(vid)}" rel="noopener">{img(img_path(n["image"], "news"), "")}<span>{ICONS["out"]}Watch the video on YouTube</span></a>'
        pdf = file_url(n['pdf']) if n.get('pdf') else ''
        pdf_ok = pdf and os.path.exists(os.path.join(PUB, pdf.lstrip('/')))
        lead_img = img(img_path(n['image'], 'news'), '', 'article-img', lazy=False) if n.get('image') and 'default.png' not in n['image'] and not embeds else ''
        pdf_html = (f'<p class="article-pdf"><a class="btn" href="{e(pdf, True)}">{ICONS["down"]}Read the full article (PDF, {file_size(pdf)})</a></p>' if pdf_ok else '')
        if not re.sub(r'<[^>]+>|\s', '', body_html) and not embeds and pdf_ok:
            body_html = f'<p>Full Fat Audio featured in {e(source[0]) if source else "the press"}{(" in " + e(when[0])) if when else ""}. Download the article below to read it in full.</p>' if (source or when) else '<p>Download the article below to read it in full.</p>'
        art = f'''<article class="article"><div class="wrap article-grid">
<header class="article-head"><p class="crumb"><a href="/news/">News</a></p><h1>{e(tidy(n["title"]))}</h1>{meta}</header>
<div class="article-media">{lead_img}{embeds}</div>
<div class="article-body prose">{body_html}{pics}{pdf_html}</div>
</div></article>'''
        desc = n.get('meta_description') or re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', body_html)).strip()[:150] or n['title']
        page(f'/news/{n["slug"]}/', tidy(n['title']), desc[:158], art,
             og_image=img_path(n['image'], 'news') if n.get('image') and 'default.png' not in n['image'] else '/img/og.jpg')


def build_downloads():
    def group_of(d):
        h = d['href'].lower()
        if d['title'].startswith('G1 DSP Software'):
            return 'allcontrol'
        if not h.endswith('.pdf') and ('FATWARE' in d['title'] or 'DSP' in d['title']):
            return 'software'
        if 'discontinued' in d['cats'] and 'current' not in d['cats']:
            return 'discontinued'
        return 'datasheets'
    groups = [('datasheets', 'Datasheets and manuals', ''),
              ('software', 'FATWARE DSP software', '<p class="group-note">FATWARE controls FFA G3 and G2 DSP amplifiers and FFA matrix processors over Ethernet from a PC, Mac or iPad. Install the latest version for your computer; older versions are kept here for existing systems.</p>'),
              ('discontinued', 'Discontinued products', ''),
              ('allcontrol', 'G1 DSP AllControl software', '<p class="group-note">Control software for first generation FFA DSP amplifiers.</p>')]
    seen, buckets = set(), {g[0]: [] for g in groups}
    for d in C['downloads']:
        key = (re.sub(r'\s+', ' ', d['title']).strip().lower(), d['href'].rsplit('/', 1)[-1])
        if key in seen:
            continue
        seen.add(key)
        buckets[group_of(d)].append(d)
    out = ''
    for gid, gname, intro in groups:
        rows = ''
        for d in buckets[gid]:
            h = file_url(d['href'].replace('http://www.fullfataudio.com', 'https://www.fullfataudio.com'))
            lines = [l.strip(' -\t') for l in tidy(d['desc']).split('\n') if l.strip(' -\t')]
            lines = [l for l in lines if not l.lower().startswith('the new features')]
            if gid == 'software' and len(lines) > 1:
                first = lines[0]
                more = '<details><summary>What’s new</summary><ul>' + ''.join(f'<li>{e(l)}</li>' for l in lines[1:]) + '</ul></details>'
            else:
                first, more = ' '.join(lines), ''
            first = re.sub(r'\s+', ' ', first)
            size = file_size(h) if h.startswith('/files/') else ''
            title = re.sub(r'\s+', ' ', tidy(d['title'])).strip()
            rows += f'''<li class="dl-row">
<div class="dl-info"><h3>{e(title)}</h3>{f"<p>{e(first)}</p>" if first else ""}{more}</div>
<p class="dl-date">{e(d["date"])}</p>
<a class="btn btn-small btn-ghost" href="{e(h, True)}" aria-label="Download {e(title)}">{ICONS["down"]}<span>{file_kind(h)}{(" " + size) if size else ""}</span></a>
</li>'''
        out += f'<section class="dl-group" id="{gid}" aria-labelledby="{gid}-h"><h2 id="{gid}-h">{gname}</h2>{intro}<ul class="dl-rows" role="list">{rows}</ul></section>'
    chips = '<nav class="chips" aria-label="Download types">' + ''.join(f'<a href="#{g}">{n}</a>' for g, n, _ in groups) + '</nav>'
    body = page_head('Downloads', 'Datasheets, the FFA user manual and FATWARE DSP control software, for current and previous models.', chips)
    body += f'<div class="wrap section-tight downloads">{out}</div>'
    page('/downloads/', 'Downloads: datasheets, manual and DSP software',
         'Download Full Fat Audio datasheets, the FFA user manual and FATWARE G3 DSP control software for Mac and PC, plus archive datasheets for discontinued models.', body)


def build_distributors():
    nav = '<nav class="chips" aria-label="Regions">' + ''.join(
        f'<a href="#{re.sub("[^a-z]+", "-", r["region"].lower()).strip("-")}">{e(r["region"])}</a>' for r in C['distributors'] if r['dealers']) + '</nav>'
    out = ''
    for r in C['distributors']:
        if not r['dealers']:
            continue
        rid = re.sub('[^a-z]+', '-', r['region'].lower()).strip('-')
        cards = ''
        for d in r['dealers']:
            name = tidy(d['name'])
            m = re.match(r'^([A-Z][A-Za-z ()]+?)\s*:\s*(.+)$', name)
            where, nm = (m.group(1).strip().title().replace('(South America)', '(South America)'), m.group(2).strip()) if m else ('', name)
            addr_lines = [tidy(l) for l in d['address'].split('\n') if l and l.strip() != nm and not l.lower().startswith(('company:',))]
            addr_lines = [re.sub(r'^(Contact|Address|City|Country|ZIP)\s*:\s*', lambda mm: ('Contact: ' if mm.group(1) == 'Contact' else ''), l) for l in addr_lines]
            contacts = ''
            for c in d['contacts']:
                k, t, h = c['kind'], tidy(c['text'].strip()), c['href'].strip()
                if k.startswith('tel') or k.startswith('tel/fax'):
                    t = re.sub(r'^Tel:\s*', '', t)
                    contacts += f'<li>{ICONS["phone"]}<span>{e(t)}</span></li>'
                elif k == 'email' and h:
                    em = h.replace('mailto:', '').strip()
                    contacts += f'<li>{ICONS["mail"]}<a href="mailto:{e(em, True)}">{e(em)}</a></li>'
                elif k == 'web' and h:
                    contacts += f'<li>{ICONS["out"]}<a href="{e(h, True)}" rel="noopener">{e(ext_host(h))}</a></li>'
            cards += f'''<li class="dealer">{f'<p class="dealer-where">{e(where)}</p>' if where else ''}<h3>{e(nm)}</h3>
<address>{"<br>".join(e(l) for l in addr_lines)}</address><ul class="dealer-contact" role="list">{contacts}</ul></li>'''
        out += f'<section class="region" id="{rid}" aria-labelledby="{rid}-h"><h2 id="{rid}-h">{e(r["region"])}</h2><ul class="dealers" role="list">{cards}</ul></section>'
    body = page_head('Dealers and distributors', 'Buy FFA amplifiers through our dealers in the UK and distributors around the world. If there is no one near you, <a href="/contact-us/">contact us directly</a>.', nav)
    body += f'<div class="wrap section-tight">{out}</div>{cta_band()}'
    page('/distributors/', 'Dealers and distributors', 'Find a Full Fat Audio dealer or distributor in the UK, Europe, the USA and South America, Asia, the Middle East and Australasia.', body)


def build_support():
    s = C['support']['text']
    body = page_head('Service and support', 'FFA amplifiers are built for years of continuous, reliable use with very little maintenance. If something does go wrong, we will get your amplifier back to work as quickly as possible.')
    body += f'''<div class="wrap section-tight support">
<div class="support-grid">
 <section class="prose">
  <h2>Before you send an amplifier in</h2>
  <p>Operator error or unusually extreme conditions can cause faults in any electrical equipment. Please check these first:</p>
  <ul class="ticks">
   <li>The amplifier is connected to the correct mains voltage.</li>
   <li>Everything else in the signal chain is working: mixing console, EQ, controller or crossover, playback source and loudspeakers.</li>
   <li>All external cabling is intact, connected and in phase.</li>
  </ul>
  <h2>Returning an amplifier for repair</h2>
  <p>If your FFA amplifier still does not work properly, return it to the dealer you bought it from, in its original shipping carton, with carriage prepaid. We will return it to you once it has been repaired.</p>
  <p>Please include:</p>
  <ul class="ticks"><li>a description of the fault</li><li>the amplifier serial number</li><li>your address and contact details</li></ul>
 </section>
 <aside class="support-side">
  <div class="panel">
   <h2>Service and technical enquiries</h2>
   <p><a class="big-link" href="mailto:{SERVICE_EMAIL}">{ICONS["mail"]}{SERVICE_EMAIL}</a></p>
   <p><a class="big-link" href="tel:{PHONE_TEL}">{ICONS["phone"]}{PHONE_DISPLAY}</a></p>
   <p><a class="btn" href="/contact-us/?type=service">Send a service enquiry</a></p>
  </div>
  <div class="panel panel-plain">
   <h2>Operation manual</h2>
   <p>Setting up, connections, protection and indicators for FFA amplifiers.</p>
   <p><a class="btn btn-ghost" href="/files/downloads/FFA_manual_webver.pdf">{ICONS["down"]}Download the manual (PDF, {file_size("/files/downloads/FFA_manual_webver.pdf")})</a></p>
  </div>
 </aside>
</div>
<section class="warranty prose" id="warranty" aria-labelledby="w-h">
 <h2 id="w-h">Warranty statement and policy</h2>
 <p>All our products are manufactured by FFA and are warranted to be free from defects in components and factory workmanship under normal use and service for a period of five (5) years from the date of original purchase from an authorised FFA dealer. If a fault occurs with an FFA product during the warranty period we will undertake to repair, or at our option replace, the product at no charge to its owner, provided the unit is returned undamaged and shipping prepaid to an authorised service facility or to the factory.</p>
 <p>This warranty shall be null and void if the product is subjected to:</p>
 <ul class="ticks">
  <li>Repair work or alteration by a person other than those authorised by FFA.</li>
  <li>Exposure to rain, moisture or liquids.</li>
  <li>Glycol smoke or haze fluids. If the amplifier is exposed to this substance, a build-up within the amplifier can cause irreparable damage to components and circuit boards.</li>
  <li>Mechanical damage, including shipping accidents.</li>
  <li>War, civil insurrection, misuse, abuse, operation with incorrect AC voltage, incorrect connections, wrong accessories, incorrect use of accessories, operation with faulty associated equipment, exposure to inclement weather conditions, and normal wear and tear. Units on which the serial number has been removed or defaced will not be eligible for warranty service.</li>
 </ul>
 <p>FFA shall not be responsible for any incidental or consequential damages. FFA’s responsibility is limited to the product itself. FFA take no responsibility for any loss due to cancellation of any events, rent of replacement equipment, costs due to third parties, customer’s loss of profit, or any other indirect costs or losses however incurred.</p>
 <p>FFA operates a policy of continued research and development and accordingly reserves the right to change or improve features and specifications without notice.</p>
 <p>This warranty is exclusive, and no other warranty is expressed or implied. This warranty does not affect your statutory rights. Please contact your supplier for specific regional information, as rights and disclaimers may vary from country to country.</p>
</section>
</div>'''
    page('/support/', 'Service, support and warranty', 'How to get an FFA amplifier serviced or repaired, our five year warranty policy, and the FFA operation manual download.', body)


def build_about():
    body = page_head('About Full Fat Audio', 'We design and manufacture high performance power amplifiers for professional audio, at our factory and design centre in Hertfordshire, England.')
    body += f'''<div class="wrap section-tight about">
<div class="about-grid">
 <section class="prose">
  <p>Full Fat Audio is an independent company, launched in 2003. Our innovative amplifier designs are assembled and tested in Hertfordshire. We specify quality components for their construction and buy them from specialist UK suppliers, who manufacture our custom-designed components for us.</p>
  <p>Our amplifiers are used at many popular live music festivals every year, and are permanently installed in established nightclubs, theatres and music venues in England, Europe and beyond.</p>
  <h2>The technology</h2>
  <p>FFA power amplifiers use our proven, reliable high frequency switch-mode power supply (SMPS). It saves space and weight, and uses less power than traditional low frequency supplies. Our rugged SMPS is specified with massive bulk storage capacitance, so there is no drop in audio performance, even when driving high current 2 Ohm loads.</p>
  <p>Our bass engines, the FFA-6000, FFA-8000 and FFA-10000, have dual independent power supplies. They are built for the most demanding bass applications: we believe the dual mono approach is the best way to achieve ultimate bass performance.</p>
  <p>FFA Class D pulse width modulation (PWM) amplifiers convert mains power very efficiently and are the ideal partner for our power supply. The amplifier stage produces far less wasted heat than a conventional power amplifier, so it does not need massive heat sinks or a large, bulky chassis. Our SMPS uses a high frequency foil-wound transformer that still delivers high current, but is vastly smaller than a traditional low frequency transformer.</p>
  <p>We design our amplifiers knowing they will be used in high temperatures and the most demanding environments. They are compact power packs, with rugged mechanical construction to protect the electronics and ensure a long service life. The output stage uses state of the art MOSFET power devices for reliable, efficient, high current on demand, and careful circuit design ensures high quality sound.</p>
 </section>
 <figure class="about-pic">{resp("", "about-amp.jpg", "Close-up of an FFA amplifier front panel", sizes="(min-width: 1000px) 40vw, 100vw").replace("/img//", "/img/")}</figure>
</div>

<section class="history" id="history" aria-labelledby="hist-h">
 <h2 id="hist-h">Our history</h2>
 <div class="history-grid prose">
  <div>
   <h3>2003: the FFA-5000</h3>
   <p>Our first power amplifier, the FFA-5000, had an unusual feature: dual switch-mode power supplies, so both channels were completely independent of each other. The big advantage of dual power is redundancy. Historically, many amplifier designs that suffered a catastrophic failure lost not one channel of audio but both. Audio performance benefits from this design philosophy too.</p>
   <p>The amplifier section used our own discrete Class D PWM circuitry and was specified to drive 2500 W at 2 Ohms, in a chassis weighing just 12 kg. The FFA-5000 was known for excellent bass reproduction, with no compromise in audio performance when driven into 2 Ohm loads.</p>
  </div>
  <div>
   <h3>The kitchen table years</h3>
   <p>In the early days, amplifiers were built on the kitchen table, and customers often found their orders being soak tested in the bathroom. They weren’t being washed: they were being burnt in, driven into dummy resistive loads, because the bathroom was the only space big enough for the load banks.</p>
   <p>From those humble beginnings, and with the support, feedback and occasional understanding of our loyal customers, FFA designs soon became highly reliable and delivered the very high power our customers needed. Many of the customers who trusted us with their high end shows and festival stages back then are still with us.</p>
  </div>
 </div>
 <h3 class="ach-h">Where you will find FFA</h3>
 <ul class="achievements" role="list">
  <li><strong>Installed worldwide</strong><span>Entertainment venues across the UK, Europe, Asia and the Americas, from small karaoke bars, regional theatres and schools to local nightclubs and world renowned clubs.</span></li>
  <li><strong>Festivals and touring</strong><span>Our rugged design suits temporary installs and touring: the UK’s temperamental summers, snow festivals in the Alps and desert festivals in America and North Africa.</span></li>
  <li><strong>Capital Sound</strong><span>The renowned UK tour house uses FFA four-channel amplifiers Europe-wide, from stage monitors to multi-way front of house systems.</span></li>
  <li><strong>Funktion-One Research</strong><span>The high end loudspeaker designers chose us to supply OEM versions of our amplifiers for premier installations such as Space in Ibiza, Moscow and Egypt.</span></li>
  <li><strong>Noise Control Audio and Stagecore</strong><span>Noise Control Audio power their loudspeakers with FFA OEM amplifiers. Sister company Stagecore supplies 15 stages every year at Glastonbury Festival.</span></li>
 </ul>
</section>
</div>{cta_band()}'''
    page('/about/', 'About us and our history', 'Full Fat Audio is an independent British manufacturer of Class D power amplifiers, founded in 2003 and based in Hertfordshire. Our technology, history and customers.', body)


def build_contact():
    models = ''.join(f'<option value="{s}">{e(PRODUCTS[s]["name"])}</option>' for f in FAMILIES for s in f['models'])
    body = page_head('Contact us', 'Questions about the range, pricing, a system or a repair? Send us a message or give us a call.')
    body += f'''<div class="wrap section-tight contact">
<div class="contact-grid">
 <section class="contact-form-wrap" aria-labelledby="form-h">
  <h2 id="form-h">Send an enquiry</h2>
  <form class="enquiry" id="enquiry" action="/api/enquiry" method="post" novalidate>
   <fieldset class="seg">
    <legend>What is it about?</legend>
    <label><input type="radio" name="type" value="sales" checked><span>Sales and product advice</span></label>
    <label><input type="radio" name="type" value="service"><span>Service and technical</span></label>
    <label><input type="radio" name="type" value="dealer"><span>Becoming a dealer</span></label>
    <label><input type="radio" name="type" value="other"><span>Something else</span></label>
   </fieldset>
   <div class="field-row">
    <p class="field"><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required maxlength="120"></p>
    <p class="field"><label for="f-company">Company <span class="opt">(optional)</span></label><input id="f-company" name="company" autocomplete="organization" maxlength="120"></p>
   </div>
   <div class="field-row">
    <p class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required maxlength="160"></p>
    <p class="field"><label for="f-phone">Phone <span class="opt">(optional)</span></label><input id="f-phone" name="phone" type="tel" autocomplete="tel" maxlength="40"></p>
   </div>
   <div class="field-row">
    <p class="field"><label for="f-country">Country</label><input id="f-country" name="country" autocomplete="country-name" maxlength="80" value="United Kingdom"></p>
    <p class="field"><label for="f-model">Model <span class="opt">(optional)</span></label><select id="f-model" name="model"><option value="">Not sure / not relevant</option>{models}</select></p>
   </div>
   <p class="field field-serial" hidden><label for="f-serial">Serial number <span class="opt">(if you have it)</span></label><input id="f-serial" name="serial" maxlength="60"></p>
   <p class="field"><label for="f-message">Message</label><textarea id="f-message" name="message" rows="6" required maxlength="4000"></textarea></p>
   <p class="hp" aria-hidden="true"><label for="f-website">Website</label><input id="f-website" name="website" tabindex="-1" autocomplete="off"></p>
   <p class="form-note">We will only use your details to reply to your enquiry.</p>
   <p><button class="btn" type="submit">Send enquiry</button></p>
   <p class="form-status" role="status" aria-live="polite"></p>
  </form>
 </section>
 <aside class="contact-side">
  <div class="panel">
   <h2>Call</h2>
   <p><a class="big-link" href="tel:{PHONE_TEL}">{ICONS["phone"]}{PHONE_DISPLAY}</a></p>
   <h2>Email</h2>
   <p>Sales<br><a class="big-link" href="mailto:{SALES_EMAIL}">{ICONS["mail"]}{SALES_EMAIL}</a></p>
   <p>Service and technical<br><a class="big-link" href="mailto:{SERVICE_EMAIL}">{ICONS["mail"]}{SERVICE_EMAIL}</a></p>
  </div>
  <div class="panel panel-plain">
   <h2>Factory and design centre</h2>
   <address>{"<br>".join(e(a) for a in ADDRESS)}</address>
   <p><a class="more" href="https://www.google.com/maps/search/?api=1&amp;query=Fairclough+Hall+Farm+Halls+Green+Hitchin+SG4+7DP" rel="noopener">Open in Google Maps</a></p>
  </div>
 </aside>
</div>
</div>'''
    page('/contact-us/', 'Contact us', f'Contact Full Fat Audio in Halls Green, Hitchin, Hertfordshire. Call {PHONE_DISPLAY}, email sales or service, or send an enquiry online.', body)


def build_simple():
    # Opportunities
    body = page_head('Careers at Full Fat Audio', 'Full Fat Audio is a growing business, and we want to recruit talented people to join our team.')
    body += f'''<div class="wrap section-tight prose narrow">
<p>If you would like to work with us, send your CV to <a href="mailto:{SALES_EMAIL}?subject=Careers%20at%20Full%20Fat%20Audio">{SALES_EMAIL}</a>, or call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a> for an informal conversation.</p>
</div>'''
    page('/opportunities/', 'Careers', 'Recruitment opportunities at Full Fat Audio Ltd, a growing British manufacturer of professional audio amplifiers in Hertfordshire.', body)
    # WEEE
    body = page_head('WEEE and recycling', 'When your FFA product reaches the end of its useful life, please make sure it is recycled properly.')
    body += f'''<div class="wrap section-tight prose narrow">
<p>The WEEE Regulations 2013 are the UK interpretation of the EU WEEE Directive, and aim to reduce the quantity of waste electrical and electronic equipment (WEEE) disposed of in the UK. Producers of electrical and electronic equipment are required to pay for the reuse, recycling and recovery of their products by registering as a producer, which means joining a producer compliance scheme.</p>
<p>Full Fat Audio Ltd has been registered with the producer compliance scheme Comply Direct since January 2007, ensuring 100% compliance with the WEEE Regulations 2013.</p>
<p class="callout">Our WEEE producer registration number is <strong>WEE/GC1527WV</strong>.</p>
<p>Old electrical equipment can be recycled along with its metal enclosure. Our amplifiers are marked with a crossed-out wheeled bin symbol on the rear panel. Please do not put any electrical equipment, including anything marked with the crossed-out wheeled bin symbol, in your general waste bin.</p>
<p>We can arrange WEEE collections for our customers through a trusted network of WEEE recycling facilities made available by Comply Direct. We arrange collection and transport of your WEEE so it is reprocessed and recycled, and the minimum goes to landfill. <a href="/contact-us/?type=other">Ask us about a collection</a>.</p>
<p class="logos">{img("/img/comply-direct.webp", "Comply Direct")}</p>
<p><a href="https://www.complydirect.com" rel="noopener">complydirect.com</a> <a href="http://www.recyclinginaction.com" rel="noopener">recyclinginaction.com</a></p>
</div>'''
    page('/weee/', 'WEEE and recycling', 'Full Fat Audio is registered with Comply Direct for WEEE compliance (WEE/GC1527WV). How to recycle your FFA amplifier at the end of its life.', body)
    # Legal
    body = page_head('Legal')
    body += f'''<div class="wrap section-tight prose narrow">
<h2>Company information</h2>
<p>This website is operated by Full Fat Audio Ltd, Meadow Barn, Fairclough Hall Farm, Halls Green, Hitchin, Hertfordshire, SG4 7DP, United Kingdom.</p>
<p>Telephone <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>. Email <a href="mailto:{SALES_EMAIL}">{SALES_EMAIL}</a>.</p>
<h2>Product information</h2>
<p>FFA operates a policy of continued research and development and reserves the right to change or improve features and specifications without notice. See our <a href="/support/#warranty">warranty statement</a> for warranty terms.</p>
<h2>Trademarks</h2>
<p>Neutrik®, speakON® and powerCON® are registered trademarks of Neutrik AG. Dante is a trademark of Audinate. Other product and company names are the property of their respective owners.</p>
<h2>Recycling</h2>
<p>Our WEEE producer registration number is WEE/GC1527WV. <a href="/weee/">How to recycle FFA equipment</a>.</p>
</div>'''
    page('/legal/', 'Legal', 'Company and legal information for Full Fat Audio Ltd, Hitchin, Hertfordshire.', body)
    # 404
    body = f'''<section class="page-head notfound"><div class="wrap">
<h1>That page has gone quiet</h1>
<p class="lead">We could not find the page you asked for. It may have moved when we rebuilt the website.</p>
<p class="hero-actions"><a class="btn" href="/products/">Browse the range</a><a class="btn btn-ghost" href="/downloads/">Downloads</a><a class="btn btn-ghost" href="/contact-us/">Contact us</a></p>
</div></section>'''
    page('/404', 'Page not found', 'The page you were looking for could not be found.', body)


def build_assets():
    open(os.path.join(PUB, 'img', 'logo.svg'), 'w').write(logo_svg(standalone=True))
    open(os.path.join(PUB, 'favicon.svg'), 'w').write(favicon_svg())
    urls = ''.join(f'<url><loc>{SITE_URL}{p}</loc></url>' for p in sorted(SITEMAP))
    open(os.path.join(PUB, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    open(os.path.join(PUB, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n')


if __name__ == '__main__':
    build_home(); build_products()
    for p in C['products']:
        build_product(p)
    build_news(); build_downloads(); build_distributors(); build_support(); build_about(); build_contact(); build_simple()
    build_assets()
    print(len(SITEMAP), 'pages')
