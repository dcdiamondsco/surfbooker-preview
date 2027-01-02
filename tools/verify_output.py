"""Independent post-build checks and reproducible output digest."""
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree
import re, json
from urllib.parse import unquote
from html import unescape
from release import version_assets
from release_validation import local_target, page_references, unlabelled_form_controls
from destination_photos import add_destination_photos
from school_photos import add_business_photos, add_school_photos
from place_photos import add_place_photos
from link_previews import check_link_preview, without_share_photo
from trip_help import BUTTON, NOT_ON
from page_speed import header_photo, without_speed
from site_footer import FOOTER
from visitor_count import add_visitor_count
from stay_links import add_stay_links
from repeat_photos import differs_only_by_spares, repeats
from held_for_now import HELD
from release_indexing import NOINDEX_META, NOINDEX_PAGES
# Every page of ours with a review, plus Morans, which has a full page too.
from food_page_wording import reword
from reviewed_wording import is_reviewed
from food_reviewed import FOOD_REVIEWED
from fistral_partners import check as check_fistral_partners
root = Path('dist')
site = 'https://surfbooker.com'
# Letter-only forms of the names held in release.py.
blocked = re.compile('newdawn|sandycovehotel|westbeachone|previewsurfbooker|boringdonhall|budockvean|carrickdhuholidaypark|emmausguesthouse|mounthavenhotel|carnllidilleithyr|lleithyrfarm|prioryview|soarmillcovehotel|wormsheadhotel|hotelcalifornia|fortinnrooms')
def verify(text, path):
    normalized = re.sub('[^a-z]', '', unquote(unescape(text)).lower())
    if blocked.search(normalized):
        raise ValueError(path)
