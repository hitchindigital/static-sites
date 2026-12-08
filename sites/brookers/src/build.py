#!/usr/bin/env python3
"""Builds the Brookers concept site into ../public. Run: python3 src/build.py"""
import json, os, re, html
from pathlib import Path
from data import *

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
VER = "6"
e = html.escape

# ---------- icons (24px stroke icons) ----------
ICONS = {
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "arrow": '<path d="M5 12h14M13 5l7 7-7 7"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M18 6 6 18M6 6l12 12"/>',
    "truck": '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.62L18.3 8.38A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    "tag": '<path d="M12.6 2.6A2 2 0 0 0 11.2 2H4a2 2 0 0 0-2 2v7.2a2 2 0 0 0 .6 1.4l8.7 8.7a2.4 2.4 0 0 0 3.4 0l6.6-6.6a2.4 2.4 0 0 0 0-3.4z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
    "saw": '<path d="M3 17 17 3l4 4L7 21H3z"/><path d="m7 13 2 2M10 10l2 2M13 7l2 2"/>',
    "ruler": '<path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.4 2.4 0 0 1 0-3.4l2.6-2.6a2.4 2.4 0 0 1 3.4 0Z"/><path d="m14.5 12.5 2-2M11.5 9.5l2-2M8.5 6.5l2-2M17.5 15.5l2-2"/>',
    "door": '<path d="M13 4h3a2 2 0 0 1 2 2v14M2 20h3M13 20h9M10 12v.01"/><path d="M13 4.6v16.2a1 1 0 0 1-1.2 1L5 20V5.6a2 2 0 0 1 1.5-1.9l4-1A2 2 0 0 1 13 4.6Z"/>',
    "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9z"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
    "droplet": '<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5S5 13 5 15a7 7 0 0 0 7 7z"/>',
    "gift": '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7M7.5 8a2.5 2.5 0 0 1 0-5C10 3 12 8 12 8s2-5 4.5-5a2.5 2.5 0 0 1 0 5"/>',
    "bulb": '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5M9 18h6M10 22h4"/>',
    "flame": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.4-.5-2-1-3-1.1-2.1-.2-4 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.2.4-2.3 1-3.3.4 1.6 1.4 2.8 2.5 2.8Z"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 0 5.5-4.8 10-10 10Z"/><path d="M2 21c0-3 1.9-5.4 5.2-6.1A13 13 0 0 0 13 12"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.7 9a1 1 0 0 1-.7 0C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.2-2.7a1.2 1.2 0 0 1 1.6 0C14.5 3.8 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "helmet": '<path d="M2 18a1 1 0 0 0 1 1h18a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1H3a1 1 0 0 0-1 1z"/><path d="M10 10V5a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1v5M4 15v-3a6 6 0 0 1 6-6M14 6a6 6 0 0 1 6 6v3"/>',
    "key": '<path d="m15.5 7.5 2.3 2.3a1 1 0 0 0 1.4 0l2.1-2.1a1 1 0 0 0 0-1.4L19 4M21 2l-9.6 9.6"/><circle cx="7.5" cy="15.5" r="5.5"/>',
    "box": '<path d="M21 8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4a2 2 0 0 0 1-1.7Z"/><path d="m3.3 7 8.7 5 8.7-5M12 22V12"/>',
    "drill": '<path d="M10 18a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1H5a3 3 0 0 1-3-3 1 1 0 0 1 1-1z"/><path d="M13 10H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1zM5 10l2 8M14 4h4M14 8h4M18 5h4v2h-4"/>',
    "screw": '<path d="M7 3h10v3H7zM9 6v12l3 3 3-3V6M9 9l6 2M9 13l6 2"/>',
    "brick": '<rect x="3" y="4" width="18" height="16" rx="1"/><path d="M3 9.3h18M3 14.6h18M12 4v5.3M8 9.3v5.3M16 9.3v5.3M12 14.6V20"/>',
    "roller": '<rect x="2" y="2" width="16" height="6" rx="2"/><path d="M10 16v-2a2 2 0 0 1 2-2h8a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/><rect x="8" y="16" width="4" height="6" rx="1"/>',
    "pipe": '<path d="M3 7h7a3 3 0 0 1 3 3v11M3 4v6M10 21h6"/><path d="M13 14h5a3 3 0 0 0 3-3V3"/>',
    "pan": '<path d="M2 12h14a6 6 0 0 1-6 6H8a6 6 0 0 1-6-6ZM16 12h6M6 8V6M10 8V5M14 8V6"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "star": '<path d="M11.5 2.3a.5.5 0 0 1 1 0l2.3 4.7a2 2 0 0 0 1.5 1.1l5.2.8a.5.5 0 0 1 .3.9l-3.8 3.7a2 2 0 0 0-.6 1.8l.9 5.2a.5.5 0 0 1-.8.6l-4.6-2.5a2 2 0 0 0-1.9 0l-4.6 2.5a.5.5 0 0 1-.8-.6l.9-5.2a2 2 0 0 0-.6-1.8L1.7 9.8a.5.5 0 0 1 .3-.9l5.2-.8a2 2 0 0 0 1.5-1.1z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "post": '<path d="M22 13V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v12c0 1.1.9 2 2 2h8"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7M19 16v6M16 19h6"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.5 12.9 17 22l-5-3-5 3 1.5-9.1"/>',
    "spray": '<path d="M3 3h.01M7 5h.01M11 7h.01M3 7h.01M7 9h.01M3 11h.01"/><rect x="15" y="5" width="4" height="4"/><path d="m19 9 2 2v10c0 .6-.4 1-1 1h-6c-.6 0-1-.4-1-1V11l2-2M13 14h8"/>',
    "instagram": '<rect x="2" y="2" width="20" height="20" rx="5"/><path d="M16 11.4A4 4 0 1 1 12.6 8 4 4 0 0 1 16 11.4zM17.5 6.5h.01"/>',
    "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "home": '<path d="M3 10.2 12 3l9 7.2V20a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',
    "nav": '<path d="m3 11 19-9-9 19-2-8z"/>',
    "upload": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12"/>',
}

