"""One photo per beach, everywhere the beach itself is pictured (David, 29 Dec 2026).

data/destination-photos.json holds the photo for each beach guide. It is used for:
- the header and share image on the beach's guide, lessons, hire, stays and surf shop pages
- every index, link, homepage and map card that stands for that beach
Photos inside a page (galleries, schools, stays, facilities) are left alone, and so
are pages David wanted without a header photo.
"""
import json, re
from html import escape
from pathlib import Path

photos = json.loads((Path(__file__).resolve().parents[1] / 'data/destination-photos.json').read_text())
site = 'https://surfbooker.com'
# Pages David wants with their own header photo instead of the beach's.
page_headers = {
    # 29 Dec 2026, David: the Ho! Surf shopfront is the large photo on the Westward Ho! hire page.
    'surf-hire/westward-ho/index.html': {
        'image': '/img/ho-surf-front', 'sizes': [[1600, 900]], 'position': 'left top',
        'alt': 'Ho! Surf shopfront overlooking Westward Ho! Beach'},
}
# Folder names that differ from the beach's guide folder.
aliases = {'fistral-beach': 'fistral', 'gwithian': 'gwithian-godrevy', 'sennen': 'sennen-cove',
           'crantock-beach': 'crantock', 'summerleaze-beach': 'summerleaze', 'porthmeor-beach': 'porthmeor',
           'great-western-beach': 'great-western', 'towan-beach-newquay': 'towan-newquay',
           'thurso-beach': 'thurso', 'ballycastle-beach': 'ballycastle', 'downhill-beach': 'downhill'}
beach_route = re.compile(r'^/?(guides|surf-lessons|surf-hire|accommodation)/([a-z-]+)/(?:index\.html)?$')
# Surf shop pages sit inside their region's folder.
shop_route = re.compile(r'^/?(surf-shops)/[a-z-]+/([a-z-]+)/(?:index\.html)?$')
url_token = re.compile(r'url\(\s*(["\']?)[^)]*?\1\s*\)')
img_tag = re.compile(r'<img\b[^>]*>', re.I)
href = re.compile(r'\bhref="([^"#]+)"')
card = re.compile(
    r'<(a|article|li)\b(?=[^>]*\bclass="[^"]*\b(?:plan-card|nearby-card|location-card|hire-card|place-card|image-card|guide-card|finder-card|area-place)\b)[^>]*>.*?</\1>', re.S)

def beach(route):
    match = beach_route.match(route) or shop_route.match(route)
    slug = match and aliases.get(match[2], match[2])
    return (match[1], slug) if slug in photos else (None, None)

def width_for(photo, wanted):
    widths = [w for w, _ in photo['sizes']]
    return next((w for w in widths if w >= wanted), widths[-1])

def file(photo, wanted):
    return f"{photo['image']}-{width_for(photo, wanted)}.webp"

def srcset(photo):
    return ', '.join(f"{photo['image']}-{w}.webp {w}w" for w, _ in photo['sizes'])

def image(photo, wanted, sizes, extra):
    width = width_for(photo, wanted)
    height = dict(photo['sizes'])[width]
    return (f'<img src="{file(photo, wanted)}" srcset="{srcset(photo)}" sizes="{sizes}" width="{width}" height="{height}" '
            f'alt="{escape(photo["alt"])}" {extra}>')

def swap_card(match):
    text = match[0]
    end = text.index('>') + 1
    opening, body = text[:end], text[end:]
    link = href.search(opening) if match[1] == 'a' else href.search(body)
    section, slug = beach(link[1]) if link else (None, None)
    if not slug: return text
    # Lessons and hire link cards on other pages show the activity, not the beach.
    if section == 'surf-shops': return text
    if section in ('surf-lessons', 'surf-hire') and re.search(r'\b(?:plan|nearby)-card\b', opening): return text
    photo = photos[slug]
    if 'url(' in opening:
        return url_token.sub(lambda _: f"url('{file(photo, 800)}')", opening) + body
    def swap(img):
        sizes = re.search(r'\bsizes="([^"]*)"', img[0])
        return image(photo, 800, sizes[1] if sizes else '(max-width: 700px) 100vw, 400px', 'loading="lazy" decoding="async"')
    return opening + img_tag.sub(swap, body, count=1)

def swap_header(text, photo):
    head_end = text.index('<body')
    title_end = text.index('</h1>')
    head, header, rest = text[:head_end], text[head_end:title_end], text[title_end:]
    hero = image(photo, 1200, '100vw', 'loading="eager" decoding="async" fetchpriority="high"')
    if photo.get('position'): hero = hero[:-1] + f' style="object-position:{photo["position"]}">'
    header, count = re.subn(r'(<(?:figure class="dg-hero-media"|section class="accommodation-hero[^"]*")[^>]*>\s*)<img\b[^>]*>',
                            lambda m: m[1] + hero, header, count=1)
    if not count:
        # The first layer is the tint, which fills the header wherever it is placed.
        place = f";background-position:center,{photo['position']}" if photo.get('position') else ''
        header, count = re.subn(r'(<header class="(?:lesson|hire|photo)-hero"[^>]*?)url\([^)]*\)(?:;background-position:[^";]*)?',
                                lambda m: f"{m[1]}url('{file(photo, 1200)}'){place}", header, count=1)
    if not count:
        head, count = re.subn(r'(\.destination-hero\s*\{[^{}]*?)url\([^)]*\)(\s*[^/;{}]*?/\s*cover)?',
                              lambda m: f'{m[1]}url("{file(photo, 1200)}")' + (f' {photo.get("position", "center")} / cover' if m[2] else ''), head, count=1)
        head = re.sub(r'(\.destination-hero\s*\{[^{}]*?background-position:)[^;}]*', lambda m: m[1] + photo.get('position', 'center'), head, count=1)
    if photo.get('credit') and 'class="dg-hero-credit"' in text and count:
        credit = f'<p class="dg-hero-credit">{escape(photo["credit"], quote=False)}</p>'
        header, rest = (re.sub(r'<p class="dg-hero-credit">.*?</p>', lambda _: credit, part, flags=re.S) for part in (header, rest))
    share = file(photo, 1200)
    width = width_for(photo, 1200)
    old = re.search(r'<meta\s+property="og:image"\s+content="([^"]+)"', head)
    for key, value in (('og:image', site + share), ('twitter:image', site + share), ('og:image:alt', escape(photo['alt'])),
                       ('twitter:image:alt', escape(photo['alt'])), ('og:image:width', width), ('og:image:height', dict(photo['sizes'])[width])):
        head = re.sub(rf'(<meta\s+(?:property|name)="{key}"\s+content=")[^"]*', lambda m: m[1] + str(value), head)
    text = head + header + rest
    # Structured data names the share image too.
    if old and '/brand/' not in old[1]:
        text = re.sub(r'("image"\s*:\s*\[?\s*")' + re.escape(old[1]) + '"', lambda m: m[1] + site + share + '"', text)
    return re.sub(r'(<link rel="preload" as="image"[^>]*?imagesrcset=")[^"]*', lambda m: m[1] + srcset(photo), text, count=1)

def add_destination_photos(name, text):
    """Safe to run twice: a page already using the right photos is unchanged."""
    if name.endswith('.js'):
        return re.sub(r'("url":"([^"]+)","image":")[^"]*',
                      lambda m: m[1] + file(photos[beach(m[2])[1]], 480) if beach(m[2])[1] else m[0], text)
    text = card.sub(swap_card, text)
    slug = beach(name)[1]
    photo = page_headers.get(name) or photos.get(slug)
    return swap_header(text, photo) if photo else text
