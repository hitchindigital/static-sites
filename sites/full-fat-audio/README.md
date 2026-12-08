# Full Fat Audio (fullfataudio.com rebuild)

Pro-audio amplifier manufacturer in Halls Green, Hitchin. Pitch/preview site: https://ffa.hitchin.build

- `build/build.py` generates every page in `public/` from `build/content.json` (all content scraped from the legacy site: products, specs, news, dealers, downloads) plus the page copy and range data in the script. Run `python3 build/build.py` from this folder after editing.
- `build/images.py` one-off image pipeline (legacy photos + Instagram picks in `build/insta/`) → WebP in `public/img/`.
- `public/css/site.css`, `public/js/site.js` – hand-written, no frameworks. Font: Archivo variable (width + weight axes), self-hosted.
- Logo: `public/img/logo.svg` is the original dot-matrix "ffa" tab rebuilt as vector from the old PNG (brand magenta `#AD1C88`).
- `public/files/` – datasheets, manual and press PDFs (same file names as the old `/ffa/files/` paths; `_redirects` maps old URLs).
- G1 AllControl installers (.msi/.zip/.iso, up to 50 MB) still link to the old host – move them to R2 before the old server is switched off.
- `src/index.js` – Worker: `/api/enquiry` (contact form → email via Email Routing). Everything else is static.

## Launch checklist (moving to fullfataudio.com)
1. Put fullfataudio.com DNS on Cloudflare; add `fullfataudio.com` + `www.fullfataudio.com` custom-domain routes in `wrangler.jsonc`.
2. `SITE_URL` in `build/build.py` → `https://www.fullfataudio.com`; rebuild.
3. Remove the noindex rules from `public/_headers`.
4. Enquiry email: verify the client's address as an Email Routing destination, then update `TO` in `src/index.js` and `destination_address` in `wrangler.jsonc`.
5. Host the AllControl installers (R2) and update `LEGACY` links; add a privacy policy page.