def ic(name, cls="i"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'

ROOF = '<svg class="roof" viewBox="0 0 120 40" aria-hidden="true"><path d="M0 38h34V22L52 6l8 6V4h6v13l12 10v11h42"/></svg>'

DMAP = {d["slug"]: d for d in DEPTS}

def maplink(b):
    from urllib.parse import quote
    return "https://www.google.com/maps/dir/?api=1&destination=" + quote(BRANCHES[b]["map_q"])

def tel(n):
    return "tel:+44" + n.replace(" ", "")[1:]

# ---------- layout ----------
def header(path):
    dept_links = "".join(f'<li><a href="/departments/{d["slug"]}/">{ic(d["icon"])}<span>{e(d["long"])}</span></a></li>' for d in DEPTS)
    def cur(p):
        return ' aria-current="page"' if path.startswith(p) else ""
    return f'''
<a class="skip" href="#main">Skip to content</a>
<div class="notice" data-festive hidden>
  <div class="wrap notice__in">{ic("clock")}<p><strong>Christmas hours:</strong> Bilton Road closes 5pm Wed 23 Dec and reopens 7.30am Mon 4 Jan. Bucklersbury is open Sundays 13 &amp; 20 Dec, 10am–4pm.</p><a href="/branches/#festive">All festive hours</a></div>
</div>
<header class="hdr" data-hdr>
  <div class="wrap hdr__in">
    <a class="logo" href="/" aria-label="Brookers home"><img src="/logo-navy.png" width="242" height="95" alt="Brookers — For Building and Home"></a>
    <nav class="nav" aria-label="Main">
      <ul class="nav__list">
        <li class="has-mega"><a href="/departments/"{cur("/departments")} aria-haspopup="true">Departments {ic("chev","i i--s")}</a>
          <div class="mega"><div class="mega__in"><ul class="mega__grid">{dept_links}</ul>
            <div class="mega__aside"><p class="eyebrow">Can't see it?</p><p>We stock thousands of lines and can order thousands more for next-day collection.</p><a class="btn btn--sm" href="/contact/">Ask the team {ic("arrow")}</a></div></div></div></li>
        <li class="has-drop"><a href="/branches/"{cur("/branches")} aria-haspopup="true">Branches {ic("chev","i i--s")}</a>
          <ul class="drop">
            <li><a href="/branches/bilton-road/"><strong>Bilton Road</strong><span>DIY &amp; trade superstore</span></a></li>
            <li><a href="/branches/bucklersbury/"><strong>Bucklersbury</strong><span>Home store &amp; Post Office</span></a></li>
            <li><a href="/branches/stevenage/"><strong>Serving Stevenage</strong><span>Free local delivery</span></a></li>
          </ul></li>
        <li><a href="/trade/"{cur("/trade")}>Trade &amp; Accounts</a></li>
        <li><a href="/our-story/"{cur("/our-story")}>Our Story</a></li>
        <li><a href="/news/"{cur("/news")}>News &amp; Guides</a></li>
        <li><a href="/careers/"{cur("/careers")}>Careers</a></li>
      </ul>
    </nav>
    <div class="hdr__cta">
      <a class="hdr__phone" href="{tel(MAIN_PHONE)}">{ic("phone")}<span><small>Call Bilton Road</small>{MAIN_PHONE}</span></a>
      <a class="btn btn--sm hdr__contact" href="/contact/">Contact</a>
      <button class="burger" type="button" aria-expanded="false" aria-controls="drawer" data-burger>{ic("menu")}<span class="sr">Menu</span></button>
    </div>
  </div>
</header>
<div class="drawer" id="drawer" data-drawer hidden>
  <div class="drawer__in">
    <details open><summary>Departments {ic("chev","i i--s")}</summary><ul class="drawer__depts">{"".join(f'<li><a href="/departments/{d["slug"]}/">{ic(d["icon"])}{e(d["name"])}</a></li>' for d in DEPTS)}</ul></details>
    <details><summary>Branches {ic("chev","i i--s")}</summary><ul><li><a href="/branches/bilton-road/">Bilton Road, Hitchin</a></li><li><a href="/branches/bucklersbury/">Bucklersbury &amp; Post Office</a></li><li><a href="/branches/stevenage/">Serving Stevenage</a></li><li><a href="/branches/">All opening hours</a></li></ul></details>
    <ul class="drawer__main">
      <li><a href="/trade/">Trade &amp; Cash Accounts</a></li>
      <li><a href="/our-story/">Our Story</a></li>
      <li><a href="/news/">News &amp; Guides</a></li>
      <li><a href="/careers/">Careers</a></li>
      <li><a href="/contact/">Contact us</a></li>
    </ul>
    <div class="drawer__call">
      <a class="btn btn--block" href="{tel(MAIN_PHONE)}">{ic("phone")} Bilton Road · {MAIN_PHONE}</a>
      <a class="btn btn--block btn--ghost" href="{tel(BRANCHES["bucklersbury"]["phone"])}">{ic("phone")} Bucklersbury · {BRANCHES["bucklersbury"]["phone"]}</a>
    </div>
  </div>
</div>'''

def footer():
    return f'''
<footer class="ftr">
  <div class="wrap">
    <div class="ftr__top">
      <div class="ftr__brand">
        <img src="/logo-white.png" width="242" height="95" alt="Brookers — For Building and Home" loading="lazy">
        <p>Family-owned builders' merchant and homeware store, serving Hitchin and North Hertfordshire since 1876.</p>
        <div class="social">
          <a href="{INSTAGRAM}" aria-label="Brookers on Instagram" rel="noopener">{ic("instagram")}</a>
          <a href="{FACEBOOK}" aria-label="Brookers on Facebook" rel="noopener">{ic("facebook")}</a>
        </div>
      </div>
      <div><h3>Bilton Road</h3><p>Unit 7 Bilton Road, Cadwell Lane<br>Hitchin SG4 0SB</p><p><a href="{tel(MAIN_PHONE)}">{MAIN_PHONE}</a></p><p class="ftr__hrs">Mon–Fri 7.30am–5pm<br>Sat 8am–2pm · Sun closed</p></div>
      <div><h3>Bucklersbury</h3><p>39 Bucklersbury<br>Hitchin SG5 1BQ</p><p><a href="{tel(BRANCHES["bucklersbury"]["phone"])}">{BRANCHES["bucklersbury"]["phone"]}</a></p><p class="ftr__hrs">Mon–Sat 9am–5pm<br>Sun closed · Post Office in store</p></div>
      <div><h3>Explore</h3><ul><li><a href="/departments/">Departments</a></li><li><a href="/trade/">Trade &amp; Cash Accounts</a></li><li><a href="/branches/stevenage/">Free Stevenage delivery</a></li><li><a href="/our-story/">150 years of Brookers</a></li><li><a href="/news/">News &amp; guides</a></li><li><a href="/careers/">Careers</a></li><li><a href="/contact/">Contact</a></li></ul></div>
    </div>
    <div class="ftr__base">
      <p>&copy; <span data-year>2026</span> T. Brooker &amp; Sons Ltd. All rights reserved.</p>
      <p class="ftr__award">{ic("award")} Most Engaged Partner — NBG Awards 2026</p>
      <p>Website by <a href="https://hitchin.digital" rel="noopener">Hitchin Digital</a></p>
    </div>
  </div>
</footer>
<nav class="dock" aria-label="Quick actions">
  <a href="{tel(MAIN_PHONE)}">{ic("phone")}<span>Call</span></a>
  <a href="/branches/">{ic("clock")}<span>Hours</span></a>
  <a href="{maplink("bilton-road")}" rel="noopener">{ic("nav")}<span>Directions</span></a>
  <a href="/departments/">{ic("box")}<span>Shop</span></a>
</nav>
<div class="lightbox" data-lightbox hidden><button type="button" class="lightbox__x" data-lb-close aria-label="Close">{ic("close")}</button><figure><img alt=""><figcaption></figcaption></figure></div>'''

def page(path, title, desc, body, og_img="/img/bilton3.webp", schema=None):
    full = f"{title} | Brookers, Hitchin" if path != "/" else "Brookers | Builders' Merchant & Homeware Store in Hitchin since 1876"
    sc = f'<script type="application/ld+json">{json.dumps(schema)}</script>' if schema else ""
    doc = f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}{og_img}">
<meta property="og:url" content="{SITE}{path}">
<meta name="theme-color" content="#003366">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&family=Fraunces:ital,opsz,wght@0,9..144,400..700;1,9..144,400..600&display=swap">
<link rel="stylesheet" href="/css/site.css?v={VER}">
{sc}
</head>
<body>
{header(path)}
<main id="main">
{body}
</main>
{footer()}
<script>window.BROOKERS={json.dumps({"hours": {k: v["hours"] for k, v in BRANCHES.items()}, "festive": FESTIVE, "festiveUntil": FESTIVE_UNTIL})};</script>
<script src="/js/site.js?v={VER}" defer></script>
</body>
</html>'''
    out = PUB / path.strip("/") / "index.html" if path != "/404" else PUB / "404.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")

def crumbs(items):
    parts = ['<a href="/">Home</a>'] + [f'<a href="{u}">{e(t)}</a>' if u else f'<span aria-current="page">{e(t)}</span>' for t, u in items]
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<span class="sep">/</span>'.join(parts) + '</nav>'

def status(b, compact=False):
    return f'<span class="status" data-status="{b}"><i></i><b>Checking hours…</b></span>'

def dept_card(d, i=0):
    where = " · ".join(BRANCHES[b]["name"] for b, _ in d["where"])
    return f'''<a class="dcard" href="/departments/{d["slug"]}/" style="--i:{i}">
  <span class="dcard__img"><img src="/img/dept/{d["img"]}.webp" alt="" loading="lazy" width="900" height="600"></span>
  <span class="dcard__body"><span class="dcard__icon">{ic(d["icon"])}</span><strong>{e(d["long"])}</strong><span class="dcard__txt">{e(d["short"])}</span><span class="dcard__where">{ic("pin","i i--s")} {e(where)}</span></span>
