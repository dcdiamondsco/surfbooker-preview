"""No page shows the same photo twice (David, 29 Dec 2026).

Runs last, after every other photo step. The first place a photo appears keeps it (page
headers and galleries always do); any later link, card or business tile that would repeat it
gets another photo of the same beach from data/spare-photos.json:
- photos: spare photos of each beach, best first (files are in img/spare/)
- same:   photos that look alike but have different file names, mapped to one name
- place:  the beach (or town) each photo shows
- near:   the next beach along, used when a place has no spare photo left
Safe to run twice: a finished page is unchanged.
"""
import json, re
from html import escape, unescape
from pathlib import Path
from urllib.parse import unquote
from destination_photos import beach, photos as beaches

data = json.loads((Path(__file__).resolve().parents[1] / 'data/spare-photos.json').read_text())
spares, same, places, near = data['photos'], data['same'], data['place'], data['near']
token = re.compile(r'<img\b[^>]*>|url\(\s*(["\']?)(?P<url>/[^)"\']+)\1\s*\)|<(?P<close>/?)(?P<tag>a|article|li)\b[^>]*>')
card_box = re.compile(r'<a\b|\bclass="[^"]*(?:card|tile|listing|area-place|stay)')
background = re.compile(r'url\(\s*["\']?(/[^)"\']+)["\']?\s*\)')
src = re.compile(r'\ssrc="([^"]+)"')
href = re.compile(r'\bhref="([^"#?]+)')
hero_style = re.compile(r'(?:-|\.)hero\b[^{}]*\{[^{}]*?url\(\s*["\']?(/[^)"\']+)')

def key(path):
    """One name for a photo, whatever size, format or lookalike copy is used."""
    name = re.sub(r'(-\d{3,4})?\.\w+$', '', unquote(unescape(path)).split('?')[0].lstrip('/'))
    return same.get(name, name)

def place_of(name, link):
    if name in places: return places[name]
    stay = re.match(r'/accommodation/stays/([^/]+)/', link or '')
    if stay: return places.get(key(f'/img/stay-cards/{stay[1]}-29dec.webp')) or places.get(key(f'/img/stay-cards/{stay[1]}.webp'))
    return beach(link)[1] if link else None

def spare_tag(photo, old=None):
    sizes = re.search(r'\bsizes="([^"]*)"', old or '')
    kind = re.search(r'\bclass="([^"]*)"', old or '')
    width, height = photo['sizes'][-1]
    srcset = ', '.join(f'{photo["image"]}-{w}.webp {w}w' for w, _ in photo['sizes'])
    return (f'<img{f" class={chr(34)}{kind[1]}{chr(34)}" if kind else ""} src="{photo["image"]}-{width}.webp" srcset="{srcset}" '
            f'sizes="{sizes[1] if sizes else "(max-width: 700px) 100vw, 400px"}" width="{width}" height="{height}" '
            f'alt="{escape(photo["alt"])}" loading="lazy" decoding="async">')

def page_photos(text):
    """Every photo on the page, in order: (start, end, name, in a card or link, link target)."""
    start = text.index('<body')
    found, cards = [], []
    hero = hero_style.search(text[:start])
    # Some guides set the same header photo again on the body tag.
    if hero and '--hero-image' not in text[start:text.index('>', start)]: found.append((0, 0, key(hero[1]), False, None))
    for match in token.finditer(text, start):
        if match['tag']:
            if match['close']:
                if cards: cards.pop()
                continue
            cards.append(match)
            # Some cards carry their photo as a background on the opening tag.
            back = background.search(match[0])
            if back:
                link = href.search(match[0]) or href.search(text, match.end(), match.end() + 400)
                found.append((match.start() + back.start(), match.start() + back.end(), key(back[1]), True, link and link[1]))
            continue
        path = match['url'] or (src.search(match[0]) or [0, ''])[1]
        if not path or path.startswith('data:') or path.endswith('.svg') or '/brand/' in path or 'logo' in path.lower(): continue
        tile = 'school-card-photo' in match[0] or 'dog-photo' in match[0]
        link = None
        boxes = [box for box in cards if card_box.search(box[0])]
        if boxes:
            opening = boxes[0]
            link = href.search(opening[0]) or href.search(text, opening.end(), opening.end() + 400)
        found.append((match.start(), match.end(), key(path), bool(boxes) or tile, link and link[1]))
    return found

def repeats(text):
    names = [photo[2] for photo in page_photos(text)]
    return sorted({name for name in names if names.count(name) > 1})

def swap_repeats(name, text):
    found = page_photos(text)
    shown = {photo[2] for photo in found}
    fixed = {photo[2] for photo in found if not photo[3]}
    kept, edits = set(), []
    for start, end, photo, can_swap, link in found:
        if not can_swap: continue
        if photo not in kept and photo not in fixed:
            kept.add(photo)
            continue
        place = place_of(photo, link) or beach(name)[1]
        choices = spares.get(place, []) + spares.get(near.get(place), [])
        spare = next((s for s in choices if key(s['image'] + '.webp') not in shown), None)
        if not spare:
            raise ValueError((name, 'photo shown twice and no spare photo left in data/spare-photos.json for', place, photo, link))
        shown.add(key(spare['image'] + '.webp'))
        old = text[start:end]
        edits.append((start, end, spare_tag(spare, old) if old.startswith('<img') else f"url('{spare['image']}-{spare['sizes'][-1][0]}.webp')"))
    for start, end, new in reversed(edits):
        text = text[:start] + new + text[end:]
    return text

any_photo = re.compile(r'<img\b[^>]*>|url\([^)]*\)')

def differs_only_by_spares(page, expected):
    """The page matches what another photo step expects, apart from swapped repeats."""
    if any_photo.sub('', page) != any_photo.sub('', expected): return False
    return all(a == b or '/img/spare/' in a for a, b in zip(any_photo.findall(page), any_photo.findall(expected)))
