# Surfbooker SEO audit — 13 December 2026
Base preview commit: 8d8360d16cef54cf13ea058cac13c71354036092. Inventory: 1326 HTML files, not necessarily unique indexable pages. Candidate URLs are inferred from paths, not confirmed live. Preview intentionally blocks indexing; keep that intact. Do not deploy to Netlify or change production robots settings from this branch.
## Search Console baseline (13 Nov–10 Dec)
- Teatro Lounge: 1,881 impressions, 1 click, position 7.61; 353 impressions from three explicit menu query variants (zero clicks). Added direct official editorial menu resource and aligned metadata; official source https://thelounges.co.uk/teatro/menus.
- Haven Primrose Valley: 1,548 impressions, 1 click, position 43.02; more useful snippet, ranking/content work still needed.
- Coast & Country Cottages: 186 impressions, zero clicks, position 34.91; fixed incomplete snippet and misleading Bantham link label.
- Bayview Farm Holiday Cottages query: 35 impressions, zero clicks, position 18.51; fixed truncated snippet.
- Cabana Westward Ho query: 30 impressions, 3 clicks, position 7.3; fixed incomplete metadata; category page's single impression does not justify consolidation.
- Bantham surf query: 19 impressions, zero clicks, position 10.89 on old /guides/surfing-bantham/ URL. Preview has HTML redirect to /guides/bantham/; verify live HTTP redirect, canonical, sitemap and query performance before changing URL.
## Verification
Five HTML edits: title, robots and canonical retained, three description tags checked, JSON-LD parses. Browser rendering, HTTP status, production redirects, external links beyond the official menu source, forms and performance not tested. No claim of production deployment.
## Repository mapping
surfbooker/surfbooker appears to be older North Devon project (23 sitemap entries). dcdiamondsco/surfbooker-preview matches newer site and includes target pages. dcdiamondsco/surfbooker returned LADFOX content; do not modify it. Production build source not yet verified. Preview has robots Disallow / and noindex,nofollow; no sitemap expected there. Verify separate production settings.
## Next actions
Run full local audit script on preview and production source once identified. Review broken paths, redirect aliases, orphan pages, title/description clusters, malformed descriptions and links; fix root generation template instead of repeating hand edits. Review each guide and listing for verified facts, local links, accessible navigation and original imagery. Audit consent, forms, structured data and performance. Prioritise search demand and complete destination clusters. Compare production GSC data 28 days after release. Follow Google guidance https://developers.google.com/search/docs/fundamentals/ai-optimization-guide; do not promise AI rankings or invent facts.
