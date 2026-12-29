"""Add a photo to every card that links to a beach guide, surf lessons or surf hire (David, 29 Dec 2026).

Photos and their alt text live in data/guide-card-photos.json. Where a guide has
two photos, the second is used on pages that already show the first one.
Lessons and hire links use the /surf-lessons/ or /surf-hire/ photo unless their
own page is listed.
"""
import json, re
from html import escape, unescape
from pathlib import Path
from urllib.parse import unquote

photos = json.loads(Path('data/guide-card-photos.json').read_text())
guide_card = re.compile(r'(<a class="(?:plan-card|nearby-card))(" href="(/guides/[^"#]+/|/surf-(?:lessons|hire)/(?:[^"#]+/)?)(?:#[^"]*)?"[^>]*>)((?:(?!</a>).)*)(</a>)', re.S)
img_src = re.compile(r'<img\b[^>]*?\bsrc="([^"]+)"', re.I)

def photo_key(path):
    """Name a photo the same way whichever folder, size or format it is served in."""
    stem = re.sub(r'(-\d+)?\.\w+$', '', unquote(unescape(path)).split('/')[-1])
    return re.sub(r'^lic-(?:uk-destinations|cornwall)-', '', stem.lower().replace(' ', '-'))

def add_guide_photos(name, text):
    shown = {photo_key(src) for src in img_src.findall(text)}
    def add(match):
        if '<img' in match[4]:
            return match[0]
        options = photos.get(match[3]) or photos.get(re.sub(r'^(/surf-(?:lessons|hire)/).*', r'\1', match[3]))
        if not options:
            raise ValueError((name, 'no card photo for', match[3]))
        photo = next((p for p in options if photo_key(p['source']) not in shown), options[0])
        shown.add(photo_key(photo['source']))
        widths, base = photo['widths'], photo['image']
        srcset = ', '.join(f'{base}-{w}.webp {w}w' for w in widths)
        width = widths[-1]
        img = (f'<img src="{base}-{widths[0]}.webp" srcset="{srcset}" sizes="(max-width: 700px) 100vw, 400px" '
               f'width="{width}" height="{round(width / 1.5)}" alt="{escape(photo["alt"])}" loading="lazy" decoding="async">')
        return f'{match[1]} has-guide-photo{match[2]}{match[4]}{img}{match[5]}'
    return guide_card.sub(add, text)