</a>'''

def branch_card(key, big=False):
    b = BRANCHES[key]
    hours = "".join(f'<li data-days="{i}"><span>{e(d)}</span><span>{e(t)}</span></li>' for i, (d, t) in enumerate(b["hours_text"]))
    return f'''<article class="bcard">
  <a class="bcard__img" href="/branches/{key}/"><img src="/img/{b["img_ext"]}.webp" alt="Brookers {e(b["name"])}, {e(b["town"])}" loading="lazy"></a>
  <div class="bcard__body">
    <p class="eyebrow">{e(b["kicker"])}</p>
    <h3><a href="/branches/{key}/">{e(b["name"])}<span>, {e(b["town"])}</span></a></h3>
    {status(key)}
    <address>{"<br>".join(e(l) for l in b["lines"])}</address>
    <ul class="hours">{hours}</ul>
    <div class="bcard__actions">
      <a class="btn btn--sm" href="{tel(b["phone"])}">{ic("phone")} {b["phone"]}</a>
      <a class="btn btn--sm btn--ghost" href="{maplink(key)}" rel="noopener">{ic("nav")} Directions</a>
    </div>
  </div>
</article>'''

def cash_cta():
    return f'''<section class="cta-band">
  <div class="wrap cta-band__in">
    <div class="cta-band__img"><img src="/img/cash.webp" alt="Cash Account discounts of 5%, 10% and 15% in store" loading="lazy"></div>
    <div>
      <p class="eyebrow eyebrow--brass">Register &amp; save</p>
      <h2>Open a free Cash Account and save in every branch</h2>
      <p>Pay as you go, with discounts on a wide range of products across Brookers — for trade customers and serious DIYers alike.</p>
      <a class="btn btn--brass" href="/trade/#account">Open an account {ic("arrow")}</a>
    </div>
  </div>
</section>'''

def form_note():
    return '<p class="form__note">This is a demo of the new website, so nothing will be sent. On the live site, submissions go straight to the Brookers team.</p>'

# ---------- pages ----------
def home():
    proj = "".join(f'<a class="chip" href="/departments/{s}/">{ic(i)}<span>{e(t)}</span>{ic("arrow","i i--s chip__arr")}</a>' for t, s, i in PROJECTS)
    depts = "".join(dept_card(d, i) for i, d in enumerate(DEPTS))
    news = [n for n in NEWS if n["slug"] != "nbg-awards-2026"][:3]
    ncards = "".join(news_card(n) for n in news)
    body = f'''
<section class="hero">
  <img class="hero__bg" src="/img/bilton3.webp" alt="" fetchpriority="high">
  <div class="wrap hero__in">
    <div class="hero__copy">
      <p class="eyebrow eyebrow--light">{ROOF} Builders' merchant &amp; homeware · Hitchin</p>
      <h1>For building <em>&amp;</em> home, since 1876.</h1>
      <p class="hero__lede">Trade-priced building supplies, timber, paint, tools and homeware across two Hitchin branches — with the friendly, knowledgeable family service North Herts has trusted for 150 years.</p>
      <div class="hero__btns">
        <a class="btn btn--brass btn--lg" href="/departments/">Browse departments {ic("arrow")}</a>
        <a class="btn btn--light btn--lg" href="/branches/">Find a branch</a>
      </div>
    </div>
    <div class="seal" aria-label="150 years, 1876 to 2026">
      <svg viewBox="0 0 200 200" aria-hidden="true"><defs><path id="c" d="M100 100m-74 0a74 74 0 1 1 148 0a74 74 0 1 1-148 0"/></defs><circle cx="100" cy="100" r="96" class="seal__ring"/><circle cx="100" cy="100" r="58" class="seal__inner"/><text><textPath href="#c" startOffset="0">FAMILY OWNED · HITCHIN · EST. 1876 · FAMILY OWNED · HITCHIN · EST. 1876 ·</textPath></text></svg>
      <span class="seal__n">150</span><span class="seal__y">years</span>
    </div>
  </div>
  <div class="wrap">
    <div class="openbar">
      <a class="openbar__b" href="/branches/bilton-road/"><span class="openbar__name">Bilton Road <small>Superstore &amp; trade</small></span>{status("bilton-road")}</a>
      <a class="openbar__b" href="/branches/bucklersbury/"><span class="openbar__name">Bucklersbury <small>Home store &amp; Post Office</small></span>{status("bucklersbury")}</a>
      <a class="openbar__b openbar__b--del" href="/branches/stevenage/"><span class="openbar__name">Stevenage customers <small>Free local delivery</small></span><span class="status status--info">{ic("truck","i i--s")} <b>Call {DELIVERY_PHONE}</b></span></a>
    </div>
  </div>
</section>

<section class="sec sec--tight">
  <div class="wrap">
    <div class="sec__head sec__head--row"><h2 class="h3">What are you working on?</h2><a class="link" href="/departments/">All 12 departments {ic("arrow","i i--s")}</a></div>
    <div class="chips">{proj}</div>
  </div>
</section>

<section class="sec sec--paper">
  <div class="wrap">
    <div class="sec__head">
      <p class="eyebrow">{ROOF} Trade, DIY &amp; home</p>
      <h2>Everything under two roofs</h2>
      <p class="sec__lede">From a single screw to a lorry-load of blocks — twelve departments across our Bilton Road superstore and Bucklersbury town-centre store.</p>
    </div>
    <div class="dgrid">{depts}</div>
  </div>
</section>

<section class="trade">
  <div class="wrap trade__in">
    <div class="trade__copy">
      <p class="eyebrow eyebrow--brass">For the trade</p>
      <h2>A proper merchant, with people who know the job</h2>
      <p>Open from 7.30am with a yard full of heavyside, timber and landscaping, and Section Heads who'll help you price up big or complex orders.</p>
      <a class="btn btn--brass" href="/trade/">Trade services &amp; accounts {ic("arrow")}</a>
    </div>
    <ul class="feats">
      <li>{ic("eye")}<div><strong>‘Magic Eye’ colour matching</strong><span>Match and mix almost any colour in Dulux, Crown, Armstead and more.</span></div></li>
      <li>{ic("saw")}<div><strong>Sheet cutting service</strong><span>Ply, MDF and OSB cut to size at Bilton Road.</span></div></li>
      <li>{ic("drill")}<div><strong>Next-day tools</strong><span>Thousands of hand and power tools to order for next-day collection.</span></div></li>
      <li>{ic("flame")}<div><strong>Flogas &amp; solid fuel</strong><span>North Herts' premier Flogas distributor, delivered within 25 miles.</span></div></li>
      <li>{ic("truck")}<div><strong>Local delivery</strong><span>Including free delivery for our Stevenage customers.</span></div></li>
      <li>{ic("tag")}<div><strong>Cash Account savings</strong><span>Pay-as-you-go discounts across all our branches.</span></div></li>
    </ul>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec__head sec__head--row"><div><p class="eyebrow">{ROOF} Visit us</p><h2>Two Hitchin branches</h2></div><a class="link" href="/branches/">Opening hours &amp; festive times {ic("arrow","i i--s")}</a></div>
    <div class="bgrid">{branch_card("bilton-road")}{branch_card("bucklersbury")}</div>
  </div>
