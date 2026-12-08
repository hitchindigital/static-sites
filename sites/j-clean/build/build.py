#!/usr/bin/env python3
"""Generates the J-Clean site into ../public from content.json + the content below.

Run:  python3 build/build.py      (from sites/j-clean)
Images in public/img were converted once from the old j-clean.co.uk site; this script only writes HTML/XML.
"""
import json, os, re, html, datetime
from icons import ic, stars

CREDIT = "<!--\n\n   _   _ _ _       _     _         ____  _       _ _        _\n  | | | (_) |_ ___| |__ (_)_ __   |  _ \\(_) __ _(_) |_ __ _| |\n  | |_| | | __/ __| '_ \\| | '_ \\  | | | | |/ _` | | __/ _` | |\n  |  _  | | || (__| | | | | | | | | |_| | | (_| | | || (_| | |\n  |_| |_|_|\\__\\___|_| |_|_|_| |_| |____/|_|\\__, |_|\\__\\__,_|_|\n                                           |___/\n\n  Created by Hitchin Digital\n  https://hitchin.digital\n\n-->"

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.normpath(os.path.join(HERE, '..', 'public'))
SITE_URL = 'https://jclean.hitchin.build'   # change to https://j-clean.co.uk at launch (and remove the noindex rule in public/_headers)
D = json.load(open(os.path.join(HERE, 'content.json'), encoding='utf-8'))
E = html.escape
YEAR = datetime.date.today().year

BIZ = dict(
    name='J-Clean', phone='01462 420639', phone_tel='+441462420639', email='info@j-clean.co.uk',
    addr='Suite 9, 30 Bancroft, Hitchin SG5 1LE', vat='828288981', reg='4926082',
    facebook='https://www.facebook.com/pages/J-Clean/269302426442659', x='https://x.com/jclean_herts',
    google='https://www.google.com/search?q=J-Clean+carpet+cleaning+Hitchin+reviews',
)
PEOPLE = [('Jill Lucas', 'Office', '07790 581508'), ('Richard Lucas', '', '07866 428151'), ('Jerry Lucas', '', '07866 471327')]
N_TESTIMONIALS = len(D['testimonials'])
T_COUNT = f'{(N_TESTIMONIALS // 50) * 50}+'   # e.g. 450+
YEARS = YEAR - 1984

def slugify(s):
    s = re.sub(r"[’']", '', s.lower())
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def paras(text):
    out = []
    for block in re.split(r'\n\s*\n', text.strip()):
        block = block.strip()
        if not block:
            continue
        lines = [l.strip() for l in block.split('\n') if l.strip()]
        if all(l.startswith('• ') for l in lines):
            out.append('<ul>' + ''.join(f'<li>{E(l[2:])}</li>' for l in lines) + '</ul>')
        else:
            out.append('<p>' + '<br>'.join(E(l) for l in lines) + '</p>')
    return '\n'.join(out)

def img(name, alt, w, h, cls='', eager=False, sizes='(max-width: 800px) 100vw, 50vw', sm=True):
    """Responsive <img> for a converted image (name without extension, relative to /img)."""
    srcset = f' srcset="/img/{name}-sm.webp 720w, /img/{name}.webp {w}w" sizes="{sizes}"' if sm else ''
    load = ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ''
    return f'<img{c} src="/img/{name}.webp"{srcset} width="{w}" height="{h}" alt="{E(alt)}"{load}>'

# ---------------------------------------------------------------- services
SERVICES = [
 dict(slug='carpet-cleaning', name='Carpet Cleaning – Hot Water Extraction', short='Carpet cleaning', img='svc-hot-water', w=1024, h=680,
      alt='J-Clean technician cleaning carpets at a furniture store in Letchworth', icon='droplet',
      blurb='A deep-down clean that lifts embedded grit, leaves no sticky residue and dries fast.',
      body=['Did you know that it is important not to wait until your carpets and rugs look dirty but to maintain them by cleaning them regularly, which will prolong their life?',
            'We use only the best, most effective cleaning system – Hot Water Extraction Cleaning – and the highest quality solutions. This system is the only method recommended by the world’s leading carpet manufacturers, Shaw Industries.',
            'Your carpets and rugs will receive a deep-down clean which will remove the surface stains and soiling and also the dirt and damaging grit which is embedded at the base of the pile. This method leaves no sticky residue and so avoids fast re-soiling. Fast drying is guaranteed, meaning carpets can be walked on almost straight away. All spots and stains will be individually treated with specialist spot and stain removal techniques.',
            'Cleaning your carpets will leave your home feeling fresh, clean and deodorised, but you will also have extended the life and improved the appearance of your soft furnishings.'],
      points=['Recommended by leading carpet manufacturers', 'Removes embedded grit at the base of the pile', 'No sticky residue, so no fast re-soiling', 'Fast drying – walk on it almost straight away'],
      kw=['carpet', 'dried']),
 dict(slug='carpet-dry-cleaning', name='Carpet Cleaning – Dry Cleaning', short='Carpet dry cleaning', img='svc-dry', w=800, h=600,
      alt='Rotary dry cleaning machine on a commercial carpet', icon='wind',
      blurb='A dry method for carpets and rugs whose make-up is unsuitable for hot water extraction.',
      body=['We also offer a dry carpet cleaning method which is used for carpets and rugs which, due to their make-up, are unsuitable for hot water extraction cleaning.',
            'Cleaning your carpets will leave your home feeling fresh, clean and deodorised, but you will also have extended the life and improved the appearance of your soft furnishings.'],
      points=['Ideal for moisture-sensitive carpets and rugs', 'Fresh, clean and deodorised results', 'Extends the life of your carpets'], kw=['carpet']),
 dict(slug='rug-cleaning', name='Rug Cleaning', short='Rug cleaning', img='svc-rug', w=1024, h=680,
      alt='Patterned rug after cleaning by J-Clean', icon='sparkle',
      blurb='Every rug is inspected first so the right method and solutions care for your investment.',
      body=['We are proud to offer a specialist rug cleaning service of a very high standard. All rugs are inspected before cleaning to ensure that the right methods and solutions are used when caring for your valuable investment.',
            f'With over {YEARS} years’ experience of rug cleaning in Hertfordshire and Bedfordshire you can be assured that they are in safe hands and will be treated with the utmost care and attention.'],
      points=['Every rug inspected before cleaning', 'Method and solutions matched to the rug', 'Utmost care for valuable rugs'], kw=['rug']),
 dict(slug='upholstery-cleaning', name='Upholstery Cleaning', short='Upholstery cleaning', img='svc-upholstery', w=1400, h=1046,
      alt='Richard cleaning a light coloured settee', icon='home',
      blurb='Tried and tested methods for every type of fabric – suites, chairs, settees and more.',
      body=['We believe that our standards for cleaning upholstery are unrivalled. Our tried and tested methods are the result of over ' + str(YEARS) + ' years’ experience of cleaning all types of fabric and upholstery. On average we would spend at least 3–4 hours cleaning a three piece suite; however, sometimes further time may be needed to ensure the best results possible are achieved.',
            'We are sure you will be delighted how clean and fresh your upholstery will look.'],
      points=['All types of fabric upholstery', 'At least 3–4 hours on a three piece suite', 'Recommended by top furniture retailers'], kw=['suite', 'sofa', 'settee', 'upholstery']),
 dict(slug='leather-cleaning', name='Leather Cleaning & Reconditioning', short='Leather cleaning', img='svc-leather', w=1024, h=768,
      alt='Adding a leather conditioner to freshly cleaned leather upholstery', icon='shield',
      blurb='Specialist cleaning mousse and conditioning cream keep leather soft, supple and protected.',
      body=['To bring out the best in your leather upholstery and maintain its soft supple feel, a specialised leather cleaning mousse and conditioning/protecting cream are part of our leather cleaning system.',
            'Regular cleaning and conditioning are essential in keeping the leather from drying out, cracking and peeling, especially as a result of leather upholstery sitting in direct sunlight or close to central heating radiators.'],
      points=['Specialised leather cleaning mousse', 'Conditioning and protecting cream', 'Helps prevent drying, cracking and peeling'], kw=['leather']),
 dict(slug='spot-stain-removal', name='Spot & Stain Removal', short='Spot & stain removal', img='svc-stain', w=1024, h=768,
      alt='Tricky cosmetic stain removed from a brand new carpet', icon='target',
      blurb='Specialist products and years of know-how – call us straight away for the best result.',
      body=['If you have accidentally stained your carpet or upholstery we have a range of specialist products and years of technical experience for removing spots and stains. Contacting us straight away and allowing us to work on the stain quickly will in most cases achieve an excellent result.'],
      points=['Specialist spot and stain products', 'Free advice – call us straight away', 'Red wine, blood, nail varnish, grease and more'], kw=['stain', 'wine']),
 dict(slug='scotchgard-protection', name='Scotchgard Protection', short='Scotchgard protection', img='svc-scotchgard', w=460, h=360,
      alt='Red wine spill beading on a Scotchgard protected fabric', icon='award',
      blurb='Long-lasting protection for new or freshly cleaned carpets and upholstery.',
      body=['We provide a Scotchgard protection service for your carpets and upholstery. This can be applied to new or freshly cleaned carpets and upholstery.'],
      points=['Resists soiling', 'Spills can be blotted away more easily', 'Long lasting protection', 'Easier, more effective cleaning', 'Preserves the appearance', 'Protects your investment'],
      kw=['scotchgard', 'protect']),
]
SVC = {s['slug']: s for s in SERVICES}

