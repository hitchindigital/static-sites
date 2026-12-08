# Expressions Photography (expressionsbyda.com rebuild)

Photography portfolio of Dennis Anguige FRPS. Preview: https://expressions.hitchin.build

- `build/content.json` – galleries (Travels, Jazz, Abstractions & More, in the old site's order, with captions made from the
  original filenames, a few spellings corrected) and the five journal posts, scraped from the old WordPress site.
- `build/images.py /path/to/originals` – makes `public/img/<slug>-s.webp` (640px grid) and `-l.webp` (1600px lightbox) and
  `build/images.json`. Originals are not kept in the repo.
- `build/build.py` – writes every page in `public/` (page copy lives in the script). Run `python3 build/build.py` after edits.
- `public/css/site.css`, `public/js/site.js` – hand-written, no frameworks. Fonts (DM Serif Text, Raleway, Libre Franklin – the
  old site's fonts) are self-hosted. Brand colours from the logo: charcoal `#44444c`, grey `#8c8c8c`.
- `src/index.js` – Worker: `/api/enquiry` (contact form → email via Email Routing) and 301s from old feed/category URLs.
  All page URLs match the old site (`/travels/`, `/jazz/`, `/more/`, `/journal/<slug>/`, `/about/`, `/contact/`).

## Launch checklist (moving to expressionsbyda.com)
1. Put expressionsbyda.com DNS on Cloudflare; add `expressionsbyda.com` + `www.expressionsbyda.com` custom-domain routes.
2. `SITE_URL` in `build/build.py` → `https://expressionsbyda.com`; rebuild.
3. Remove the noindex rules from `public/_headers`; `robots.txt` → allow all + sitemap.
4. Contact form: verify Dennis's address as an Email Routing destination, update `TO` in `src/index.js` and `destination_address`.
5. Ask Dennis to check the photo captions (built from filenames).
