# Production generator patches — 13 December 2026

Copy-paste guide for `SurfbookerUK/Surfbooker` branch `site-rebuild-2026-11-01` when David approves a consolidated production release. The snippets below were read from that branch at `76b9649d2f28f7a5057bdbb5b4b20833395d5133` (read-only). Nothing in `SurfbookerUK/Surfbooker` was edited, pushed, or deployed for this note.

Apply the generator fixes first, then port hand-built copy. Do not copy the preview tree over production. Preview `CNAME` (`preview.surfbooker.com`), `robots.txt` (`Disallow: /`), and page-level `noindex, nofollow` must stay out of production. Production pages that should be indexed stay `index, follow`.

`scripts/build-accommodation.mjs` deletes a duplicate stay file when the slug is in `DUPLICATE_STAYS`. It does not write `_redirects`. Add both the map and the 301 rules, or the old URL 404s.

## 1. `scripts/build-accommodation.mjs`

### 1a. `DUPLICATE_STAYS`

Current map, around the `removedStays` declaration:

```javascript
export const DUPLICATE_STAYS = {
  "great-western-hotel": "the-great-western-hotel",
  "haven-perran-sands-holiday-park": "perran-sands-holiday-park",
  "saunton-sands-hotel-source-spa-and-wellness": "saunton-sands-hotel",
  "the-porthtowan-eco-park": "mount-pleasant-eco-park",
  "golden-coast-leisure-park": "woolacombe-bay-holiday-park",
  "driftwood-spars-rooms": "the-driftwood-spars-rooms",
  "little-hill-end-pilton-moor": "little-hill-end-barn-pilton-moor"
};
```

Add the three approved duplicates. Keep `the-headland-hotel`. `fistral-beach-hotel-and-spa-2` is in the production tree and the live sitemap even though that directory is not in preview.

```javascript
export const DUPLICATE_STAYS = {
  "great-western-hotel": "the-great-western-hotel",
  "haven-perran-sands-holiday-park": "perran-sands-holiday-park",
  "saunton-sands-hotel-source-spa-and-wellness": "saunton-sands-hotel",
  "the-porthtowan-eco-park": "mount-pleasant-eco-park",
  "golden-coast-leisure-park": "woolacombe-bay-holiday-park",
  "driftwood-spars-rooms": "the-driftwood-spars-rooms",
  "little-hill-end-pilton-moor": "little-hill-end-barn-pilton-moor",
  "the-headland-hotel-and-spa": "the-headland-hotel",
  "bedruthan-hotel-and-spa-2": "bedruthan-hotel-and-spa",
  "fistral-beach-hotel-and-spa-2": "fistral-beach-hotel-and-spa"
};
```

### 1b. Philema deny list

Boringdon Hall and Budock Vean are not pages in preview or in the inspected production tree. Add this next to `DUPLICATE_STAYS`, and call it at the top of `withStayResearch`, before `STAY_LOCATIONS` and before the research JSON is read. A later import then cannot recreate either property under those slugs or under those names.

```javascript
const PHILEMA_DENY_SLUGS = new Set(["boringdon-hall", "budock-vean"]);

function isPhilemaExcluded(property) {
  const slug = String(property?.slug || "").toLowerCase();
  const name = String(property?.name || "");
  return PHILEMA_DENY_SLUGS.has(slug) || /\bboringdon hall\b/i.test(name) || /\bbudock vean\b/i.test(name);
}
```

Inside `withStayResearch`, the first lines become:

```javascript
function withStayResearch(property) {
  if (isPhilemaExcluded(property)) { removedStays.push(property); return null; }
  if (STAY_LOCATIONS[property.slug]) property = { ...property, location: STAY_LOCATIONS[property.slug] };
  if (DUPLICATE_STAYS[property.slug]) { removedStays.push({ ...property, redirectTo: DUPLICATE_STAYS[property.slug] }); return null; }
  // ...unchanged research-file logic...
```

