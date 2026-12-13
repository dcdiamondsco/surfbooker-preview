# Surfbooker master development backlog
## Operating rules
Read this file and latest branch head before each batch. Complete multiple coherent tasks within execution limits, validate, commit without force, update this backlog. Preserve concurrent work. No production writes or deploys until reconciliation and release checks pass; avoid expenditure, destructive changes and pricing changes without approval. Never copy preview noindex/robots settings to production.
Production reference: SurfbookerUK/Surfbooker, site-rebuild-2026-11-01, inspected head 76b9649d2f28f7a5057bdbb5b4b20833395d5133. Development: dcdiamondsco/surfbooker-preview, seo-master-audit-2026-12-13.
## Queue
- [x] Identify production repository and configured branch.
- [x] Compare full repository inventories (3350 identical shared files, 1235 differing at initial comparison).
- [ ] P0 Inventory production generators and map output ownership; inspect build order and source data.
- [ ] P0 Reconcile preview improvements against production source and generators; record conflicts and patch plan.
- [ ] P0 Verify published deployment commit, production robots, canonical URLs, redirects and sitemap.
- [ ] P0 Run technical audit: broken links, assets, redirects, duplicate IDs, indexability.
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
Phases 1–5: metadata, navigation, accessibility and contextual links; see existing audit documents. Phase 6: twelve category hubs already linked to guides, no edits required. Exact deployed commit not yet verified. Do not mark source-only checks as browser tests.
