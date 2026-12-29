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
    'accommodation/stays/bigbury-on-sea-holiday-cottages/index.html',
    'accommodation/stays/braunton-inn/index.html',
    'accommodation/stays/chapel-porth-farm-campsite/index.html',
    'accommodation/stays/coastguards-cottage-bantham/index.html',
    'accommodation/stays/croyde-bay-holiday-resort/index.html',
    'accommodation/stays/croyde-holidays/index.html',
    'accommodation/stays/golden-bay-holiday-village/index.html',
    'accommodation/stays/gwel-an-mor-widemouth-bay/index.html',
    'accommodation/stays/lynton-cottage-hotel/index.html',
    'accommodation/stays/morans-bed-and-breakfast-at-lower-lodge/index.html',
    'accommodation/stays/ocean-surf-lodge/index.html',
    'accommodation/stays/pentire-hotel-new-polzeath/index.html',
    'accommodation/stays/polzeath-beach-house/index.html',
    'accommodation/stays/primrose-valley-hotel/index.html',
    'accommodation/stays/ringmore-holiday-cottages/index.html',
    'accommodation/stays/sandy-acres-lodge/index.html',
    'accommodation/stays/sandy-hollow-bed-and-breakfast/index.html',
    'accommodation/stays/saunton-sands-farm-holiday-cottages/index.html',
    'accommodation/stays/sennen-rise/index.html',
    'accommodation/stays/surfside-polzeath/index.html',
    'accommodation/stays/the-atlantic-st-ives/index.html',
    'accommodation/stays/the-beach-house-widemouth-bay/index.html',
    'accommodation/stays/the-beachcomber-gwithian/index.html',
    'accommodation/stays/the-cottage-hotel-st-agnes/index.html',
    'accommodation/stays/the-garrack-hotel/index.html',
    'accommodation/stays/the-godrevy-beach-hotel/index.html',
    'accommodation/stays/the-granary/index.html',
    'accommodation/stays/the-grosvenor-guest-house/index.html',
    'accommodation/stays/the-inn-at-perranporth/index.html',
    'accommodation/stays/the-land-s-end-hostel-and-camping/index.html',
    'accommodation/stays/the-mowhay-polzeath/index.html',
    'accommodation/stays/the-nook-at-mawgan-porth/index.html',
    'accommodation/stays/the-old-forge-bantham/index.html',
    'accommodation/stays/the-old-school-house-st-agnes/index.html',
    'accommodation/stays/the-old-vicarage-perranuthnoe/index.html',
    'accommodation/stays/the-perranporth-inn-nearby/index.html',
    'accommodation/stays/the-queens-arms-breage-rooms/index.html',
    'accommodation/stays/the-sand-bar-rooms-apartments/index.html',
    'accommodation/stays/the-summer-house-perranporth/index.html',
    'accommodation/stays/the-traveller-s-rest-rooms/index.html',
    'accommodation/stays/the-weir-bistro-and-hotel/index.html',
    'accommodation/stays/the-wellington-hotel-penzance/index.html',
    'accommodation/stays/thistledoo-bed-and-breakfast/index.html',
    'accommodation/stays/town-lodge-newquay/index.html',
    'accommodation/stays/trevaunance-cove-holiday-cottages/index.html',
    'accommodation/stays/upton-towans-holiday-cottages/index.html',
    # Retired hostel notice: keep its old URL reachable, but not in search.
    'accommodation/stays/yha-port-eynon/index.html',
})
NOINDEX_META = '<meta name="robots" content="noindex, follow">'
