# hitchin.ai

Hitchin AI, the Hitchin Group's AI brand. Static site served as an asset-only Cloudflare Worker.

- `public/index.html` is generated: `python3 build/build.py build/cloud-template.html`
  (it starts from the published hitchin.cloud Carrd page so the layout, buttons, links and
  snow match the other brand sites, then swaps in the AI colour, logo and content).
- Brand colour `#5CC6B8`; links at rest use the 15% tint `#DEEDE6`.
- Logo and icons are Fraunces outlines (Hitchin: wght 800, .AI: wght 430, opsz 144, SOFT 100).
