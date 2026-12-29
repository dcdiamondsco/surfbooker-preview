"""Create gently denoised responsive photo variants without upscaling originals."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
import hashlib
import re
from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "img" / "clean"
OUT.mkdir(parents=True, exist_ok=True)
TAG = re.compile(r"<img\b[^>]*>", re.I)
ATTR = re.compile(r"""([\w:-]+)\s*=\s*(["'])(.*?)\2""", re.S)
SUFFIX = re.compile(r"-(?:\d{3,4})(?=\.[^.]+$)")
CACHE = {}
EXT = {".jpg", ".jpeg", ".png", ".webp", ".avif"}

def local_path(value, page):
    url = urlsplit(value)
    if url.scheme or url.netloc or not url.path:
        return None
    p = (ROOT / unquote(url.path.lstrip("/")) if url.path.startswith("/")
         else page.parent / unquote(url.path)).resolve()
    if not p.is_relative_to(ROOT) or p.suffix.lower() not in EXT or not p.is_file():
        return None
    return p

def variants(source):
    stem = SUFFIX.sub("", source.stem)
    paths = [source]
    for p in source.parent.glob(stem + "-*"):
        if p.suffix.lower() in EXT and SUFFIX.sub("", p.stem) == stem:
            paths.append(p)
    return paths

def prepare(paths):
    valid = []
    for p in set(paths):
        try:
            with Image.open(p) as im:
                if im.width >= 400 and im.height >= 220:
                    valid.append((im.width * im.height, p))
        except (OSError, ValueError):
            pass
    if not valid:
        return None
    source = max(valid, key=lambda x: x[0])[1]
    if source in CACHE:
        return CACHE[source]
    key = hashlib.sha256(str(source.relative_to(ROOT)).encode()).hexdigest()[:16]
    existing = []
    for p in OUT.glob(f"{key}-*.webp"):
        m = re.fullmatch(r"[0-9a-f]+-(\d+)\.webp", p.name)
        if m:
            existing.append((int(m.group(1)), "/" + p.relative_to(ROOT).as_posix()))
    if existing:
        CACHE[source] = sorted(existing)
        return CACHE[source]
    with Image.open(source) as raw:
        im = ImageOps.exif_transpose(raw).convert("RGB")
        # A light filter reduces high-frequency noise while retaining detail.
        im = im.filter(ImageFilter.GaussianBlur(0.42))
        width, height = im.size
        key = hashlib.sha256(str(source.relative_to(ROOT)).encode()).hexdigest()[:16]
        sizes = sorted({min(width, n) for n in (800, 1600)})
        result = []
        for w in sizes:
            h = round(height * w / width)
            target = OUT / f"{key}-{w}.webp"
            resized = im if w == width else im.resize((w, h), Image.Resampling.LANCZOS)
            resized.save(target, "WEBP", quality=86, method=5)
            result.append((w, "/" + target.relative_to(ROOT).as_posix()))
        CACHE[source] = result
        return result

def process(page):
    html = page.read_text(encoding="utf-8")
    def replace(match):
        tag = match.group()
        attrs = {m.group(1).lower(): m.group(3) for m in ATTR.finditer(tag)}
        src = local_path(attrs.get("src", ""), page)
        if not src or "/clean/" in src.as_posix() or re.search(r"logo|favicon|icon|brand|wordmark", src.name, re.I):
            return tag
        paths = variants(src)
        for item in attrs.get("srcset", "").split(","):
            bits = item.strip().split()
            if bits:
                p = local_path(bits[0], page)
                if p:
                    paths.append(p)
        result = prepare(paths)
        if not result:
            return tag
        tag = ATTR.sub(lambda m: "" if m.group(1).lower() in ("src", "srcset", "sizes") else m.group(), tag)
        srcset = ", ".join(f"{url} {w}w" for w, url in result)
        sizes = attrs.get("sizes", "100vw")
        # Preserve existing sizing hints and all other image attributes.
        return tag[:-1].rstrip().removesuffix("/").rstrip() + f' src="{result[-1][1]}" srcset="{srcset}" sizes="{sizes}">'
    updated = TAG.sub(replace, html)
    if updated != html:
        page.write_text(updated, encoding="utf-8")

for page in ROOT.rglob("*.html"):
    if not any(part in {".git", "dist", "node_modules", "vendor"} for part in page.relative_to(ROOT).parts):
        process(page)
print(f"Prepared {len(CACHE)} unique photos")