STAIN_ADVICE = dict(
    do=['Always act quickly – and if in doubt, call us for free advice. It could save you the cost of replacing your carpets or upholstery.',
        'Be patient and never panic when trying to remove spillages.',
        'Gently dab the affected area with a clean white towel – this will lift most spillages.',
        'If a stain is still evident, dab with a white towel rinsed in COLD water, working from the outside of the stain inwards to stop it spreading.'],
    dont=['Never scrub or rub – this distorts the pile, which can then lead to permanent marking.',
          'Never use off-the-shelf supermarket shampoos – they tend to set the stain and clog the pile with sticky foam that is impossible to rinse out, and can darken the area as dirt sticks to the dried-in foam.',
          'Avoid products with oxidising bleaches – they tint stains to make them less visible but tend to bleach and lighten fibres.',
          'Don’t leave it – if a stain is left untreated it may become impossible to remove.'])

WHY = [('users', 'Family based business'), ('shield', 'All our technicians are fully trained, insured and in uniform'),
       ('clock', 'Quick drying time with minimum disruption'), ('target', 'Expert stain removal techniques'),
       ('leaf', 'Residue free solutions that prolong the carpet’s life'), ('award', f'Over {YEARS} years of experience'),
       ('pound', 'No hidden costs – the price we quote is the price you pay'), ('smile', 'Above all, an efficient and friendly service')]

HERTS = ['Hitchin', 'Pirton', 'Ickleford', 'Stevenage', 'Graveley', 'Wymondley', 'Letchworth', 'Baldock', 'Ashwell', 'Royston', 'Hertford', 'Hoddesdon', 'Broxbourne', 'Cheshunt', 'Ware', 'Stanstead Abbotts', 'Bishops Stortford', 'Buntingford', 'Puckeridge', 'Standon', 'Sawbridgeworth', 'Much Hadham', 'Watton at Stone', 'Walkern', 'Benington', 'Knebworth', 'Tewin', 'Welwyn', 'Welwyn Garden City', 'Hatfield', 'St Albans', 'Harpenden', 'Redbourn', 'Markyate', 'London Colney', 'Hemel Hempstead', 'Potters Bar', 'Offley']
BEDS = ['Luton', 'Stopsley', 'Bedford', 'Arlesey', 'Shillington', 'Meppershall', 'Shefford', 'Biggleswade', 'Sandy', 'Stotfold', 'Dunstable', 'Houghton Regis', 'Ampthill', 'Flitwick', 'Lower Stondon', 'Henlow', 'Clifton', 'Langford', 'Wrestlingworth', 'Gravenhurst', 'Clophill', 'Silsoe', 'Maulden', 'Cranfield', 'Marston Moretaine', 'Wootton', 'Kempston', 'Haynes', 'Great Barford', 'Blunham', 'Potton', 'Studham', 'Leighton Buzzard', 'Woburn', 'Tempsford', 'Toddington', 'Harlington', 'Westoning', 'Barton Le Clay']
KEY_TOWNS = ['Hitchin', 'Baldock', 'Bedford', 'Letchworth', 'Stevenage', 'Luton', 'Dunstable', 'Biggleswade', 'Royston']

FEATURED_T = ['J Churchman, Henlow', 'S Maddison, Hitchin', 'S Jones, Pirton', 'A Maple, Pirton', 'P Goude, Letchworth', 'L Daniels, Stotfold',
              'A Eglinton, Stevenage', 'F Worboys, Hitchin', 'S Bishop Welwyn Garden City', 'C Payne, Bedford', 'M Smith, Stanford', 'L Harvey, Dunstable']

def tcard(t, cls=''):
    name = t['name'].strip()
    initial = (re.sub(r'^(mr|mrs|ms|miss|dr)\.?\s+', '', name, flags=re.I)[:1] or 'J').upper()
    c = f' {cls}' if cls else ''
    body = '<br>'.join(E(l) for l in t['text'].split('\n') if l.strip())
    return (f'<figure class="t-card{c}">{ic("quote", "q")}'
            f'<blockquote>{body}</blockquote><footer><span class="av" aria-hidden="true">{E(initial)}</span>'
            f'<span><cite>{E(name)}</cite>{stars()}</span></footer></figure>')

def featured_testimonials():
    by = {t['name']: t for t in D['testimonials']}
    return [by[n] for n in FEATURED_T if n in by]

def testimonial_for(keywords, exclude=()):
    for t in D['testimonials']:
        txt = t['text'].lower()
        if 80 < len(t['text']) < 330 and any(k in txt for k in keywords) and t['name'] not in exclude:
            return t
    return D['testimonials'][0]

# ---------------------------------------------------------------- news
SKIP_NEWS = {'94', '57'}   # old notices that the previous contact form was broken – not true of the new site
NEWS = []
seen = {}
for s in D['news']:
    if s['id'] in SKIP_NEWS:
        continue
    t = s['title'].strip()
    if t.isupper():
        t = t.capitalize()
    if t.startswith('Have you taken down your Christmas decorations'):
        t = 'Have you taken down your Christmas decorations?'
    t = re.sub(r'\.{3,}$', '', t).rstrip(' .')
    base = slugify(t)[:60].strip('-')
    seen[base] = seen.get(base, 0) + 1
    slug = base if seen[base] == 1 else f'{base}-{seen[base]}'
    body = s['body'].replace('…', '…')
    plain = re.sub(r'\s+', ' ', body).strip()
    exc = plain[:150].rsplit(' ', 1)[0].rstrip(',.;:') + '…' if len(plain) > 150 else plain
    NEWS.append(dict(id=s['id'], title=t, slug=slug, body=body, excerpt=exc, imgs=s.get('imgs', [])))

# ---------------------------------------------------------------- layout
NAV = [('/', 'Home'), ('/about/', 'About'), ('/services/', 'Services'), ('/gallery/', 'Gallery'),
       ('/testimonials/', 'Testimonials'), ('/areas/', 'Areas'), ('/news/', 'News'), ('/contact/', 'Contact')]

