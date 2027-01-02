"""Google and link-share wording for the places David has tried himself (2 January 2027).

python3 tools/reviewed_wording.py [checkout]   Safe to run again.
He doesn't want "Review" in these titles. They ask the question a visitor has, and the description
gives part of the answer, taken from what the page says. Only add a place he has really been to.
food_page_wording.py leaves these titles and descriptions alone.
"""
from html import escape, unescape
from pathlib import Path
import json
import re
import sys

REVIEWED_WORDING = {
    'food-drink/clevedon/teatro-lounge': (
        'Teatro Lounge, Clevedon: Worth a Stop? Plus Opening Times',
        'Our favourite stop off the M5 near junction 20. Our honest review: the tuna melt we always order, prices, dogs and children. Open every day 9am to 11pm.'),
    'food-drink/haverfordwest/forbidden-florist': (
        'Forbidden Florist, Haverfordwest: Is It Any Good?',
        'Flower walls, neon signs and birdcage booths, but is the food any good? Our honest review of the burger, eggs Benedict and pork belly, plus opening times.'),
    'food-drink/instow/the-instow-arms': (
        'The Instow Arms, Instow: Worth a Visit? Plus Opening Times',
        'Why we keep going back to this waterfront pub, which table to ask for, and when it gets busy. Our honest review, with parking, dogs and opening times.'),
    'food-drink/westward-ho/cabana': (
        'Cabana, Westward Ho!: Worth a Visit? Plus Opening Times',
        'Our favourite brunch spot in Westward Ho!, right by the slipway. Our honest review: what to order, where to park, dogs, and summer and winter opening times.'),
    'food-drink/westward-ho/tea-on-the-green': (
        'Tea on the Green, Westward Ho!: Are the Cakes Worth It?',
        'Huge slices of Biscoff, Creme Egg and Toblerone cake. See our photos and honest review, how to get a table, and the days it closes for baking.'),
    'food-drink/westward-ho/the-pier-house': (
        'The Pier House, Westward Ho!: Worth It for the View?',
        'Where we go in Westward Ho! for a special occasion. Our honest review of the sunset view, tables, groups, dogs and parking, plus food times.'),
    'food-drink/westward-ho/the-waterfront-inn': (
        "The Waterfront Inn, Westward Ho!: What It's Really Like",
        'The brisket loaded fries were lovely, the cod goujon baguette less so. Our honest review of the food, prices, outdoor seating and dogs, plus opening times.'),
    'accommodation/stays/modern-apartment-westward-ho': (
        "Westward Lookout, Westward Ho!: What It's Really Like",
        'A two-bedroom apartment with a huge sea view, but what is it like to stay in? Our honest review of the rooms, the walk to the beach and the hills back.'),
    'accommodation/stays/rwts-rooms-and-resto': (
        "Rwts Rooms and Resto, Broad Haven: What It's Really Like",
        'Comfortable beds, sea views and a breakfast you should not skip. Our honest review of the rooms and food at Rwts, on the seafront at Broad Haven.'),
}


def is_reviewed(text):
    found = re.search(r'<link\s+rel="canonical"\s+href="https://[^/"]+/([^"]*?)/?"', text)
    return bool(found) and found[1] in REVIEWED_WORDING


def reword(text, title, description):
    old_title = unescape(re.search(r'<title>(.*?)</title>', text, re.S)[1]).strip()
    old_description = unescape(re.search(r'<meta name="description" content="([^"]*)"', text)[1])
    text = re.sub(r'<title>.*?</title>', lambda m: f'<title>{escape(title, quote=False)}</title>', text, count=1, flags=re.S)
    for key, value in (('description', description), ('og:description', description), ('twitter:description', description),
                       ('og:title', title), ('twitter:title', title)):
        text, count = re.subn(rf'(<meta (?:name|property)="{key}" content=")[^"]*', lambda m: m[1] + escape(value), text)
        assert count == 1, key

    def schema(block):
        out = block[0]
        if re.search(r'"@type": ?"WebPage"', out):
            for key, old, new in (('name', old_title, title), ('description', old_description, description)):
                for ascii_ in (True, False):
                    out = re.sub(rf'("{key}": ?){re.escape(json.dumps(old, ensure_ascii=ascii_))}',
                                 lambda m: m[1] + json.dumps(new, ensure_ascii=ascii_), out)
        return out
    return re.sub(r'<script type="application/ld\+json">.*?</script>', schema, text, flags=re.S)


def main(root):
    for slug, wording in REVIEWED_WORDING.items():
        page = root / slug / 'index.html'
        page.write_text(reword(page.read_text(encoding='utf-8'), *wording), encoding='utf-8')
    print(len(REVIEWED_WORDING), 'reviewed pages worded')


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parents[1])