</section>

<section class="po">
  <div class="wrap po__in">
    <img src="/img/post.webp" alt="Post Office" width="250" height="228" loading="lazy">
    <div><h2 class="h3">Hitchin's main Post Office is inside Brookers Bucklersbury</h2><p>Banking, foreign currency and all the traditional Post Office services — with a personal touch. Open Monday to Saturday, 9am–5pm.</p></div>
    <a class="btn btn--ghost" href="/branches/bucklersbury/#post-office">Post Office details {ic("arrow")}</a>
  </div>
</section>

<section class="story">
  <div class="wrap story__in">
    <figure class="story__img"><img src="/img/archive/BROOKERS-1876.webp" alt="Brookers' first shop on Walsworth Road, Hitchin, in 1876" loading="lazy"><figcaption>Our first shop on Walsworth Road, 1876</figcaption></figure>
    <div class="story__copy">
      <p class="eyebrow eyebrow--brass">150 years in Hitchin</p>
      <h2>Handed from father to son since 1876</h2>
      <p class="story__quote">“There's hardly a home in Hitchin, Letchworth and the surrounding areas that doesn't contain something from Brookers.”</p>
      <p>Thomas Brooker bought his first shop for £178 1s 8d. A century and a half later, the family are still in the shops, talking to customers — the personal touch that's always been our recipe for success.</p>
      <dl class="stats"><div><dt>1876</dt><dd>Founded in Hitchin</dd></div><div><dt>1898</dt><dd>Bucklersbury opens</dd></div><div><dt>12</dt><dd>Departments</dd></div></dl>
      <a class="btn btn--light" href="/our-story/">Read our story {ic("arrow")}</a>
    </div>
  </div>
</section>

<section class="sec sec--paper">
  <div class="wrap">
    <div class="sec__head sec__head--row"><div><p class="eyebrow">{ROOF} Latest</p><h2>News &amp; product guides</h2></div><a class="link" href="/news/">All articles {ic("arrow","i i--s")}</a></div>
    <div class="ngrid">
      <a class="award" href="/news/nbg-awards-2026/">
        <img src="/img/award.webp" alt="The Brookers team collecting their award on stage" loading="lazy">
        <span class="award__body"><span class="pill">{ic("award","i i--s")} Award win</span><strong>Most Engaged Partner at the 2026 National Buying Group Awards</strong><span>A brilliant night for the team, and a celebration of the relationships we've built with our suppliers.</span></span>
      </a>
      {ncards}
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap split">
    <figure class="quote">
      <div class="quote__stars">{ic("star")*5}</div>
      <blockquote>“The Brookers superstore in Bilton Road will rival any large chain DIY store in stock, but aces the competition with its friendly, knowledgeable staff.”</blockquote>
      <figcaption>Stephen W, Hitchin</figcaption>
    </figure>
    <div class="jobs">
      <p class="eyebrow">{ROOF} Join the family</p>
      <h2 class="h3">Work at Brookers</h2>
      <p>From the shop floor to the warehouse, deliveries to accounts — with training, a profit share scheme and 28 days' holiday. Experience isn't always necessary.</p>
      <a class="btn" href="/careers/">See careers {ic("arrow")}</a>
    </div>
  </div>
</section>
{cash_cta()}'''
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "HardwareStore", "name": "Brookers Bilton Road", "parentOrganization": "T. Brooker & Sons Ltd", "telephone": "+441462434501",
         "address": {"@type": "PostalAddress", "streetAddress": "Unit 7 Bilton Road, Cadwell Lane", "addressLocality": "Hitchin", "postalCode": "SG4 0SB", "addressCountry": "GB"},
         "openingHours": ["Mo-Fr 07:30-17:00", "Sa 08:00-14:00"], "foundingDate": "1876"},
        {"@type": "HomeGoodsStore", "name": "Brookers Bucklersbury", "telephone": "+441462419884",
         "address": {"@type": "PostalAddress", "streetAddress": "39 Bucklersbury", "addressLocality": "Hitchin", "postalCode": "SG5 1BQ", "addressCountry": "GB"},
         "openingHours": ["Mo-Sa 09:00-17:00"]}]}
    page("/", "Home", "Brookers is a family-owned builders' merchant and homeware store in Hitchin, Hertfordshire, serving North Herts since 1876. Building supplies, timber, paint, tools, kitchenware and the Post Office.", body, schema=schema)

def departments_index():
    body = f'''
<section class="phead phead--plain"><div class="wrap">
  {crumbs([("Departments", None)])}
  <h1>Departments</h1>
  <p class="phead__lede">Twelve departments for trade, DIY and the home, across our Bilton Road superstore and Bucklersbury town-centre store. If you can't see it, ask — we can order thousands more lines for next-day collection.</p>
</div></section>
<section class="sec sec--paper sec--top0"><div class="wrap"><div class="dgrid">{"".join(dept_card(d,i) for i,d in enumerate(DEPTS))}</div></div></section>
{cash_cta()}'''
    page("/departments/", "Departments", "Browse Brookers' twelve departments: building materials, timber, plumbing, paint, kitchenware, electrical, landscaping, workwear, cleaning, tools, fuel and ironmongery.", body)

def dept_page(d):
    where = "".join(f'''<a class="where" href="/branches/{b}/"><strong>{e(BRANCHES[b]["name"])}, {e(BRANCHES[b]["town"])}</strong><span>{e(note)}</span>{status(b)}</a>''' for b, note in d["where"])
    services = "".join(f'<li>{ic(i)}<span>{e(t)}</span></li>' for i, t in d["services"])
    ranges = "".join(f'<div class="range"><h3>{e(k)}</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in v)}</ul></div>' for k, v in d["ranges"].items())
    brands = "".join(f'<li>{e(b)}</li>' for b in d["brands"])
    prods = ""
    if d["products"]:
        prods = f'''<section class="sec"><div class="wrap"><div class="sec__head"><p class="eyebrow">{ROOF} In stock now</p><h2>Popular with our customers</h2></div>
<div class="pgrid">{"".join(f'<article class="pcard"><h3>{e(n)}</h3><p>{e(t)}</p></article>' for n,t in d["products"])}</div>
<p class="pgrid__note">Prices and availability in branch — call <a href="{tel(MAIN_PHONE)}">{MAIN_PHONE}</a> to check stock or reserve.</p></div></section>'''
    fact = f'<aside class="fact"><p class="eyebrow eyebrow--brass">Did you know?</p><p>{e(d["fact"])}</p></aside>' if d.get("fact") else ""
    related = [x for x in DEPTS if x["slug"] != d["slug"]]
    idx = DEPTS.index(d)
    rel = [DEPTS[(idx + k) % len(DEPTS)] for k in (1, 2, 3)]
    body = f'''
<section class="phead">
  <div class="wrap phead__grid">
    <div>
      {crumbs([("Departments", "/departments/"), (d["long"], None)])}
      <span class="phead__icon">{ic(d["icon"])}</span>
      <h1>{e(d["long"])}</h1>
      <p class="phead__lede">{e(d["intro"][0])}</p>
      <ul class="svc">{services}</ul>
    </div>
    <div class="phead__img"><img src="/img/dept/{d["img"]}.webp" alt="{e(d["long"])} at Brookers" width="900" height="600"></div>
  </div>
