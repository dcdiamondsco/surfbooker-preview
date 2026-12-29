"""Every place linked near the bottom of a page shows its photo (David, 29 Dec 2026).

- stay cards use the stay's own card photo (data/stay-card-photos.json, img/stay-cards/)
- nearby areas, beaches and "Explore accommodation in ..." links use the photo at the
  top of the page they link to, so a place looks the same everywhere
Card-sized copies are listed in data/place-card-photos.json. Runs after destination_photos.py. Safe to run twice: a finished page is unchanged.
"""
import json, re
from functools import lru_cache
from html import escape
from pathlib import Path
from destination_photos import add_destination_photos, beach, image, photos as beaches

root = Path(__file__).resolve().parents[1]
stays = json.loads((root / 'data/stay-card-photos.json').read_text())
# Card-sized copies of page header photos that only exist as one large file.
small = json.loads((root / 'data/place-card-photos.json').read_text())
guide_cards_by_folder = {route.strip('/').split('/')[-1]: options[0] for route, options in
                         json.loads((root / 'data/guide-card-photos.json').read_text()).items()}
card_sizes = '(max-width: 700px) 100vw, 400px'
lazy = 'loading="lazy" decoding="async"'
stay_card = re.compile(r'<a class="((?:listing-card|property-card))" href="(/accommodation/stays/([^/"]+)/[^"]*)"([^>]*)>((?:(?!</a>).)*)</a>', re.S)
base_link = re.compile(r'<a class="base-link" href="(/accommodation/[^"#?]+/)">((?:(?!</a>).)*)</a>', re.S)
crosslink = re.compile(r'(<aside class="sb-accommodation-crosslink)("[^>]*>\s*<span>[^<]*</span>\s*<a href="(/accommodation/[^"#?]*)">)([^<]*)(</a>)')
all_guides = re.compile(r'<a class="plan-card" href="/guides/">((?:(?!</a>|<img).)*)</a>', re.S)
shop_area = re.compile(r'<a class="coverage-card" href="(/surf-shops/[^"#?]+/)">((?:(?!</a>|<img).)*)</a>', re.S)
# "Nearby beaches" was a line of text links inside the "Make a trip of it" list.
nearby_info = re.compile(r'\s*<div class="info-card"><span class="small-label">Nearby</span><h3>Nearby beaches</h3><p>((?:(?!</p>).)*)</p></div>(\s*</div>)', re.S)
place_link = re.compile(r'<a href="(/[^"#?]+/)">([^<]+)</a>')
trip_routes = re.compile(r'(<div class="regional-trip-routes"[^>]*><p>((?:(?!</p>).)*)</p>)(</div>)', re.S)

def small_photo(src, alt):
    photo = small[src]
    return f'<img src="{photo["image"]}" width="{photo["width"]}" height="{photo["height"]}" alt="{alt}" {lazy}>'

@lru_cache(None)
def header_photo(route):
    """The photo at the top of a page, as an <img> tag for a card."""
    slug = beach(re.sub(r'^/surf-shops/.*?([^/]+)/$', r'/guides/\1/', route))[1]
    if slug:
        return image(beaches[slug], 800, card_sizes, lazy)
    name = route.strip('/') + '/index.html'
    text = add_destination_photos(name, (root / name).read_text())
    head_end = text.index('<body')
    header = text[head_end:text.index('</h1>')]
    for tag in re.findall(r'<img\b[^>]*>', header):
        src = re.search(r'\bsrc="([^"]+)"', tag)[1]
        if '/brand/' in src or 'logo' in src.lower(): continue
        srcset = re.search(r'\bsrcset="([^"]+)"', tag)
        width, height = (re.search(rf'\b{side}="(\d+)"', tag) for side in ('width', 'height'))
        alt = re.search(r'\balt="([^"]*)"', tag)[1]
        if not srcset and src in small: return small_photo(src, alt)
        sources = f' srcset="{srcset[1]}" sizes="{card_sizes}"' if srcset else ''
        size = f' width="{width[1]}" height="{height[1]}"' if width and height else ''
        return f'<img src="{src}"{sources}{size} alt="{alt}" {lazy}>'
    found = re.search(r'url\(\s*["\']?(/[^)"\']+)', header) or re.search(r'(?:-|\.)hero\s*\{[^{}]*?url\(\s*["\']?(/[^)"\']+)', text[:head_end])
    if not found and route.split('/')[-2] in guide_cards_by_folder:
        photo = guide_cards_by_folder[route.split('/')[-2]]
        width = photo['widths'][-1]
        srcset = ', '.join(f'{photo["image"]}-{w}.webp {w}w' for w in photo['widths'])
        return (f'<img src="{photo["image"]}-{photo["widths"][0]}.webp" srcset="{srcset}" sizes="{card_sizes}" '
                f'width="{width}" height="{round(width / 1.5)}" alt="{escape(photo["alt"])}" {lazy}>')
    if not found:
        raise ValueError(('no photo at the top of', route))
    # The name of the place is in the card, so a photo without its own description needs none.
    return small_photo(found[1], '') if found[1] in small else f'<img src="{found[1]}" alt="" {lazy}>'

def shop_photo_page(route):
    """Region shop pages share a few stock headers, so regions use their beach guide's photo."""
    region = f'/guides/{route.strip("/").split("/")[-1]}/'
    return region if route.count('/') == 3 and (root / region.strip('/') / 'index.html').exists() else route

def place_card(route, label):
    return f'<a class="nearby-card has-guide-photo" href="{route}"><h3>{label}</h3>{header_photo(route)}</a>'

def add_stay(match):
    kind, link, slug, attrs, body = match.groups()
    if '<img' in body: return match[0]
    if slug not in stays:
        raise ValueError(('no card photo for stay', slug))
    photo = stays[slug]
    img = (f'<img src="/img/stay-cards/{slug}.webp" width="{photo["width"]}" height="{photo["height"]}" '
           f'alt="{escape(photo["alt"])}" {lazy}>')
    return f'<a class="{kind} has-guide-photo" href="{link}"{attrs}>{body}{img}</a>'

def add_nearby(match):
    links = place_link.findall(match[1])
    if not links: return match[0]
    cards = ''.join(place_card(route, label) for route, label in links)
    return f'{match[2]}<h3 style="margin:30px 0 12px">Nearby beaches</h3><div class="nearby-grid">{cards}</div>'

def add_trip_route(match):
    cards, used = '', set()
    for route, label in place_link.findall(match[2]):
        if not route.startswith('/guides/') or route in used: continue
        used.add(route)
        label = label[0].upper() + label[1:]
        cards += place_card(route, label)
    return f'{match[1]}<div class="nearby-grid">{cards}</div>{match[3]}' if cards else match[0]

def add_place_photos(text):
    text = stay_card.sub(add_stay, text)
    text = base_link.sub(lambda m: f'<a class="base-link has-guide-photo" href="{m[1]}">{m[2]}{header_photo(m[1])}</a>', text)
    text = all_guides.sub(lambda m: f'<a class="plan-card has-guide-photo" href="/guides/">{m[1]}{header_photo("/guides/")}</a>', text)
    text = shop_area.sub(lambda m: f'<a class="coverage-card has-guide-photo" href="{m[1]}">{m[2]}{header_photo(shop_photo_page(m[1]))}</a>', text)
    text = crosslink.sub(lambda m: f'{m[1]} has-place-photo{m[2]}{m[4]}{header_photo(m[3])}{m[5]}', text)
    text = nearby_info.sub(add_nearby, text)
    return trip_routes.sub(add_trip_route, text)
