"""Get the header photo and text on screen sooner (master plan SEO-011).

On every page: Google's font file no longer holds up the first paint (the fonts already swap in when ready).
On pages whose header photo is a CSS background: the browser is told about the photo at once, and phones
get an 800px copy. If release.py says a copy is missing, run: python3 tools/page_speed.py <photo> ..."""
import re, sys
from pathlib import Path
from urllib.parse import unquote

FONTS = re.compile(r'<link href="(https://fonts\.googleapis\.com/css2[^"]+)" rel="stylesheet">')
VARIABLE = re.compile(r'<(?:header|section|div)\b[^>]*?class="((?:photo|school|hire|lesson|simple)-hero)\b([^"]*)"[^>]*?style="[^"]*?(--(?:[a-z]+-)?hero-image):\s*url\([\'"]?([^\'")]+)[\'"]?\)')
RULE = re.compile(r'(?m)^\s*(\.destination-hero|\.hero)\s*\{([^{}]*url\([\'"]?([^\'")]+)[\'"]?\)[^{}]*)\}')
LAYER = re.compile(r'(?:linear|radial)-gradient\((?:[^()]|\([^()]*\))*\)|url\([^)]*\)')
STACK = re.compile(r'(["\'])Space Grotesk\1(?=\s*,(?!\s*SbArial))')
SMALL_ENOUGH = 70_000
missing = set()


def small_name(url):
    """/img/x-1200.webp -> /img/x-800.webp; names without a size get -800 added."""
    stem = re.sub(r'-(?:9|1\d|2\d)\d\d$', '', url.rsplit('.', 1)[0])
    return stem + '-800.webp'


def steady_fonts(text):
    """Name the matching stand-in fonts (top of site-navigation.css) after Space Grotesk."""
    return STACK.sub(lambda m: f'{m[0]}, SbArial, SbRoboto', text)


def header_photo(text):
    """(photo, how to swap it on phones) for a header photo set in CSS, or None."""
    if re.search(r'<link[^>]*rel="preload"[^>]*as="image"', text): return None
    found = VARIABLE.search(text)
    if found and 'business-listing-hero' not in found[2]:
        return found[4], lambda small: f'.{found[1]}{{{found[3]}:url("{small}")!important}}'
    found = RULE.search(text)
    if found and re.search(rf'class="{found[1][1:]}["\s]', text):
        layers = LAYER.findall(found[2])
        return found[3], lambda small: 'body %s{background-image:%s}' % (
            found[1], ','.join(f'url("{small}")' if layer.startswith('url(') else layer for layer in layers))
    return None


def add_speed(text, root):
    text = steady_fonts(text)
    text = FONTS.sub(lambda m: f'<link href="{m[1]}" rel="stylesheet" media="print" onload="this.media=\'all\'">'
                               f'<noscript>{m[0]}</noscript>', text) if 'media="print" onload' not in text else text
    hero = header_photo(text)
    if not hero: return text
    photo, swap = hero
    full, small = root / unquote(photo).lstrip('/'), small_name(photo)
    if not full.exists(): return text
    big = full.stat().st_size > SMALL_ENOUGH
    if big and not (root / unquote(small).lstrip('/')).exists():
        missing.add(unquote(photo).lstrip('/')); big = False
    if big:
        add = (f'<link rel="preload" as="image" href="{small}" media="(max-width: 700px)" fetchpriority="high">'
               f'<link rel="preload" as="image" href="{photo}" media="(min-width: 701px)" fetchpriority="high">')
        where = f'<style>@media (max-width: 700px){{{swap(small)}}}</style>'
    else:
        add, where = f'<link rel="preload" as="image" href="{photo}" fetchpriority="high">', ''
    at = re.search(r'<title\b', text).start()
    return (text[:at] + add + text[at:]).replace('</head>', where + '</head>', 1)


def without_speed(text):
    """The page without the phone copy of its header photo, which is the same photo, not a repeat."""
    return re.sub(r'<style>@media \(max-width: 700px\)\{(?:body )?\.[a-z-]*hero\{.*?</style></head>', '</head>', text, flags=re.S)


if __name__ == '__main__':
    from PIL import Image
    for name in sys.argv[1:]:
        photo = Image.open(name).convert('RGB')
        small = Path(small_name(name))
        photo = photo.resize((800, round(photo.height * 800 / photo.width)), Image.LANCZOS)
        for quality in (74, 62, 50):
            photo.save(small, 'WEBP', quality=quality, method=6)
            if small.stat().st_size < 75_000: break
        print(small, Path(name).stat().st_size // 1024, 'KB ->', small.stat().st_size // 1024, 'KB, now git add it')