def header(path):
    items = []
    for href, label in NAV:
        if href == '/':
            continue   # the logo links home; keeps the desktop menu uncluttered
        cur = ' aria-current="page"' if href == path else ''
        act = ' active' if (href != '/' and path.startswith(href) and href != path) else ''
        if href == '/services/':
            sub = ''.join(f'<li><a href="/services/{s["slug"]}/"><img src="/img/{s["img"]}-sm.webp" alt="" width="46" height="46" loading="lazy"><span>{E(s["short"].capitalize())}<small>{E(s["blurb"][:58].rsplit(" ",1)[0])}…</small></span></a></li>' for s in SERVICES)
            sub += '<li><a class="all" href="/services/">All services ' + ic('arrow') + '</a></li>'
            items.append(f'<li class="has-sub"><a class="nl{act}" href="/services/"{cur} aria-haspopup="true">Services {ic("chev")}</a><ul class="sub">{sub}</ul></li>')
        else:
            items.append(f'<li><a class="nl{act}" href="{href}"{cur}>{label}</a></li>')
    dnav = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == path else ''
        dnav.append(f'<a href="{href}"{cur}>{label}</a>')
        if href == '/services/':
            dnav.append('<div class="d-sub">' + ''.join(f'<a href="/services/{s["slug"]}/">{E(s["short"].capitalize())}</a>' for s in SERVICES) + '<a href="/care-kit/">Care Kit</a></div>')
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap"><div class="tb-l">{stars()} &nbsp;Family-run carpet &amp; upholstery cleaners in Hitchin since 1984</div>
<div class="tb-r"><a href="tel:{BIZ['phone_tel']}">{ic('phone')}{BIZ['phone']}</a><a class="tb-email" href="mailto:{BIZ['email']}">{ic('mail')}{BIZ['email']}</a></div></div></div>
<header class="header" id="top"><div class="wrap">
<a class="brand" href="/" aria-label="J-Clean home"><img src="/img/logo.svg" alt="J-Clean" width="300" height="95"></a>
<nav class="nav" aria-label="Main"><ul>{''.join(items)}</ul></nav>
<div class="hdr-cta"><a class="hdr-phone" href="tel:{BIZ['phone_tel']}"><small>Call Jill</small><strong>{BIZ['phone']}</strong></a>
<a class="btn btn-sm" href="/contact/">Free quote</a>
<button class="burger" type="button" aria-label="Open menu" aria-controls="drawer" aria-expanded="false">{ic('menu')}</button></div>
</div></header>
<div class="drawer" id="drawer" aria-hidden="true"><div class="scrim" data-close></div><div class="panel" role="dialog" aria-modal="true" aria-label="Menu">
<div class="d-head"><img src="/img/logo.svg" alt="J-Clean" width="300" height="95"><button class="burger" type="button" aria-label="Close menu" data-close style="display:inline-flex">{ic('x')}</button></div>
<nav aria-label="Mobile">{''.join(dnav)}</nav>
<div class="d-foot"><a class="btn" href="/contact/">{ic('send','btn-ico')}Get a free quote</a><a class="btn btn-ghost" href="tel:{BIZ['phone_tel']}">{ic('phone')}{BIZ['phone']}</a></div>
</div></div>'''

def footer(path=''):
    svc = ''.join(f'<li><a href="/services/{s["slug"]}/">{E(s["short"].capitalize())}</a></li>' for s in SERVICES)
    band = '' if path == '/contact/' else f'<section class="section-sm"><div class="wrap">{cta_band()}</div></section>'
    return f'''{band}
<footer class="footer"><div class="wrap"><div class="f-grid">
<div class="f-brand"><img src="/img/logo-white.svg" alt="J-Clean" width="300" height="95" loading="lazy">
<p>Hertfordshire and Bedfordshire’s premier carpet and upholstery cleaning specialists. Family-run from Hitchin since 1984.</p>
<div class="social"><a href="{BIZ['facebook']}" rel="noopener" target="_blank" aria-label="J-Clean on Facebook">{ic('facebook')}</a><a href="{BIZ['x']}" rel="noopener" target="_blank" aria-label="J-Clean on X (Twitter)">{ic('xlogo')}</a></div></div>
<div><h4>Services</h4><ul>{svc}<li><a href="/care-kit/">J-Clean Care Kit</a></li></ul></div>
<div><h4>J-Clean</h4><ul><li><a href="/about/">About us</a></li><li><a href="/gallery/">Gallery</a></li><li><a href="/testimonials/">Testimonials</a></li><li><a href="/areas/">Areas we cover</a></li><li><a href="/news/">News</a></li><li><a href="/contact/">Contact &amp; quotes</a></li></ul></div>
<div><h4>Get in touch</h4><ul class="f-contact">
<li>{ic('phone')}<span><a href="tel:{BIZ['phone_tel']}">{BIZ['phone']}</a><br><small>Office – ask for Jill</small></span></li>
<li>{ic('mail')}<a href="mailto:{BIZ['email']}">{BIZ['email']}</a></li>
<li>{ic('pin')}<span>{E(BIZ['addr'])}</span></li></ul>
<div class="cards-ok">{ic('card')}We accept all major UK cards</div></div>
</div>
<div class="f-bottom"><div>© {YEAR} J-Clean. VAT No. {BIZ['vat']} · Registered in England No. {BIZ['reg']} · Registered Office: {E(BIZ['addr'])}</div>
<div class="legal"><a href="/terms/">Terms of use</a><a href="/privacy/">Privacy policy</a><span>Website by <a href="https://hitchin.digital" target="_blank" rel="noopener">Hitchin Digital</a></span></div></div>
</div></footer>
<div class="mbar"><a class="btn btn-ghost" href="tel:{BIZ['phone_tel']}">{ic('phone')}Call</a><a class="btn" href="/contact/">{ic('send')}Free quote</a></div>'''

def cta_band(title='Ready for cleaner, fresher carpets?', text='Tell us what needs cleaning and we’ll come back with a fixed quote – the price we quote is the price you pay.'):
    return f'''<div class="cta-band rv"><div><span class="eyebrow">Free, no-obligation quotes</span><h2>{title}</h2><p>{text}</p></div>
<div class="acts"><a class="tel" href="tel:{BIZ['phone_tel']}">{ic('phone')}<span><small>Call Jill in the office</small>{BIZ['phone']}</span></a>
<a class="btn btn-light btn-lg" href="/contact/">Request a free quote {ic('arrow')}</a></div></div>'''

def jsonld():
    data = {
        '@context': 'https://schema.org', '@type': 'LocalBusiness', '@id': SITE_URL + '/#business',
        'name': 'J-Clean', 'description': 'Family-run carpet and upholstery cleaning specialists serving Hertfordshire and Bedfordshire since 1984.',
        'url': SITE_URL + '/', 'telephone': '+44 1462 420639', 'email': BIZ['email'], 'image': SITE_URL + '/img/og.jpg', 'logo': SITE_URL + '/img/logo.svg',
        'foundingDate': '1984', 'founder': {'@type': 'Person', 'name': 'Jerry Lucas'}, 'vatID': 'GB' + BIZ['vat'],
        'address': {'@type': 'PostalAddress', 'streetAddress': 'Suite 9, 30 Bancroft', 'addressLocality': 'Hitchin', 'addressRegion': 'Hertfordshire', 'postalCode': 'SG5 1LE', 'addressCountry': 'GB'},
        'areaServed': [{'@type': 'AdministrativeArea', 'name': 'Hertfordshire'}, {'@type': 'AdministrativeArea', 'name': 'Bedfordshire'}],
        'sameAs': [BIZ['facebook'], BIZ['x']], 'paymentAccepted': 'Cash, Credit Card, Debit Card',
        'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'Cleaning services', 'itemListElement': [
            {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': s['name'], 'url': f"{SITE_URL}/services/{s['slug']}/"}} for s in SERVICES]},
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'

def page(path, title, desc, main, head_extra='', og_img='/img/og.jpg', schema=False):
    full_title = title if 'J-Clean' in title else f'{title} | J-Clean'
    canon = SITE_URL + path
    return f'''<!doctype html>
