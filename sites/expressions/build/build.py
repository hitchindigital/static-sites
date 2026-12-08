"""Generate every page of the Expressions Photography site into ../public.

    python3 build/build.py

Content (galleries, captions, journal posts) lives in build/content.json, image sizes in
build/images.json (written by build/images.py). Page copy is in this script.
"""
import json, os, re, math
from html import escape as e
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, '..', 'public')
SITE_URL = 'https://expressions.hitchin.build'   # change to https://expressionsbyda.com at launch
YEAR = date.today().year

C = json.load(open(os.path.join(HERE, 'content.json')))
DIMS = json.load(open(os.path.join(HERE, 'images.json')))
ALL = C['galleries']                       # every photo on the old site (images kept for swapping in during review)
CURATED = json.load(open(os.path.join(HERE, 'curated.json')))   # the slimmed-down selection shown on the site, in display order
GAL = {k: [next(i for i in ALL[k] if i['slug'] == s) for s in CURATED[k]] for k in ALL}
POSTS = C['posts']

def slug(fn):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', re.sub(r'\.\w+$', '', fn).lower())).strip('-')
BY_SLUG = {i['slug']: (k, i) for k, g in ALL.items() for i in g}

# Dennis's articles on Macfilos (third-party site). Listed and linked from the Journal; the full text can be brought
# across once Dennis supplies it (keep a canonical link to Macfilos for any article that stays published there).
ELSEWHERE = [
    ('A Passion for Leica: Not a Leica photographer but a photographer with a Leica', 'https://www.macfilos.com/2025/03/18/a-passion-for-leica/', '2025-03-18', 'Why an engineer\u2019s eye keeps coming back to Leica.'),
    ('National Tea Day: A visit to the home of Ceylon Tea', 'https://www.macfilos.com/2023/04/21/national-tea-day-a-visit-to-the-home-of-ceylon-tea/', '2023-04-21', 'From the British cuppa to the tea estates of Sri Lanka\u2019s Hill Country.'),
    ('Mazarron Mines: A photographer\u2019s candy store on the Costa Calida', 'https://www.macfilos.com/2022/12/30/mazarron-mines-a-photographers-candy-shop-on-the-costa-calida/', '2022-12-30', 'The moonscape of an abandoned mine in Murcia.'),
    ('Orford Ness Peninsula: A dark and brooding place on the Suffolk coast of England', 'https://www.macfilos.com/2022/12/19/orford-ness-peninsular-a-dark-and-brooding-place-on-the-suffolk-coast-of-england/', '2022-12-19', 'An eerie, hard-to-reach corner of the Suffolk coast.'),
    ('Kolkata: City of Joy in pictures', 'https://www.macfilos.com/2021/02/05/kolkata-city-of-joy-in-pictures/', '2021-02-05', 'Looking back over several visits to Kolkata.'),
    ('Under threat: Artisanal oil drilling in Myanmar', 'https://www.macfilos.com/2020/12/18/under-threat-artisanal-oil-drilling-in-myanmar/', '2020-12-18', 'Hand-dug oil wells along the Irrawaddy, and a way of life in decline.'),
    ('Up, Up and Away: Hot air ballooning in Myanmar', 'https://www.macfilos.com/2020/11/13/up-up-and-away-hot-air-ballooning-in-myanmar/', '2020-11-13', 'Myanmar from the basket of a balloon.'),
    ('Chile: One of the world\u2019s greatest destinations for photographers', 'https://www.macfilos.com/2020/10/23/chile-one-of-the-worlds-greatest-destinations-for-photographers/', '2020-10-23', 'Deserts, glaciers and Patagonia: the case for Chile.'),
]

