# Technical audit — 13 December 2026

Preview tree: `dcdiamondsco/surfbooker-preview`, branch `seo-master-audit-2026-12-13`, starting commit `cd705a908c11866174c7b0ba5c5e7c45c61bc92e`.

This is a static file audit. It is not a browser test. HTTP checks below are `curl` against the live origin only, and only for the URLs named.

Command, from the preview checkout, preview mode (no `--production`):

```
python3 tools/audit_site.py . --output /tmp/surfbooker-audit.csv
```

`tools/audit_site.py` does not modify site files. The checker now also records duplicate `id` attributes, `srcset` and icon/preload URLs, whether a meta-refresh target file exists, `<div>` open/close balance outside scripts, styles and comments, missing `</html>`, `</head>` or `</body>`, the text of `robots.txt`, and local `url()` references in CSS. JSON-LD is still a `json.loads` syntax check, not a schema.org validity check.

## Counts

1,326 HTML files. `robots.txt` stayed `User-agent: *` / `Disallow: /`. CSS `url()` missing: 0 before and after.

| Check | Before | After |
| --- | ---: | ---: |
| Pages with any review flag | 293 | 252 |
| Possibly truncated meta descriptions | 153 | 153 |
| HTML meta-refresh stubs (targets all exist) | 97 | 97 |
| Unclosed `<div>` (every surf school profile, off by 1) | 37 | 0 |
| Broken internal links (`href="undefined"`) | 3 | 0 |
| Pages with no static inbound link | 2 | 2 |
| Missing local JS/CSS/image | 1 | 0 |
| Preview page missing `noindex` | 1 | 0 |
| Redirect target missing | 0 | 0 |
| Duplicate `id` | 0 | 0 |
| Invalid JSON-LD (`json.loads` failed) | 0 | 0 |
| Missing document close tags | 0 | 0 |
| Duplicate titles, duplicate descriptions, H1 count not 1, missing canonical, canonical path mismatch, missing `lang`, missing image `alt` | 0 | 0 |

The first run of the checker, before the extra columns, reported 257 flagged pages. That total did not include the 37 unclosed divs. Flag hits after the extra checks were 294 across 293 pages, because `surf-schools/westcountry-surf-school/index.html` had both a truncated description and an unclosed div. After the fixes the remaining 252 pages are exactly the 153 truncated descriptions, the 97 refresh stubs, and the 2 unlinked hubs. Westcountry's truncated description is still in the 153.

## Fixes applied in this preview tree

Editorial sentences, design rules, prices, `CNAME`, and `robots.txt` were not changed.

- 37 `surf-schools/*/index.html` pages were each missing the close for `div.shell` around the enquiry form. `section.availability-section` opened `div.shell` and `div.availability-grid`, and only one `</div>` came before `</section>`. One `</div>` was added after `</form>`. The same hole is in production `scripts/build-site.mjs` (the availability section template). `build-site.mjs` is not in the Netlify command, so a deploy does not regenerate these files, but the next manual school build will put the hole back unless that template is patched.
- `href="undefined"` on Little Haven, in `surf-hire/broad-haven/`, `surf-lessons/broad-haven/`, and `surf-shops/wales/broad-haven/`, is now plain text. There is no Little Haven guide, lesson, hire, or shop URL. The Broad Haven guide already shows Little Haven as a card without a link.
- Ten beach labels pointed at hand-built brand shops. Nearby "Broad Haven" and the Broad Haven "Surf shops" cards now go to `/surf-shops/wales/broad-haven/`. Nearby "Freshwater West" and the Freshwater West "Surf shops" cards now go to `/surf-shops/wales/freshwater-west/`. The surf-shops index cards for New Dawn Organics and Six Foot and Clean were left on the brand URLs. Those ten links were not 404s; the audit's unresolved-link count does not include them. They are URL-consistency fixes. `build-location-pages.mjs` will recreate them until the sibling-path bug below is patched.
- `guides/westward-ho/index.html` had `index,follow`. It is now `noindex, nofollow`, matching every other preview guide. This robots change is preview-only. Live `https://surfbooker.com/guides/westwardho!/` is `index,follow` with canonical `https://surfbooker.com/guides/westwardho!/`. Do not copy this preview robots tag to production.
- `food-and-drink/index.html` referenced `/scripts/review-new-badges.js`, which was absent. The file was copied from production `scripts/review-new-badges.js` at `76b9649d` (796 bytes, no secrets). It only removes `.review-new-badge` after 28 days.