<html lang="en-GB" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc)}">
{CREDIT}
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#4d4580">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="J-Clean"><meta property="og:locale" content="en_GB">
<meta property="og:title" content="{E(full_title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE_URL}{og_img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/fonts/fraunces.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/fonts/figtree.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css?v={VER}">
<script>document.documentElement.classList.remove('no-js')</script>
{jsonld() if schema else ''}{head_extra}
</head>
<body>
{header(path)}
<main id="main">
{main}
</main>
{footer(path)}
<script src="/js/site.js?v={VER}" defer></script>
</body>
</html>'''

def crumbs(*items):
    li = ['<li><a href="/">Home</a></li>']
    for href, label in items[:-1]:
        li.append(f'<li><a href="{href}">{E(label)}</a></li>')
    li.append(f'<li aria-current="page">{E(items[-1][1])}</li>')
    ld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE_URL + h} for i, (h, n) in enumerate([('/', 'Home')] + list(items))]}
    return f'<nav aria-label="Breadcrumb"><ol class="crumbs">{"".join(li)}</ol></nav><script type="application/ld+json">{json.dumps(ld)}</script>'

def phero(crumb, h1, lead='', eyebrow=''):
    eb = f'<span class="eyebrow">{eyebrow}</span>' if eyebrow else ''
    ld = f'<p class="lead">{lead}</p>' if lead else ''
    return f'<section class="phero"><div class="wrap">{crumb}{eb}<h1>{h1}</h1>{ld}</div></section>'

def write(path, content):
    fp = os.path.join(PUB, path.strip('/'), 'index.html') if path != '/404' else os.path.join(PUB, '404.html')
    if path == '/':
        fp = os.path.join(PUB, 'index.html')
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(content)
    PAGES.append(path)

PAGES = []
VER = datetime.datetime.now().strftime('%Y%m%d%H%M')

def svc_cards(limit=None, feature=True):
    cards = []
    for s in SERVICES[:limit]:
        cards.append(f'''<a class="svc-card rv" href="/services/{s['slug']}/"><div class="img"><img src="/img/{s['img']}-sm.webp" alt="{E(s['alt'])}" width="720" height="{round(720*s['h']/s['w'])}" loading="lazy" decoding="async"></div>
<div class="body"><h3>{E(s['name'])}</h3><p>{E(s['blurb'])}</p><span class="link-arrow">Find out more {ic('arrow')}</span></div></a>''')
    if feature:
        cards.append(f'''<a class="svc-card feature rv" href="/care-kit/"><div class="body"><span class="eyebrow">Look after it yourself</span><h3>J-Clean Care Kit</h3>
<p>Everything you need to care for and maintain your carpets and fabric upholstery between cleans – including our spot stain remover.</p><span class="link-arrow">See what’s in the kit {ic('arrow')}</span></div></a>''')
    return '<div class="svc-grid">' + ''.join(cards) + '</div>'

def town_chips(towns):
    return '<ul class="town-chips">' + ''.join(f'<li>{ic("pin")}{E(t)}</li>' for t in towns) + '</ul>'

# ---------------------------------------------------------------- HOME
def home():
    why = ''.join(f'<li class="rv"><span class="ic">{ic(i)}</span><span>{E(t)}</span></li>' for i, t in WHY)
    tcards = ''.join(tcard(t) for t in featured_testimonials())
    m = f'''
<section class="hero"><div class="wrap">
<div class="hero-copy">
<span class="eyebrow">Carpet &amp; upholstery cleaning · Herts &amp; Beds</span>
<h1>Cleaner, fresher, <em>healthier</em> carpets – at home or at work.</h1>
<p class="lead">As your local premier carpet and upholstery cleaning specialists, we offer the very latest in cleaning equipment and materials. Family-run from Hitchin since 1984.</p>
<div class="hero-ctas"><a class="btn btn-lg" href="/contact/">Get a free quote {ic('arrow')}</a><a class="btn btn-ghost btn-lg" href="tel:{BIZ['phone_tel']}">{ic('phone')}{BIZ['phone']}</a></div>
<ul class="chips"><li>{ic('check-circle')}Trained, insured &amp; uniformed</li><li>{ic('check-circle')}Fixed quotes, no hidden costs</li><li>{ic('check-circle')}Quick drying</li></ul>
</div>
<div class="hero-art">
<div class="hero-img">{img('hero', 'J-Clean technician cleaning a cream fabric sofa', 2000, 1494, eager=True, sizes='(max-width: 960px) 100vw, 46vw')}</div>
<div class="float f1"><span class="f-ico">{ic('users')}</span><span><strong>Family-run since 1984</strong><small>Started by Jerry Lucas, joined by his brother Richard in 1991</small></span></div>
<div class="float f2"><span><span class="big">5★</span></span><span><strong>Google reviews</strong><small>{T_COUNT} testimonials</small></span></div>
</div>
</div></section>

<div class="wrap"><div class="stats rv">
<div class="stat"><div class="num">1984</div><p>Established in Hitchin – over {YEARS} years’ experience</p></div>
<div class="stat"><div class="num">{T_COUNT}</div><p>Genuine testimonials from delighted customers</p></div>
<div class="stat"><div class="num">5{stars(1)}</div><p>Rated on Google – most customers come by recommendation</p></div>
<div class="stat"><div class="num">2</div><p>Counties covered – Hertfordshire and Bedfordshire</p></div>
</div></div>

<section class="section"><div class="wrap why">
<div class="why-aside"><span class="eyebrow">Why choose J-Clean?</span><h2>The best standard of cleaning <em>money can buy</em></h2>
<p class="lead">Our professional service is recommended and used by top furniture retailers and manufacturers – and a large number of customers come back to us year after year.</p>
<a class="link-arrow" href="/about/">Meet the family {ic('arrow')}</a>
<div class="img">{img('showroom', 'J-Clean cleaning the carpets at a furniture store in Letchworth', 1024, 680, sizes='(max-width: 960px) 100vw, 40vw')}</div></div>
<ul class="why-list">{why}</ul>
</div></section>

<section class="section bg-tint"><div class="wrap">
<div class="sec-head center"><span class="eyebrow">Our services</span><h2>Carpet, rug, upholstery &amp; leather cleaning</h2>
<p class="lead">With most of our customers coming through recommendation, our service levels and standards speak for themselves.</p></div>
{svc_cards()}
</div></section>

<section class="section"><div class="wrap ba-wrap">
<div><div class="ba" data-ba>
<img src="/img/ba-before.webp" alt="Bedroom carpet with bad staining, before cleaning" width="576" height="768" loading="lazy">
<img class="after" src="/img/ba-after.webp" alt="The same bedroom carpet after J-Clean removed the staining" width="576" height="768" loading="lazy">
<span class="tag l">Before</span><span class="tag r">After</span>
<div class="handle"><span class="knob">{ic('handle')}</span></div>
<input type="range" min="0" max="100" value="50" aria-label="Drag to compare before and after cleaning">
</div><p class="ba-note">Drag to compare – bad staining removed from a bedroom carpet</p></div>
<div><span class="eyebrow">Expert stain removal</span><h2>See the <em>difference</em> for yourself</h2>
<p class="lead">Red wine, nail varnish, sweet and sour sauce, blood, graphite grease – even a pigeon that came down the chimney. If it’s on your carpet or upholstery, we’ve seen it before.</p>
<ul class="tick-list"><li>{ic('check-circle')}Every spot and stain individually treated</li><li>{ic('check-circle')}Residue-free solutions, so carpets stay cleaner for longer</li><li>{ic('check-circle')}Call us straight away for free advice – it could save you the cost of replacing</li></ul>
<a class="btn" href="/gallery/">View before &amp; after gallery {ic('arrow')}</a></div>
</div></section>

<section class="section bg-cream"><div class="wrap split">
<div class="media rv"><div class="img">{img('van', 'J-Clean’s liveried purple van', 1024, 680)}</div><div class="badge-circle"><div><span>{YEARS}</span><small>years in<br>Hitchin</small></div></div></div>
<div><span class="eyebrow">Carpet cleaning experts</span><h2>Hertfordshire and Bedfordshire’s premier carpet cleaners</h2>
<p>Based in Hitchin, we have established ourselves as the area’s premier carpet and upholstery (both fabric and leather) cleaning specialists. Our professional service is recommended and used by top furniture retailers and manufacturers.</p>
<p>We are proud to say that the majority of J-Clean’s customers come by recommendation from clients who have been delighted with the excellent service they have received. A large number of customers come back year after year as they know they will always get the best standard of carpet and upholstery cleaning that money can buy.</p>
<p>Over the years we have provided our top quality service to a wide-ranging clientele including local celebrities, pop stars, TV presenters and professional sportsmen. We are also very proud of the large number of 5 star Google reviews that we have received.</p>
<a class="link-arrow" href="/about/">Our story {ic('arrow')}</a></div>
</div></section>

