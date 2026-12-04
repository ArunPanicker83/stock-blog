# investpulse.uk — Daily Stock Market Blog

Static website served by GitHub Pages at https://investpulse.uk

- `index.html` — the blog (built from the Claude artifact page with `tools/build_web.py`)
- `impressum.html`, `datenschutz.html` — legal pages
- `assets/company-info.js` — tap-a-company-name info bubbles; facts in `assets/companies.json` (added to by the news task), prices in `assets/company-prices.json` (written by `tools/seo_pages.py`)
- `fonts/`, `logos/`, `favicon.svg` — self-hosted assets (no Google requests)
- `CNAME` — custom domain for GitHub Pages; keep this file

Aggregated analyst ratings for information only — not investment advice.
