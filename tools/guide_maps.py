"""Put the small beach map on guides. Safe to run again: python3 tools/guide_maps.py [site folder]

Add a beach guide to BEACHES (its name and how many km around it to show), or an area guide to AREAS.
Beach positions come from surf-destinations.js, so a new beach must be in there first."""
import hashlib, re, sys
from pathlib import Path

BEACHES = {
    'croyde': ('Croyde', 10), 'westward-ho': ('Westward Ho!', 16), 'woolacombe': ('Woolacombe', 10),
    'saunton': ('Saunton', 10), 'perranporth': ('Perranporth', 10), 'fistral': ('Fistral', 6),
    'towan-newquay': ('Towan Beach', 6), 'summerleaze': ('Summerleaze', 10),
    'widemouth-bay': ('Widemouth Bay', 10), 'rhosneigr': ('Rhosneigr', 10),
}
AREAS = {'wales/gower': 'Gower', 'wales/pembrokeshire': 'Pembrokeshire'}


def asset(root, name, versioned):
    return f'/{name}?v={hashlib.sha256((root / name).read_bytes()).hexdigest()[:10]}' if versioned else f'/{name}'


def add_map(root, slug, known, versioned):
    path = root / 'guides' / slug / 'index.html'
    old = text = path.read_text()
    text = re.sub(r'\s*<div class="guide-map"[^>]*></div>', '', text)
    text = re.sub(r'<link rel="stylesheet" href="/guide-map\.css[^"]*">|<script src="/guide-map\.js[^"]*" defer></script>', '', text)
    if slug in AREAS:
        start = text.index('<div class="guide-grid">')
        end = text.index('</div></section>', start)
        urls = [u for u in dict.fromkeys(re.findall(r'href="(/guides/[^"/]+/)"', text[start:end])) if u in known]
        div = f'<div class="guide-map" data-beaches="{" ".join(urls)}" role="region" aria-label="Map of {AREAS[slug]} surf beaches"></div>'
    else:
        name, km = BEACHES[slug]
        if f'/guides/{slug}/' not in known: raise ValueError(slug)
        end = re.compile(r'<div class="section-head">.*?</div>', re.S).search(text, text.index('id="nearby"')).end()
        div = f'<div class="guide-map" data-beach="/guides/{slug}/" data-km="{km}" role="region" aria-label="Map of {name} and nearby surf beaches"></div>'
    text = text[:end] + div + text[end:]
    head = f'<link rel="stylesheet" href="{asset(root, "guide-map.css", versioned)}"><script src="{asset(root, "guide-map.js", versioned)}" defer></script></head>'
    text = text.replace('</head>', head, 1)
    if text != old: path.write_text(text)
    print(slug, 'changed' if text != old else 'same')


def main(root):
    known = set(re.findall(r'"url":"(/guides/[^"]+)"', (root / 'surf-destinations.js').read_text()))
    versioned = bool(re.search(r'site-navigation\.css\?v=', (root / 'index.html').read_text()))
    for slug in [*BEACHES, *AREAS]: add_map(root, slug, known, versioned)


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv) > 1 else '.'))
