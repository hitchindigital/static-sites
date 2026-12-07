# J-Clean (j-clean.co.uk rebuild)

Carpet & upholstery cleaning company in Hitchin. Preview: https://jclean.hitchin.build

- `build/build.py` generates every page in `public/` from `build/content.json` (testimonials, gallery, news scraped from the old site) plus the page copy in the script. Run `python3 build/build.py` from this folder after editing.
- `public/css/site.css`, `public/js/site.js` – hand-written, no frameworks. Fonts (Fraunces, Figtree) are self-hosted.
- `public/img/logo.svg` – the original logo traced to vector (brand purple `#7a71b4`, charcoal `#231f20`).
- `src/index.js` – Worker: `/api/enquiry` (quote form → email via Email Routing) and 301s from every old `.php` URL.

## Launch checklist (moving to j-clean.co.uk)
1. Put j-clean.co.uk DNS on Cloudflare; add `j-clean.co.uk` + `www.j-clean.co.uk` custom-domain routes in `wrangler.jsonc`.
2. `SITE_URL` in `build/build.py` → `https://j-clean.co.uk`; rebuild.
3. Remove the noindex rules from `public/_headers`.
4. Enquiry email: verify the client's address (e.g. info@j-clean.co.uk) as an Email Routing destination, then update `TO` in `src/index.js` and `destination_address` in `wrangler.jsonc`.
5. Privacy policy text is the 2010 original – needs a GDPR/UK GDPR update before launch.
