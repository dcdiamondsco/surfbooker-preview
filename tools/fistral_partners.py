"""Fistral Beach Hotel & Spa and The Esplanade come first wherever Fistral stays are listed.

They are Surfbooker partners (David, 2 Jan 2027). Run once per tree after changing a stay list:
    python3 tools/fistral_partners.py <source root or preview main checkout> [--photos]
--photos adds the card photo to guide cards, which the release build otherwise adds itself.
Safe to run twice. verify_output.py calls check() on every page.
"""
import json, re, sys
from pathlib import Path

FBH, ESP = 'fistral-beach-hotel-and-spa', 'the-esplanade-hotel'
PARTNERS = [FBH, ESP]
OTHERS = ['the-headland-hotel', 'oceanside-hotel']
URL = '/accommodation/stays/'
NAME = {FBH: 'Fistral Beach Hotel &amp; Spa', ESP: 'The Esplanade Hotel'}
ALT = {FBH: 'Fistral Beach Hotel and Spa on the hill above Fistral Beach, with surfers in the water',
       ESP: 'The Esplanade Hotel in Newquay, a white three-storey building with a wooden Esplanade sign at the front'}
KIND = {FBH: 'Adults-only beachfront hotel and spa', ESP: 'Family hotel overlooking Fistral'}
WALK = {FBH: "An adults-only hotel a 2-minute walk from Fistral Beach",
        ESP: "A family hotel looking over Fistral Beach, a few minutes' walk from the sand"}
GUIDE = {FBH: 'An adults-only hotel a 2-minute walk from Fistral Beach.',
         ESP: 'A family hotel looking straight over Fistral Beach.'}
DOGS = {FBH: 'Adults-only beach hotel and spa. Dogs are welcome in a limited number of rooms for an extra charge.',
        ESP: 'Family hotel overlooking Fistral. Dogs are welcome in selected rooms for a fee, and there is a self-service dog wash.'}

def img(s):
    return f'<img src="/img/stay-cards/{s}.webp" width="960" height="640" alt="{ALT[s]}" loading="lazy" decoding="async">'

def prop(kind):
    return lambda s, q: f'<a class="property-card" href="{URL}{s}/{q}"><div class="property-card-image">{img(s)}</div><div class="property-card-copy"><h3>{NAME[s]}</h3><span class="property-card-type">{kind[s]}</span></div></a>'

def dog(tag, blurb):
    return lambda s, q: (f'<a class="dog-stay" href="{URL}{s}/"><{tag}>{NAME[s]}</{tag}><p>Esplanade Road, Newquay</p>'
                         + (f'<p>{DOGS[s]}</p>' if blurb else '') + f'{img(s)}</a>')

def guide(photos, action=True):
    more = '<span class="lc-action">View accommodation</span>' if action else ''
    return lambda s, q: (f'<a class="listing-card{" has-guide-photo" if photos else ""}" href="{URL}{s}/{q}"><div class="lc-body">'
                         f'<h3>{NAME[s]}</h3><p>{GUIDE[s]}</p>{more}</div>{img(s) if photos else ""}</a>')

def put(text, start, card, before=None):
    """Put the pair at the top of the list that opens at `start`, or just ahead of stay `before` in it."""
    assert text.count(start) == 1, (start, text.count(start))
    at = text.index(start) + len(start)
    head, rest = text[:at], text[at:]
    end = re.match(r'(?:\s*<a\b(?:(?!</a>).)*</a>)+', rest, re.S).end()
    row, tail = rest[:end], rest[end:]
    first = re.search(r'href="[^"?]*(\?[^"]*)?"', row)
    for s in PARTNERS:
        row = re.sub(rf'<a\b[^>]*href="{URL}{s}/[^"]*"(?:(?!</a>).)*</a>', '', row, flags=re.S)
    pair = ''.join(card(s, first[1] or '') for s in PARTNERS)
    if before:
        cards = re.findall(r'\s*<a\b(?:(?!</a>).)*</a>', row, re.S)
        i = next(n for n, c in enumerate(cards) if f'{URL}{before}/' in c)
        row = ''.join(cards[:i]) + pair + ''.join(cards[i:])
    else:
        row = pair + row
    return head + row + tail

def schema_list(text, names):
    """Keep the page's ItemList in the same order as the cards."""
    def fix(m):
        data = json.loads(m[1])
        for node in data.get('@graph', []):
            if node.get('@type') != 'ItemList': continue
            items = [i for i in node['itemListElement'] if not any(f'{URL}{s}/' in i['url'] for s in PARTNERS)]
            at = next((n for n, i in enumerate(items) if f'{URL}{OTHERS[0]}/' in i['url']), None)
            if at is None: continue
            items[at:at] = [{'@type': 'ListItem', 'position': 0, 'name': names[s], 'url': f'https://surfbooker.com{URL}{s}/'} for s in PARTNERS]
            for n, i in enumerate(items, 1): i['position'] = n
            node['itemListElement'] = items
            if 'numberOfItems' in node: node['numberOfItems'] = len(items)
            return m[0].replace(m[1], json.dumps(data, ensure_ascii=False))
        return m[0]
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix, text, flags=re.S)