</section>
<section class="sec sec--paper">
  <div class="wrap dlayout">
    <div class="dlayout__main">
      <p class="lead">{e(d["intro"][1])}</p>
      <h2 class="h3">Range highlights</h2>
      <div class="ranges">{ranges}</div>
    </div>
    <aside class="dlayout__side">
      <div class="panel"><h2 class="h4">Where to find it</h2>{where}</div>
      <div class="panel"><h2 class="h4">Brands we stock</h2><ul class="brands">{brands}</ul></div>
      {fact}
      <div class="panel panel--navy"><h2 class="h4">Need a hand?</h2><p>Our team can check stock, advise on quantities and help with large orders.</p><a class="btn btn--brass btn--block" href="{tel(MAIN_PHONE)}">{ic("phone")} {MAIN_PHONE}</a></div>
    </aside>
  </div>
</section>
{prods}
<section class="sec sec--paper"><div class="wrap"><div class="sec__head sec__head--row"><h2 class="h3">More departments</h2><a class="link" href="/departments/">See all {ic("arrow","i i--s")}</a></div><div class="dgrid dgrid--3">{"".join(dept_card(x,i) for i,x in enumerate(rel))}</div></div></section>
{cash_cta()}'''
    page(f'/departments/{d["slug"]}/', d["long"], f'{d["long"]} at Brookers, Hitchin. {d["short"]}', body, og_img=f'/img/dept/{d["img"]}.webp')

def festive_table():
    return f'''<section class="sec sec--paper" id="festive"><div class="wrap">
<div class="sec__head"><p class="eyebrow">{ROOF} Christmas &amp; New Year</p><h2>Festive opening hours</h2></div>
<div class="festive">
  <div class="panel"><h3>Bilton Road</h3><ul class="hours hours--lg"><li><span>Closes</span><span>5pm Wednesday 23 December</span></li><li><span>Reopens</span><span>7.30am Monday 4 January</span></li></ul></div>
  <div class="panel"><h3>Bucklersbury</h3><ul class="hours hours--lg"><li class="hl"><span>Sun 13 &amp; 20 Dec</span><span>Open 10am – 4pm</span></li><li><span>Thu 24 Dec</span><span>Closes at 4pm</span></li><li><span>25, 26, 27 &amp; 28 Dec</span><span>Closed</span></li><li><span>Tue 29 Dec</span><span>Open as usual</span></li><li><span>Thu 31 Dec</span><span>Closes at 4pm</span></li><li><span>Fri 1 Jan</span><span>Closed</span></li></ul></div>
</div></div></section>'''

def branches_index():
    body = f'''
<section class="phead phead--plain"><div class="wrap">
  {crumbs([("Branches", None)])}
  <h1>Branches &amp; opening hours</h1>
  <p class="phead__lede">Two Hitchin branches — our Bilton Road superstore and trade counter, and our Bucklersbury town-centre store with the Post Office. Stevenage customers get free local delivery.</p>
</div></section>
<section class="sec sec--top0"><div class="wrap"><div class="bgrid">{branch_card("bilton-road")}{branch_card("bucklersbury")}</div>
<a class="delivery" href="/branches/stevenage/">{ic("truck")}<div><strong>In Stevenage?</strong><span>Our Gunnels Wood Road branch has closed, but we deliver free across Stevenage. Call Richard on {DELIVERY_PHONE}.</span></div>{ic("arrow")}</a>
</div></section>
{festive_table()}'''
    page("/branches/", "Branches & Opening Hours", "Brookers branches in Hitchin: Bilton Road superstore (Mon–Fri 7.30am–5pm, Sat 8am–2pm) and Bucklersbury town centre store and Post Office (Mon–Sat 9am–5pm).", body)

def branch_page(key):
    b = BRANCHES[key]
    from urllib.parse import quote
    dl = "".join(dept_card(DMAP[s], i) for i, s in enumerate(b["depts"]))
    hours = "".join(f'<li><span>{e(d)}</span><span>{e(t)}</span></li>' for d, t in b["hours_text"])
    notes = "".join(f'<p class="note">{e(n)}</p>' for n in b["notes"])
    extra = ""
    gallery = ""
    if key == "bucklersbury":
        extra = f'''<section class="po po--page" id="post-office"><div class="wrap po__in">
<img src="/img/post.webp" alt="Post Office" width="250" height="228" loading="lazy">
<div><h2 class="h3">Hitchin's main Post Office</h2><p>Inside Brookers Bucklersbury: banking, foreign currency and traditional Post Office services, all with a personal touch. Open Monday – Saturday 9am–5pm, closed Sunday.</p></div></div></section>'''
        intro2 = "The extra space at our Bilton Road superstore let us move trade services and heavier building supplies out of town, so Bucklersbury can concentrate on what it does best: kitchenware, home, garden and DIY essentials — and Farrow & Ball paint, mixed while you wait."
        gallery = '<div class="mini-gal"><img src="/img/hitchin.webp" alt="The Brookers sign above the Bucklersbury shop" loading="lazy"><img src="/img/bucks2.webp" alt="Pet supplies at Brookers Bucklersbury" loading="lazy"><img src="/img/wa2.webp" alt="Cuprinol Garden Shades on the shelf" loading="lazy"></div>'
    else:
        intro2 = "Bilton Road is our superstore and trade counter, with a yard for heavyside materials, timber, fencing and hard landscaping. One of our customers put it best: it rivals any large chain DIY store for stock, but beats them on friendly, knowledgeable staff."
        gallery = '<div class="mini-gal"><img src="/img/bilton.webp" alt="Outside Brookers Bilton Road" loading="lazy"><img src="/img/wa1.webp" alt="Dulux Trade paint at Brookers" loading="lazy"><img src="/img/dept/timber.webp" alt="Timber at Brookers" loading="lazy"></div>'
    body = f'''
<section class="bhero">
  <img class="bhero__bg" src="/img/{b["img"]}.webp" alt="">
  <div class="wrap bhero__in">
    {crumbs([("Branches", "/branches/"), (b["name"], None)])}
    <p class="eyebrow eyebrow--light">{e(b["kicker"])}</p>
    <h1>{e(b["name"])}<span>, {e(b["town"])}</span></h1>
    {status(key)}
  </div>
</section>
<section class="sec sec--paper sec--top0">
  <div class="wrap binfo">
    <div class="panel binfo__card">
      <div><h2 class="h4">{ic("pin")} Address</h2><address>{"<br>".join(e(l) for l in b["lines"])}</address><a class="link" href="{maplink(key)}" rel="noopener">Get directions {ic("arrow","i i--s")}</a></div>
      <div><h2 class="h4">{ic("clock")} Opening hours</h2><ul class="hours" data-hours="{key}">{hours}</ul>{notes}</div>
      <div><h2 class="h4">{ic("phone")} Call us</h2><a class="big-tel" href="{tel(b["phone"])}">{b["phone"]}</a><a class="link" href="/contact/">Send a message {ic("arrow","i i--s")}</a></div>
    </div>
    <div class="binfo__map"><iframe title="Map of Brookers {e(b["name"])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={quote(b["map_q"])}&z=15&output=embed"></iframe></div>
  </div>
</section>
<section class="sec"><div class="wrap split split--top"><div><p class="eyebrow">{ROOF} About this branch</p><h2>{e(b["kicker"])}</h2><p class="lead">{e(b["summary"])}</p><p>{e(intro2)}</p></div>{gallery}</div></section>
{extra}
<section class="sec sec--paper"><div class="wrap"><div class="sec__head"><p class="eyebrow">{ROOF} In this branch</p><h2>Departments at {e(b["name"])}</h2></div><div class="dgrid">{dl}</div></div></section>
{festive_table()}'''
    page(f"/branches/{key}/", f'{b["name"]}, {b["town"]}', f'Brookers {b["name"]}, {", ".join(b["lines"])}. {b["kicker"]}. Call {b["phone"]}.', body, og_img=f'/img/{b["img"]}.webp')

