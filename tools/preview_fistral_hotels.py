"""Put the two Philema hotels, with photos, on the Fistral pages of the PREVIEW site (David, 29 Dec 2026).

Both hotels are held out of the release build, so this runs on a checkout of preview
`main` after a refresh:  python3 tools/preview_fistral_hotels.py <path to main checkout>
Safe to run twice.
"""
import re, sys
from pathlib import Path

root = Path(sys.argv[1])
hotels = [
    ('fistral-beach-hotel-and-spa', 'Fistral Beach Hotel &amp; Spa', 'Adults-only beachfront hotel and spa',
     'An adults-only hotel a 2-minute walk from Fistral Beach.',
     'Fistral Beach Hotel and Spa on the hill above Fistral Beach, with surfers in the water'),
    ('the-esplanade-hotel', 'The Esplanade Hotel', 'Family hotel overlooking Fistral',
     'A family hotel looking straight over Fistral Beach.',
     'The Esplanade Hotel in Newquay, a white three-storey building with a wooden Esplanade sign at the front'),
]
def photo(slug, alt):
    return f'<img src="/img/stay-cards/{slug}.webp" width="960" height="640" alt="{alt}" loading="lazy" decoding="async">'
def link(slug): return f'href="/accommodation/stays/{slug}/"'

plain = ''.join(f'<a class="nearby-card has-guide-photo" {link(s)}><h3>{n}</h3>{photo(s, a)}</a>' for s, n, _, _, a in hotels)
listing = ''.join(f'<a class="listing-card has-guide-photo" {link(s)}><div class="lc-body"><span class="badge listed">Listed on Surfbooker</span><span class="lc-meta">{k}</span><h3>{n}</h3><p>{d}</p><span class="lc-action">View accommodation</span></div>{photo(s, a)}</a>' for s, n, k, d, a in hotels)
stay = ''.join(f'<a class="property-card" {link(s)}><div class="property-card-image">{photo(s, a)}</div><div class="property-card-copy"><h3>{n}</h3><span class="property-card-type">{k}</span></div></a>' for s, n, k, _, a in hotels)
heading = 'Hotels at Fistral Beach'
section = f'<section class="section" id="fistral-hotels" aria-labelledby="fistral-hotels-title">\n  <div class="shell">\n    <div class="section-head"><h2 id="fistral-hotels-title">{heading}</h2></div>\n    <div class="nearby-grid">{plain}</div>\n  </div>\n</section>\n\n'
school = f'<section class="details-section" id="fistral-hotels"><div class="shell"><div class="section-heading"><h2>{heading}</h2></div><div class="nearby-grid">{plain}</div></div></section>\n'
provider = f'<section class="simple-card simple-copy" id="fistral-hotels"><h2>{heading}</h2><div class="nearby-grid">{plain}</div></section>\n    '
faqs = '<section class="section" id="faqs"'
# page: (text to find, new text, insert before or after it)
pages = {
    'guides/fistral': ('On Surfbooker</h3><div class="listing-grid">', listing, 'after'),
    'surf-lessons/fistral': (faqs, section, 'before'),
    'surf-hire/fistral': (faqs, section, 'before'),
    'surf-shops/cornwall/fistral-beach': (faqs, section, 'before'),
    'accommodation/fistral-beach': ('Places to stay in Fistral Beach</h2></div><div class="property-card-grid">', stay, 'after'),
    'surf-schools/fistral-beach-surf-school': ('<section class="availability-section"', school, 'before'),
    'surf-hire/providers/fistral-beach-surf-school': ('<section class="simple-card simple-copy hire-enquiry-section"', provider, 'before'),
}
for page, (find, new, where) in pages.items():
    path = root / page / 'index.html'
    text = path.read_text()
    if all(link(h[0]) in text for h in hotels): continue
    if text.count(find) != 1: raise SystemExit(f'{page}: place to insert not found')
    path.write_text(text.replace(find, find + new if where == 'after' else new + find))
    print('added', page)