<section class="section"><div class="wrap">
<div class="t-head"><div class="sec-head"><span class="eyebrow">Testimonials</span><h2>Over {T_COUNT[:-1]} happy customers – <em>and counting</em></h2></div>
<a class="btn btn-ghost" href="/testimonials/">Read all {N_TESTIMONIALS} testimonials {ic('arrow')}</a></div>
<div class="t-slider"><div class="t-track" tabindex="0" aria-label="Customer testimonials">{tcards}</div>
<div class="t-nav"><button type="button" data-dir="-1" aria-label="Previous testimonials">{ic('arrow-l')}</button><button type="button" data-dir="1" aria-label="Next testimonials">{ic('arrow')}</button></div></div>
</div></section>

<section class="section bg-deep"><div class="wrap areas">
<div><span class="eyebrow">Areas we cover</span><h2>Carpet cleaning across Hertfordshire &amp; Bedfordshire</h2>
<p>We provide our expert carpet and upholstery cleaning services in your home or offices in Hitchin, Baldock, Bedford, Letchworth, Stevenage, Luton, Dunstable, Biggleswade, Royston and all the surrounding towns and villages in Herts and Beds.</p>
<a class="btn btn-light" href="/areas/">See all {len(HERTS) + len(BEDS)} towns &amp; villages {ic('arrow')}</a></div>
<div>{town_chips(KEY_TOWNS + ['+ surrounding villages'])}</div>
</div></section>

<section class="section"><div class="wrap split rev">
<div class="media rv"><div class="img">{img('first-van', 'J-Clean’s first van in 1984', 1182, 786)}</div></div>
<div><span class="eyebrow">Why use us?</span><h2>Do your research before choosing a carpet cleaner</h2>
<p>There are many companies around that do not invest in training, use badly maintained machines and cheap detergents that can cause a disaster in your home. We were one of the first companies in Herts and Beds to start in this industry – as this picture of our first van shows – and have gained a vast amount of experience in that time.</p>
<p>At first a cheap price might seem attractive, but you usually find that you get what you pay for. Take a look at our testimonials and Google reviews before you decide – or just call and have a chat with Jill on <a href="tel:{BIZ['phone_tel']}">{BIZ['phone']}</a>.</p>
<a class="link-arrow" href="/news/{NEWS[0]['slug']}/">Read the full story {ic('arrow')}</a></div>
</div></section>
'''
    write('/', page('/', 'J-Clean | Carpet & Upholstery Cleaning in Hitchin, Hertfordshire & Bedfordshire',
                    f'Family-run carpet, rug, upholstery and leather cleaning specialists based in Hitchin since 1984. Covering Hertfordshire and Bedfordshire. {T_COUNT} testimonials. Free quotes.',
                    m, schema=True))

# ---------------------------------------------------------------- SERVICES
def services_index():
    m = phero(crumbs(('/services/', 'Services')), 'Carpet cleaning, upholstery cleaning <em>&amp; more</em>',
              'As Hertfordshire and Bedfordshire’s premier carpet and upholstery cleaning specialists we offer the very latest in cleaning equipment and materials, giving you cleaner, fresher and healthier carpets at home or at work.', 'Our services')
    m += f'''<section class="section-sm"><div class="wrap">
<div class="callout rv">{ic('info')}<p>With most of our customers coming through recommendation, our service levels and standards speak for themselves. If you ask anyone in Hertfordshire or Bedfordshire for a carpet cleaning or upholstery cleaning recommendation – the chances are they’ll tell you the name of J-Clean. <a href="/testimonials/">Read our testimonials</a> to see why.</p></div>
{svc_cards()}</div></section>'''
    write('/services/', page('/services/', 'Carpet & Upholstery Cleaning Services in Herts & Beds',
                             'Hot water extraction and dry carpet cleaning, rug cleaning, upholstery and leather cleaning, spot and stain removal and Scotchgard protection from J-Clean of Hitchin.', m))

def service_page(s):
    used = set()
    t = testimonial_for(s['kw'])
    others = ''.join(f'<li><a href="/services/{o["slug"]}/"{" aria-current=page" if o is s else ""}>{E(o["short"].capitalize())}{ic("chev-r")}</a></li>' for o in SERVICES)
    body = ''.join(f'<p>{E(p)}</p>' for p in s['body'])
    pts_title = 'The benefits of Scotchgard Protection' if s['slug'] == 'scotchgard-protection' else 'At a glance'
    pts = f'<h2>{pts_title}</h2><ul class="tick-list">' + ''.join(f'<li>{ic("check-circle")}{E(p)}</li>' for p in s['points']) + '</ul>'
    extra = ''
    if s['slug'] == 'spot-stain-removal':
        extra = f'''<h2>Help and advice</h2>
<div class="dodont"><div class="do"><h4>{ic('check-circle')}Do</h4><ul>{''.join(f"<li>{E(x)}</li>" for x in STAIN_ADVICE['do'])}</ul></div>
<div class="dont"><h4>{ic('x-circle')}Don’t</h4><ul>{''.join(f"<li>{E(x)}</li>" for x in STAIN_ADVICE['dont'])}</ul></div></div>
<div class="callout">{ic('bottle')}<p>If you prefer to tackle a stain yourself, or would like to spot clean marks on your carpets and upholstery, we recommend the products in our <a href="/care-kit/">J-Clean Care Kit</a>, which you can order from us.</p></div>'''
    if s['slug'] in ('carpet-cleaning', 'upholstery-cleaning', 'leather-cleaning'):
        extra += '<div class="callout">' + ic('sparkle') + '<p>Ask about <a href="/services/scotchgard-protection/">Scotchgard protection</a> – it can be applied to freshly cleaned carpets and upholstery to help them resist soiling and spills.</p></div>'
    m = f'''<section class="phero"><div class="wrap phero-split"><div>{crumbs(('/services/', 'Services'), (f"/services/{s['slug']}/", s['short'].capitalize()))}
<span class="eyebrow">Our services</span><h1>{E(s['name'])}</h1><p class="lead">{E(s['blurb'])}</p>
<div class="hero-ctas" style="margin:1.6rem 0 0"><a class="btn" href="/contact/?service={s['slug']}">Get a free quote {ic('arrow')}</a><a class="btn btn-ghost" href="tel:{BIZ['phone_tel']}">{ic('phone')}{BIZ['phone']}</a></div></div>
<div class="img">{img(s['img'], s['alt'], s['w'], s['h'], eager=True, sizes='(max-width: 900px) 100vw, 45vw')}</div></div></section>
<section class="section-sm"><div class="wrap layout">
<article class="prose">{body}{pts}{extra}</article>
<aside class="aside">
<div class="card deep"><h3>Free, fixed-price quote</h3><p>No hidden costs – the price we quote is the price you pay.</p><a class="btn btn-light" href="/contact/?service={s['slug']}">Request a quote</a></div>
{tcard(t)}
<div class="card"><h3>All services</h3><ul class="side-links">{others}<li><a href="/care-kit/">J-Clean Care Kit{ic('chev-r')}</a></li></ul></div>
</aside></div></section>'''
    write(f"/services/{s['slug']}/", page(f"/services/{s['slug']}/", f"{s['name']} in Hertfordshire & Bedfordshire",
                                          f"{s['blurb']} {s['short'].capitalize()} from J-Clean, family-run in Hitchin since 1984. Free quotes across Herts and Beds.", m))

# ---------------------------------------------------------------- CARE KIT
def care_kit():
    items = [('bottle', 'Carpet & Upholstery Foaming Shampoo', 'Used to remove areas of general soiling.'),
             ('droplet', 'Dried in Stain Remover', 'For the removal of stubborn stains such as dried in tea, coffee, blood etc.'),
             ('target', 'Spot Stain Remover', 'Used to remove a variety of stains.'),
             ('cloth', 'Quality Cleaning Cloth', 'Excellent at cleaning carpets & upholstery to a lint free finish.'),
             ('wipe', 'Oil, Ink & Shoe Polish Spotting Wipes', 'Used to remove fresh ink stains, oil and shoe polish.')]
    kit = ''.join(f'<li class="rv"><span class="ic">{ic(i)}</span><h3>{E(n)}</h3><p>{E(d)}</p></li>' for i, n, d in items)
    m = f'''<section class="phero"><div class="wrap phero-split"><div>{crumbs(('/care-kit/', 'Care Kit'))}<span class="eyebrow">J-Clean Care Kit</span>
