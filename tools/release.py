"""Build solely from reviewed, tracked static sources. Never run legacy generators."""
import re, subprocess, shutil, tempfile, os
from hashlib import sha256
from pathlib import Path
from html import unescape
from xml.sax.saxutils import escape
from urllib.parse import unquote
from release_indexing import NOINDEX_META, NOINDEX_PAGES
from guide_photos import add_guide_photos
from link_previews import add_link_previews
from destination_photos import add_destination_photos
from school_photos import add_business_photos, add_school_photos
from place_photos import add_place_photos
from trip_help import add_trip_help
from page_speed import add_speed, missing, steady_fonts
from site_footer import use_site_footer
from visitor_count import add_visitor_count
from stay_links import add_stay_links
from repeat_photos import swap_repeats
from held_for_now import is_held, remove_held

os.chdir(Path(__file__).resolve().parents[1])
origin = 'https://surfbooker.com'
# Held as plain 404s, with no redirects.
# Carrick Dhu Holiday Park: its operator asked on 16 November 2026 not to be included.
# Emmaus Guest House: the owner emailed on 12 November 2026 to say they no longer
# operate as a B&B and asked not to be listed.
# The Carrick (/accommodation/stays/the-carrick/) is a different, live property.
# 19 December 2026, David: hold four stays until the owners confirm they are trading:
# Mount Haven Hotel (website shows a casino page), Carn Llidi at Lleithyr Farm
# (website redirects elsewhere), Priory View B&B (domain for sale) and Soar Mill
# Cove Hotel (closed until spring 2027). Carn Llidi the hill and Lleithyr Meadow
# campsite are separate and stay live.
# 20 December 2026, David: hold The Worm's Head (Rhossili) while its rooms are
# unavailable. Worm's Head the headland stays live.
# Fistral Beach Hotel and The Esplanade were released on 29 December 2026 (David:
# "fistral pages are good to go").
hold = re.compile(r'new[\W_]*dawn|boringdon[\W_]*hall|budock[\W_]*vean|carrick[\W_]*dhu[\W_]*holiday[\W_]*park|emmaus[\W_]*guest[\W_]*house|mount[\W_]*haven[\W_]*hotel|carn[\W_]*llidi[\W_]*lleithyr|lleithyr[\W_]*farm|priory[\W_]*view|soar[\W_]*mill[\W_]*cove[\W_]*hotel|worms[\W_]*head[\W_]*hotel|hotel[\W_]*california|fort[\W_]*inn[\W_]*rooms', re.I)
def check(name, value):
    match = hold.search(unquote(unescape(value)))
    if match or 'preview.surfbooker.com' in value.lower():
        raise ValueError((name, value[max(0,match.start()-30):match.end()+50] if match else 'preview domain'))


# Normalise only visible copy in recognised enquiry forms. Preserve the
# form markup, submission target, validation and Netlify routing fields.
enquiry_form = re.compile(r'<form\b(?P<attrs>[^>]*)>.*?</form\s*>', re.I | re.S)
enquiry_label = re.compile(r'(>\s*)Your enquiry(\s*<)', re.I)
enquiry_submit = re.compile(r'(<button\b[^>]*\btype=["\x27]submit["\x27][^>]*>\s*)Send enquiry(\s*</button\s*>)', re.I)

def normalise_enquiry(match):
    attrs = match['attrs']
    if not (re.search(r'\bdata-netlify\b', attrs, re.I)
            or re.search(r'\bclass=["\x27][^"\x27]*(?:enquiry|provider-form)', attrs, re.I)):
        return match[0]
    fragment = enquiry_label.sub(r'\g<1>Message\g<2>', match[0])
    # Netlify still receives the honeypot field, but visitors never tab to it.
    if re.search(r'\bnetlify-honeypot=["\x27]bot-field["\x27]', attrs, re.I):
        fragment = re.sub(
            r'(<p\b)( class="sr-only"><label>[^<]*<input\b[^>]*\bname="bot-field"[^>]*>\s*</label>\s*</p>)',
            r'\1 hidden\2', fragment, flags=re.I)
    return enquiry_submit.sub(r'\g<1>Submit\g<2>', fragment)