COLLECTIONS = [
    dict(key='travels', name='Travels', path='/travels/', cover='myanmar-lake-inle-fisherman',
         blurb='People and places across Asia, South America and beyond, with a lifelong pull towards South and South East Asia and, more recently, South America.',
         lede='A selection of portraits, street scenes and landscapes, from the ghats of Kolkata and the ferries of Dhaka to the Hunza Valley, Lake Inle and the Atacama Desert.'),
    dict(key='jazz', name='Jazz', path='/jazz/', cover='mose-allison-brecon-jazz-festival',
         blurb='Musicians in the moment, on stage at festivals and clubs from Scarborough and Brecon to Funchal and the Azores.',
         lede='A selection of musicians in the moment at Love Supreme, Brecon, Scarborough, Funchal, Angrajazz and the clubs in between, from Pharoah Sanders and Hugh Masekela to the best of today’s British scene.'),
    dict(key='more', name='Abstractions & More', path='/more/', cover='spike',
         blurb='Texture, form, light and colour: rust, rock, architecture and the details most people walk straight past.',
         lede='Texture, form, light and colour. Rock art and architecture, reflections, pattern and snowfields: the details most people walk straight past.'),
]
COL = {c['key']: c for c in COLLECTIONS}
NAV = [('Travels', '/travels/'), ('Jazz', '/jazz/'), ('Abstractions & More', '/more/'), ('Journal', '/journal/'), ('About', '/about/'), ('Get in Touch', '/contact/')]
SOCIAL = [
    ('Instagram', 'https://www.instagram.com/expressionsbyda/', '@expressionsbyda', '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor"/>'),
    ('Facebook', 'https://www.facebook.com/expressionsphotographybyda/', 'Expressions Photography', '<path d="M15 3h-2.5A4.5 4.5 0 0 0 8 7.5V10H5.5v3.5H8V21h3.5v-7.5h3l.5-3.5h-3.5V8a1 1 0 0 1 1-1H15z"/>'),
    ('X (Twitter)', 'https://twitter.com/expressionsbyda', '@expressionsbyda', '<path d="M4 4l16 16M20 4 4 20" />'),
    ('Flickr', 'https://www.flickr.com/photos/153892465@N04/', 'Photostream', '<circle cx="7" cy="12" r="3.5"/><circle cx="17" cy="12" r="3.5"/>'),
]
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'
BACK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12H4M10 6l-6 6 6 6"/></svg>'
def icon(d): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'

CREDIT = r'''<!--

   _   _ _ _       _     _         ____  _       _ _        _
  | | | (_) |_ ___| |__ (_)_ __   |  _ \(_) __ _(_) |_ __ _| |
  | |_| | | __/ __| '_ \| | '_ \  | | | | |/ _` | | __/ _` | |
  |  _  | | || (__| | | | | | | | | |_| | | (_| | | || (_| | |
  |_| |_|_|\__\___|_| |_|_|_| |_| |____/|_|\__, |_|\__\__,_|_|
                                           |___/

  Created by Hitchin Digital
  https://hitchin.digital

-->'''

def ratio(s):
    w, h = DIMS[s]; return w / h

def caption(k, i):
    return i['title'], i['sub']

def head(title, desc, path, og=None, extra=''):
    og = og or '/og.jpg'
    return f'''<!DOCTYPE html>
<html lang="en-GB" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{CREDIT}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE_URL}{path}">
<meta name="theme-color" content="#44444c">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Expressions Photography">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE_URL}{og}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/dm-serif-text.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/libre-franklin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css?v={VER}">
{extra}</head>'''

