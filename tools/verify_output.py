"""Independent post-build checks and reproducible output digest."""
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree
import re, json
from urllib.parse import unquote, urlsplit
from html import unescape
root = Path('dist')
site = 'https://surfbooker.com'
blocked = re.compile('newdawn|esplanadehotel|fistralbeachhotel|previewsurfbooker|boringdonhall|budockvean')
def verify(text, path):
    normalized = re.sub('[^a-z]', '', unquote(unescape(text)).lower())
    if blocked.search(normalized):
        raise ValueError(path)
def local_target(href):
    u = urlsplit(unescape(href))
    if u.scheme and u.scheme not in ('http','https'): return None
    if u.netloc and u.netloc not in ('surfbooker.com','www.surfbooker.com'): return None
    path = unquote(u.path).lstrip('/')
    target = root / path
    if not target.suffix: target = target / 'index.html'
    return target, unquote(u.fragment)
urls = set()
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
    if p.suffix != '.html': continue
    if name == '404.html':
        assert 'noindex' in text
        continue
    html_pages.append((p,text))
    lang = re.search(r'<html\b[^>]*\blang="([^"]+)"', text, re.I)
    assert lang and lang.group(1).lower() == 'en-gb', (p, lang.group(1) if lang else None)
    page_ids = re.findall(r'\bid="([^"]+)"', text, re.I)
    assert len(page_ids) == len(set(page_ids)), p
    for img in re.findall(r'<img\b[^>]*>', text, re.I):
        assert re.search(r'\balt="[^"]*"', img, re.I), (p, img[:160])
    assert 'noindex' not in text.lower() and 'nofollow' not in text.lower(), p
    desc_match = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', text, re.I)
    assert desc_match and desc_match.group(1).strip(), p
    assert not re.search(r'\b(?:and|with|including|or|the|to|for|its|a|an|across|from|near|beside|between|into|over|under|around|about|at|by|in|on|of)\.$', desc_match.group(1), re.I), p
    if name.startswith('accommodation/stays/') and re.search(r'\bReview pending\b', text, re.I):
        head = text.split('</head>',1)[0]
        assert not re.search(r'\b(?:our review|reviewed by Surfbooker|Surfbooker review|reviews?\b)', head, re.I), p
    assert text.count('id="main"') == 1 and text.count('href="#main"') == 1, p
    if name.startswith(('guides/','surf-lessons/','surf-hire/','surf-shops/')):
        assert not re.search(r'class="[^"]*\b(?:dg-nav|dg-jump|dg-hero-intro|dg-hero-actions)\b', text, re.I), p
        assert not re.search(r'\bcompare (?:surf schools|schools|surf shops|surf hire|surf lessons)\b', text, re.I), p
    url = site+'/'+name.removesuffix('index.html')
    assert url not in urls and text.count('rel="canonical"') == 1, p
    canonical = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', text, re.I)
    assert canonical and canonical.group(1) == url, p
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
    desc_key = unescape(desc_match.group(1)).strip().casefold()
    assert title_key not in titles, (p, titles.get(title_key))
    assert desc_key not in descriptions, (p, descriptions.get(desc_key))
    titles[title_key] = p
    descriptions[desc_key] = p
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
        for control in re.findall(r'<(?:input|textarea|select)\\b[^>]*>', body, re.I):
            if re.search(r'\\btype="(?:hidden|submit|button|reset)"', control, re.I): continue
            if re.search(r'\\btype="checkbox"', control, re.I): continue
            cid = re.search(r'\\bid="([^"]+)"', control, re.I)
            named = re.search(r'\\b(?:aria-label|aria-labelledby)="[^"]+"', control, re.I)
            labelled = bool(cid and re.search(r'<label\\b[^>]*\\bfor="'+re.escape(cid.group(1))+r'"', body, re.I))
            assert labelled or named, (p, control[:180])
        forms += 1
for p,text in html_pages:
    for asset in re.findall(r'<(?:img|script|source)\b[^>]*\bsrc="([^"]+)"', text, re.I):
        target = local_target(asset)
        if target is not None:
            dest, _ = target
            assert dest.exists(), (p, asset)
    for href in re.findall(r'<a\b[^>]*\bhref="([^"]+)"', text, re.I):
        target = local_target(href)
        if target is None: continue
        dest, fragment = target
        assert dest.exists(), (p, href)
        if fragment and dest.suffix == '.html':
            dest_text = dest.read_text()
            assert re.search(r'\bid="'+re.escape(fragment)+r'"', dest_text, re.I), (p, href)
locs = [el.text for el in ElementTree.parse(root/'sitemap.xml').iterfind('.//{*}loc')]
assert sorted(urls) == sorted(locs) and len(urls)>1200
assert not (root/'CNAME').exists()
assert (root/'robots.txt').read_text().splitlines() == ['User-agent: *','Allow: /','Disallow: /scripts/','Disallow: /data/','Disallow: /docs/', 'Sitemap: '+site+'/sitemap.xml']
print(count,'files',len(urls),'indexable URLs',forms,'Netlify forms including analytics',digest.hexdigest())
