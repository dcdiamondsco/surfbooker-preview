"""Links from each stay page to other stays, dog friendly stays and places to eat.

David, 2 Jan 2027: stay pages should link to other accommodation and other pages,
and dog answers should link to the dog friendly page for that area.

Adds two things to /accommodation/stays/<stay>/ pages:
1. A link at the end of the "Can I bring a dog?" answer, where dogs are taken.
2. A short paragraph above the enquiry form linking the place, its dog friendly
   page, its food page and its region. Anything the page already links is left out.

Link wording comes from the heading of the page it goes to. Safe to run twice.
"""
import re
from html import unescape
from pathlib import Path

# place: (region page, dog friendly page or '' for the UK one, food page)
PLACES = {}


def _add(region, rows):
    for row in rows.strip().splitlines():
        place, dog, food = (part.strip() for part in row.split('|'))
        PLACES[place] = (region, dog, food)


_add('cornwall', '''
bude|bude|bude
summerleaze-beach|bude|bude
widemouth-bay|bude|bude
trebarwith-strand|cornwall|cornwall
polzeath|cornwall|polzeath
constantine-bay|cornwall|padstow
harlyn-bay|cornwall|padstow
mawgan-porth|newquay|mawgan-porth
watergate-bay|newquay|mawgan-porth
newquay|newquay|newquay
fistral-beach|newquay|newquay
great-western-beach|newquay|newquay
towan-beach-newquay|newquay|newquay
crantock-beach|newquay|crantock
holywell-bay|newquay|crantock
perranporth|cornwall|perranporth
st-agnes|cornwall|st-agnes
trevaunance-cove|cornwall|st-agnes
porthtowan|cornwall|st-agnes
gwithian|st-ives|hayle
gwithian-godrevy|st-ives|hayle
hayle|st-ives|hayle
hayle-towans|st-ives|hayle
st-ives|st-ives|st-ives
porthmeor-beach|st-ives|st-ives
sennen|cornwall|sennen
sennen-cove|cornwall|sennen
praa-sands|cornwall|porthleven
mullion-lizard|cornwall|cornwall
''')
_add('north-devon', '''
appledore|north-devon|appledore
bideford|north-devon|bideford
braunton|north-devon|braunton
saunton|north-devon|braunton
croyde|north-devon|croyde
putsborough|north-devon|woolacombe
woolacombe|north-devon|woolacombe
mortehoe|north-devon|woolacombe
ilfracombe|north-devon|ilfracombe
combe-martin|north-devon|combe-martin
instow|north-devon|instow
lynmouth|north-devon|lynmouth
northam|north-devon|northam
westward-ho|north-devon|westward-ho
''')
_add('south-devon', '''
bantham|south-devon|bantham
bigbury-on-sea|south-devon|bantham
challaborough|south-devon|bantham
kingsbridge-south-hams|south-devon|devon
salcombe|south-devon|devon
''')
_add('southern-england', '''
boscombe-pier|dorset|bournemouth
bournemouth|dorset|bournemouth
southbourne|dorset|southbourne
highcliffe|dorset|highcliffe
swanage|dorset|swanage
kimmeridge-bay|dorset|kimmeridge
burton-bradstock|dorset|burton-bradstock
lyme-regis|dorset|southern-england
bracklesham-bay|west-wittering|witterings
east-wittering|west-wittering|witterings
west-wittering|west-wittering|witterings
brighton|brighton|brighton
shoreham|brighton|shoreham
eastbourne|eastbourne|eastbourne
joss-bay||broadstairs
chale-isle-of-wight|isle-of-wight|southern-england
compton-bay|isle-of-wight|freshwater
freshwater-bay-isle-of-wight|isle-of-wight|freshwater
shanklin|isle-of-wight|shanklin
''')
_add('wales', '''
abersoch|wales|abersoch
hells-mouth-porth-neigwl|wales|abersoch
rhosneigr|wales|rhosneigr
rest-bay-porthcawl|wales|porthcawl
broad-haven|pembrokeshire|broad-haven
newgale|pembrokeshire|broad-haven
nolton-haven|pembrokeshire|broad-haven
freshwater-east|pembrokeshire|manorbier
freshwater-west|pembrokeshire|manorbier
manorbier|pembrokeshire|manorbier
marloes-sands|pembrokeshire|marloes
whitesands|pembrokeshire|st-davids
caswell-bay|gower|mumbles
langland-bay|gower|mumbles
llangennith|gower|gower
oxwich-bay|gower|gower
port-eynon|gower|gower
rhossili-bay|gower|gower
''')
_add('northeast-england-yorkshire', '''
bamburgh|northumberland|bamburgh
beadnell-bay|northumberland|bamburgh
druridge-bay|northumberland|amble
south-shields||south-shields
tynemouth-longsands||tynemouth
redcar|yorkshire-coast|saltburn
saltburn|yorkshire-coast|saltburn
runswick-bay|yorkshire-coast|whitby
sandsend|yorkshire-coast|whitby
whitby|yorkshire-coast|whitby
scarborough-north-bay|yorkshire-coast|scarborough
cayton-bay|yorkshire-coast|scarborough
filey-bay|yorkshire-coast|filey
''')
_add('scotland', '''
balevullin-tiree|scotland|tiree
belhaven-bay|scotland|dunbar
coldingham-bay|scotland|coldingham
pease-bay|scotland|coldingham
dalmore-bay-lewis|scotland|lewis
dunnet-bay|scotland|thurso
melvich|scotland|thurso
thurso-beach|scotland|thurso
thurso-east|scotland|thurso
lossiemouth|scotland|lossiemouth
machrihanish|scotland|machrihanish
fraserburgh|scotland|fraserburgh
''')
_add('northern-ireland', '''
ballycastle-beach|northern-ireland|ballycastle
white-park-bay|northern-ireland|ballycastle
benone-strand|northern-ireland|castlerock
castlerock|northern-ireland|castlerock
downhill-beach|northern-ireland|castlerock
portrush-east-strand|northern-ireland|portrush
portrush-west-strand|northern-ireland|portrush
whiterocks|northern-ireland|portrush
portstewart-strand|northern-ireland|portstewart
''')