`buildAccommodationPages` already `rmSync`s every `removedStays` slug, so a denied property's HTML is removed on the next accommodation build. Do not add Boringdon Hall or Budock Vean pages while porting the Fistral Beach Hotel or Esplanade pages.

### 1c. Stop mid-word meta descriptions

Current cutter in the `withStayResearch` return object:

```javascript
metaDescription: (r.overview || "").length > 60 ? r.overview.replace(/\s+\S*$/, "").slice(0, 155).replace(/[,;:\s]+\S*$/, "") + "." : property.metaDescription,
```

`slice(0, 155)` cuts mid-word. The following replace drops only the trailing fragment after a space or punctuation, then a full stop is added. A cut that lands on `and`, `with`, `the`, or the same class of word becomes `and.` This is why preview still has descriptions that end that way. Hand-editing the HTML does not survive the next accommodation build.

Replace that one property with a call to this function. Put the function next to `isPhilemaExcluded`.

```javascript
function trimMetaDescription(overview, fallback) {
  const text = String(overview || "").replace(/\s+/g, " ").trim();
  if (text.length <= 60) return fallback;
  const limit = 155;
  const dangling = /\b(?:and|with|including|or|the|to|for|its|a|an)$/i;
  if (text.length <= limit) return /[.!?]$/.test(text) ? text : `${text}.`;
  const sentences = text.match(/[^.!?]+[.!?]+/g) || [];
  let built = "";
  for (const sentence of sentences) {
    const next = `${built}${sentence}`.trim();
    if (next.length > limit) break;
    if (dangling.test(next.replace(/[.!?]+$/, ""))) continue;
    built = next;
  }
  if (built.length >= 80) return built;
  let cut = text.slice(0, limit + 1);
  const space = cut.lastIndexOf(" ");
  cut = (space > 60 ? cut.slice(0, space) : cut.slice(0, limit)).replace(/[,;:\s]+$/, "");
  cut = cut.replace(dangling, "").replace(/[,;:\s]+$/, "");
  if (!/[.!?]$/.test(cut)) cut += ".";
  return cut;
}
```

```javascript
metaDescription: trimMetaDescription(r.overview, property.metaDescription),
```

Prefer a whole sentence that fits in 155 characters. If no sentence fits, cut on a word boundary and do not leave a dangling conjunction. Do not invent a new sentence to fill the gap.

## 2. `scripts/build-site.mjs` — close the school-profile shell

`build-site.mjs` is not in the Netlify command. The 37 committed school profiles were closed in preview. The next manual `node scripts/build-site.mjs` run will reopen the hole unless this template changes.

Current availability block (the form template already closes the `<form>`):

```javascript
    <section class="availability-section" id="availability-request"><div class="shell"><div class="availability-grid">
      <div class="availability-copy">
        <p class="eyebrow">Surfbooker enquiry</p>
        <h2>Send an enquiry</h2>
        <p>Tell us when you&rsquo;d like to surf and we&rsquo;ll pass your enquiry to the relevant provider. The provider confirms availability, final pricing and payment directly; Surfbooker does not complete the booking. We usually reply within 48 hours.</p>
      </div>
      ${renderSchoolAvailabilityForm(school, path)}
    </div></section>
```

`</div>` closes `div.availability-grid`. `div.shell` stays open. Add the shell close:

```javascript
      ${renderSchoolAvailabilityForm(school, path)}
    </div></div></section>
```

Do not change lesson prices. Do not mark Quiksilver Surf School photos as cleared. The Quiksilver profile only needs the same extra `</div>` as the other school profiles.

## 3. Protect hand-built brand shops and stop `href="undefined"`

Hand-built pages that must survive every mutating step:

- `surf-shops/new-dawn-organics/index.html`
- `surf-shops/six-foot-and-clean/index.html`

They are not in the inspected production commit. Live URLs 404. A generator must not create, rewrite, or strip them once they are ported.

### 3a. `scripts/build-location-pages.mjs`

In `buildLocationPages`, skip those files before they can enter `pageIndex` or `targets`. `rel` from `walk()` looks like `surf-shops/new-dawn-organics/index.html`.

