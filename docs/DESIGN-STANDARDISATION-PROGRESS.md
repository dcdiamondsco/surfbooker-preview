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
