# Surfbooker master development backlog
## Operating rules
Read this file and latest branch head before each batch. Complete multiple coherent tasks within execution limits, validate, commit without force, update this backlog. Preserve concurrent work. No production writes or deploys until reconciliation and release checks pass; avoid expenditure, destructive changes and pricing changes without approval. Never copy preview noindex/robots settings to production.
Production reference: SurfbookerUK/Surfbooker, site-rebuild-2026-11-01, inspected head 76b9649d2f28f7a5057bdbb5b4b20833395d5133 (read-only, 13 Dec 2026). Development: dcdiamondsco/surfbooker-preview, seo-master-audit-2026-12-13, audit base cd705a908c11866174c7b0ba5c5e7c45c61bc92e.
## Queue
- [x] Identify production repository and configured branch.
- [x] Compare full repository inventories (3350 identical shared files, 1235 differing at initial comparison).
- [x] P0 Inventory production generators and map output ownership; inspect build order and source data. See docs/RECONCILIATION-AND-GENERATOR-MAP.md.
- [x] P0 Reconcile preview improvements against production source and generators; record conflicts and patch plan. Plan only. No production patch and no deploy.
- [ ] P0 Confirm the exact Netlify deploy commit. Live robots, sitemap, and the sample canonicals and redirects were fetched 13 Dec 2026. No commit SHA was in the response headers, and live HTML was not hashed against 76b9649d.
- [x] P0 Run technical audit: broken links, assets, redirects, duplicate IDs, indexability. See docs/TECHNICAL-AUDIT-2026-12-13.md.
- [ ] P1 Prioritise Search Console impressions, CTR and positions 4–20; research competing pages.
- [ ] P1 Improve unique metadata, headings and thin listings using supported facts.
- [ ] P1 Improve destination clusters and contextual links across all six pillars.
- [ ] P1 Audit structured data, editorial attribution and AI-search answerability.
- [ ] P2 Standardise templates, mobile layout, accessibility and navigation.
- [ ] P2 Audit performance, images and enquiry conversion journeys.
- [ ] P2 Validate build reproducibility and prevent generated changes being overwritten.
- [ ] P3 Review international expansion readiness and ongoing monitoring.
- [ ] Release: consolidated patch, browser QA, production safeguards, deployment verification and rollback plan.
## Progress
Phases 1–5: metadata, navigation, accessibility and contextual links; see existing audit documents. Phase 6: twelve category hubs already linked to guides, no edits required.

P0 technical audit, 13 Dec 2026, static checker only (not a browser test). 1,326 HTML files. Extended checker before fixes: 293 pages flagged. After fixes: 252. Cleared: 37 unclosed school-profile divs, 3 `href="undefined"` Little Haven links, 1 missing `/scripts/review-new-badges.js`, 1 preview guide (`guides/westward-ho/`) that had `index,follow` and now has `noindex, nofollow` for preview isolation only. Also retargeted 10 beach labels that pointed at the New Dawn Organics and Six Foot and Clean brand URLs; those targets existed, so they were not in the broken-link count. Left on purpose: 153 generator-truncated descriptions, 97 meta-refresh stubs whose target files all exist, and 2 hubs with no static inbound link (`accommodation/dog-friendly/`, `accommodation/spa-hotels/`). Duplicate ids 0, invalid JSON-LD 0, CSS `url()` missing 0. Headland Hotel and Spa is not a 404 in preview or on the live site. Do not copy the Westward Ho! preview noindex to production. Quiksilver photos were not marked cleared. Prices were not changed.

Live `https://surfbooker.com` on 13 Dec 2026: robots allow `/` and disallow `/scripts/`, `/data/`, `/docs/`; sitemap has 1,165 URLs, every lastmod `2026-12-10` (build clock, not a SHA); `/guides/surfing-bantham/` and `/guides/bantham/` share an etag and canonical `.../guides/surfing-bantham/`; `/guides/Bantham/` is 301 to `/guides/bantham/`; `/surf-lessons/fistral-beach/` and `/surf-hire/fistral-beach/` are 301 to the short fistral paths; brand shops 404; Westward Ho! canonical is `/guides/westwardho!/` and is index,follow. Exact deployed commit still unverified.

Generator map: `netlify.toml` runs `scripts/netlify-build.mjs` only. `build-site.mjs` is not in that command. Brand shops and Rwts need explicit skips before any production rebuild. Esplanade (`esplanadehotelnewquay.co.uk`) and Fistral Beach Hotel (`fistralbeachhotel.co.uk`) official anchors are not in `scripts/lib/approved-links.mjs`; the stripper and `verify-site.mjs` would drop or fail them. Boringdon Hall and Budock Vean are absent from both trees; there is no deny list yet. Do not mark source-only checks as browser tests.

P1 preview batch, 13 Dec 2026, static checker only (not a browser test). Same 1,326 HTML files. Before this batch: 252 pages flagged (153 possibly truncated descriptions, 97 meta-refresh stubs, 2 hubs with no static inbound link). After: 217 pages flagged (116 possibly truncated descriptions, 99 meta-refresh stubs, the same 2 hubs). Added stubs: `the-headland-hotel-and-spa` to `the-headland-hotel`, and `bedruthan-hotel-and-spa-2` to `bedruthan-hotel-and-spa`. `fistral-beach-hotel-and-spa-2` is not in this preview tree. No other `*-2` stay directory. All 589 stay canonicals are parameterless. Preview has no `_redirects` file; the 301s are in `docs/PRODUCTION-GENERATOR-PATCHES-2026-12-13.md` only. Teatro Lounge is described as the Clevedon café bar beside the Curzon, off M5 junction 20, because that is what the page says. 37 Cornwall, Devon or Newquay descriptions that had an earlier complete sentence were trimmed to that sentence. 23 in that region had no earlier complete sentence and were left for the generator patch, along with the other remaining truncated descriptions. Quiksilver photos were not marked cleared. Prices were not changed. `robots.txt` stayed `Disallow: /`. `CNAME` stayed `preview.surfbooker.com`.
