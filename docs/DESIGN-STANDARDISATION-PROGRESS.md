# Design standardisation progress — preview main

Updated 14 December 2026. This document tracks implementation, not a claim of final visual approval.

## Inventory

- 1,326 HTML files inspected on preview main.
- 97 are legacy guide redirect stubs without the shared stylesheet; all other 1,229 pages load `/site-navigation.css` (including a successful retry of The Whiteleaf).
- Representative templates inspected: homepage, destination guide, lesson, hire, shop, school, accommodation index and stay, food and drink.

## Implemented

- Shared editorial type tokens in `site-navigation.css`: Instrument Serif headings; Space Grotesk body, navy #0f2a33, RWTS/Esplanade measured desktop hero H1 54.4px and body 17px, section H2 capped at 33.6px; mobile H1 and H2 scaling.
- Rules target recurring hero titles, location lines, main section headings and editorial paragraphs. Card and form component typography remains controlled by its template.
- Commits: `064d00059a0c934737e2d146a5cb83c1b9545300`, `491f0ce03776ca7e5ada342ce905a5df80e85464`.

## Verification

- Measured computed desktop typography on live RWTS and served preview Esplanade (same H1 54.4px, section H2 33.6px, body 17px).
- Served preview Woolacombe lesson page after first shared commit: desktop H1 54.4px, mobile 390px H1 33.15px, no horizontal overflow. The section H2 was 48px before the second commit; the corrected 33.6px cap has not yet been visually rechecked.
- All 1,229 content pages reference the shared CSS. Source coverage is not the same as visual verification.

## Remaining

- Render desktop and mobile screenshots from every template after the latest commit; inspect local inline rules and component H3, button, paragraph, address and subtitle treatment. Sixteen pages contain inline `!important` declarations in a style block, including hand-built guides and the two hotel reference pages; inspect rather than erase them indiscriminately.
- Verify long titles, all image and content spacing, focus states, buttons, cards, forms and enquiry functionality.
- Preserve the preview noindex/robots restrictions, live URLs, and the separate production source. Do not publish the Esplanade or Fistral hotel listings or production changes without release review.

Publication readiness: **not ready**. No full-page visual or functionality audit has been completed.

## Batch: guide locations on main — 14 December 2026

Ported 106 reviewed `sb-hero-address` lines from the audit branch to preview main by inserting only the line after each existing H1; no page content was replaced. The 13 previously repeated title prefixes had already been removed on audit, so Woolacombe now reads `North Devon, England`. Commit `60398683613b893fb34b715b6bfd856de3c6cc9a`. Spot-checked Woolacombe, Broad Haven and Bantham source; preview noindex and robots remain. Served preview currently does not expose the latest main typography token, so its rendered pages cannot validate this commit yet.

# Surfbooker design standardisation progress

Updated 14 December 2026. Working branch: `seo-master-audit-2026-12-13`. Production is a separate repository and branch; no production release is authorised by this document.

## Inventory

- 1,326 HTML files in the branch tree, including the root homepage.
- Directory counts: accommodation 716 (including stays and hubs), guides 208, surf hire 124, surf lessons 114, surf shops 109, surf schools 37, food and drink 7, and eight other utility or business pages plus the homepage.
- Existing technical audit identified 97 meta-refresh redirects. They must be excluded from visual page work; the audit also identified two unlinked hubs. Individual applicable-page classification is pending, so a reliable completed/remaining count cannot yet be claimed.
- Recent commits through `6fb34789` include guide location subtitle changes and hotel gallery work; preserve them. The roughly 106 updated guides must be verified in place.

## Completed in this batch

- Corrected the common accommodation property mobile hero minimum from 310px to 250px, aligning it with RWTS. Desktop property heroes already use 340px in `accommodation.css`.
- Kept image crop customisation per property and the existing location subtitles. This shared rule affects the stay template; it is not evidence that each of the 589 stay pages has passed visual or address review.

## Verification

- Source inspection of RWTS and the shared accommodation stylesheet, including the contradictory mobile rule.
- Static tree inventory and recent commit review. No rendered screenshots, browser viewport measurements, link crawl, or enquiry submission test were performed in this batch.
- Preview `robots.txt` still reads `User-agent: * / Disallow: /`; no indexing controls, canonical URLs, or hotel files were edited.

## Remaining and blockers

- Classify every HTML route as content, redirect, duplicate, or utility; establish exact applicable and reviewed counts.
- Inspect representative rendered desktop and mobile pages for each template. Confirm that long titles and mobile enquiry controls fit a 250px hero before tightening additional template CSS.
- Audit and verify business postal addresses and page location subtitles without inventing postcodes; review the recently changed guides and eliminate duplicates.
- Standardise guide, lesson, hire, shop, school, category, food, and utility templates; add the homepage CTA only where appropriate and avoid duplicates.
- Run the existing static audit, broken asset/link checks, overflow/accessibility checks, schema/canonical checks, and actual enquiry flow tests; reconcile against the production generator and live deploy SHA.
- Fistral hotel and Esplanade hotel listings are excluded from publication. The Fistral Beach guide is distinct. Preview noindex and robots controls must remain. No production publication is ready.

## Commits

- This document and the shared accommodation CSS fix are intended to land in one branch commit. Record the resulting SHA after the ref update.

## Location subtitle cleanup — 14 December 2026

Reviewed all 1,314 category and place `index.html` files in the audit branch (335 guide/accommodation hub pages and 979 other pages). Thirteen guide hero subtitles repeated the exact H1 as their first comma-separated component; removed that component and retained the wider verified location. No business street addresses were changed. Commit: `37cce2cc59b6039e41bbb1477f326953939c0392`. Static source verification only; preview main and production were not changed by this batch.

## North Devon service category subtitles — 14 December 2026
Added geographic subtitles immediately after the single H1 on 6 service category pages: surf-lessons/croyde/index.html, surf-hire/croyde/index.html, surf-lessons/saunton/index.html, surf-hire/saunton/index.html, surf-lessons/woolacombe/index.html, surf-hire/woolacombe/index.html. Checked existing shared stylesheet, noindex, absence of redirect and duplicate subtitle, and unchanged head. Geographic locations are North Devon, England. Rendered checks remain pending; no production deployment.