<h1>Carpet &amp; Upholstery <em>Care Kit</em></h1><p class="lead">This Carpet &amp; Upholstery Care Kit provides the cleaning products you need to care for and maintain the appearance of your carpet and fabric upholstery.</p>
<div class="hero-ctas" style="margin:1.6rem 0 0"><a class="btn" href="/contact/?service=care-kit">Order a Care Kit {ic('arrow')}</a><a class="btn btn-ghost" href="tel:{BIZ['phone_tel']}">{ic('phone')}{BIZ['phone']}</a></div></div>
<div class="img" style="aspect-ratio:3/4;max-width:380px;margin:0 auto;background:#fff">{img('care-kit', 'The J-Clean Care Kit', 300, 500, eager=True, sm=False)}</div></div></section>
<section class="section-sm"><div class="wrap"><div class="sec-head"><span class="eyebrow">What’s in the kit</span><h2>Five products for everyday spills and soiling</h2></div>
<ul class="kit">{kit}</ul></div></section>
<section class="section-sm bg-tint"><div class="wrap wrap-narrow"><h2>Useful tips for caring for your upholstered furniture and carpets</h2>
<ul class="tick-list"><li>{ic('check-circle')}Regularly vacuum upholstery, as this will help to prevent the build-up of general soiling.</li>
<li>{ic('check-circle')}Do not attempt to use any other cleaning materials on your carpet and upholstery other than those provided in this kit.</li></ul>
<p>Need more help with a stain? Read our <a href="/services/spot-stain-removal/">spot &amp; stain removal advice</a> – or call us straight away for free advice.</p></div></section>'''
    write('/care-kit/', page('/care-kit/', 'J-Clean Carpet & Upholstery Care Kit', 'The J-Clean Care Kit: foaming shampoo, dried-in stain remover, spot stain remover, cleaning cloth and spotting wipes to keep carpets and upholstery looking their best.', m))

# ---------------------------------------------------------------- ABOUT
def about():
    tl = [('1984', 'first-van', 'Jerry Lucas starts J-Clean – our first van'),
          ('1991', None, 'Richard joins his brother as word spreads and Jerry’s workload increases'),
          ('1995', 'g/scan0005', 'Opening of our new office/warehouse'),
          ('1997', 'team-1997', 'The J-Clean team'),
          ('1998', 'g/scan0002', 'Our Scotchgard Protector van'),
          ('2001', 'g/scan0001', 'Our van from 2001'),
          ('2004', 'g/dsc-0066', 'Our van from 2004'),
          ('2007', 'g/dsc-0067', 'Our van from 2007'),
          ('2011', 'g/dsc-0315', 'Our new liveried J-Clean vans arrive'),
          (str(YEAR), None, f'Still family-run – with {T_COUNT} testimonials and counting')]
    def tl_img(i, t):
        return f'<img src="/img/{i}-sm.webp" alt="{E(t)}" width="120" height="84" loading="lazy">' if i else ''
    tli = ''.join(f'<li class="rv"><span class="yr">{y}</span><div class="ev">{tl_img(i, t)}<p>{E(t)}</p></div></li>' for y, i, t in tl)
    m = f'''<section class="phero"><div class="wrap phero-split"><div>{crumbs(('/about/', 'About us'))}<span class="eyebrow">About J-Clean</span>
<h1>Hertfordshire and Bedfordshire’s <em>premier</em> carpet cleaners</h1>
<p class="lead">A family business with a reputation for being professional, friendly, punctual and carrying out carpet and upholstery cleaning to the highest possible standard.</p></div>
<div class="img">{img('team-1997', 'The J-Clean team in 1997', 1182, 786, eager=True, sizes='(max-width: 900px) 100vw, 45vw')}</div></div></section>
<section class="section-sm"><div class="wrap layout"><article class="prose">
<h2>Our story</h2>
<p>J-Clean was started by Jerry Lucas in 1984 after several years gaining experience by working for other carpet cleaning companies. His aim was to provide the best carpet cleaning service in the Hertfordshire and Bedfordshire area.</p>
<p>Richard joined his brother in J-Clean in 1991 as word spread and Jerry’s workload increased, and together they have gone on to give J-Clean a reputation for being professional, friendly, punctual and carrying out carpet and upholstery cleaning to the highest possible standard.</p>
<p>We are proud to say that the majority of J-Clean’s customers come by recommendation from clients who have been delighted with the excellent service they have received. Please take a look at our <a href="/testimonials/">testimonials page</a> to see the positive feedback we receive. A large number of customers come back year after year as they know they will always get the best standard of carpet and upholstery cleaning that money can buy.</p>
<blockquote>Over the years J-Clean have provided their top quality service to a wide-ranging clientele including local celebrities, pop stars, TV presenters, professional sportsmen, weathermen and newsreaders.</blockquote>
<p>Jerry’s knowledge and experience of the cleaning industry is so well respected that he has previously been involved in providing training and advice to a national network of specialised cleaners employed by Europe’s largest carpet and furniture repair and stain removal network.</p>
</article>
<aside class="aside"><div class="card deep"><h3>Talk to Jill</h3><p>Jill is always available during office hours to help with bookings, quotations or advice.</p><a class="btn btn-light" href="tel:{BIZ['phone_tel']}">{ic('phone')}{BIZ['phone']}</a></div>
{tcard(featured_testimonials()[1])}</aside></div></section>
<section class="section bg-tint"><div class="wrap"><div class="sec-head center"><span class="eyebrow">The family</span><h2>Meet the J-Clean team</h2></div>
<div class="team">
<article class="member rv"><div class="img">{img('jerry-1997', 'Jerry answering the phone at the office in 1997', 800, 1179, sm=True, sizes='(max-width: 900px) 100vw, 33vw')}</div><div class="body"><h3>Jerry Lucas</h3><p class="role">Founder · since 1984</p><p>Started J-Clean in 1984 and has trained and advised specialised cleaners for Europe’s largest carpet and furniture repair and stain removal network.</p><a href="tel:+447866471327">{ic('phone')} 07866 471327</a></div></article>
<article class="member rv"><div class="img">{img('richard', 'Richard cleaning a white chair', 1024, 680, sizes='(max-width: 900px) 100vw, 33vw')}</div><div class="body"><h3>Richard Lucas</h3><p class="role">Technician · since 1991</p><p>Joined his brother in 1991 as word spread – and is often named in our testimonials for his care and attention to detail.</p><a href="tel:+447866428151">{ic('phone')} 07866 428151</a></div></article>
<article class="member rv"><div class="img">{img('jill', 'Jill lending a hand cleaning carpets', 1024, 680, sizes='(max-width: 900px) 100vw, 33vw')}</div><div class="body"><h3>Jill Lucas</h3><p class="role">Office · 30+ years</p><p>Jill (Jerry’s wife) runs the office. Whether you want to make a booking, arrange a quotation or just need some advice, Jill will be happy to help.</p><a href="tel:{BIZ['phone_tel']}">{ic('phone')} {BIZ['phone']}</a></div></article>
</div></div></section>
<section class="section"><div class="wrap wrap-narrow"><div class="sec-head"><span class="eyebrow">Our history</span><h2>Four decades of J-Clean</h2><p class="lead">Images from our <a href="/gallery/#history">history gallery</a>, dating from 1984 to the present day.</p></div>
<ol class="timeline">{tli}</ol></div></section>'''
    write('/about/', page('/about/', 'About J-Clean – Family-Run Carpet Cleaners Since 1984',
                          'J-Clean was started by Jerry Lucas in 1984, joined by his brother Richard in 1991, with Jill running the office. Hertfordshire and Bedfordshire’s premier carpet cleaners.', m))

# ---------------------------------------------------------------- GALLERY
GAL_IDS = {'1': ('before-after', 'Before / After', 'See the results before and after cleaning.'),
           '2': ('at-work', 'J-Clean at Work', 'All the hard work that goes into achieving superb cleaning results.'),
           '3': ('general', 'General', 'General day to day pictures of our company.'),
           '4': ('history', 'History', 'Images dating from 1984 to the present day.')}

def gallery():
    tabs, albums, n = [], [], 0
    for k, (aid, title, intro) in GAL_IDS.items():
        g = D['gallery'][k]
        first = k == '1'
        tabs.append(f'<button type="button" role="tab" id="tab-{aid}" aria-controls="{aid}" aria-selected="{"true" if first else "false"}" data-album="{aid}">{title}<span>{len(g["items"])}</span></button>')
        figs = []
        for it in g['items']:
            im = it['img']
            cap = it['caption'][:1].upper() + it['caption'][1:]
            figs.append(f'<figure><button class="g-item" type="button" data-full="/img/{im["full"]}" data-cap="{E(cap)}"><img src="/img/{im["-sm"]}" alt="{E(cap)}" width="{im["w-sm"]}" height="{im["h-sm"]}" loading="lazy" decoding="async"><figcaption>{E(cap)}</figcaption></button></figure>')
        albums.append(f'<section class="album" id="{aid}" role="tabpanel" aria-labelledby="tab-{aid}"{"" if first else " hidden"}><p class="album-intro">{E(intro)}</p><div class="g-grid">{"".join(figs)}</div></section>')
    m = phero(crumbs(('/gallery/', 'Gallery')), 'Our work, <em>in pictures</em>',
              'As a testament to our work, and to support our clients’ testimonials, here are galleries of our work and staff – from before-and-after results to our very first van in 1984.', 'Gallery')
    m += f'''<section class="section-sm"><div class="wrap"><div class="tabs" role="tablist" aria-label="Gallery albums">{''.join(tabs)}</div>{''.join(albums)}</div></section>