destination_prefixes = ('guides/', 'surf-lessons/', 'surf-hire/', 'surf-shops/')
# These four blocks are already hidden by the shared editorial CSS. Keep the
# modern footer, hero media/heading and body planning links untouched.
retired_destination_blocks = tuple(
    re.compile(rf'<{tag}\b[^>]*\bclass=["\x27]{css_class}["\x27][^>]*>.*?</{tag}\s*>', re.I | re.S)
    for tag, css_class in (
        ('nav', 'dg-nav'), ('nav', 'dg-jump'),
        ('p', 'dg-hero-intro'), ('div', 'dg-hero-actions'),
    )
)
comparison = re.compile(r'\bcompare (surf schools|schools|surf shops|surf hire|surf lessons)\b', re.I)
comparison_terms = {
    'schools': 'surf schools',
    'surf schools': 'surf schools',
    'surf shops': 'surf shops',
    'surf hire': 'surf hire',
    'surf lessons': 'surf lessons',
}
anchor_copy = re.compile(r'(<a\b[^>]*>)([^<]*)(</a\s*>)', re.I)
description_meta = re.compile(
    r'<meta\b(?=[^>]*\b(?:name|property)=["\x27](?:description|og:description|twitter:description)["\x27])[^>]*>',
    re.I,
)
meta_content = re.compile(r'(\bcontent=)(["\x27])(.*?)\2', re.I)

def update_comparison_copy(text):
    def replace(match):
        verb = 'Find' if match[0][0].isupper() else 'find'
        return f'{verb} {comparison_terms[match[1].lower()]}'
    return comparison.sub(replace, text)

def normalise_destination(content):
    for block in retired_destination_blocks:
        content = block.sub('', content)
    content = anchor_copy.sub(lambda m: m[1] + update_comparison_copy(m[2]) + m[3], content)
    return description_meta.sub(
        lambda tag: meta_content.sub(lambda m: m[1] + m[2] + update_comparison_copy(m[3]) + m[2], tag[0]),
        content,
    )

def normalise_editorial_markup(name, content):
    content = enquiry_form.sub(normalise_enquiry, content)
    if name.startswith(destination_prefixes):
        content = normalise_destination(content)
    content = re.sub(r'(<a\b[^>]*\shref="/list-your-school/"[^>]*>)\s*(?:List or upgrade your surf school|List your surf business)\s*(</a>)',
                     r'\g<1>List your business\2', content, flags=re.I)
    # 27 December 2026, David: each business type has its own listing page under
    # /list-your-business/. Lesson pages link to the surf school one.
    if name.startswith('surf-lessons/'):
        content = re.sub(
            r'(<a\b[^>]*\shref=")/list-your-school/("[^>]*>\s*Add or update your listing\s*</a>)',
            r'\g<1>/list-your-business/surf-school/\2', content, flags=re.I)
    for old, new in (('/list-your-accommodation/', '/list-your-business/accommodation/'),
                     ('/list-your-school/', '/list-your-business/')):
        content = re.sub(rf'(<a\b[^>]*\shref="){old}(")', rf'\g<1>{new}\2', content, flags=re.I)
    return content

# Beach-specific RNLI lifeguard patrol pages and the RNLI beach-safety page are
# the only general outbound links kept (David, 18 Dec 2026). All other outbound
# links are still stripped, apart from the credit links below.
rnli_link = re.compile(r'https://rnli\.org/(?:find-my-nearest/lifeguarded-beaches/[a-z0-9-]+(?:/[a-z0-9-]+)?/?|water-safety/beach-safety/?)$')

# Paid Featured profiles keep one link to the business's own website; Standard
# listings keep none (David, 27 Dec 2026). Add each profile when it goes live:
# {'surf-schools/example/index.html': 'https://www.example.co.uk/'}
featured_websites = {}

