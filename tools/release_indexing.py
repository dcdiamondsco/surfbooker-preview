"""Explicit live indexing exclusions preserved during the Surfbooker release.

The listings below were served as public, noindex pages on 16 Dec 2026.
Keep them reachable and outside the XML sitemap unless separately reviewed.
Do not copy this policy into generated site assets.
"""

NOINDEX_PAGES = frozenset({
    # Where Stripe sends a business after it pays for a Featured listing.
    'list-your-business/thank-you/index.html',
    'accommodation/stays/27-the-terrace/index.html',
    'accommodation/stays/bantham-holiday-cottages/index.html',
    'accommodation/stays/beacon-country-house-hotel/index.html',
    'accommodation/stays/croyde-bay-holiday-resort/index.html',
    'accommodation/stays/croyde-holidays/index.html',
    'accommodation/stays/lynton-cottage-hotel/index.html',
    'accommodation/stays/ocean-surf-lodge/index.html',
    'accommodation/stays/saunton-sands-farm-holiday-cottages/index.html',
    'accommodation/stays/the-grosvenor-guest-house/index.html',
    'accommodation/stays/the-land-s-end-hostel-and-camping/index.html',
    'accommodation/stays/the-queens-arms-breage-rooms/index.html',
    'accommodation/stays/town-lodge-newquay/index.html',
    'accommodation/stays/trevaunance-cove-holiday-cottages/index.html',
    # Unverifiable stay listings kept reachable for a later recheck, 31 December 2026.
    'accommodation/stays/yha-scarborough/index.html',
    'accommodation/stays/atlantic-hotel/index.html',
    'accommodation/stays/glamping-at-the-paddocks/index.html',
    'accommodation/stays/finest-stays/index.html',
    'accommodation/stays/the-bay-view-inn-rooms/index.html',
})
NOINDEX_META = '<meta name="robots" content="noindex, follow">'