```javascript
const HAND_BUILT_LOCATION_PAGES = new Set([
  "surf-shops/new-dawn-organics/index.html",
  "surf-shops/six-foot-and-clean/index.html"
]);
```

Inside the `for (const rel of walk(type))` loop, after `rel` is known:

```javascript
if (HAND_BUILT_LOCATION_PAGES.has(rel)) continue;
```

Today the walk indexes a page under `d.slug` and, when two paths share a slug, keeps the shorter path:

```javascript
if (!pageIndex[type].has(d.slug) || pageIndex[type].get(d.slug).length > path.length) pageIndex[type].set(d.slug, path);
```

A brand URL is shorter than `/surf-shops/wales/broad-haven/`. If the brand page's HTML contains a guide link for that beach, the brand URL wins and nearby "Broad Haven" or "Freshwater West" labels point at the brand shop. Prefer the path whose leaf matches the destination slug.

```javascript
function preferLocationPath(current, candidate, slug) {
  if (!current) return candidate;
  const leaf = (p) => p.replace(/\/$/, "").split("/").pop();
  const score = (p) => (leaf(p) === slug ? 0 : 1) * 10000 + p.length;
  return score(candidate) < score(current) ? candidate : current;
}
```

```javascript
pageIndex[type].set(d.slug, preferLocationPath(pageIndex[type].get(d.slug), path, d.slug));
```

Little Haven has no sibling page. The nearby renderer currently does this:

```javascript
const nearby = (d.nearby || []).slice(0, 4).map((n) => {
  const nk = n.href ? n.href.match(/\/guides\/surfing-([^/]+)\//)?.[1] : null;
  const sib = nk ? pageIndex[type]?.get(nk) : null;
  return `[${n.name}](${sib || n.href})${n.distance ? ` (${n.distance.toLowerCase()})` : ""}`;
});
```

When `n.href` is missing, that emits `href="undefined"`. Print the name as text instead.

```javascript
const nearby = (d.nearby || []).slice(0, 4).map((n) => {
  const nk = n.href ? n.href.match(/\/guides\/surfing-([^/]+)\//)?.[1] : null;
  const sib = nk ? pageIndex[type]?.get(nk) : null;
  const href = sib || (typeof n.href === "string" && n.href && n.href !== "undefined" ? n.href : "");
  const dist = n.distance ? ` (${n.distance.toLowerCase()})` : "";
  return href ? `[${n.name}](${href})${dist}` : `${n.name}${dist}`;
});
```

### 3b. `scripts/apply-visitor-chrome.mjs`

At the start of the `for (const file of walkHtml(rootDir))` loop, before any rewrite:

```javascript
const HAND_BUILT_CHROME_SKIP = new Set([
  "surf-shops/new-dawn-organics/index.html",
  "surf-shops/six-foot-and-clean/index.html"
]);
```

```javascript
const rel = relative(rootDir, file).replace(/\\/g, "/");
if (HAND_BUILT_CHROME_SKIP.has(rel)) continue;
```

`relative` is already imported. This keeps the brand pages' own header, centred logo, and footer. Do not broaden the nav regex in a way that deletes `.rwts-hero-nav` or `.accommodation-hero-logo`.

### 3c. `scripts/dedupe-page-images.mjs`

`processPage` already returns early for food, hire providers, school profiles, and `guides/westwardho!/`. Add the brand shops to that guard:

```javascript
if (/^(food-drink\/|surf-hire\/providers\/|surf-schools\/|guides\/westwardho!\/|surf-shops\/new-dawn-organics\/|surf-shops\/six-foot-and-clean\/)/.test(rel)) return [];
```

### 3d. `scripts/strip-external-links.mjs`

`KEEP_PAGES` currently keeps only the image-credits page. Add the brand shops so their own external links are not stripped:

```javascript
const KEEP_PAGES = new Set([
  "image-credits/index.html",
  "surf-shops/new-dawn-organics/index.html",
  "surf-shops/six-foot-and-clean/index.html"
]);
```