def header(path):
    items = ''.join(f'<li><a href="{u}"{" aria-current=page" if path.startswith(u) else ""}>{e(n)}</a></li>' for n, u in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="hdr">
  <div class="wrap hdr-in">
    <a class="logo" href="/" aria-label="Expressions Photography by Dennis Anguige, home">
      <img class="d" src="/brand/logo.webp" width="900" height="145" alt="Expressions Photography by Dennis Anguige">
      <img class="w" src="/brand/logo-white.webp" width="900" height="145" alt="">
    </a>
    <button class="menu-btn" aria-label="Menu" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button>
    <nav class="nav" id="nav" aria-label="Main"><ul>{items}</ul></nav>
  </div>
</header>'''

def footer():
    cols = ''.join(f'<li><a href="{c["path"]}">{e(c["name"])}</a></li>' for c in COLLECTIONS)
    soc = ''.join(f'<a href="{u}" rel="noopener" target="_blank" aria-label="{n}">{icon(d)}</a>' for n, u, _, d in SOCIAL)
    return f'''<footer class="ftr">
  <div class="wrap">
    <div class="ftr-grid">
      <div class="ftr-brand">
        <img src="/brand/logo-white.webp" width="900" height="145" alt="Expressions Photography by Dennis Anguige" loading="lazy">
        <p>The photography of Dennis Anguige FRPS: travel, jazz and the abstract, from over 45 years behind the camera.</p>
        <div class="soc">{soc}</div>
      </div>
      <div><h4>Collections</h4><ul>{cols}</ul></div>
      <div><h4>More</h4><ul><li><a href="/journal/">Journal</a></li><li><a href="/about/">About Dennis</a></li><li><a href="/contact/">Get in Touch</a></li></ul></div>
    </div>
    <div class="ftr-bot">
      <span>&copy; {YEAR} Dennis Anguige. All rights reserved. Photographs may not be reproduced without permission.</span>
      <span>Website by <a href="https://hitchin.digital" rel="noopener">Hitchin Digital</a>, the carbon-neutral website builder</span>
    </div>
  </div>
</footer>
<script src="/js/site.js?v={VER}" defer></script>
</body>
</html>'''

def page(path, title, desc, body, og=None, cls='', extra=''):
    html = head(title, desc, path, og, extra) + f'\n<body class="{cls}">\n' + header(path) + f'\n<main id="main">\n{body}\n</main>\n' + footer()
    out = os.path.join(PUB, path.strip('/'), 'index.html') if path != '/404' else os.path.join(PUB, '404.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(html)
    PAGES.append(path)

def img(s, size='s', alt='', cls='', lazy=True, sizes=None):
    w, h = DIMS[s]
    if size == 's':
        sw, sh = (640, round(h * 640 / w)) if w > 640 else (w, h)
        src = f'/img/{s}-s.webp'
        srcset = f' srcset="/img/{s}-s.webp {min(w,640)}w, /img/{s}-l.webp {w}w" sizes="{sizes or "(max-width:600px) 100vw, 640px"}"'
    else:
        sw, sh = w, h; src = f'/img/{s}-l.webp'; srcset = ''
    return f'<img src="{src}"{srcset} width="{sw}" height="{sh}" alt="{e(alt)}"{" loading=lazy decoding=async" if lazy else ""}{f" class={cls}" if cls else ""}>'

def lb_attrs(s, title, sub):
    return f'data-lb="/img/{s}-l.webp" data-title="{e(title)}" data-sub="{e(sub)}"'

def fmt_date(d):
    y, m, dd = map(int, d.split('-'))
    return date(y, m, dd).strftime('%-d %B %Y')

def words(p):
    t = ' '.join(re.sub('<[^>]+>', '', b.get('html', '') + ' '.join(b.get('items', []))) for b in p['blocks'])
    return len(t.split())

# ---------------------------------------------------------------- home
def home():
    # (photo, collection page, focal point for narrow screens)
    # Led by the abstracts, as promised in the quote, with one each from Travels and Jazz to show the range.
    hero = [('contour2', '/more/', '40%'), ('parabola', '/more/', '50%'), ('torrent', '/more/', '45%'), ('myanmar-lake-inle-fishing', '/travels/', '68%'),
            ('stride', '/more/', '60%'), ('bahia-1', '/more/', '50%'), ('gregory-porter-brecon-jazz-festival', '/jazz/', '42%'), ('majorelle3', '/more/', '50%')]
    slides, dots = '', ''
    for n, (s, u, fx) in enumerate(hero):
        k, i = BY_SLUG[s]
        cap = f'<a href="{u}#{s}"><b>{e(i["title"])}</b>{e(i["sub"] or COL[k]["name"])}</a>'
        src = f'/img/{s}-l.webp'
        im = f'<img src="{src}" alt="{e(i["title"])}" fetchpriority="high">' if n == 0 else f'<img data-src="{src}" alt="{e(i["title"])}">'
        slides += f'<div class="slide{" on" if n == 0 else ""}" style="--fx:{fx}" data-cap="{e(cap)}">{im}</div>'
        dots += f'<button{" class=on" if n == 0 else ""} aria-label="Show photograph {n+1}"></button>'
    cols = ''
    for c in COLLECTIONS:
        n = len(GAL[c['key']])
        cols += f'''<a class="col rv" href="{c["path"]}">{img(c["cover"], "s", "", sizes="(max-width:900px) 100vw, 33vw")}
      <div class="col-txt"><h3>{e(c["name"])}</h3><p>{e(c["blurb"])}</p><span class="n">{n} photographs {ARROW}</span></div></a>'''
    picks = ['myanmar-ngpali-temple-ftom-the-air', 'chile-patagonia-grey-lagoon', 'parabola', 'india-kolkata-pilgrim',
             'samara-joy-angra-jazz-festival', 'majorelle2', 'vietnam-ninh-binh-young-lady']
    mos = ''
    for s in picks:
        k, i = BY_SLUG[s]
        t, sub = caption(k, i)
        mos += f'<a href="{COL[k]["path"]}#{s}" {lb_attrs(s, t, sub or COL[k]["name"])}>{img(s, "s", t, sizes="(max-width:760px) 50vw, 640px")}<span class="tip">{e(t)}</span></a>'
    cards = ''.join(post_card(p) for p in POSTS[:3])
    total = sum(len(g) for g in GAL.values())
    countries = len({i['tag'] for i in GAL['travels']})
    first = hero[0][0]
    body = f'''<section class="hero" aria-label="Featured photographs">
  <div class="slides">{slides}</div>
  <div class="hero-in"><div class="wrap">
    <div>
      <p class="eyebrow">The photography of Dennis Anguige FRPS</p>
      <h1 class="lc">The art in everyday things, travel &amp; jazz</h1>
      <div class="hero-actions"><a class="btn light" href="#work">View the collections {ARROW}</a></div>
    </div>
    <div><div class="hero-cap"><span class="c"></span></div><div class="dots">{dots}</div></div>
  </div></div>
  <span class="scroll-cue" aria-hidden="true"></span>
</section>

<section class="sec">
  <div class="wrap intro">
    <p class="eyebrow rv">Welcome</p>
    <div class="rv">
      <p class="big">Expressions is the home of Dennis Anguige’s photography: <em>more than 45 years of looking closely</em> at people, music and the world’s quieter details.</p>
      <div class="stats">
        <div><b>45+</b><span>Years behind<br>the camera</span></div>
        <div><b>{total}</b><span>Favourite<br>photographs</span></div>
        <div><b>{countries}</b><span>Countries in<br>Travels</span></div>
      </div>
      <a class="link" href="/about/">About Dennis {ARROW}</a>
    </div>
  </div>
</section>

<section class="sec tight" id="work" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head rv"><div><p class="eyebrow">Collections</p><h2 class="lc">Three ways of seeing</h2></div></div>
    <div class="cols">{cols}</div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head rv"><div><p class="eyebrow">Selected work</p><h2 class="lc">A few favourites</h2><p>Tap any photograph to see it full screen.</p></div></div>
    <div class="mosaic rv" data-lb-group>{mos}</div>
  </div>
</section>

<section class="sec stone">
  <div class="wrap quote rv">
    <img src="/brand/roundel.png" width="96" height="96" alt="" loading="lazy">
    <blockquote>“I’m equally passionate about travel, photography and art, and to be able to combine these has been a privilege and a pleasure.”<cite>Dennis Anguige FRPS</cite></blockquote>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head rv"><div><p class="eyebrow">Journal</p><h2 class="lc">Stories behind the pictures</h2></div><a class="link" href="/journal/">All journal posts {ARROW}</a></div>
    <div class="posts">{cards}</div>
  </div>
</section>

{instagram()}

{cta('india-kolkata-hooghly-river')}'''
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "name": "Expressions Photography", "url": SITE_URL + "/"},
        {"@type": "Person", "name": "Dennis Anguige", "honorificSuffix": "FRPS", "jobTitle": "Photographer", "url": SITE_URL + "/about/",
         "memberOf": {"@type": "Organization", "name": "The Royal Photographic Society"}, "sameAs": [s[1] for s in SOCIAL]}]})
    extra = f'<link rel="preload" as="image" href="/img/{first}-l.webp" fetchpriority="high">\n<script type="application/ld+json">{ld}</script>\n'
    page('/', 'Expressions Photography by Dennis Anguige FRPS | Travel, Jazz & Abstract Photography',
         'The photography of Dennis Anguige FRPS: travel portraits and landscapes, live jazz, and abstract images from over 45 years behind the camera.',
         body, cls='home', extra=extra)

def instagram():
    # Live feed: site.js asks /api/instagram for the latest posts (needs IG_TOKEN set on the Worker, see README).
    # Until it's connected, or if Instagram is down, these photos from the collections show, linking to his profile.
    fallback = ['majorelle2', 'india-kolkata-flower-seller', 'joshua-redman2-funchal-jazz-festival', 'rust3', 'chile-atacama-desert-moon-valley', 'vimala-rowe-scarborough-jazz-festival']
    tiles = ''.join(f'<a href="{SOCIAL[0][1]}" rel="noopener" target="_blank">{img(s, "s", BY_SLUG[s][1]["title"], sizes="(max-width:760px) 33vw, 220px")}</a>' for s in fallback)
    return f'''<section class="sec tight ig">
  <div class="wrap">
    <div class="sec-head rv"><div><p class="eyebrow">On Instagram</p><h2 class="lc">@expressionsbyda</h2><p>New work, as it happens.</p></div>
      <a class="link" href="{SOCIAL[0][1]}" rel="noopener" target="_blank">Follow on Instagram {ARROW}</a></div>
    <div class="ig-grid rv" data-ig>{tiles}</div>
  </div>
</section>'''

def cta(s):
    return f'''<section class="cta">
  {img(s, "l", "", lazy=True)}
  <div class="wrap rv">
    <p class="eyebrow">Get in touch</p>
    <h2 class="lc">Seen something you like?</h2>
    <p>Whether it’s a question about a photograph, a journal story or photography in general, Dennis would be glad to hear from you.</p>
    <a class="btn light" href="/contact/">Send a message {ARROW}</a>
  </div>
</section>'''

def post_card(p):
    s = slug(p['hero'])
    return f'''<a class="post-card rv" href="/journal/{p["slug"]}/"><div class="im">{img(s, "s", "", sizes="(max-width:900px) 100vw, 640px")}</div>
      <div><time datetime="{p["date"]}">{fmt_date(p["date"])}</time><h3>{e(p["title"])}</h3><p>{e(p["desc"])}</p></div></a>'''

# ---------------------------------------------------------------- galleries
def gallery(c):
    k = c['key']; items = GAL[k]
    filt = ''
    if k == 'travels':
        tags = {}
        for i in items: tags[i['tag']] = tags.get(i['tag'], 0) + 1
        btns = f'<li><button aria-pressed="true" data-f="">All<sup>{len(items)}</sup></button></li>' + ''.join(
            f'<li><button aria-pressed="false" data-f="{e(t)}">{e(t)}<sup>{n}</sup></button></li>' for t, n in sorted(tags.items()))
        filt = f'<ul class="filters" aria-label="Filter by country">{btns}</ul>'
    tiles = ''
    for i in items:
        s = i['slug']; t, sub = caption(k, i)
        alt = f'{t}, {sub}' if sub else t
        tiles += f'<a class="g" id="{s}" href="/img/{s}-l.webp" {lb_attrs(s, t, sub)} data-tag="{e(i["tag"])}" style="--r:{ratio(s):.3f}"><i></i>{img(s, "s", alt, sizes="(max-width:600px) 60vw, 33vw")}</a>'
    nxt = COLLECTIONS[(COLLECTIONS.index(c) + 1) % 3]
    body = f'''<section class="phead"><div class="wrap">
  <p class="eyebrow">Collection</p>
  <div class="phead-row"><h1>{e(c["name"])}</h1><span class="count"><b>{len(items)}</b> photographs</span></div>
  <p class="lede">{e(c["lede"])}</p>
</div></section>
<section style="padding-bottom:clamp(64px,8vw,120px)"><div class="wrap">
  {filt}
  <div class="gallery" data-lb-group>{tiles}</div>
  <div class="next-col"><span class="eyebrow" style="margin:0">Next collection</span><a href="{nxt["path"]}"><span class="nm">{e(nxt["name"])} →</span></a></div>
</div></section>'''
    page(c['path'], f'{c["name"]} | Expressions Photography by Dennis Anguige', c['lede'], body, og=f'/img/{c["cover"]}-l.webp')

# ---------------------------------------------------------------- journal
def journal():
    cards = ''.join(post_card(p) for p in POSTS)
    elsewhere = ''.join(f'<li><a href="{u}" rel="noopener" target="_blank"><time datetime="{d}">{fmt_date(d)}</time><b>{e(t)}</b><span>{e(s)}</span>{ARROW}</a></li>' for t, u, d, s in ELSEWHERE)
    body = f'''<section class="phead"><div class="wrap">
  <p class="eyebrow">Journal</p><h1>Journal</h1>
  <p class="lede">Festival reviews, travel stories and the occasional digression, written by Dennis to go with the photographs.</p>
</div></section>
<section style="padding-bottom:clamp(60px,7vw,100px)"><div class="wrap"><div class="posts list">{cards}</div></div></section>
<section class="sec stone" id="elsewhere"><div class="wrap">
  <div class="sec-head rv"><div><p class="eyebrow">Elsewhere</p><h2 class="lc">Also published on Macfilos</h2><p>Dennis also writes for Macfilos. These articles are published there.</p></div></div>
  <ul class="elsewhere rv">{elsewhere}</ul>
</div></section>'''
    page('/journal/', 'Journal | Expressions Photography by Dennis Anguige', 'Jazz festival reviews and travel stories from photographer Dennis Anguige FRPS.', body)

def figs(files, title):
    n = len(files)
    port = n == 1 and ratio(slug(files[0])) < 1
    out = f'<div class="figs n{min(n,4)}{" port" if port else ""}" data-lb-group>'
    for f in files:
        s = slug(f)
        out += f'<a href="/img/{s}-l.webp" {lb_attrs(s, title, "Dennis Anguige")}>{img(s, "l" if n == 1 and not port else "s", f"Photograph from {title}", sizes="(max-width:900px) 100vw, 50vw")}</a>'
    return out + '</div>'

def post(p, prev, nxt):
    s = slug(p['hero'])
    parts = []
    for b in p['blocks']:
        if b['t'] == 'imgs': parts.append(figs(b['files'], p['title']))
        elif b['t'] == 'ul': parts.append('<ul>' + ''.join(f'<li>{x}</li>' for x in b['items']) + '</ul>')
        elif b['t'] == 'quote': parts.append(f'<blockquote>{b["html"]}</blockquote>')
        elif b['t'] in ('h2', 'h3'): parts.append(f'<h2 style="font-size:30px;margin:1.6em 0 .6em">{b["html"]}</h2>')
        else:
            dc = ' class="dc"' if not any(x.startswith('<p') for x in parts) and re.match(r'[A-Za-z]', re.sub('<[^>]+>', '', b['html'])) else ''
            parts.append(f'<p{dc}>{b["html"]}</p>')
    mins = max(1, math.ceil(words(p) / 230))
    pn = '<div class="pnav">'
    pn += f'<a href="/journal/{prev["slug"]}/"><span class="meta">← Newer</span><b>{e(prev["title"])}</b></a>' if prev else '<span></span>'
    pn += f'<a class="nx" href="/journal/{nxt["slug"]}/"><span class="meta">Older →</span><b>{e(nxt["title"])}</b></a>' if nxt else '<span></span>'
    pn += '</div>'
    body = f'''<article>
<header class="art-hero">{img(s, "l", "", lazy=False)}
  <div class="wrap"><a class="crumb" href="/journal/">{BACK} Journal</a>
  <div class="meta"><time datetime="{p["date"]}">{fmt_date(p["date"])}</time><span>{mins} min read</span></div>
  <h1>{e(p["title"])}</h1></div>
</header>
<div class="narrow prose">
{chr(10).join(parts)}
{pn}
</div>
</article>
<div style="height:clamp(60px,8vw,110px)"></div>'''
    ld = json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": p['title'], "datePublished": p['date'],
                     "author": {"@type": "Person", "name": "Dennis Anguige"}, "image": f'{SITE_URL}/img/{s}-l.webp', "description": p['desc']})
    page(f'/journal/{p["slug"]}/', f'{p["title"]} | Expressions Photography Journal', p['desc'], body, og=f'/img/{s}-l.webp',
         extra=f'<script type="application/ld+json">{ld}</script>\n')

# ---------------------------------------------------------------- about
def about():
    s = 'india-kolkata-hooghly-river'
    k, i = BY_SLUG[s]
    body = f'''<section class="phead"><div class="wrap">
  <p class="eyebrow">About</p><h1>About Dennis Anguige</h1>
</div></section>
<section style="padding-bottom:clamp(70px,9vw,130px)"><div class="wrap about-grid">
  <figure class="rv">{img(s, "l", f"{i['title']}, {i['sub']}")}<figcaption>{e(i["title"])}, {e(i["sub"])}</figcaption></figure>
  <div class="about-txt rv">
    <p class="big">Dennis Anguige FRPS is a UK-based photographer with over 45 years’ experience, which began in his early twenties when he was given his first camera, a Praktica TL.</p>
    <p>His first forays into photography were with transparencies and laboratory-processed film, which soon led to him processing his own film and printing in a makeshift darkroom.</p>
    <p>The darkroom lasted until 2005, when he was dragged kicking and screaming into the world of digital photography.</p>
    <p>Today he works predominantly with mirrorless cameras (mostly Leica) and has recently returned, in part, to film photography, using Leica reflex cameras, with the creation of a new darkroom.</p>
    <p>Dennis is a Fellow of the Royal Photographic Society and a member of its Travel, Landscape and Visual Art groups, which he continues to support.</p>
    <p>The privilege and good fortune to travel, with a penchant for South and South East Asia and more recently South America, has resulted in many iconic images.</p>
    <p>“I’m equally passionate about travel, photography and art, and to be able to combine these has been a privilege and a pleasure. The outcome of these passions has led to the creation of this website, where I’m pleased to share some of my images with you.”</p>
    <div class="creds">
      <div><b>FRPS</b><span>Fellow of the Royal Photographic Society</span></div>
      <div><b>RPS groups</b><span>Member of the Travel, Landscape and Visual Art groups</span></div>
      <div><b>Leica</b><span>Mirrorless digital, plus Leica reflex cameras for film</span></div>
      <div><b>The darkroom</b><span>Back to developing and printing film by hand</span></div>
    </div>
  </div>
</div></section>
<section class="sec stone"><div class="wrap">
  <div class="sec-head rv"><div><p class="eyebrow">A life in photography</p><h2 class="lc">From Praktica to Leica</h2></div></div>
  <ol class="timeline rv">
    <li><b>The start</b><span>Given his first camera, a Praktica TL, in his early twenties. Transparencies and lab-processed film.</span></li>
    <li><b>The darkroom</b><span>Developing and printing his own film in a makeshift home darkroom.</span></li>
    <li><b>2005</b><span>“Dragged kicking and screaming” into digital photography.</span></li>
    <li><b>Today</b><span>Leica mirrorless for digital, and a new darkroom for a partial return to film.</span></li>
  </ol>
</div></section>
{cta('chile-patagonia-from-lake-sarmiento')}'''
    page('/about/', 'About Dennis Anguige FRPS | Expressions Photography',
         'Dennis Anguige FRPS is a UK-based photographer with over 45 years’ experience, a Fellow of the Royal Photographic Society and a member of its Travel, Landscape and Visual Art groups.',
         body, og=f'/img/{s}-l.webp')

# ---------------------------------------------------------------- contact
def contact():
    soc = ''.join(f'<li><a href="{u}" rel="noopener" target="_blank">{icon(d)}<span>{e(n)}</span><small>{e(h)}</small></a></li>' for n, u, h, d in SOCIAL)
    tick = icon('<circle cx="12" cy="12" r="10"/><path d="m8 12 3 3 5-6"/>')
    body = f'''<section class="phead"><div class="wrap">
  <p class="eyebrow">Contact</p><h1>Get in touch</h1>
</div></section>
<section style="padding-bottom:clamp(80px,10vw,140px)"><div class="wrap contact-grid">
  <div class="contact-aside rv">
    <p>Have a question about a photograph, one of the journal stories, or photography in general? Ask away. Dennis reads every message and will get back to you.</p>
    <p>You can also follow new work on social media.</p>
    <ul class="socials">{soc}</ul>
  </div>
  <div class="form rv">
    <form id="cform" novalidate>
      <div class="row">
        <div class="field"><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required><p class="err">Please tell us your name.</p></div>
        <div class="field"><label for="f-email">Email address</label><input id="f-email" name="email" type="email" autocomplete="email" required><p class="err">Please check your email address.</p></div>
      </div>
      <div class="field"><label for="f-topic">What’s it about?</label>
        <select id="f-topic" name="topic"><option>A general question</option><option>A photograph on the site</option><option>A journal story</option><option>Something else</option></select></div>
      <div class="field"><label for="f-msg">Your message</label><textarea id="f-msg" name="message" required></textarea><p class="err">Please add a short message.</p></div>
      <div class="hp" aria-hidden="true"><label for="f-web">Leave this empty</label><input id="f-web" name="website" tabindex="-1" autocomplete="off"></div>
      <div class="form-foot"><small>Your details are only used to reply to your message.</small><button class="btn" type="submit">Send message {ARROW}</button></div>
      <p class="form-msg" role="alert"></p>
    </form>
    <div class="done-msg" aria-live="polite">{tick}<h2 class="lc">Thank you</h2><p>Your message is on its way. Dennis will be in touch soon.</p></div>
  </div>
</div></section>'''
    page('/contact/', 'Get in Touch | Expressions Photography by Dennis Anguige', 'Contact photographer Dennis Anguige FRPS with a question about a photograph, a journal story or photography in general.', body)

def notfound():
    body = f'''<section class="nf"><div class="wrap">
  <p class="eyebrow">Page not found</p><h1 class="lc">Out of frame</h1>
  <p>Sorry, that page has moved or no longer exists. Try one of the collections instead.</p>
  <a class="btn" href="/">Back to the home page {ARROW}</a>
</div></section>'''
    page('/404', 'Page not found | Expressions Photography', 'Page not found.', body)

if __name__ == '__main__':
    import hashlib
    VER = hashlib.md5((open(os.path.join(PUB, 'css/site.css')).read() + open(os.path.join(PUB, 'js/site.js')).read()).encode()).hexdigest()[:8]
    PAGES = []
    home()
    for c in COLLECTIONS: gallery(c)
    journal()
    for n, p in enumerate(POSTS):
        post(p, POSTS[n - 1] if n > 0 else None, POSTS[n + 1] if n + 1 < len(POSTS) else None)
    about(); contact(); notfound()
    urls = ''.join(f'<url><loc>{SITE_URL}{p}</loc></url>' for p in PAGES if p != '/404')
    open(os.path.join(PUB, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    print(len(PAGES), 'pages')