def stevenage():
    body = f'''
<section class="bhero bhero--short">
  <img class="bhero__bg" src="/img/stevenage.webp" alt="">
  <div class="wrap bhero__in">
    {crumbs([("Branches", "/branches/"), ("Serving Stevenage", None)])}
    <p class="eyebrow eyebrow--light">Gunnels Wood Road branch now closed</p>
    <h1>Still serving Stevenage</h1>
  </div>
</section>
<section class="sec sec--paper sec--top0"><div class="wrap split split--top">
  <div class="panel panel--pad">
    <p class="lead">Our Stevenage branch closed on Friday 26 June. Thank you to all of our customers for their support over the years — Brookers is still very much open, and you can get everything you need from our Hitchin branch or through our <strong>free delivery service</strong>.</p>
    <div class="deliv">
      <div class="deliv__icon">{ic("truck")}</div>
      <div><h2 class="h3">Free delivery to Stevenage</h2><p>Can't make it to Hitchin? Call Richard and we'll deliver your order free of charge.</p>
      <div class="bcard__actions"><a class="btn btn--brass" href="{tel(DELIVERY_PHONE)}">{ic("phone")} Richard · {DELIVERY_PHONE}</a><a class="btn btn--ghost" href="{tel(MAIN_PHONE)}">Hitchin store · {MAIN_PHONE}</a></div></div>
    </div>
  </div>
  {branch_card("bilton-road")}
</div></section>'''
    page("/branches/stevenage/", "Serving Stevenage", "Brookers' Stevenage branch has closed, but we still serve Stevenage with free local delivery from our Hitchin branch. Call Richard on 01462 419894.", body, og_img="/img/stevenage.webp")

def trade():
    body = f'''
<section class="phead phead--navy"><div class="wrap phead__grid">
  <div>{crumbs([("Trade & Accounts", None)])}
  <p class="eyebrow eyebrow--brass">For trade &amp; serious DIY</p>
  <h1>Trade services &amp; Cash Accounts</h1>
  <p class="phead__lede">Trade prices, early opening, a yard full of stock and people who know the job. Open a free Cash Account to save across every branch.</p>
  <a class="btn btn--brass" href="#account">Open a Cash Account {ic("arrow")}</a></div>
  <div class="phead__img"><img src="/img/cash.webp" alt="Cash Account discounts in store"></div>
</div></section>
<section class="sec sec--paper"><div class="wrap">
  <div class="sec__head"><p class="eyebrow">{ROOF} What we offer</p><h2>Services that save you time</h2></div>
  <div class="svcgrid">
    <article>{ic("users")}<h3>Section Heads for big jobs</h3><p>Dedicated department heads help price up large or complex orders so you get the right products at the best price.</p></article>
    <article>{ic("eye")}<h3>‘Magic Eye’ colour matching</h3><p>Our spectrometer-based mixing machine at Bilton Road can match and mix almost any colour. Farrow &amp; Ball mixed at Bucklersbury.</p></article>
    <article>{ic("saw")}<h3>Sheet cutting</h3><p>Plywood, MDF and OSB cut to size, plus planed and treated timber by the metre.</p></article>
    <article>{ic("drill")}<h3>Next-day tools</h3><p>Thousands of hand and power tools from the leading brands available to order for next-day collection.</p></article>
    <article>{ic("flame")}<h3>Flogas &amp; fuel delivery</h3><p>North Herts' premier Flogas distributor. Butane, propane and solid fuel delivered within 25 miles.</p></article>
    <article>{ic("clock")}<h3>Open from 7.30am</h3><p>Bilton Road opens early on weekdays so you can collect and get to site.</p></article>
  </div>
</div></section>
<section class="sec" id="account"><div class="wrap split split--top">
  <div>
    <p class="eyebrow">{ROOF} Register &amp; save</p>
    <h2>Open a free Cash Account</h2>
    <p class="lead">Sign up on a pay-as-you-go basis and receive discounts on a wide range of products throughout our branches.</p>
    <ul class="ticks"><li>{ic("check")} No credit checks — pay as you go</li><li>{ic("check")} Discounts at Bilton Road and Bucklersbury</li><li>{ic("check")} For trade customers and DIYers</li><li>{ic("check")} Use it from your very next visit</li></ul>
  </div>
  <form class="form panel panel--pad" data-demo-form>
    <h3>Apply for a Cash Account</h3>
    <div class="form__row"><label>Full name<input name="name" required autocomplete="name"></label><label>Company <small>(optional)</small><input name="company" autocomplete="organization"></label></div>
    <div class="form__row"><label>Email<input type="email" name="email" required autocomplete="email"></label><label>Phone<input type="tel" name="phone" required autocomplete="tel"></label></div>
    <div class="form__row"><label>Postcode<input name="postcode" autocomplete="postal-code"></label><label>I'm a…<select name="type"><option>Trade customer</option><option>DIY / homeowner</option><option>Business (non-trade)</option></select></label></div>
    <label>Usual branch<select name="branch"><option>Bilton Road</option><option>Bucklersbury</option><option>Both</option></select></label>
    <label class="check"><input type="checkbox" name="news"> Send me offers and news from Brookers</label>
    <button class="btn btn--brass btn--block" type="submit">Apply now {ic("arrow")}</button>
    {form_note()}
    <div class="form__ok" hidden>{ic("check")}<p><strong>Thanks — that's all we need.</strong> In the live site this would go straight to the Brookers accounts team.</p></div>
  </form>
</div></section>'''
    page("/trade/", "Trade Services & Cash Accounts", "Trade services at Brookers, Hitchin: Section Heads for big orders, Magic Eye colour matching, sheet cutting, next-day tools, Flogas delivery and free Cash Accounts.", body, og_img="/img/cash.webp")

def our_story():
    tl = "".join(f'<li class="tl__item"><span class="tl__year">{e(y)}</span><div><h3>{e(t)}</h3><p>{e(x)}</p></div></li>' for y, t, x in TIMELINE)
    gal = "".join(f'<button type="button" class="gal__item" data-lb="/img/archive/{f}.webp" data-cap="{e(c)}"><img src="/img/archive/{f}.webp" alt="{e(c)}" loading="lazy"><span>{e(c)}</span></button>' for f, c in ARCHIVE)
    body = f'''
<section class="phead phead--story"><div class="wrap phead__grid">
  <div>{crumbs([("Our Story", None)])}
  <p class="eyebrow eyebrow--brass">1876 – 2026</p>
  <h1>150 years of Brookers</h1>
  <p class="phead__lede">There's hardly a home in Hitchin, Letchworth and the surrounding area that doesn't contain something from Brookers. For a century and a half we've provided home, DIY and trade materials to the people of North Hertfordshire.</p></div>
  <figure class="phead__img phead__img--sepia"><img src="/img/archive/image10.webp" alt="Thomas Brooker, founder, centre, in 1933"><figcaption>Thomas Brooker, our founder (centre), in 1933 — alongside our current Managing Director's grandfather.</figcaption></figure>
</div></section>
<section class="sec sec--paper"><div class="wrap story-intro">
  <p class="lead">The business has always been a family concern, handed from father to son. To this day, members of the Brooker family can be seen in the shops, talking to customers and bringing the personal touch that has been a major part of the firm's recipe for success.</p>
  <p>Over the years the family bought premises, extended them, added departments and modernised them to keep pace with an ever-changing society — while keeping the same ‘people before profits’ values.</p>
</div></section>
<section class="sec"><div class="wrap"><div class="sec__head"><p class="eyebrow">{ROOF} Timeline</p><h2>From Walsworth Road to today</h2></div><div class="tlwrap"><div><ol class="tl">{tl}</ol><p class="src">Historical notes adapted from an article in the North Herts Gazette.</p></div><aside class="tlwrap__side"><figure><img src="/img/archive/image1.webp" alt="The T. Brooker &amp; Sons fleet in the 1930s" loading="lazy"><figcaption>The Brookers fleet in the 1930s</figcaption></figure><figure><img src="/img/archive/image8.webp" alt="Inside the Bucklersbury branch" loading="lazy"><figcaption>Inside Bucklersbury</figcaption></figure></aside></div></div></section>
<section class="sec sec--dark"><div class="wrap"><div class="sec__head"><p class="eyebrow eyebrow--brass">From the archive</p><h2>Photographs &amp; findings</h2><p class="sec__lede">Prams, petroleum oil and a fleet of vans — a few treasures from the Brookers archive. There's more on our <a href="{FACEBOOK}" rel="noopener">Facebook page</a>.</p></div><div class="gal">{gal}</div></div></section>'''
    page("/our-story/", "Our Story — 150 Years", "The history of Brookers, family-owned in Hitchin since 1876: from Thomas Brooker's first shop on Walsworth Road to 150 years serving North Hertfordshire.", body, og_img="/img/archive/BROOKERS-1876.webp")