REGION_NAMES = {
    'cornwall': 'Cornwall', 'north-devon': 'North Devon', 'south-devon': 'South Devon',
    'southern-england': 'southern England', 'wales': 'Wales', 'scotland': 'Scotland',
    'northeast-england-yorkshire': 'Yorkshire and northeast England',
    'northern-ireland': 'Northern Ireland',
}
# Destinations on the enquiry form whose name is not the start of their page address.
DESTINATIONS = {
    'sennen-cove-beach': 'sennen-cove', 'towan-beach': 'towan-beach-newquay',
    'kingsbridge-and-south-hams': 'kingsbridge-south-hams',
    'mullion-and-the-lizard': 'mullion-lizard', 'chale': 'chale-isle-of-wight',
    'freshwater-bay': 'freshwater-bay-isle-of-wight',
    'gwithian-and-godrevy': 'gwithian-godrevy',
}
# Answers that turn dogs away, or do not say whether the rooms take them.
NO_DOGS = re.compile(r'(?:No\b|Not\b|Ask the\b|The hotel accepts service|The guest house does not|'
                     r'Apartment 1 does not|There is a dog walking)')
STAY = re.compile(r'accommodation/stays/[^/]+/index\.html$')
ENQUIRY = re.compile(r'[ \t]*<section class="accommodation-section property-enquiry-section"')
DOG_ANSWER = re.compile(r'(<h3>[^<]*\bdogs?\b[^<]*</h3>\s*<p>)(.*?)(</p>)', re.S | re.I)


def _heading(root, route):
    page = Path(root) / route.strip('/') / 'index.html'
    if not page.exists():
        return None
    text = page.read_text()
    if 'http-equiv="refresh"' in text:
        return None
    return re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', text, re.S)[1]).strip()


def _place(text):
    found = re.search(r'name="destination" value="([^"]*)"', text)
    slug = ''
    if found:
        slug = re.sub(r"[^a-z0-9]+", '-', unescape(found[1]).lower().replace("'", '')).strip('-')
        slug = DESTINATIONS.get(slug, slug)
    if slug in PLACES:
        return slug
    for related in re.findall(r'data-related-destination="([^"]*)"', text):
        if related in PLACES:
            return related
    return None


def _lower(words):
    return words[0].lower() + words[1:]


def add_stay_links(name, text, root='.'):
    if not STAY.match(name) or 'class="accommodation-section stay-more"' in text:
        return text
    place = _place(text)
    if not place or not ENQUIRY.search(text):
        return text
    region, dog, food = PLACES[place]
    dog_route = f'/accommodation/dog-friendly/{dog}/' if dog else '/accommodation/dog-friendly/'
    dog_words = _lower(_heading(root, dog_route))

    def answer(match):
        if NO_DOGS.match(match[2].strip()) or dog_route in match[2]:
            return match[0]
        return f'{match[1]}{match[2].rstrip()} See more <a href="{dog_route}">{dog_words}</a>.{match[3]}'
    text = DOG_ANSWER.sub(answer, text, count=1)

    main = text[text.find('<main'):text.find('</main>')]

    def link(route, words):
        return '' if f'href="{route}"' in main else f'<a href="{route}">{words}</a>'

    stay_route = f'/accommodation/{place}/'
    heading = _heading(root, stay_route)
    near = heading and re.search(r'\b(in|near|at|around) .*', heading)
    first = link(stay_route, f'places to stay {near[0]}') if near else ''
    wider = link(f'/accommodation/{region}/', f'more stays in {REGION_NAMES[region]}')
    dogs = link(dog_route, dog_words)
    eat = link(f'/food-drink/{food}/', _lower(_heading(root, f'/food-drink/{food}/')))
    stays = [f'all {first}' if first else '', wider]
    sentences = []
    if any(stays):
        sentences.append('See ' + ', or '.join(filter(None, stays)) + '.')
    if dogs:
        sentences.append(f'Bringing a dog? Look at {dogs}.')
    if eat:
        sentences.append(f'For meals out, see {eat}.')
    if not sentences:
        return text
    section = ('<section class="accommodation-section stay-more"><h2>More stays and places to eat</h2>'
               f'<p>{" ".join(sentences)}</p></section>\n')
    return ENQUIRY.sub(lambda m: section + m[0], text, count=1)


if __name__ == '__main__':
    import sys
    root = Path(sys.argv[1])
    changed = 0
    for page in sorted(root.glob('accommodation/stays/*/index.html')):
        before = page.read_text()
        if 'http-equiv="refresh"' in before:
            continue
        after = add_stay_links(str(page.relative_to(root)), before, root)
        if after == before:
            print('no change', page.parent.name)
        else:
            page.write_text(after)
            changed += 1
    print(changed, 'pages changed')