# Stays with a "Visit the official website" link in the header photo, as on the
# Esplanade and Fistral Beach Hotel pages (David asked for Rwts, 28 Dec 2026,
# and Newberry Beach Lodge, 29 Dec 2026).
official_sites = {
    'accommodation/stays/rwts-rooms-and-resto/index.html': 'https://www.rwts.uk/',
    'accommodation/stays/newberry-beach-lodge/index.html': 'https://www.newberrybeachlodge.co.uk/',
    'accommodation/stays/fistral-beach-hotel-and-spa/index.html': 'https://fistralbeachhotel.co.uk/',
    'accommodation/stays/the-esplanade-hotel/index.html': 'https://esplanadehotelnewquay.co.uk/',
}

def keep_or_strip_link(name, credit_links, match):
    url = match[1]
    if url in credit_links or rnli_link.match(url) or url == official_sites.get(name):
        return match[0]
    if url == featured_websites.get(name):
        # Paid links must be marked as sponsored for Google.
        return f'<a href="{url}" rel="sponsored noopener">{match[2]}</a>'
    return match[2]

# CSS and scripts are cached for a day, so their address changes with their content.
# Without this a returning visitor can get a new page with yesterday's styling
# (area page photos stopped short of their tile on 30 December 2026).
local_asset = re.compile(r'(<(?:link|script)\b[^>]*\b(?:href|src)=")(/[^"?#]+\.(?:css|js))(?:\?[^"#]*)?"', re.I)

def version_assets(s, root, seen=None):
    seen = {} if seen is None else seen
    def add(match):
        url = match[2]
        if url not in seen:
            seen[url] = sha256((root/unquote(url).lstrip('/')).read_bytes()).hexdigest()[:10]
        return f'{match[1]}{url}?v={seen[url]}"'
    return local_asset.sub(add, s)

def render(name, s, route):
    s = normalise_editorial_markup(name, s)
    s = re.sub(r'<a\b[^>]*href="[^"]*"[^>]*>.*?</a>',lambda m: '' if hold.search(m[0].split('>')[0]) else m[0],s,flags=re.S|re.I)
    s = s.replace('fistral-beach-surfers-sunset-', 'lic-cornwall-fistral-beach-')
    s = re.sub(r'<p class="dg-(?:hero-credit|credits)">[^\n]*?The Esplanade Hotel.*?</p>','<p class="dg-credits"><a href="/image-credits/">Image credits</a></p>',s)
    s = re.sub(r'<meta\s+name="robots"[^>]+>', '', s,flags=re.I)
    if name == '404.html' or name in NOINDEX_PAGES:
        s = s.replace('</head>', NOINDEX_META + '</head>')
    elif 'noindex' in s.lower() or 'nofollow' in s.lower():
        raise ValueError(name)
    s = re.sub(r'<link rel="canonical"[^>]+>',f'<link rel="canonical" href="{origin}{route}">',s)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*',rf'\g<1>{origin}{route}',s)
    if name == 'accommodation/stays/rwts-rooms-and-resto/index.html':
        s = s.replace('Organic <span>New Dawn products.</span>', 'organic products.')
        s = re.sub(r'^.*(?:newdawnorganic|rwts-newdawn-link).*$', '', s, flags=re.M)
    # Preserve only the verified Holywell photo attribution links on the credits page.
    credit_links = {
        'https://creativecommons.org/licenses/by-sa/3.0/',
        'https://commons.wikimedia.org/wiki/File:Holywell_Bay.jpg',
    } if name == 'image-credits/index.html' else set()
    s = re.sub(r'<a\b[^>]*href="((?:https?:)?//(?!surfbooker\.com/)[^"]+)"[^>]*>(.*?)</a>',
               lambda match: keep_or_strip_link(name, credit_links, match),
               s, flags=re.S|re.I)
    return s