## 4. `scripts/lib/approved-links.mjs`

Current file:

```javascript
export const APPROVED_LINKS = {
  "accommodation/stays/rwts-rooms-and-resto/index.html": ["newdawnorganicskinandhaircare.co.uk"]
};
```

Esplanade and Fistral Beach Hotel keep visible official anchors. `strip-external-links.mjs` removes them, and `verify-site.mjs` fails the build, unless these hosts are approved on those exact files. `isApprovedLink` already strips a leading `www.`.

```javascript
export const APPROVED_LINKS = {
  "accommodation/stays/rwts-rooms-and-resto/index.html": ["newdawnorganicskinandhaircare.co.uk"],
  "accommodation/stays/the-esplanade-hotel/index.html": ["esplanadehotelnewquay.co.uk"],
  "accommodation/stays/fistral-beach-hotel-and-spa/index.html": ["fistralbeachhotel.co.uk"]
};
```

Keep `https://esplanadehotelnewquay.co.uk/` on the Esplanade page and `https://fistralbeachhotel.co.uk/` on the Fistral Beach Hotel page. Do not drop them when porting. The Fistral surf school URL is only a hidden `provider_url` field, not a visible anchor.

## 5. `_redirects`

Preview does not contain a `_redirects` file. Do not create one in preview and then copy it to production. Add these rules to production `_redirects`, in the existing "Removed or merged stays" block, using the same `301!` shape as the rules already there:

```
/accommodation/stays/the-headland-hotel-and-spa/* /accommodation/stays/the-headland-hotel/ 301!
/accommodation/stays/the-headland-hotel-and-spa /accommodation/stays/the-headland-hotel/ 301!
/accommodation/stays/bedruthan-hotel-and-spa-2/* /accommodation/stays/bedruthan-hotel-and-spa/ 301!
/accommodation/stays/bedruthan-hotel-and-spa-2 /accommodation/stays/bedruthan-hotel-and-spa/ 301!
/accommodation/stays/fistral-beach-hotel-and-spa-2/* /accommodation/stays/fistral-beach-hotel-and-spa/ 301!
/accommodation/stays/fistral-beach-hotel-and-spa-2 /accommodation/stays/fistral-beach-hotel-and-spa/ 301!
```

`build-sitemap.mjs` omits paths that `_redirects` sends with 301 or 302. After these rules, the three source URLs drop out of the sitemap and the kept slugs stay.

Keep the existing lesson and hire rules: `/surf-lessons/fistral-beach/` and `/surf-hire/fistral-beach/` already 301 to `/surf-lessons/fistral/` and `/surf-hire/fistral/`.

## 6. Copy to port onto production canonical URLs

Do not replace a production canonical file with a preview refresh stub.

| Preview content file | Production canonical to edit | Do not overwrite production with |
| --- | --- | --- |
| `guides/bantham/index.html` | The file served at `/guides/surfing-bantham/` (200 rewrite from `guides/Bantham/`) | `guides/surfing-bantham/index.html` refresh stub |
| `guides/saunton/index.html` | The file served at `/guides/surfing-saunton-sands/` (200 rewrite from `guides/Saunton/`) | `guides/surfing-saunton-sands/index.html` refresh stub |
| `guides/freshwater-west/index.html` | Whichever production file is canonical for Freshwater West. Confirm before paste. | A preview refresh stub |
| `guides/caswell-bay/index.html` | Whichever production file is canonical for Caswell Bay. Confirm before paste. | A preview refresh stub |
| `guides/fistral/index.html` | Production Fistral guide, if its canonical is `/guides/fistral/` | `guides/surfing-fistral-beach/` if that file is only a stub in preview |
| `guides/westward-ho/index.html` | `guides/westwardho!/` with canonical `https://surfbooker.com/guides/westwardho!/` and `index, follow` | Preview `noindex` |

`seo-polish.mjs` shortens `<title>` values over 65 characters under `guides/` and `accommodation/`. The titles below are within that limit (decoded character counts).

