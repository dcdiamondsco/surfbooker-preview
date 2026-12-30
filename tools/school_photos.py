"""Put a beach photo behind every surf school card (David, 29 Dec 2026).

data/school-photos.json names one photo per school, used on every page: the school's own, or
a spare photo of a beach where it teaches ("spare": "beach/number", data/spare-photos.json).
Never the beach's main photo: that is the page header, and photos must not repeat.
A school's hire cards use the same photo. The look is in site-navigation.css.

Each tile shows only the business name, at the bottom of the photo (David, 29 Dec 2026).
Surf schools, hire and shops with no page of their own get the same tile, not a plain
text row; data/business-photos.json says which photo when it is not the page's beach.
No address or details under the tile either (David, 29 Dec 2026).
"""
import json, re
from html import escape, unescape
from pathlib import Path
from destination_photos import aliases, file, photos as beaches, srcset
from repeat_photos import spares

schools = json.loads((Path(__file__).resolve().parents[1] / 'data/school-photos.json').read_text())
del schools['_note']
card_open = re.compile(r'<(a|article|div)\b[^>]*\bclass="(?:listing-card|provider-card)\b[^"]*"[^>]*>')
school_link = re.compile(r'\bhref="/(surf-schools|surf-hire/providers)/([a-z0-9-]+)/"')
heading = re.compile(r'<(h[2-4])\b[^>]*>(.*?)</\1>', re.S)
businesses = json.loads((Path(__file__).resolve().parents[1] / 'data/business-photos.json').read_text())
del businesses['_note']
row = re.compile(
    r'<div class="dg-row">\s*<div><h3>(?P<name>(?:(?!</h3>).)*)</h3><span class="dg-row-type">(?P<type>[^<]*)</span></div>\s*'
    r'(?:<span></span>\s*)?(?:<p>(?:(?!</p>).)*</p>\s*)?</div>'
    r'|<div class="dg-row business-row"><div class="business-tile has-school-photo"><img\b[^>]*><div class="school-card-copy"><h3>(?P<name2>(?:(?!</h3>).)*)</h3></div></div>'
    r'(?:<p>(?:(?!</p>).)*</p>)?</div>', re.S)
surf_type = re.compile(r'^(?!caf|coffee).*(?:surf|hire|watersport|paddleboard|beach shop)', re.I)
page_beach = re.compile(r'(?:guides|surf-lessons|surf-hire|surf-shops/[a-z-]+)/([a-z-]+)/index\.html$')

def photo_tag(slug):
    entry = schools.get(slug) or ({'spare': slug} if '/' in slug else {'beach': slug})
    if 'spare' in entry:
        place, number = entry['spare'].split('/')
        photo = next(s for s in spares[place] if s['image'].endswith(f'/{place}-{number}'))
    else:
        photo = beaches[entry['beach']] if 'beach' in entry else entry
    width, height = photo['sizes'][-1]
    if 'file' in photo:
        source = f'src="{photo["file"]}"'
    else:
        source = f'src="{file(photo, 800)}" srcset="{srcset(photo)}" sizes="(max-width: 700px) 100vw, 600px"'
    position = f' style="object-position:{photo["position"]}"' if photo.get('position') else ''
    return (f'<img class="school-card-photo" {source} width="{width}" height="{height}" '
            f'alt="{escape(photo["alt"])}" loading="lazy" decoding="async"{position}>')

def card_end(text, start, tag):
    depth = 0
    for match in re.compile(rf'<(/?){tag}\b[^>]*>').finditer(text, start):
        depth += -1 if match[1] else 1
        if not depth: return match.end()
    raise ValueError(('unclosed card', text[start:start + 120]))

def add_school_photos(text):
    """Safe to run twice: a finished page is unchanged."""
    out, done = [], 0
    for match in card_open.finditer(text):
        if match.start() < done: continue
        end = card_end(text, match.start(), match[1])
        link = school_link.search(text, match.start(), end)
        if not link: continue
        if link[2] not in schools:
            # Hire-only businesses are not surf schools.
            if link[1] == 'surf-hire/providers': continue
            raise ValueError(('no photo for surf school', link[2]))
        title = heading.search(text, match.start(), end)
        if not title: raise ValueError(('surf school card without a name', link[2]))
        name = title[2].strip().replace('Hire Surf Hire', 'Hire')
        kind = re.search(r'class="([a-z]+-card)', match[0])[1]
        out += [text[done:match.start()],
                f'<a class="{kind} has-school-photo" href="/{link[1]}/{link[2]}/">{photo_tag(link[2])}'
                f'<div class="school-card-copy"><{title[1]}>{name}</{title[1]}></div></a>']
        done = end
    return ''.join(out) + text[done:]

def add_business_photos(route, text):
    """Safe to run twice: a finished page is unchanged."""
    place = page_beach.search(route)
    place = place and aliases.get(place[1], place[1])
    def tile(match):
        name = match['name'] or match['name2']
        if match['type'] and not surf_type.search(unescape(match['type'])): return match[0]
        photo = businesses.get(unescape(name), place)
        if not photo or (photo not in schools and photo not in beaches and '/' not in photo): raise ValueError(('no photo for business', route, name))
        return (f'<div class="dg-row business-row"><div class="business-tile has-school-photo">{photo_tag(photo)}'
                f'<div class="school-card-copy"><h3>{name}</h3></div></div></div>')
    text = row.sub(tile, text)
    return re.sub(r'<div class="dg-rows">(?=\s*<div class="dg-row business-row">)', '<div class="dg-rows business-tiles">', text)