def careers():
    perks = [("tag", "Competitive pay", "Competitive rates of pay across every role."), ("clock", "28 days' holiday", "Including bank holidays, pro-rata for part-time."), ("users", "Profit share", "An equal share of trading profits for every employee, after qualifying periods."), ("helmet", "Full uniform", "Provided from day one."), ("gift", "Staff discount", "Across our branches, after qualifying periods."), ("shield", "Pension", "Auto-enrolment pension scheme (age and hours apply)."), ("pin", "Free parking", "At all of our sites.")]
    pk = "".join(f'<li>{ic(i)}<div><strong>{e(t)}</strong><span>{e(x)}</span></div></li>' for i, t, x in perks)
    body = f'''
<section class="phead phead--plain"><div class="wrap">
  {crumbs([("Careers", None)])}
  <h1>Work with us</h1>
  <p class="phead__lede">Brookers has been trading since 1876 and we're still a family business, with the same ‘people before profits’ values. Join us and you're more than a number — you're part of the extended Brooker family.</p>
</div></section>
<section class="sec sec--paper sec--top0"><div class="wrap split split--top">
  <div>
    <p class="lead">We want everyone to feel valued: treated with respect, supported by colleagues, listened to and recognised for their contribution.</p>
    <p>Roles range from accounts and administration to shop-floor and senior sales, warehouse and delivery. Experience isn't always necessary — we offer training and development. Even if nothing's advertised, we're always keen to hear from people looking for their next opportunity.</p>
    <h2 class="h3">What we offer</h2>
    <ul class="perks">{pk}</ul>
  </div>
  <form class="form panel panel--pad" data-demo-form>
    <h3>Apply or register your interest</h3>
    <div class="form__row"><label>Full name<input name="name" required autocomplete="name"></label><label>Phone<input type="tel" name="phone" required autocomplete="tel"></label></div>
    <label>Email<input type="email" name="email" required autocomplete="email"></label>
    <div class="form__row"><label>Area of interest<select name="area"><option>Shop floor & sales</option><option>Trade counter</option><option>Warehouse & yard</option><option>Delivery driver</option><option>Accounts & administration</option><option>Anything suitable</option></select></label><label>Hours<select name="hours"><option>Full time</option><option>Part time</option><option>Either</option></select></label></div>
    <label>Tell us about yourself<textarea name="about" rows="4"></textarea></label>
    <label class="file">{ic("upload")}<span>Attach your CV <small>(PDF or Word, optional)</small></span><input type="file" name="cv" accept=".pdf,.doc,.docx"></label>
    <button class="btn btn--brass btn--block" type="submit">Send application {ic("arrow")}</button>
    {form_note()}
    <div class="form__ok" hidden>{ic("check")}<p><strong>Thank you for your interest in working for T. Brooker &amp; Sons Ltd.</strong> In the live site this would go straight to the team.</p></div>
  </form>
</div></section>'''
    page("/careers/", "Careers", "Jobs at Brookers in Hitchin: shop floor, trade counter, warehouse, delivery and accounts. Profit share, 28 days' holiday, staff discount and training.", body)

def contact():
    body = f'''
<section class="phead phead--plain"><div class="wrap">
  {crumbs([("Contact", None)])}
  <h1>Contact us</h1>
  <p class="phead__lede">Questions about products, stock or an order? Call the branch or send us a message.</p>
</div></section>
<section class="sec sec--paper sec--top0"><div class="wrap split split--top">
  <div class="cgrid">
    <a class="ccard" href="{tel(MAIN_PHONE)}">{ic("phone")}<div><strong>Bilton Road &amp; general enquiries</strong><span>{MAIN_PHONE}</span></div></a>
    <a class="ccard" href="{tel(BRANCHES["bucklersbury"]["phone"])}">{ic("phone")}<div><strong>Bucklersbury</strong><span>{BRANCHES["bucklersbury"]["phone"]}</span></div></a>
    <a class="ccard" href="{tel(DELIVERY_PHONE)}">{ic("truck")}<div><strong>Free Stevenage delivery — Richard</strong><span>{DELIVERY_PHONE}</span></div></a>
    <div class="ccard ccard--plain">{ic("pin")}<div><strong>Bilton Road</strong><span>Unit 7 Bilton Road, Cadwell Lane, Hitchin SG4 0SB</span>{status("bilton-road")}</div></div>
    <div class="ccard ccard--plain">{ic("pin")}<div><strong>Bucklersbury</strong><span>39 Bucklersbury, Hitchin SG5 1BQ</span>{status("bucklersbury")}</div></div>
    <div class="ccard ccard--plain">{ic("instagram")}<div><strong>Follow us</strong><span><a href="{INSTAGRAM}" rel="noopener">Instagram</a> · <a href="{FACEBOOK}" rel="noopener">Facebook</a></span></div></div>
  </div>
  <form class="form panel panel--pad" data-demo-form>
    <h3>Send a message</h3>
    <div class="form__row"><label>Name<input name="name" required autocomplete="name"></label><label>Phone<input type="tel" name="phone" autocomplete="tel"></label></div>
    <label>Email<input type="email" name="email" required autocomplete="email"></label>
    <label>Which branch?<select name="branch"><option>Not sure / general</option><option>Bilton Road</option><option>Bucklersbury</option><option>Stevenage delivery</option></select></label>
    <label>Message<textarea name="msg" rows="5" required></textarea></label>
    <button class="btn btn--brass btn--block" type="submit">Send message {ic("arrow")}</button>
    {form_note()}
    <div class="form__ok" hidden>{ic("check")}<p><strong>Thanks — message received.</strong> In the live site this would go straight to the Brookers team.</p></div>
  </form>
</div></section>'''
    page("/contact/", "Contact Us", "Contact Brookers in Hitchin: Bilton Road 01462 434501, Bucklersbury 01462 419884, free Stevenage delivery 01462 419894.", body)

# ---------- news ----------
BLOG = json.load(open(ROOT / "src" / "blog.json"))
EMOJI = re.compile(r"^[☀-➿\U0001F300-\U0001FAFF✀-➿️‍ ]+")

