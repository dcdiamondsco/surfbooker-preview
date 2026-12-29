"""Put a beach photo behind every surf school card (David, 29 Dec 2026).

data/school-photos.json names one photo per school, used on every page: the photo
of a beach where it teaches (from data/destination-photos.json), or the school's own.
A school's hire cards use the same photo. The look is in site-navigation.css.
"""
import json, re
from html import escape
from pathlib import Path
from destination_photos import file, photos as beaches, srcset

schools = json.loads((Path(__file__).resolve().parents[1] / 'data/school-photos.json').read_text())
del schools['_note']
card_open = re.compile(r'<(a|article|div)\b[^>]*\bclass="(?:listing-card|provider-card)\b[^"]*"[^>]*>')
school_link = re.compile(r'\bhref="/(surf-schools|surf-hire/providers)/([a-z0-9-]+)/"')
old_photo = re.compile(
    r'\s*(?:<div class="(?:lc-media|listing-image-wrap)[^"]*">(?:(?!</?div\b).)*</div>'
    r'|<img\b[^>]*\bclass="(?:school-listing-image|provider-image|school-card-photo)"[^>]*>)', re.S)

copy_box = re.compile(r'\s*<div class="(?:lc-body|listing-card-body|school-listing-content|provider-body|school-card-copy)\b')

def photo_tag(slug):
    entry = schools[slug]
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
        opening = match[0]
        if 'has-school-photo' not in opening:
            opening = opening.replace('class="', 'class="has-school-photo ', 1)
            opening = re.sub(r'class="has-school-photo ([^"]*)"', r'class="\1 has-school-photo"', opening)
        body = old_photo.sub('', text[match.end():end], count=1)
        if not copy_box.match(body):
            close = f'</{match[1]}>'
            body = f'<div class="school-card-copy">{body.removesuffix(close)}</div>{close}'
        out += [text[done:match.start()], opening, photo_tag(link[2]), body]
        done = end
    return ''.join(out) + text[done:]