## Checked and left unchanged

- `/accommodation/stays/the-headland-hotel-and-spa/` exists in this tree and returns HTTP 200 on the live site. It is in the live sitemap, and so is `/accommodation/stays/the-headland-hotel/`. Newquay, Fistral, Watergate Bay, and Mawgan Porth cards that use the `-and-spa` slug are not 404s. The page's own title and breadcrumb say Mawgan Porth, while the body describes the Fistral headland hotel and production `data/stay-addresses.json` has `Headland Rd, Newquay TR7 1EW` for that slug. Merging the two slugs would change a live listing. Not done.
- Trevaunance Cove nearby links to `/surf-lessons/st-agnes/` match production `_redirects` and the location-page alias. Left as they are.
- `accommodation/dog-friendly/` and `accommodation/spa-hotels/` have `noindex` and no static inbound link. No new navigation was added.
- 153 meta descriptions still end on a dangling word (`and.`, `with.`, `the.`, and the same pattern). The cutter is `withStayResearch` in `scripts/build-accommodation.mjs`: it slices the overview to 155 characters and adds a full stop. Hand-editing the HTML would be overwritten on the next accommodation build, and it would change editorial copy. Left for the generator patch.
- 97 preview guides use a meta refresh plus `noindex` and a canonical on the destination. Every refresh target file exists. These stubs are not production's `_redirects`. See the reconciliation note. They were not converted into production redirects.
- Quiksilver Surf School only received the same missing `</div>` as the other school profiles. No photo was marked cleared. Subscription prices were not edited.

## Live origin, 13 December 2026

Fetched with `curl` from this environment. `server: Netlify`. No response header carried a git commit SHA. `x-nf-request-id` is a request id.

| URL | Result |
| --- | --- |
| `https://surfbooker.com/robots.txt` | 200. `Allow: /`, `Disallow: /scripts/`, `/data/`, `/docs/`, sitemap line. Matches production source `robots.txt`. It is not the preview `Disallow: /`. |
| `https://surfbooker.com/sitemap.xml` | 200. 1,165 `<loc>` values. Every `<lastmod>` is `2026-12-10`. That date is whatever clock `scripts/build-sitemap.mjs` had at build time, not a commit id. |
| `https://surfbooker.com/guides/surfing-bantham/` | 200. Title `Bantham Surfing: Conditions, Lessons & Hire`. Robots `index,follow,...`. Canonical `https://surfbooker.com/guides/surfing-bantham/`. |
| `https://surfbooker.com/guides/bantham/` | 200, same etag as the surfing-bantham URL, same canonical `.../guides/surfing-bantham/`. |
| `https://surfbooker.com/guides/Bantham/` | 301 to `/guides/bantham/`. |
| `https://surfbooker.com/guides/westwardho!/` | 200. Robots `index,follow,...`. Canonical `https://surfbooker.com/guides/westwardho!/`. |
| `https://surfbooker.com/surf-lessons/fistral-beach/` | 301 to `/surf-lessons/fistral/`. |
| `https://surfbooker.com/surf-lessons/fistral/` | 200. Canonical `https://surfbooker.com/surf-lessons/fistral/`. Robots `index,follow,max-image-preview:large`. |
| `https://surfbooker.com/surf-hire/fistral-beach/` | 301 to `/surf-hire/fistral/`. |
| `https://surfbooker.com/surf-shops/new-dawn-organics/` | 404. |
| `https://surfbooker.com/surf-shops/six-foot-and-clean/` | 404. |
| `https://surfbooker.com/accommodation/stays/the-headland-hotel-and-spa/` | 200, and the URL is in the sitemap. |

Sitemap contains `https://surfbooker.com/guides/surfing-bantham/` and `https://surfbooker.com/guides/westwardho!/`. It does not contain the brand-shop URLs. It does contain both Headland slugs and `.../fistral-beach-hotel-and-spa-2/`, which also exists in the inspected production tree.

The deployed commit SHA was not exposed and was not proved by hashing live HTML against `76b9649d`. Sample redirects behave like that tree's `_redirects`, and the brand shops 404, which fits those pages being absent from that commit. That is consistent, not an identity check.
