#!/usr/bin/env python3
"""Build a Hitchin Group brand site.

    python3 build/build.py [brand]        (default brand: digital)

Shared layout lives in build/templates (base, service page, macros) and build/assets
(CSS, JS, fonts, images). Each brand has build/brands/<brand>/ with:
  brand.json    name, colours, logo, contact details, nav, services, group
  content.json  page content (work, steps, ethos, FAQs ...)
  pages.json    page list: file, path, title, description
  pages/*.html  page templates
To make a sister brand: copy brands/digital, change brand.json (colour + logo) and the copy.
Output goes to ../public (the Worker's asset folder).
"""
import hashlib, json, shutil, sys
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined, ChainableUndefined

HERE = Path(__file__).resolve().parent
brand_key = sys.argv[1] if len(sys.argv) > 1 else "digital"
BR = HERE / "brands" / brand_key
OUT = HERE.parent / "public"

b = json.loads((BR / "brand.json").read_text())
c = json.loads((BR / "content.json").read_text())
pages = json.loads((BR / "pages.json").read_text())
work_by = {w["key"]: w for w in c.get("work", [])}
svc_by = {s["slug"]: s for s in b["services"]}

ICON = lambda d, extra='': f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{extra}>{d}</svg>'
icons = {
    "Instagram": ICON('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor"/>'),
    "X": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.8 3h3.1l-6.8 7.7L22 21h-6.2l-4.9-6.3L5.3 21H2.2l7.2-8.3L2 3h6.4l4.4 5.8L17.8 3zm-1.1 16.2h1.7L7.4 4.7H5.6l11.1 14.5z"/></svg>',
    "Facebook": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.6-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.9v3h2.6V21h3z"/></svg>',
    "LinkedIn": ICON('<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>'),
    "mail": ICON('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5 12 13l8.5-6.5"/>'),
    "phone": ICON('<path d="M5 4h3.5l1.7 4.3-2.2 1.4a11 11 0 0 0 6.3 6.3l1.4-2.2L20 15.5V19a1 1 0 0 1-1 1A16 16 0 0 1 4 5a1 1 0 0 1 1-1z"/>'),
    "pin": ICON('<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>'),
    "award": ICON('<circle cx="12" cy="9" r="6"/><path d="M8.5 13.9 7 22l5-3 5 3-1.5-8.1"/>'),
    "star": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="m12 2.8 2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4L2.8 9.5l6.4-.8L12 2.8z"/></svg>',
    "google": ICON('<path d="M20.5 12.2c0-.6 0-1.2-.2-1.7H12v3.3h4.8a4.2 4.2 0 0 1-1.8 2.7"/><path d="M15 16.5a5.6 5.6 0 0 1-8.5-3"/><path d="M6.4 10.4A5.6 5.6 0 0 1 15.6 8"/>'),
}

def schema(page):
    org = {
        "@context": "https://schema.org", "@type": "ProfessionalService",
        "@id": b["url"] + "/#business", "name": b["name"], "url": b["url"],
        "logo": b["url"] + "/assets/img/" + b.get("logo_raster", b["logo"]), "image": b["url"] + "/assets/img/share.jpg",
        "description": b["description"], "email": b["email"], "telephone": b["phone_tel"],
        "foundingDate": str(b.get("founded", "")),
        "address": {"@type": "PostalAddress", "streetAddress": b["street"], "addressLocality": b["town"],
                    "postalCode": b["postcode"], "addressCountry": "GB"},
        "geo": {"@type": "GeoCoordinates", "latitude": b["geo"][0], "longitude": b["geo"][1]},
        "areaServed": ["Hitchin", "Letchworth", "Baldock", "Hertfordshire"],
        "parentOrganization": {"@type": "Organization", "name": b["company"]["legal"], "url": b["company"]["group_url"]},
        "sameAs": [s["url"] for s in b["socials"]],
    }
    if page.get("service"):
        s = svc_by[page["service"]]
        return json.dumps({"@context": "https://schema.org", "@graph": [org, {
            "@type": "Service", "name": s["title"], "description": page["description"],
            "provider": {"@id": org["@id"]}, "areaServed": org["areaServed"], "url": b["url"] + page["path"]}]}, ensure_ascii=False)
    return json.dumps(org, ensure_ascii=False)

# Fresh output, keeping nothing stale
if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "assets").mkdir(parents=True)
for sub in ("img", "fonts"):
    shutil.copytree(HERE / "assets" / sub, OUT / "assets" / sub)
for f in ("site.css", "site.js"):
    shutil.copy(HERE / "assets" / f, OUT / "assets" / f)
# Photo treatment: every photo-*.webp (and the awards photo) gets a duotone copy in the brand colours,
# shadows -> charcoal, mid-tones -> brand colour, highlights -> cream. Originals stay for the hover-to-colour effect.
def _duotone():
    import numpy as np
    from PIL import Image, ImageOps
    rgb = lambda h: np.array([int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
    stops = [(0.0, rgb(b.get('duo_dark', '#2A2827'))), (0.55, rgb(b['colour'])), (1.0, rgb(b.get('duo_light', '#F5F4EE')))]
    img = OUT / 'assets' / 'img'
    srcs = [f for f in img.glob('photo-*.webp') if '-duo-' not in f.name] + list(img.glob('awards-*.webp'))
    for f in srcs:
        g = np.asarray(ImageOps.autocontrast(ImageOps.grayscale(Image.open(f)), cutoff=1)).astype(np.float32) / 255
        out = np.zeros(g.shape + (3,), np.float32)
        for c in range(3):
            out[..., c] = np.interp(g, [s_[0] for s_ in stops], [s_[1][c] for s_ in stops])
        name = f.name.replace('photo-', 'photo-', 1)
        stem, size = f.stem.rsplit('-', 1)
        Image.fromarray(out.clip(0, 255).astype('uint8')).save(img / f'{stem}-duo-{size}.webp', 'WEBP', quality=80, method=4)
    print('duotones:', len(srcs))
_duotone()

version = hashlib.sha1((HERE / "assets/site.css").read_bytes() + (HERE / "assets/site.js").read_bytes()).hexdigest()[:8]

env = Environment(loader=FileSystemLoader([str(BR / "pages"), str(HERE / "templates")]),
                  undefined=ChainableUndefined, autoescape=True, trim_blocks=True, lstrip_blocks=True)
for p in pages:
    ctx = dict(b=b, c=c, page=p, icons=icons, work_by=work_by, version=version, schema=schema(p),
               svc=svc_by.get(p.get("service")), photo_alt=p.get("photo_alt", ""))
    html = env.get_template(p["file"]).render(**ctx)
    out = OUT / (p.get("out") or (p["path"].strip("/") + "/index.html" if p["path"] != "/" else "index.html"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print("built", out.relative_to(OUT))

urls = "\n".join(f'  <url><loc>{b["url"]}{p["path"]}</loc><priority>{p.get("priority", "0.5")}</priority></url>'
                 for p in pages if not p.get("nosite"))
(OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {b['url']}/sitemap.xml\n")
print("done:", brand_key, "->", OUT)
