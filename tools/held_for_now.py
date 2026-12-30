"""Pages built and ready but not cleared to go live (David, 29 Dec 2026).

To publish one, delete its line in HELD (and its entry in LEFTOVERS) and rebuild.
Sandy Cove Hotel and Westbeach One are not listed: they are on preview `main` only.
"""
import re

HELD = {
    # All seven photos are tagged as made or edited with an AI tool; to be confirmed.
    'accommodation/stays/newberry-beach-lodge/',
    # May have closed: its website address is for sale.
    'food-drink/westward-ho/the-village-inn/',
    # CAMRA lists it as closed long term, future uncertain (Nov 2026).
    'food-drink/bideford/crabby-dicks/',
    # Listed as permanently closed (checked 30 Dec 2026).
    'food-drink/bideford/sagor-indian-palace/',
    # CAMRA lists it as closed long term since 5 October 2026.
    'food-drink/bideford/the-appledore-inn/',
}
ASSETS = ('images/accommodation/properties/newberry-beach-lodge/',)

# Wording about a held page that sits outside a card or list row: page, text, replacement.
LEFTOVERS = []

def is_held(name):
    return name.startswith(tuple(HELD) + ASSETS)

def also_without(paragraph, page):
    """The "Also in <town>: a, b and c." line without the held page."""
    label = paragraph[3:paragraph.index(':')]
    links = [a for a in re.findall(r'<a\b.*?</a>', paragraph) if f'"/{page}"' not in a]
    if not links: return ''
    return f'<p>{label}: ' + (', '.join(links[:-1]) + ' and ' if len(links) > 1 else '') + links[-1] + '.</p>'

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
        text = re.sub(rf'\s*<li><a\b[^>]*href="{url}">(?:(?!</li>).)*</li>', '', text)
        text = re.sub(rf'<p>Also in (?:(?!</p>).)*href="{url}"(?:(?!</p>).)*</p>', lambda m: also_without(m[0], page), text)
        text = re.sub(rf'\s*<a href="{url}">[^<]*</a>;', '', text)
        if name == 'guides/combe-martin/index.html':
            text = re.sub(r'<section class="section" id="stay".*?</section>\s*', '', text, flags=re.S)
        if page in text: raise ValueError(('held page still mentioned', name, page))
    return text