def build(out):
    urls, moves = [], {}
    rendered_noindex = set()
    rules=Path('release/redirects').read_text()
    aliases={a+'/':b for a,b in re.findall(r'^(/surf-[^ *]+) +(/[^ ]+) 301!',rules,re.M)}
    for path in Path('guides').glob('*/index.html'):
        text=path.read_text()
        if 'http-equiv="refresh"' in text:
            aliases['/'+str(path.parent)+'/']=re.search(r'url=([^"]+)',text,re.I)[1]
    for name in sorted(subprocess.check_output(['git','ls-files','-z']).decode().split('\0')):
        src=Path(name)
        if src.suffix.lower() not in '.html .css .js .webp .jpg .jpeg .avif .png .ico'.split(): continue
        if hold.search(unquote(name)) or 'fistral-beach-surfers-sunset-' in name or is_held(name): continue
        dest=out/name
        dest.parent.mkdir(exist_ok=True,parents=True)
        if src.is_symlink(): raise ValueError(name)
        if src.suffix!='.html':
            if src.suffix in ('.js','.css'): check(name,src.read_text())
            if src.suffix in ('.css','.js'):
                dest.write_text(add_destination_photos(name, src.read_text().replace('fistral-beach-surfers-sunset-', 'lic-cornwall-fistral-beach-')) if name == 'surf-destinations.js' else src.read_text().replace('fistral-beach-surfers-sunset-', 'lic-cornwall-fistral-beach-'))
            else: shutil.copyfile(src,dest)
            continue
        route='/'+name.removesuffix('index.html')
        s=remove_held(name,src.read_text())
        if re.search('http-equiv="refresh"',s,re.I):
            moves[route]=re.search(r'url=([^"]+)',s,re.I)[1]
            continue
        if route in aliases: continue
        if name in NOINDEX_PAGES:
            rendered_noindex.add(name)
        elif name != '404.html':
            urls.append(route)
        for old,new in aliases.items():
            if old in s: s=s.replace(old,new)
        s=add_business_photos(name,add_school_photos(add_place_photos(add_destination_photos(name,add_guide_photos(name,render(name,s,route))))))
        s=use_site_footer(s)
        s=add_visitor_count(s)
        s=add_trip_help(name,s)
        s=add_stay_links(name,s)
        s=swap_repeats(name,s)
        check(name,s)
        dest.write_text(s)
    # After every photo swap, so the shared photo is the page's final one.
    add_link_previews(out)
    # After every photo swap, so the header photo is the page's final one.
    for page in out.rglob('*.html'):
        page.write_text(add_speed(page.read_text(), out))
    for sheet in out.glob('*.css'):
        sheet.write_text(steady_fonts(sheet.read_text()))
    if missing: print('No 800px copy, run tools/page_speed.py on:', *map(repr, sorted(missing)))
    # Last, so each version matches the finished file.
    versions = {}
    for page in out.rglob('*.html'):
        page.write_text(version_assets(page.read_text(), out, versions))
    if rendered_noindex != NOINDEX_PAGES:
        raise ValueError(('missing noindex pages', sorted(NOINDEX_PAGES - rendered_noindex)))
    rules=Path('release/redirects').read_text()
    for old,new in sorted(moves.items()):
        if new not in urls or old in urls: raise ValueError((old,new))
        rules+=f'{old} {new} 301!\n'
    check('redirects',rules)
    (out/'_redirects').write_text(rules)
    robots=Path('release/robots').read_text()
    check('robots.txt',robots)
    if 'Allow: /' not in robots.splitlines() or 'Disallow: /' in robots.splitlines():
        raise ValueError('Unexpected robots policy')
    (out/'robots.txt').write_text(robots)
    for rule in rules.splitlines():
        if rule.startswith('/') and '301' in rule:
            old,new,status=rule.split()
            if not (out/new.lstrip('/')).exists() or old.rstrip('/*')+'/' in urls:
                raise ValueError(rule)
    shutil.copyfile('vendor/leaflet/LICENSE',out/'vendor/leaflet/LICENSE')
    xml='<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{origin}{escape(u)}</loc></url>\n' for u in urls)+'</urlset>\n'
    check('sitemap',xml)
    (out/'sitemap.xml').write_text(xml)
    print(len(urls),'URLs,',len(moves),'converted redirects')

if __name__=='__main__':
    if os.getenv('NETLIFY') and (os.getenv('CONTEXT'), os.getenv('BRANCH')) != ('production','main'):
        raise SystemExit('Refusing indexable output outside the production main context')
    with tempfile.TemporaryDirectory(dir='.') as tmp:
        from audit_site import run
        build(Path(tmp))
        run(Path(tmp),Path('dist-audit.csv'),True)
        if Path('dist').exists(): shutil.rmtree('dist')
        Path(tmp).rename('dist')