<div class="lb" role="dialog" aria-modal="true" aria-label="Image viewer"><button class="x" type="button" aria-label="Close">{ic('x')}</button><button class="prev" type="button" aria-label="Previous image">{ic('arrow-l')}</button><button class="next" type="button" aria-label="Next image">{ic('arrow')}</button><img alt=""><p></p><span class="count"></span></div>'''
    write('/gallery/', page('/gallery/', 'Gallery – Before & After Carpet and Upholstery Cleaning',
                            'Before and after photos of J-Clean’s carpet, upholstery and leather cleaning, our team at work, and our history since 1984.', m))

# ---------------------------------------------------------------- TESTIMONIALS
def testimonials():
    cards = ''.join(tcard(t) for t in D['testimonials'])
    m = phero(crumbs(('/testimonials/', 'Testimonials')), f'{N_TESTIMONIALS} testimonials from <em>extremely satisfied</em> customers',
              f'The majority of our customers come by recommendation. Here’s what they say – and you’ll find many more 5 star reviews on <a href="{BIZ["google"]}" rel="noopener" target="_blank">Google</a>.', 'Testimonials')
    m += f'''<section class="section-sm"><div class="wrap">
<div class="t-tools"><label class="search"><span class="sr">Search testimonials</span>{ic('search')}<input type="search" id="tsearch" placeholder="Search by town, name or keyword – e.g. Hitchin, leather, wine"></label>
<span class="t-count" id="tcount" aria-live="polite">Showing all {N_TESTIMONIALS}</span></div>
<div class="t-masonry" id="tlist">{cards}</div>
<div class="more-wrap"><button class="btn btn-ghost" type="button" id="tmore" hidden>Show more testimonials</button></div>
</div></section>'''
    write('/testimonials/', page('/testimonials/', 'Customer Testimonials',
                                 f'Read {N_TESTIMONIALS} genuine testimonials from J-Clean customers across Hertfordshire and Bedfordshire – carpet, upholstery and leather cleaning reviews.', m))

# ---------------------------------------------------------------- AREAS
def areas():
    def county(name, towns):
        return f'<div class="county rv"><h2>Carpet cleaning {name}</h2><p>Below is a more complete list of towns and villages that J-Clean cover in {name}.</p><ul>' + ''.join(f'<li>{ic("pin")}{E(t)}</li>' for t in towns) + '</ul></div>'
    m = phero(crumbs(('/areas/', 'Areas we cover')), 'Carpet cleaning in <em>Hertfordshire</em> &amp; <em>Bedfordshire</em>',
              'J-Clean offer our expert carpet and upholstery cleaning services throughout Hertfordshire and Bedfordshire – in your home or offices in Hitchin, Baldock, Bedford, Letchworth, Stevenage, Luton, Dunstable, Biggleswade, Royston and all the surrounding towns and villages.', 'Areas we cover')
    m += f'''<section class="section-sm"><div class="wrap" style="display:grid;gap:24px">{county('Hertfordshire', HERTS)}{county('Bedfordshire', BEDS)}
<div class="callout">{ic('info')}<p>Don’t see your town or village? We cover all the surrounding towns and villages in Herts and Beds – <a href="/contact/">get in touch</a> or call Jill on <a href="tel:{BIZ['phone_tel']}">{BIZ['phone']}</a>.</p></div></div></section>'''
    write('/areas/', page('/areas/', 'Areas We Cover – Carpet Cleaning Herts & Beds',
                          'J-Clean cover Hitchin, Stevenage, Letchworth, Baldock, Royston, Luton, Bedford, Dunstable, Biggleswade and the surrounding towns and villages of Hertfordshire and Bedfordshire.', m))

# ---------------------------------------------------------------- NEWS
def news():
    cards = []
    for i, n in enumerate(NEWS):
        if n['imgs']:
            im = n['imgs'][0]
            pic = f'<div class="img"><img src="/img/{im["-sm"]}" alt="" width="{im["w-sm"]}" height="{im["h-sm"]}" loading="lazy" decoding="async"></div>'
        else:
            pic = f'<div class="img ph">{ic("news")}</div>'
        cls = ' lead-story' if i == 0 else ''
        if i == 0:
            pic = f'<div class="img">{img("first-van", "J-Clean’s first van", 1182, 786, sizes="(max-width: 760px) 100vw, 50vw")}</div>'
        cards.append(f'<a class="n-card rv{cls}" href="/news/{n["slug"]}/">{pic}<div class="body"><h3>{E(n["title"])}</h3><p>{E(n["excerpt"])}</p><span class="link-arrow">Read story {ic("arrow")}</span></div></a>')
    m = phero(crumbs(('/news/', 'News')), 'News &amp; <em>advice</em>', 'Stories, tips and the latest testimonials from the J-Clean team.', 'News')
    m += f'<section class="section-sm"><div class="wrap"><div class="news-grid">{"".join(cards)}</div></div></section>'
    write('/news/', page('/news/', 'News & Advice', 'News, carpet care advice and customer stories from J-Clean, carpet and upholstery cleaners in Hitchin.', m))
    for i, n in enumerate(NEWS):
        fig = ''
        for im in n['imgs']:
            fig += f'<figure><img src="/img/{im["full"]}" alt="" width="{im["w"]}" height="{im["h"]}" loading="lazy" decoding="async"></figure>'
        if i == 0 and not fig:
            fig = f'<figure>{img("first-van", "J-Clean’s first van", 1182, 786, sizes="(max-width: 980px) 100vw, 60vw")}<figcaption>Our first van, 1984</figcaption></figure>'
        prev_n = NEWS[i + 1] if i + 1 < len(NEWS) else None
        nxt = f'<p style="margin-top:2.4em"><a class="link-arrow" href="/news/{prev_n["slug"]}/">Next story: {E(prev_n["title"])} {ic("arrow")}</a></p>' if prev_n else ''
        body = paras(n['body'])
        body = body.replace(BIZ['phone'], f'<a href="tel:{BIZ["phone_tel"]}">{BIZ["phone"]}</a>')
        m = phero(crumbs(('/news/', 'News'), (f"/news/{n['slug']}/", n['title'])), E(n['title']), '', 'News')
        m += f'''<section class="section-sm"><div class="wrap layout"><article class="prose">{body}{fig}{nxt}</article>
