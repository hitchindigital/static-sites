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
`POST /api/contact` in `src/index.js` emails enquiries to `ENQUIRY_TO` (hello@hitchin.digital) as a branded HTML email
(`src/email.js`, brand colours at the top of `src/index.js`) with a plain-text copy.
- Preferred: Postmark, from `SENDER` (website@hitchin.digital). Needs the `POSTMARK_TOKEN` secret, set in
  Cloudflare under Workers > hitchin-digital > Settings > Variables and Secrets (never committed here), and
  hitchin.digital verified as a domain in Postmark.
- Fallback (no token, or Postmark refuses): Cloudflare Email Routing from website@hitchin.ai to hello@hitchin.group
  (the only address verified for that route).

## Going live on hitchin.digital
Remove the Carrd DNS records for `hitchin.digital` and `www`, then add both as `custom_domain` routes in `wrangler.jsonc`.
The home page script redirects old Carrd links (`/#seo`, `/#contact`, `/#thedcc` ...) to the new pages.

Stock photos: Unsplash (free licence). Client screenshots: taken from each live site.