def render_blocks(blocks, title):
    out, ul, chk = [], [], []
    def flush():
        nonlocal ul, chk
        if ul: out.append("<ul>" + "".join(f"<li>{x}</li>" for x in ul) + "</ul>"); ul = []
        if chk: out.append('<ul class="ticks">' + "".join(f"<li>{ic('check')}<span>{x}</span></li>" for x in chk) + "</ul>"); chk = []
    first = True
    for tag, t in blocks:
        t = re.sub(r"\s*https?://\S+", "", t).strip()
        if not t or t.lower().startswith("according to strata"): continue
        if first and (len(t) < 110 and not t.endswith(".")) and tag != "li":
            first = False
            if t.lower().strip("?! ") in title.lower(): continue
            if len(t) > 40: continue
        first = False
        is_chk = t[0] in "✅✔"
        t2 = EMOJI.sub("", t).strip()
        if not t2: continue
        esc = e(t2)
        m = re.match(r"^([^.!?:]{3,40}?)\s{1,}(?=[A-Z])", t2) if is_chk else None
        if is_chk:
            if m and len(t2) > len(m.group(1)) + 15:
                esc = f"<strong>{e(m.group(1))}</strong> {e(t2[len(m.group(0)):])}"
            chk.append(esc); continue
        if tag == "li":
            if ":" in t2[:40]:
                a, b2 = t2.split(":", 1); esc = f"<strong>{e(a.strip())}:</strong> {e(b2.strip())}"
            ul.append(esc); continue
        flush()
        if re.match(r"^\d\.\s", t2) and len(t2) < 45:
            out.append(f"<h3>{esc}</h3>")
        elif tag in ("h1", "h2", "h3", "h4") or (len(t2) < 70 and not t2.endswith(".") and not t2.endswith(":")):
            out.append(f"<h2>{esc}</h2>")
        else:
            if re.match(r"^\d\.\s", t2):
                a = t2.split(":", 1)
                if len(a) == 2 and len(a[0]) < 40: esc = f"<strong>{e(a[0])}:</strong> {e(a[1].strip())}"
            out.append(f"<p>{esc}</p>")
    flush()
    return "\n".join(out)

NEWS = [{"slug": "nbg-awards-2026", "title": "Brookers wins Most Engaged Partner at the 2026 NBG Awards", "cat": "News", "img": "/img/award.webp", "date": "November 2026",
         "body": "<p class=\"lead\">What a night for Brookers! We brought home a win from the 2026 National Buying Group Awards, named <strong>Most Engaged Partner</strong>.</p><p>It's a brilliant moment for our team and a chance to celebrate the relationships we've built with our suppliers — fitting, in the year we mark 150 years of trading in Hitchin.</p><p>Thank you to everyone at Brookers for the work you put in every day, to our suppliers for backing us, and to NBG for a fantastic evening. Congratulations to all the other winners!</p>"}]
for slug, (title, cat, old, imgk) in NEWS_EXTRA.items():
    NEWS.append({"slug": slug, "title": title, "cat": cat, "img": f"/img/blog/{imgk}.webp", "old": old, "body": render_blocks(BLOG[old]["blocks"], title)})

def news_card(n):
    return f'''<a class="ncard" href="/news/{n["slug"]}/"><span class="ncard__img"><img src="{n["img"]}" alt="" loading="lazy"></span><span class="ncard__body"><span class="pill pill--soft">{e(n["cat"])}</span><strong>{e(n["title"])}</strong><span class="link">Read more {ic("arrow","i i--s")}</span></span></a>'''

def news_index():
    cats = sorted({n["cat"] for n in NEWS})
    filt = '<button type="button" class="fbtn is-on" data-filter="*">All</button>' + "".join(f'<button type="button" class="fbtn" data-filter="{e(c)}">{e(c)}</button>' for c in cats)
    cards = "".join(f'<div data-cat="{e(n["cat"])}">{news_card(n)}</div>' for n in NEWS)
    body = f'''
<section class="phead phead--plain"><div class="wrap">
  {crumbs([("News & Guides", None)])}
  <h1>News &amp; product guides</h1>
  <p class="phead__lede">What's new at Brookers, plus straight-talking guides to the products our team rates.</p>
  <div class="filters" role="group" aria-label="Filter articles">{filt}</div>
</div></section>
<section class="sec sec--paper sec--top0"><div class="wrap"><div class="ngrid ngrid--all" data-filter-grid>{cards}</div></div></section>'''
    page("/news/", "News & Product Guides", "News from Brookers in Hitchin and product guides on paint, woodcare, fencing, paving, sleepers and tools.", body)

def news_page(n):
    idx = NEWS.index(n)
    more = [NEWS[(idx + k) % len(NEWS)] for k in (1, 2, 3)]
    date = f'<span>{e(n["date"])}</span>' if n.get("date") else ""
    body = f'''
<article class="art">
  <header class="art__head"><div class="wrap wrap--narrow">
    {crumbs([("News & Guides", "/news/"), (n["cat"], None)])}
    <p class="art__meta"><span class="pill pill--soft">{e(n["cat"])}</span>{date}</p>
    <h1>{e(n["title"])}</h1>
  </div></header>
  <div class="wrap wrap--narrow"><figure class="art__img"><img src="{n["img"]}" alt=""></figure>
  <div class="prose">{n["body"]}</div>
  <aside class="art__cta"><div><strong>Want advice or to check stock?</strong><span>Our team is happy to help in store or on the phone.</span></div><a class="btn btn--brass" href="{tel(MAIN_PHONE)}">{ic("phone")} {MAIN_PHONE}</a></aside>
  </div>
</article>
<section class="sec sec--paper"><div class="wrap"><div class="sec__head sec__head--row"><h2 class="h3">More from Brookers</h2><a class="link" href="/news/">All articles {ic("arrow","i i--s")}</a></div><div class="ngrid ngrid--3">{"".join(news_card(m) for m in more)}</div></div></section>'''
    page(f'/news/{n["slug"]}/', n["title"], re.sub("<[^>]+>", "", n["body"])[:155].strip(), body, og_img=n["img"])

def notfound():
    body = f'''<section class="nf"><div class="wrap"><p class="eyebrow">{ROOF} Error 404</p><h1>We can't find that page</h1><p class="phead__lede">It may have moved when we updated our website. Try one of these instead:</p>
<div class="hero__btns"><a class="btn btn--brass" href="/">Home {ic("arrow")}</a><a class="btn btn--ghost" href="/departments/">Departments</a><a class="btn btn--ghost" href="/branches/">Branches &amp; hours</a></div></div></section>'''
    page("/404", "Page not found", "Page not found.", body)

def redirects():
    lines = [
        "/contact-us /contact/ 301", "/cash-accouts /trade/ 301", "/cash-accounts /trade/ 301", "/history-of-brookers /our-story/ 301",
        "/job-vacancies /careers/ 301", "/blog /news/ 301", "/bilton-road-hitchin /branches/bilton-road/ 301",
        "/bucklersbury-hitchin /branches/bucklersbury/ 301", "/gunnels-wood-road-stevenage /branches/stevenage/ 301",
    ] + [f'/{d["old"]} /departments/{d["slug"]}/ 301' for d in DEPTS] + [f'/blog/{n["old"]} /news/{n["slug"]}/ 301' for n in NEWS if n.get("old")]
    (PUB / "_redirects").write_text("\n".join(lines) + "\n")
    (PUB / "robots.txt").write_text("# Concept preview — not for indexing\nUser-agent: *\nDisallow: /\n")

if __name__ == "__main__":
    home(); departments_index(); [dept_page(d) for d in DEPTS]
    branches_index(); branch_page("bilton-road"); branch_page("bucklersbury"); stevenage()
    trade(); our_story(); careers(); contact(); news_index(); [news_page(n) for n in NEWS]; notfound(); redirects()
    print("built", sum(1 for _ in PUB.rglob("*.html")), "pages")