def show_fistral_list(text):
    """The Headland's page has a Towan list and a Fistral list, one shown at a time: show the Fistral one."""
    return (text.replace('data-related-destination="towan-beach-newquay">', 'data-related-destination="towan-beach-newquay" hidden>')
                .replace('data-related-destination="fistral-beach" hidden>', 'data-related-destination="fistral-beach">'))

def check(name, text):
    """Fail if another Fistral stay is listed ahead of, or without, the two partners."""
    body = text.split('<main', 1)[-1]
    found = re.findall(rf'<a\b[^>]*href="{URL}([a-z0-9-]+)/', body)
    here = name.removesuffix('/index.html').rsplit('/', 1)[-1]
    rivals = [found.index(s) for s in OTHERS if s in found and s != here]
    if not rivals or 'http-equiv="refresh"' in text: return
    for s in PARTNERS:
        # The Esplanade has no spa of its own, so it is not on the spa hotels page.
        if s == ESP and name.startswith('accommodation/spa-hotels/'): continue
        assert s in found and found.index(s) < min(rivals), (name, 'Fistral partners must be listed first', s)

def main(root, photos):
    grid = 'class="property-card-grid">'
    def related(place):  # the "More places to stay in ..." list for that beach
        return lambda t: re.search(rf'data-related-destination="{place}"(?: hidden)?>.*?' + grid, t, re.S)[0]
    def after(pattern): return lambda t: re.search(pattern, t, re.S)[0]
    stays = after(r'<h2>Places to stay in [^<]*</h2></div><div ' + grid)
    guides = after(r'On Surfbooker</h3><div class="listing-grid">')
    jobs = {f'accommodation/{p}': (stays, prop(KIND), None) for p in ('fistral-beach', 'newquay', 'towan-beach-newquay')}
    lists = {'the-headland-hotel': 'fistral-beach', 'oceanside-hotel': 'fistral-beach', 'great-western': 'towan-beach-newquay',
             'harbour-hotel': 'towan-beach-newquay', 'the-atlantic-hotel': 'towan-beach-newquay'}
    jobs |= {f'accommodation/stays/{p}': (related(place), prop(KIND), None) for p, place in lists.items()}
    jobs |= {f'guides/{p}': (guides, guide(photos), None) for p in ('fistral', 'crantock', 'great-western', 'towan-newquay')}
    # Lists for other beaches: their own stays lead, the pair goes ahead of The Headland.
    jobs |= {f'guides/{p}': (guides, guide(photos), 'the-headland-hotel') for p in ('watergate-bay', 'mawgan-porth')}
    jobs['accommodation/walk-to-the-beach'] = (after(r'<h2 id="walk-cornwall">.*?' + grid), prop(WALK), None)
    jobs['accommodation/dog-friendly'] = (after(r'<h2 id="dog-hotels">.*?<div class="dog-list-area" data-area="Newquay"><h3>Newquay</h3><div class="dog-stays">'), dog('h4', False), None)
    jobs['accommodation/dog-friendly/cornwall'] = (after(r'<h2 id="dog-newquay">.*?<div class="dog-stays">'), dog('h3', False), None)
    jobs['accommodation/dog-friendly/newquay'] = (after(r'<h2 id="dog-hotels">.*?<div class="dog-stays">'), dog('h3', True), None)
    if (root/'events/boardmasters/index.html').exists():
        jobs['events/boardmasters'] = (after(r'<div class="listing-grid">(?=<a [^>]*href="/accommodation/stays/)'), guide(True, action=False), None)
    for page, (start, card, before) in jobs.items():
        path = root/page/'index.html'
        old = path.read_text()
        if page.endswith('/the-headland-hotel'): old = show_fistral_list(old)
        new = schema_list(put(old, start(old), card, before), {s: NAME[s].replace('&amp;', '&') for s in PARTNERS})
        if new != path.read_text(): path.write_text(new); print('changed', page)
    path = root/'accommodation/index.html'
    text = path.read_text()
    if f'{URL}{FBH}/' not in text:
        row = f'<li><a href="{URL}the-headland-hotel/">The Headland, Newquay</a>'
        assert text.count(row) == 1 and 'These three stays give you' in text
        text = text.replace(row, f'''<li><a href="{URL}{FBH}/">Fistral Beach Hotel &amp; Spa, Newquay</a> is an adults-only hotel a 2-minute walk from <a href="/guides/fistral/">Fistral Beach</a>.</li>
          <li><a href="{URL}{ESP}/">The Esplanade Hotel, Newquay</a> is a family hotel looking straight over Fistral Beach.</li>
          ''' + row).replace('These three stays give you', 'These five stays give you')
        path.write_text(text); print('changed accommodation')

if __name__ == '__main__':
    main(Path(sys.argv[1]), '--photos' in sys.argv)
