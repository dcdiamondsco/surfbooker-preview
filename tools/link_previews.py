"""What a shared link shows in WhatsApp and elsewhere (David, 1 January 2027).

Runs on the finished pages. Every page gets a JPG share photo cropped to 1200 x 630 from
the photo it already names, a share title without "| Surfbooker" or the search-only tail,
and a description that ends on a whole sentence. Meta asks for a photo under 600 KB and at
least 300 px wide, and for a title without branding. Google titles are not changed.
Needs Pillow (pip install pillow).
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from html import escape, unescape
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote
import json
import re

SITE = 'https://surfbooker.com'
WIDTH, HEIGHT = 1200, 630
MAX_BYTES = 290_000
# Small upright share photos, each swapped for a wider copy of the same photo.
BETTER = {
    'img/social/lineup-755c46aca8ad.jpg': 'img/place-cards/lineup.webp',
    'img/social/surfers-on-beach-fe103f313f07.jpg': 'img/place-cards/surfers-on-beach.webp',
    'img/social/surfer-on-wave-2-c4b90de0a7b8.jpg': 'img/place-cards/surfer-on-wave-2.webp',
    'img/social/surfer-on-water-ariel-41355f22d8ab.jpg': 'images/Surfer on water ariel.avif',
}
FIXES = json.loads((Path(__file__).parents[1] / 'data/share-text.json').read_text())
CUT = set(FIXES['cut'])
JOINING = re.compile(r'\b(?:the|a|an|and|or|with|of|to|for|by|from|near|(?<!it )is|are|was|has|have|its|their|plus|when|some)\.$')
SENTENCE_END = re.compile(r'(?<=[.!?…])(?<!Ho!)\s+')


def meta(text, key):
    found = re.search(rf'<meta\s+(?:property|name)="{key}"\s+content="([^"]*)"', text)
    return unescape(found[1]) if found else ''


def put(text, key, value):
    value = escape(str(value), quote=True)
    pattern = rf'(<meta\s+(?:property|name)="{key}"\s+content=")[^"]*'
    if re.search(pattern, text):
        return re.sub(pattern, lambda m: m[1] + value, text)
    kind = 'name' if key.startswith('twitter:') else 'property'
    return text.replace('</head>', f'<meta {kind}="{key}" content="{value}">\n</head>', 1)


def good_text(name, description):
    """Mend descriptions that stop mid-sentence, and the ones written for us rather than readers."""
    old, new = FIXES['pages'].get(name, (None, None))
    if description == old:
        return new
    enquiry = re.fullmatch(r'Send a Surfbooker accommodation enquiry about (.+), listed for trips based around (.+)\. No external booking links or unconfirmed availability\.', description)
    if enquiry:
        return f'{enquiry[1]} is a place to stay for trips to {enquiry[2]}. See where it is and the beaches nearby.'
    hire = re.fullmatch(r'(.+) surf-hire details on Surfbooker, including equipment, published pricing, collection context and source links\.', description)
    if hire:
        return f'Surf hire from {hire[1]}: the kit they rent and where to find them.'
    description = re.sub(r'\.\.$', '.', description.strip())
    parts = SENTENCE_END.split(description)
    while len(parts) > 1 and parts[-1] in CUT:
        parts.pop()
    description = ' '.join(parts)
    return description if re.search(r'[.!?…]$', description) else description + '.'


def looks_cut(description):
    """A very short last sentence, or one ending on a joining word, is nearly always a cut."""
    parts = SENTENCE_END.split(description)
    last = parts[-1]
    return (len(parts) > 1 and len(last.split()) < 3 and not last.startswith('No ') and len(description) > 95) or bool(JOINING.search(description))


def share_title(title):
    title = re.sub(r'\s*\|\s*Surfbooker\s*$', '', title)
    title = re.sub(r': (?:Review & )?(?:Menu & )?(?:Menu|Opening Times)$', '', title)
    return re.sub(r': Rooms, (?:Location|Reviews) & Nearby Surf$', '', title)


def jpeg(path):
    from PIL import Image, ImageOps
    with Image.open(path) as source:
        picture = ImageOps.exif_transpose(source).convert('RGB')
    width = min(WIDTH, picture.width, round(picture.height * WIDTH / HEIGHT))
    picture = ImageOps.fit(picture, (width, round(width * HEIGHT / WIDTH)), Image.Resampling.LANCZOS)
    for quality in (80, 72, 64, 55):
        data = BytesIO()
        picture.save(data, 'JPEG', quality=quality, optimize=True, progressive=True)
        if data.tell() <= MAX_BYTES:
            break
    return data.getvalue(), picture.size


def local(url):
    path = unquote(re.sub(r'^https://(?:preview\.)?surfbooker\.com', '', url).split('?')[0]).lstrip('/')
    return BETTER.get(path, path)


def largest(out, path):
    """The widest copy of the same photo: name-640.webp may have a name-1200.webp beside it."""
    match = re.fullmatch(r'(.+)-(\d+)(\.\w+)', path)
    if not match:
        return path
    folder = (out / path).parent
    stem = Path(match[1]).name
    sizes = [(int(m[1]), p) for p in folder.glob('*' + match[3])
             if (m := re.fullmatch(re.escape(stem) + r'-(\d+)' + re.escape(match[3]), p.name)) and int(m[1]) <= 2400]
    return max(sizes)[1].relative_to(out).as_posix() if sizes else path


def without_share_photo(text):
    return re.sub(r'<meta\s+(?:property|name)="(?:og|twitter):image[^>]*>\s*', '', text)


def add_link_previews(out, site=SITE):
    """Pass site='https://preview.surfbooker.com' for the preview, so its links show a photo before a publish."""
    out = Path(out)
    pages = {p: p.read_text() for p in sorted(out.rglob('*.html'))}
    pages = {p: t for p, t in pages.items() if meta(t, 'og:image')}
    wanted = sorted({local(meta(t, 'og:image')) for t in pages.values()})
    folder = out / 'img/share'
    folder.mkdir(parents=True, exist_ok=True)

    def make(path):
        data, size = jpeg(out / largest(out, path))
        stem = re.sub(r'-\d+$', '', re.sub(r'[^a-z0-9]+', '-', Path(path).stem.lower()).strip('-'))
        name = f'{stem}-{sha256(data).hexdigest()[:8]}.jpg'
        (folder / name).write_bytes(data)
        return path, (f'/img/share/{name}', size)

    with ThreadPoolExecutor() as pool:
        share = dict(pool.map(make, wanted))
    for page, text in pages.items():
        url, (width, height) = share[local(meta(text, 'og:image'))]
        title = share_title(meta(text, 'og:title'))
        old = meta(text, 'description')
        name = page.relative_to(out).as_posix()
        new, social = good_text(name, old), good_text(name, meta(text, 'og:description'))
        alt = meta(text, 'og:image:alt') or title
        for key, value in (('description', new), ('og:description', social), ('twitter:description', social),
                           ('og:title', title), ('twitter:title', title), ('twitter:card', 'summary_large_image'),
                           ('og:image', site + url), ('twitter:image', site + url), ('og:image:type', 'image/jpeg'),
                           ('og:image:width', width), ('og:image:height', height),
                           ('og:image:alt', alt), ('twitter:image:alt', alt)):
            text = put(text, key, value)
        page.write_text(text)
    print(len(share), 'share photos for', len(pages), 'pages')


def check_link_preview(out, page, text):
    """For verify_output.py: the finished page must share well."""
    from PIL import Image
    title, description, image = (meta(text, k) for k in ('og:title', 'og:description', 'og:image'))
    assert title and not title.endswith('| Surfbooker'), (page, 'share title', title)
    for words in (description, meta(text, 'description')):
        assert re.search(r'[.!?…]$', words) and not looks_cut(words), (page, 'share text is cut off', words)
    assert re.fullmatch(re.escape(SITE) + r'/img/share/[a-z0-9-]+\.jpg', image), (page, 'share photo', image)
    path = Path(out) / image.removeprefix(SITE + '/')
    assert path.stat().st_size <= 300_000, (page, 'share photo is too heavy for WhatsApp', image)
    with Image.open(path) as photo:
        assert photo.width >= 300 and abs(photo.width / photo.height - WIDTH / HEIGHT) < .02, (page, image, photo.size)
        assert meta(text, 'og:image:width') == str(photo.width) and meta(text, 'og:image:height') == str(photo.height), page
    assert meta(text, 'og:image:alt'), (page, 'share photo alt')
