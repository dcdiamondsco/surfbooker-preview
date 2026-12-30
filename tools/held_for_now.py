"""Pages built and ready but not cleared to go live (David, 29 Dec 2026).

To publish one, delete its line in HELD (and its entry in LEFTOVERS) and rebuild.
Sandy Cove Hotel and Westbeach One are not listed: they are on preview `main` only.
"""
import re

HELD = {
    # Restaurant's own photo, no permission yet.
    'food-drink/westward-ho/morans/',
    # All seven photos are tagged as made or edited with an AI tool; to be confirmed.
    'accommodation/stays/newberry-beach-lodge/',
    # May have closed: its website address is for sale.
    'food-drink/westward-ho/the-village-inn/',
}
ASSETS = ('images/food-drink/westward-ho/morans/', 'images/accommodation/properties/newberry-beach-lodge/')

# Wording about a held page that sits outside a card or list row: page, text, replacement.
LEFTOVERS = [
    ('food-drink/westward-ho/index.html', ' Morans does Thai food and cocktails, and The Pier House', ' and The Pier House'),
    ('food-drink/westward-ho/index.html', 'to pub food, Thai and a clifftop table', 'to pub food and a clifftop table'),
    ('food-drink/westward-ho/index.html', ',{"@type":"ListItem","position":5,"name":"Morans","url":"https://surfbooker.com/food-drink/westward-ho/morans/"}', ''),
]

def is_held(name):
    return name.startswith(tuple(HELD) + ASSETS)

def remove_held(name, text):
    for page, old, new in LEFTOVERS:
        if name == page:
            if old not in text: raise ValueError((name, old))
            text = text.replace(old, new)
    if 'accommodation/stays/newberry-beach-lodge/' in HELD:
        # Combe Martin's only stay is held, so the area stay pages leave Combe Martin out until it is published.
        text = re.sub(r'<article class="area-place"><h3><a href="/guides/combe-martin/#stay">(?:(?!</article>).)*</article>', '', text, flags=re.S)
    for page in HELD:
        if page not in text: continue
        url = re.escape('/' + page)
        text = re.sub(rf'\s*<article class="food-review-card"[^>]*>(?:(?!</article>).)*?href="{url}"(?:(?!</article>).)*</article>', '', text, flags=re.S)
        text = re.sub(rf'\s*<li><a href="{url}">[^\n]*</li>', '', text)
        text = re.sub(rf'\s*<a href="{url}">[^<]*</a>;', '', text)
        if name == 'guides/combe-martin/index.html':
            text = re.sub(r'<section class="section" id="stay".*?</section>\s*', '', text, flags=re.S)
        if page in text: raise ValueError(('held page still mentioned', name, page))
    return text