<aside class="aside"><div class="card deep"><h3>Need a carpet cleaner?</h3><p>Call Jill for a free, no-obligation quote.</p><a class="btn btn-light" href="tel:{BIZ['phone_tel']}">{ic('phone')}{BIZ['phone']}</a></div>
<div class="card"><h3>More news</h3><ul class="side-links">{''.join(f'<li><a href="/news/{o["slug"]}/">{E(o["title"])}{ic("chev-r")}</a></li>' for o in NEWS[:6] if o is not n)}</ul></div></aside></div></section>'''
        write(f"/news/{n['slug']}/", page(f"/news/{n['slug']}/", n['title'], n['excerpt'][:155], m))

# ---------------------------------------------------------------- CONTACT
def contact():
    opts = [(s['slug'], s['short'].capitalize()) for s in SERVICES] + [('care-kit', 'Care Kit order'), ('other', 'Something else')]
    pills = ''.join(f'<label class="pill"><input type="checkbox" name="services" value="{v}"><span>{ic("check")}{E(l)}</span></label>' for v, l in opts)
    def radios(name, vals):
        return ''.join(f'<label class="pill"><input type="radio" name="{name}" value="{E(v)}"{" checked" if i == 0 else ""}><span>{ic("check")}{E(v)}</span></label>' for i, v in enumerate(vals))
    people = ''.join(f'<li><span>{n}</span><a href="tel:+44{p.replace(" ", "")[1:]}">{p}</a></li>' for n, _, p in PEOPLE)
    m = phero(crumbs(('/contact/', 'Contact')), 'Get a <em>free quote</em>',
              'If you would like a quote, or have any other general enquiry, call us or use the form below. One of our dedicated and friendly staff will be in touch as soon as possible.', 'Contact us')
    m += f'''<section class="section-sm"><div class="wrap contact-grid">
<div class="form-card" id="enquiry">
<div class="form-intro"><h2>Tell us what needs cleaning</h2><p style="color:var(--muted)">It takes about a minute. Fields marked * are required.</p>
<ol class="steps" aria-hidden="true"><li class="on">Your details</li><li>The job</li><li>Send</li></ol></div>
<form id="qform" novalidate>
<fieldset><legend>Your details</legend><div class="fgrid">
<div class="field"><label for="f-name">Your name *</label><input id="f-name" name="name" autocomplete="name" required maxlength="120"><div class="err">Please tell us your name.</div></div>
<div class="field"><label for="f-phone">Telephone *</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" required maxlength="40"><div class="err">Please add a phone number we can call you on.</div></div>
<div class="field"><label for="f-email">Email *</label><input id="f-email" name="email" type="email" autocomplete="email" required maxlength="160"><div class="err">Please check your email address.</div></div>
<div class="field"><label for="f-town">Your town / village *</label><input id="f-town" name="town" autocomplete="address-level2" required maxlength="80" list="towns"><div class="err">Please tell us where you are.</div>
<datalist id="towns">{''.join(f'<option value="{E(t)}">' for t in sorted(set(HERTS + BEDS)))}</datalist></div>
<div class="field"><label for="f-postcode">Postcode <span class="opt">(optional)</span></label><input id="f-postcode" name="postcode" autocomplete="postal-code" maxlength="10"></div>
<div class="field"><span class="lbl">Is this for a…</span><div class="pills" role="radiogroup" aria-label="Home or business">{radios('property', ['Home', 'Business'])}</div></div>
</div></fieldset>
<fieldset><legend>The job</legend>
<div class="field" style="margin-bottom:18px"><span class="lbl">What would you like cleaned? <span class="opt">(tick any)</span></span><div class="pills">{pills}</div></div>
<div class="field" style="margin-bottom:18px"><label for="f-message">Tell us more *</label><textarea id="f-message" name="message" required maxlength="4000" placeholder="e.g. lounge, hall, stairs and landing carpets, plus a three piece suite. There’s a red wine stain in the dining room."></textarea><div class="err">Please tell us a little about the job.</div><div class="hint">Rooms, items, sizes and any stains all help us give you an accurate quote.</div></div>
<div class="field"><span class="lbl">Best time to call you</span><div class="pills">{radios('besttime', ['Any time', 'Morning', 'Afternoon', 'Evening'])}</div></div>
</fieldset>
<div class="hp" aria-hidden="true"><label for="f-website">Leave this empty</label><input id="f-website" name="website" tabindex="-1" autocomplete="off"></div>
<div class="form-foot"><p>We’ll only use your details to reply to your enquiry. See our <a href="/privacy/">privacy policy</a>.</p>
<button class="btn btn-lg" type="submit"><span class="spin"></span>{ic('send','btn-ico')}<span class="lbl-t">Send enquiry</span></button></div>
<div class="form-msg" role="alert"></div>
</form>
<div class="success" role="status"><div class="tick">{ic('check')}</div><h2>Thank you – we’ve got it</h2><p class="lead">One of our friendly team will be in touch as soon as possible. If it’s urgent, call Jill on <a href="tel:{BIZ['phone_tel']}">{BIZ['phone']}</a>.</p><a class="btn btn-ghost" href="/">Back to home</a></div>
</div>
<aside class="info-card">
<div class="card"><div style="display:grid;gap:22px">
<div class="info"><span class="ic">{ic('phone')}</span><div><h4>Office – Jill</h4><a href="tel:{BIZ['phone_tel']}">{BIZ['phone']}</a><p>Bookings, quotations and advice during office hours</p></div></div>
<div class="info"><span class="ic">{ic('mail')}</span><div><h4>Email</h4><a href="mailto:{BIZ['email']}">{BIZ['email']}</a></div></div>
<div class="info"><span class="ic">{ic('pin')}</span><div><h4>Registered office</h4><p>J-Clean, {E(BIZ['addr'])}</p></div></div>
</div></div>
<div class="card"><h3>Direct numbers</h3><ul class="people">{people}</ul></div>
<div class="card deep"><h3>Fixed quotes</h3><p style="margin:0">No hidden costs – the price we quote is the price you pay. We accept all major UK cards.</p></div>
<p style="font-size:.88rem;color:var(--muted)">VAT No. {BIZ['vat']} · Registered in England No. {BIZ['reg']}</p>
</aside></div></section>'''
    write('/contact/', page('/contact/', 'Contact J-Clean – Free Carpet Cleaning Quotes',
                            f'Request a free, fixed-price quote for carpet, rug, upholstery or leather cleaning in Herts and Beds. Call Jill on {BIZ["phone"]} or send an enquiry online.', m))

# ---------------------------------------------------------------- LEGAL
def legal(slug, title, html_body, desc):
    m = phero(crumbs((f'/{slug}/', title)), title)
    m += f'<section class="section-sm"><div class="wrap wrap-narrow"><article class="prose">{html_body}</article></div></section>'
    write(f'/{slug}/', page(f'/{slug}/', title, desc, m))

def legal_pages():
    terms = open(os.path.join(HERE, 'terms.html'), encoding='utf-8').read()
    privacy = open(os.path.join(HERE, 'privacy.html'), encoding='utf-8').read()
    legal('terms', 'Terms of Use', terms, 'Terms of use for the J-Clean website.')
    legal('privacy', 'Privacy Policy', privacy, 'How J-Clean uses and protects any information that you give us when you use this website.')

def not_found():
    m = f'''<section class="nf"><div class="wrap wrap-narrow"><div class="big">404</div><h1>Oops – that page has been cleaned away</h1>
<p class="lead">The page you were looking for doesn’t exist or has moved. Our website has had a spring clean!</p>
<div class="hero-ctas" style="justify-content:center"><a class="btn" href="/">Go to the home page</a><a class="btn btn-ghost" href="/contact/">Get a free quote</a></div></div></section>'''
    write('/404', page('/404', 'Page not found', 'Page not found.', m))

def sitemap():
    urls = [p for p in PAGES if p != '/404']
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE_URL}{p}</loc></url>\n' for p in urls) + '</urlset>\n'
    open(os.path.join(PUB, 'sitemap.xml'), 'w').write(xml)
    open(os.path.join(PUB, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n')
    # Legacy URL map for the Worker (old .php pages → new pages)
    legacy = {'news': {n['id']: f"/news/{n['slug']}/" for n in NEWS}}
    open(os.path.join(HERE, '..', 'src', 'legacy-news.json'), 'w').write(json.dumps(legacy['news'], indent=0))

if __name__ == '__main__':
    home(); services_index(); [service_page(s) for s in SERVICES]; care_kit(); about(); gallery(); testimonials(); areas(); news(); contact(); legal_pages(); not_found(); sitemap()
    print(f'Built {len(PAGES)} pages into {PUB}')
