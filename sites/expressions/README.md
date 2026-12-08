# Expressions Photography (expressionsbyda.com rebuild)

Photography portfolio of Dennis Anguige FRPS. Preview: https://expressions.hitchin.build

- `build/content.json` – galleries (Travels, Jazz, Abstractions & More, in the old site's order, with captions made from the
  original filenames, a few spellings corrected) and the five journal posts, scraped from the old WordPress site.
- `build/curated.json` – the slimmed-down selection actually shown (46 Travels, 30 Jazz, 30 Abstractions), in display order.
  Swap slugs in or out from `content.json` and rebuild; every old-site photo is already processed in `public/img/`.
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
4. Instagram feed: connect Dennis's Instagram (professional account) to a Meta app, get a long-lived Instagram API token and
   `npx wrangler secret put IG_TOKEN`. Tokens last 60 days, so refresh before expiry (or add a scheduled refresh with KV).
   Until then the home page shows a strip of his photos linking to @expressionsbyda.
5. Macfilos articles are listed and linked on /journal/. To import them in full, get the text from Dennis and add them to
   `content.json` posts (with a canonical link to Macfilos where they stay published there).
6. Contact form: verify Dennis's address as an Email Routing destination, update `TO` in `src/index.js` and `destination_address`.
7. Ask Dennis to check the photo captions (built from filenames).
