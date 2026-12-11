# hitchin.digital (new site)

Hitchin Digital's website, and the template for the other Hitchin Group brand sites.
Served by the `hitchin-digital` Cloudflare Worker; preview at https://new.hitchin.digital (noindex).

## Build
    pip install jinja2
    python3 build/build.py digital      # writes ./public

- `build/templates/` shared layout: `base.html` (header, CTA band, footer), `service.html`, `macros.html`
- `build/assets/` shared CSS/JS, self-hosted fonts (Fraunces + Figtree), images
- `build/brands/digital/` everything specific to Hitchin Digital:
  `brand.json` (colour, logo, contacts, nav, services, group), `content.json` (work, steps, ethos, FAQs),
  `pages.json` (titles/descriptions/paths) and `pages/*.html`

## Making a sister brand (e.g. Hitchin IT)
1. Copy `build/brands/digital` to `build/brands/it`.
2. In `brand.json` change name, domain, `colour` / `colour_deep` (AA text colour) / `colour_tint`, logo files, contacts, nav and services.
3. Rewrite `content.json` and the pages. The layout, components and CSS stay identical, so the brands match.
4. New site folder + `wrangler.jsonc` per brand (or build to its own `public/`).

## Form
`POST /api/contact` in `src/index.js` emails enquiries to hello@hitchin.group via Cloudflare Email Routing,
sending from website@hitchin.ai (hitchin.digital's own MX is untouched).

## Going live on hitchin.digital
Remove the Carrd DNS records for `hitchin.digital` and `www`, then add both as `custom_domain` routes in `wrangler.jsonc`.
The home page script redirects old Carrd links (`/#seo`, `/#contact`, `/#thedcc` ...) to the new pages.

Stock photos: Unsplash (free licence). Client screenshots: taken from each live site.
