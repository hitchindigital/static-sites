# Static sites → Cloudflare Workers

Each folder in `sites/` is one website, deployed as its own Worker (static assets only, so requests are free and unlimited).

- `sites/<name>/wrangler.jsonc` – Worker name and settings (name = URL: `https://<name>.<your-subdomain>.workers.dev`)
- `sites/<name>/public/` – the website files

Pushing to `main` deploys only the sites that changed. Run the workflow by hand with "Redeploy every site" to push them all.

Secrets needed in GitHub (Settings → Secrets and variables → Actions): `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`.
