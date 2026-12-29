from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image, ImageOps
from io import BytesIO
import re, time

photos = [
    dict(slug="combe-martin", url="https://upload.wikimedia.org/wikipedia/commons/7/73/Combe_Martin_Panorama_%287338286364%29.jpg",
         author="xlibber", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0/",
         page="https://commons.wikimedia.org/wiki/File:Combe_Martin_Panorama_(7338286364).jpg",
         alt="Panoramic view of Combe Martin Bay and the wooded North Devon coastline"),
    dict(slug="freshwater-west", url="https://upload.wikimedia.org/wikipedia/commons/b/b8/Freshwater_West_-_a_perfect_beach_with_no_people_-_geograph.org.uk_-_8362826.jpg",
         author="David Medcalf", license="CC BY-SA 2.0", license_url="https://creativecommons.org/licenses/by-sa/2.0/",
         page="https://commons.wikimedia.org/wiki/File:Freshwater_West_-_a_perfect_beach_with_no_people_-_geograph.org.uk_-_8362826.jpg",
         alt="Freshwater West beach at low tide, with dunes and Atlantic surf")
]
for p in photos:
    req = Request(p["url"], headers={"User-Agent": "SurfbookerPreview/1.0 (surfbooker.com; hello@surfbooker.com)"})
    for attempt in range(4):
        try:
            with urlopen(req, timeout=90) as response:
                data = response.read()
            im = ImageOps.exif_transpose(Image.open(BytesIO(data))).convert("RGB")
            break
        except Exception:
            if attempt == 3: raise
            time.sleep(5 * (attempt + 1))
    if im.width < 2400: raise ValueError("Unexpectedly small source image")
    out = Path("img") / "hero-photos"
    out.mkdir(parents=True, exist_ok=True)
    widths = [800, 1600, 2400]
    urls = []
    for w in widths:
        h = round(im.height * w / im.width)
        filename = f'{p["slug"]}-{w}.webp'
        im.resize((w,h), Image.Resampling.LANCZOS).save(out / filename, "WEBP", quality=88, method=6)
        urls.append(("/img/hero-photos/" + filename, w))
    srcset = ", ".join(f"{url} {w}w" for url,w in urls)
    page = Path("guides") / p["slug"] / "index.html"
    html = page.read_text(encoding="utf-8")
    hero = f'<figure class="dg-hero-media"><img src="{urls[1][0]}" srcset="{srcset}" sizes="100vw" width="1600" height="{round(im.height*1600/im.width)}" alt="{p["alt"]}" loading="eager" decoding="async" fetchpriority="high" style="object-position:center center"></figure>'
    html, n = re.subn(r'<figure class="dg-hero-media">.*?</figure>', lambda _: hero, html, count=1, flags=re.S)
    if n != 1: raise ValueError("Hero not found: " + p["slug"])
    preload = f'<link rel="preload" as="image" imagesrcset="{srcset}" imagesizes="100vw" fetchpriority="high">'
    html = re.sub(r'<link rel="preload" as="image"[^>]*>', lambda _: preload, html, count=1)
    credit = f'<p class="dg-hero-credit">Photo: <a href="{p["page"]}">{p["author"]}</a>, <a href="{p["license_url"]}">{p["license"]}</a> via Wikimedia Commons · resized and cropped</p>'
    html, n = re.subn(r'<p class="dg-hero-credit">.*?</p>', lambda _: credit, html, count=1, flags=re.S)
    if n != 1: raise ValueError("Credit not found")
    html = re.sub(r'https://surfbooker.com/img/lic-uk-destinations-' + p["slug"] + r'-640\.webp', "https://surfbooker.com" + urls[1][0], html)
    html = re.sub(r'(<meta (?:property|name)="(?:og:image:alt|twitter:image:alt)" content=")[^"]*', lambda m: m.group(1) + p["alt"], html)
    html = re.sub(r'(<meta property="og:image:width" content=")\d+', r'\g<1>1600', html)
    html = re.sub(r'(<meta property="og:image:height" content=")\d+', lambda m: m.group(1) + str(round(im.height*1600/im.width)), html)
    page.write_text(html, encoding="utf-8")
    print("Replaced", p["slug"], im.size)