Use these strings. They were written from facts already on the preview pages. Teatro Lounge is on Great Western Road beside the Curzon cinema, off M5 junction 20. Do not call it seafront.

| Page intent | `<title>` | `<meta name="description">` |
| --- | --- | --- |
| Headland canonical `/accommodation/stays/the-headland-hotel/` | The Headland Hotel and Spa, Fistral Beach \| Surfbooker | The Headland Hotel and Spa sits above Fistral Beach in Newquay, with sea-view rooms, suites, cottages, spa pools, RenMor and Ugly Butterfly. |
| Teatro Lounge | Teatro Lounge Clevedon: Café Bar Menu & Review \| Surfbooker | Dog-friendly all-day café bar in Clevedon, beside the Curzon cinema and minutes from M5 junction 20. First-hand review, menu notes and opening times. |
| Instow Arms | The Instow Arms, Instow: Waterfront Pub & Dining \| Surfbooker | Waterfront pub in Instow for estuary dining: a varied menu, Sunday roasts, dog-friendly tables, estuary views and our review of what to order. |
| Bantham surf guide | Bantham Surf: Waves, Tides, Lessons & Hire \| Surfbooker | Bantham surf guide for South Devon: shifting sandbanks, the Avon river mouth, tides, lessons, board hire, parking and nearby stays. Mind the currents. |
| Freshwater West guide | Surfing Freshwater West: Pembrokeshire Guide \| Surfbooker | Surfing Freshwater West in Pembrokeshire: powerful Atlantic surf, strong rips, free parking, Café Môr and dogs allowed all year. Not a casual swim. |
| Caswell Bay guide | Surfing Caswell Bay: Gower Beach Guide \| Surfbooker | Surfing Caswell Bay on the Gower, near Swansea: a sheltered lifeguarded bay, a surf school, a year-round café, showers and a summer dog ban. |
| West Wittering surf shops | West Wittering Surf Shops \| 2XS & Wittering \| Surfbooker | West Wittering surf shops: 2XS on the beach, Wittering Surf Shop in East Wittering and Shore Watersports, plus lessons, hire and the beach guide. |
| Saunton lessons directory `/surf-lessons/saunton/` | Saunton Sands Surf Lessons \| Compare Schools \| Surfbooker | Saunton Sands surf lessons in North Devon: compare surf schools, what a lesson here is like, lifeguards, parking and where to stay. Not the beach guide. |
| Saunton beach guide | Surfing Saunton Sands: Beach, Tides & Conditions \| Surfbooker | Surfing Saunton Sands guide: a three-mile dune-backed beach, tides, long walls, Braunton Burrows, parking and dog access in North Devon. Not a lesson page. |
| Surf Saunton school profile | Surf Saunton \| Lesson Prices & Formats \| Surfbooker | Surf Saunton school profile at Saunton Sands, Devon: lesson formats, duration and prices before you request availability. One school, not the full list. |
| Fistral hire `/surf-hire/fistral/` | Fistral Surf Hire \| Boards & Wetsuits, Newquay \| Surfbooker | Fistral surf hire in Newquay: rent a surfboard, bodyboard or wetsuit at the beach, with parking notes and nearby beaches. Not the lesson list. |
| Fistral lessons `/surf-lessons/fistral/` | Fistral Surf Lessons \| Compare Schools, Newquay \| Surfbooker | Fistral surf lessons in Newquay: compare surf schools, beginner sessions at the southern end, lifeguards, parking and where to stay. Not the beach guide. |
| Fistral beach guide | Surfing Fistral Beach: Conditions & Beach Guide \| Surfbooker | Surfing Fistral Beach in Newquay: waves, tides, RNLI patrol dates, parking, dogs and where to stay. Hire, lessons and surf shops are separate. |
| Fistral surf shops. Preview path is `/surf-shops/cornwall/fistral-beach/`, not `/surf-shops/cornwall/fistral/`. | Fistral Surf Shops \| Buy Kit in Newquay \| Surfbooker | Fistral surf shops in Newquay: Ann's Cottage, Sunset Surf and Slide and Glide for buying or repairing kit. Lessons and board hire are separate. |
| Scotland surf-shop hub `/surf-shops/scotland/` | Surf Shops in Scotland \| Surfbooker | Surf shops in Scotland: the regional index of local beach and town shop pages, from Thurso and Dunnet Bay to Tiree, Lewis and the east coast. |