urls = set()
rendered_noindex = set()
titles = {}
descriptions = {}
digest = sha256()
count = forms = 0
html_pages = []
for p in sorted(root.rglob('*')):
    if not p.is_file(): continue
    name = p.relative_to(root).as_posix()
    verify(name,p)
    digest.update(name.encode()+b'\0'+sha256(p.read_bytes()).digest())
    count += 1
    if p.suffix not in ('.js','.css','.xml','.html','.txt',''): continue
    text = p.read_text()
    verify(text,p)
    assert not any(page in text for page in HELD), (p, 'held page mentioned')
    if p.suffix != '.html': continue
    if name == '404.html':
        assert 'noindex' in text
        continue
    html_pages.append((p,text))
    check_fistral_partners(name, text)
    lang = re.search(r'<html\b[^>]*\blang="([^"]+)"', text, re.I)
    assert lang and lang.group(1).lower() == 'en-gb', (p, lang.group(1) if lang else None)
    page_ids = re.findall(r'\bid="([^"]+)"', text, re.I)
    assert len(page_ids) == len(set(page_ids)), p
    for img in re.findall(r'<img\b[^>]*>', text, re.I):
        assert re.search(r'\balt="[^"]*"', img, re.I), (p, img[:160])
    if name in NOINDEX_PAGES:
        robots = re.findall(r'<meta\s+name="robots"[^>]*>', text, re.I)
        assert robots == [NOINDEX_META], p
        rendered_noindex.add(name)
    else:
        assert 'noindex' not in text.lower() and 'nofollow' not in text.lower(), p
    desc_match = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', text, re.I)
    assert desc_match and desc_match.group(1).strip(), p
    assert not re.search(r'\b(?:and|with|including|or|the|to|for|its|a|an|across|from|near|beside|between|into|over|under|around|about|at|by|in|on|of)\.$', desc_match.group(1), re.I), p
    if name.startswith('accommodation/stays/') and re.search(r'\bReview pending\b', text, re.I):
        head = text.split('</head>',1)[0]
        assert not re.search(r'\b(?:our review|reviewed by Surfbooker|Surfbooker review|reviews?\b)', head, re.I), p
    # 30 Dec 2026, David: no "Review pending" section in the page text; only the small label in the header photo.
    assert 'independent review will be added' not in text.lower() and not re.search(r'<h[1-6][^>]*>\s*Review pending', text, re.I), p
    assert text.count('id="main"') == 1, p
    # 29 Dec 2026, David: no "Skip to content" button on any page.
    assert 'href="#main"' not in text and 'skip to content' not in text.lower(), (p, 'skip link')
    # Every stylesheet and script carries its content's version, so no browser mixes old styling with a new page.
    assert version_assets(text, root) == text, (p, 'stylesheet or script without its current version')
    # Stay cards link from the name and photo, with no "View stay" label (David, 29 Dec 2026).
    assert not re.search(r'>\s*View stay\s*<', text, re.I), p
    # 29 December 2026, David: no website addresses beside business names.
    assert 'sb-domain' not in text, p
    # No small label above the title on photo tiles, and region guides have a header photo (David, 29 Dec 2026).
    assert not re.search(r'class="(?:status-pill|badge listed|nb-dist|lc-meta|property-card-reviewed|property-card-location|listing-topline)"', text), (p, 'label on a tile')
    if '<header class="area-hero wales-hero"' in text:
        assert re.search(r"\.area-hero\.wales-hero\{[^}]*url\('/(?!images/commons/generic-beach)[^']+'\)", text), (p, 'no header photo')
    if name == 'index.html':
        # Homepage destination tiles show the place name only (David, 29 Dec 2026).
        tiles = re.findall(r'<(li|article)\b[^>]*class="[^"]*\b(?:family-card|finder-card)\b[^>]*>(.*?)</\1>', text, re.S)
        assert tiles and all(tile.count('<a ') == 1 and '<p' not in tile and '<span' not in tile for _, tile in tiles), p
    # Place lines under titles name a real town or county, never just the country.
    assert not re.search(r'class="[^"]*\bsb-hero-address\b[^"]*"[^>]*>\s*United Kingdom\s*<', text, re.I), p
    # Owner sign-up panels sit on guest pages; keep Google from quoting them.
    assert 'be considered for a Surfbooker accommodation listing' not in text, p
    for panel in re.findall(r'<section\b[^>]*\baccommodation-cta\b[^>]*>', text, re.I):
        assert 'data-nosnippet' in panel, (p, panel)
    # Food and drink venues: full address under the title, no fact strip, questions always open.
    # Area pages (food-drink/<town>/) name the county instead of a street address.
    if name.startswith('food-drink/'):
        # 31 Dec 2026, David: every place in a town sits in one list, reviewed or not.
        assert 'id="also-heading"' not in text, (p, 'second list of places')
        # No talk of allergens on restaurant pages (David, 30 Dec 2026).
        assert not re.search(r'gluten|allerg|coeliac', text, re.I), (p, 'allergen wording')
        # Reviewed places never get a list of their own, on any food page (David, 31 Dec 2026).
    if name.startswith(('food-drink/', 'food-and-drink/')):
        for section in re.findall(r'<section\b.*?</section>', text, re.S):
            listed = set(re.findall(r'<h3><a href="/food-drink/([a-z0-9-]+/[a-z0-9-]+)/"', section))
            assert len(listed) < 2 or listed - FOOD_REVIEWED, (p, 'list of only reviewed places')
    if name.startswith('food-drink/') and name.count('/') == 2:
        # A town page lists every place we have in that town, in one section.
        town = name.split('/')[1]
        have = {f'{town}/{page.parent.name}' for page in p.parent.glob('*/index.html')}
        lists = [set(re.findall(r'<h3><a href="/food-drink/([a-z0-9-]+/[a-z0-9-]+)/"', section)) for section in re.findall(r'<section\b.*?</section>', text, re.S)]
        assert not have or any(have <= found for found in lists), (p, 'places missing from the town list')
    if name.startswith('food-drink/'):
        assert name.count('/') == 2 or re.search(r'</h1>\s*<p class="sb-hero-address">[^<]+ [A-Z]{1,2}\d[A-Z\d]?&nbsp;\d[A-Z]{2}</p>', text), p
        # Titles, addresses and Google wording as David asked on 2 January 2027.
        assert name.count('/') == 2 or reword(text) == text, (p, 'run tools/food_page_wording.py')
        assert not re.search(r'>\s*At a glance\s*<|class="food-facts"', text, re.I), p
        assert not re.search(r'>\s*Our (?:review|verdict)\s*<', text, re.I), p
        # The menu buttons open and close (David, 30 Dec 2026); questions never do.
        assert '<details' not in re.sub(r'<section class="food-section" id="menu".*?</section>', '', text, flags=re.S), (p, 'hidden question')
    # 29 Dec 2026, David: no "Overview" label on any page.
    assert not re.search(r'>\s*Overview\s*<', text), (p, 'Overview label')
    # 1 Jan 2027: stay pages give plain facts, never what a website or listing says, and never hide the questions.
    if name.startswith('accommodation/stays/'):
        assert '<details>' not in text, (p, 'questions must stay open')
        talk = re.search(r'\b(?:the (?:official )?(?:web)?site (?:says|lists|states|describes)|(?:is|are) (?:not )?(?:listed|stated) on the (?:site|pages checked)|pages checked)\b', text, re.I)
        assert not talk, (p, talk and talk.group(0))
    # Every card linking to a beach guide, surf lessons or surf hire shows a photo (David, 29 Dec 2026).
    for card in re.findall(r'<a class="(?:plan-card|nearby-card)[^"]*" href="(?:/guides/[^"#]+/|/surf-(?:lessons|hire)/[^"#]*)".*?</a>', text, re.S):
        assert '<img' in card or '--card-image:url(' in card, (p, card[:120])
    # Each beach has one photo, used everywhere the beach is pictured (David, 29 Dec 2026).
    assert differs_only_by_spares(without_share_photo(text), without_share_photo(add_destination_photos(name, text))), (p, 'beach photo differs from data/destination-photos.json')
    # Every surf school card sits on its beach photo (David, 29 Dec 2026).
    assert differs_only_by_spares(text, add_school_photos(text)), (p, 'school card differs from data/school-photos.json')
    # Surf schools, hire and shops with no page are photo tiles too, not plain text rows (David, 29 Dec 2026).
    assert differs_only_by_spares(text, add_business_photos(name, text)), (p, 'surf business without its photo tile')
    # Every place linked near the bottom of a page shows its photo (David, 29 Dec 2026).
    assert differs_only_by_spares(text, add_place_photos(text)), (p, 'place link without a photo')
    # No page shows the same photo twice (David, 29 Dec 2026).
    assert not repeats(without_speed(text)), (p, 'same photo twice', repeats(without_speed(text)))
    # Region links read "Devon beach guides" (David, 29 Dec 2026).
    assert not re.search(r'>\s*beach guides in [A-Z]', text) and not re.search(r'>\s*Beach guides in ', text), (p, 'beach guides wording')
    # Stay pages link to nearby stays, dog friendly stays and places to eat (David, 2 Jan 2027).
    assert add_stay_links(name, text, root) == text, (p, 'stay links missing')
    # Every page has the same footer (David, 2 Jan 2027).
    assert text.count('<footer class="sb-site-footer">') == text.count(FOOTER) == 1, (p, 'site footer')
    # Every page counts its visitors (master plan BIZ-007).
    assert add_visitor_count(text) == text, (p, 'visitor counting missing')
    # Header photos load first, and Google's fonts never hold up the page (master plan SEO-011).
    assert not header_photo(text), (p, 'header photo is not preloaded')
    assert not re.search(r'(?<!<noscript>)<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">', text), (p, 'fonts hold up the page')
    # Every visitor page has one "Need help?" button above the footer (David, 29 Dec 2026).
    assert text.count(BUTTON) == (0 if name.startswith(NOT_ON) else 1), (p, 'surf trip help button')
    # Stay pages describe the place in paragraphs, with no fact list (David, 28 Dec 2026).
    if name.startswith('accommodation/stays/'):
        assert not re.search(r'>\s*Practical property details|property-fact-grid"', text, re.I), p
    # Beach guides open straight into the text, with no "at a glance" title or tiles.
    if name.startswith('guides/'):
        assert not re.search(r'<h[1-6]\b[^>]*>[^<]*\bat a glance\b|class="dg-glance', text, re.I), p
    if name.startswith(('guides/','surf-lessons/','surf-hire/','surf-shops/')):
        assert not re.search(r'class="[^"]*\b(?:dg-nav|dg-jump|dg-hero-intro|dg-hero-actions)\b', text, re.I), p
        assert not re.search(r'\bcompare (?:surf schools|schools|surf shops|surf hire|surf lessons)\b', text, re.I), p
    url = site+'/'+name.removesuffix('index.html')
    assert url not in urls and text.count('rel="canonical"') == 1, p
    canonical = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', text, re.I)
    assert canonical and canonical.group(1) == url, p
    # 1 January 2027, David: links sent on WhatsApp must show good words and a good photo.
    check_link_preview(root, p, text)
    og_url = re.search(r'<meta\s+property="og:url"\s+content="([^"]*)"', text, re.I)
    if og_url: assert og_url.group(1) == url, (p, og_url.group(1), url)
    for social_key in ('og:title','og:description','twitter:title','twitter:description'):
        social = re.search(r'<meta\s+(?:property|name)="'+re.escape(social_key)+r'"\s+content="([^"]*)"', text, re.I)
        if social: assert social.group(1).strip(), (p, social_key)
    assert len(re.findall(r'<h1\b', text, re.I)) == 1, p
    headings = [int(n) for n in re.findall(r'<h([1-6])\b', text, re.I)]
    for previous, current in zip(headings, headings[1:]):
        assert current <= previous + 1, (p, previous, current)
    title_match = re.search(r'<title>(.*?)</title>', text, re.I|re.S)
    assert title_match and title_match.group(1).strip(), p
    title_key = unescape(title_match.group(1)).strip().casefold()
    # Places David has tried: no "Review" in the title (2 January 2027).
    if is_reviewed(text): assert 'review' not in title_key, p
    desc_key = unescape(desc_match.group(1)).strip().casefold()
    assert title_key not in titles, (p, titles.get(title_key))
    assert desc_key not in descriptions, (p, descriptions.get(desc_key))
    titles[title_key] = p
    descriptions[desc_key] = p
    if name not in NOINDEX_PAGES:
        urls.add(url)
    for raw_schema in re.findall(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', text, re.I|re.S):
        schema = json.loads(raw_schema)
        schema_text = json.dumps(schema, ensure_ascii=False)
        verify(schema_text, p)
        for schema_url in re.findall(r'https://surfbooker\.com/[^"\s<>]*', schema_text):
            assert 'preview.surfbooker.com' not in schema_url.lower(), (p, schema_url)
    for attrs,body in re.findall(r'<form\b([^>]*)>(.*?)</form>',text,re.S|re.I):
        if 'data-netlify' not in attrs: continue
        form_match = re.search(r'\bname="([^"]+)"',attrs)
        assert form_match, p
        form = form_match[1]
        assert 'name="form-name" value="'+form+'"' in body, p
        if re.search(r'\b(enquiry|provider-form)\b', attrs, re.I):
            assert not re.search(r'>\s*Your enquiry\s*<', body, re.I), p
            assert not re.search(r'<button\b[^>]*type="submit"[^>]*>\s*Send enquiry\s*</button>', body, re.I), p
        # Only the intentionally hidden analytics collector has no human labels.
        hidden_analytics = form == 'site-activity' and re.search(r'(?:^|\s)hidden(?:\s|=|$)', attrs, re.I)
        if not hidden_analytics:
            unlabelled = unlabelled_form_controls(body)
            assert not unlabelled, (p, unlabelled[:6])
        forms += 1
# One teal for every clickable button, set once at the end of site-navigation.css (David, 29 Dec 2026).
nav_css = (root/'site-navigation.css').read_text()
assert re.search(r'body :is\(\.btn, \.button, [^{]*\.plan-help-link[^{]*\{\s*background: #40c1c8 !important', nav_css), 'one button colour'
references = {p: page_references(text) for p,text in html_pages}
for p, page in references.items():
    for asset in page.assets:
        target = local_target(root, site, p, asset)
        if target is not None:
            dest, _ = target
            assert dest.is_file(), (p, asset)
    for href in page.links:
        target = local_target(root, site, p, href)
        if target is None:
            continue
        dest, fragment = target
        assert dest.is_file(), (p, href)
        if fragment and dest.suffix == '.html':
            if dest not in references:
                target_ids = page_references(dest.read_text()).ids
            else:
                target_ids = references[dest].ids
            assert fragment in target_ids, (p, href)
locs = [el.text for el in ElementTree.parse(root/'sitemap.xml').iterfind('.//{*}loc')]
assert rendered_noindex == NOINDEX_PAGES, sorted(NOINDEX_PAGES - rendered_noindex)
assert sorted(urls) == sorted(locs), "Sitemap must match the indexable output exactly"
# Explicitly excluded listings are still valid published pages and were
# included in the original minimum inventory.
assert len(urls) + len(rendered_noindex) > 1200, "Published HTML inventory is unexpectedly small"
assert not (root/'CNAME').exists()
assert (root/'robots.txt').read_text().splitlines() == ['User-agent: *','Allow: /','Disallow: /scripts/','Disallow: /data/','Disallow: /docs/', 'Sitemap: '+site+'/sitemap.xml']
print(count,'files',len(urls),'indexable URLs',forms,'Netlify forms including analytics',digest.hexdigest())