Local Scotland shop pages use `Surf Shops at {beach} | Local Page | Surfbooker` and a description that starts `Local surf shops at {place}` and says the page is not the Scotland-wide index. H1 on the hub is `Surf Shops in Scotland`. H1 on a local page is `Surf shops at {beach}`. That split is what stops them competing for "surf shop in scotland".

Fold these verified Headland facts into the kept page only. They are already on the two preview Headland pages. Do not add Mawgan Porth or Watergate Bay as the hotel's location.

- Official name: The Headland Hotel and Spa. Location: Fistral Beach, Newquay.
- Sea-view rooms, suites, and self-catering cottages.
- Spa with indoor and outdoor pools, an edge pool, a vitality pool, children's playground and pool.
- Restaurant RenMor, Ugly Butterfly, The Deck, afternoon tea, events spaces, a beach webcam, cooked breakfast.
- Fistral Beach under 600 m, Towan Head about 500 m, about half a mile from Newquay town centre.
- Dogs accepted on request with a nightly charge. Free on-site parking is listed.

There is no `/surf-lessons/saunton-sands/` directory in preview. The lessons directory is `/surf-lessons/saunton/`. Do not create a second lessons URL.

## 7. Pre-release verification

Run this on a production working branch. Do not push until the owner asks. Do not force-push. Do not deploy from this guide.

1. Start from `site-rebuild-2026-11-01` at or after `76b9649d`. Run `git rev-parse HEAD`. The deployed SHA was not in HTTP headers on 13 December 2026.
2. Add the brand-shop skips and the Esplanade and Fistral Beach Hotel hosts before running any generator.
3. Add the `DUPLICATE_STAYS` keys, the Philema deny list, `trimMetaDescription`, the school `</div>`, and the `_redirects` rules.
4. Port hand-built files only after the skips exist: the two brand shops and their images, and Rwts if preview is ahead. Keep canonicals on `https://surfbooker.com/...`. Remove preview `noindex` at the moment of port. Do not copy a preview `<head>` wholesale.
5. Port Westward Ho! editorial changes into `guides/westwardho!/`. Keep `index, follow` and canonical `https://surfbooker.com/guides/westwardho!/`.
6. Run `node scripts/netlify-build.mjs` locally.
7. `verify-site.mjs` must pass with the new approved links present.
8. Confirm zero preview `noindex` on URLs that should stay in the sitemap. `build-sitemap.mjs` drops every `noindex` URL.
9. Diff `surf-shops/new-dawn-organics/`, `surf-shops/six-foot-and-clean/`, `accommodation/stays/rwts-rooms-and-resto/`, the Esplanade and Fistral official anchors, and `guides/westwardho!/` before any deploy.
10. Confirm Boringdon Hall and Budock Vean were not created.
11. Confirm Quiksilver photos were not marked cleared and that £99/year and £9.99/month (accommodation, and food and drink) and £49.99/year and £4.99/month (all other business types, David 27 Dec 2026) were not changed.
12. Confirm `/accommodation/stays/the-headland-hotel-and-spa/`, `/accommodation/stays/bedruthan-hotel-and-spa-2/`, and `/accommodation/stays/fistral-beach-hotel-and-spa-2/` return 301 to the kept slug, and that stay canonicals do not include `?destination=`.
13. Production `robots.txt` stays `Allow: /` with the existing `Disallow` lines for `/scripts/`, `/data/`, and `/docs/`. It must not become preview's `Disallow: /`. Production HTML must not gain `<meta name="robots" content="noindex, nofollow">` on pages that should be indexed. `CNAME` must not become `preview.surfbooker.com`.

Static file checks are not browser tests. HTTP status, Search Console, and rendered pages need their own check after a release is actually authorised.
