"""Independent post-build checks and reproducible output digest."""
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree
import re
from urllib.parse import unquote
from html import unescape
root = Path('dist')
site = 'https://surfbooker.com'
blocked = re.compile('newdawn|esplanadehotel|fistralbeachhotel|previewsurfbooker|boringdonhall|budockvean')
def verify(text, path):
    normalized = re.sub('[^a-z]', '', unquote(unescape(text)).lower())
    if blocked.search(normalized):
        raise ValueError(path)
urls = set()
titles = {}
descriptions = {}
digest = sha256()
count = forms = 0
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
    assert 'noindex' not in text.lower() and 'nofollow' not in text.lower(), p
    desc_match = re.search(r'<meta\\s+name=["\\\']description["\\\']\\s+content=["\\\']([^"\\\']*)', text, re.I)
    if desc_match:
        assert not re.search(r'\\b(?:and|with|including|or|the|to|for|its|a|an|across|from|near|beside|between|into|over|under|around|about|at|by|in|on|of)\\.
    if name.startswith('accommodation/stays/') and re.search(r'\\bReview pending\\b', text, re.I):
        head = text.split('</head>',1)[0]
        assert not re.search(r'\\b(?:our review|reviewed by Surfbooker|Surfbooker review|reviews?\\b)', head, re.I), p
    assert text.count('id="main"') == 1 and text.count('href="#main"') == 1, p
    if name.startswith(('guides/','surf-lessons/','surf-hire/','surf-shops/')):
        assert not re.search(r'class=["\\\'][^"\\\']*\\b(?:dg-nav|dg-jump|dg-hero-intro|dg-hero-actions)\\b', text, re.I), p
        assert not re.search(r'\\bcompare (?:surf schools|schools|surf shops|surf hire|surf lessons)\\b', text, re.I), p
    url = site+'/'+name.removesuffix('index.html')
    assert url not in urls and text.count('rel="canonical"') == 1, p
    canonical = re.search(r'<link\\s+rel=["\\\']canonical["\\\']\\s+href=["\\\']([^"\\\']+)', text, re.I)
    assert canonical and canonical.group(1) == url, p
    assert len(re.findall(r'<h1\\b', text, re.I)) == 1, p
    title_match = re.search(r'<title>(.*?)</title>', text, re.I|re.S)
    assert title_match and title_match.group(1).strip(), p
    desc_match = re.search(r'<meta\\s+name=["\\\']description["\\\']\\s+content=["\\\']([^"\\\']*)', text, re.I)
    assert desc_match and desc_match.group(1).strip(), p
    title_key = unescape(title_match.group(1)).strip().casefold()
    desc_key = unescape(desc_match.group(1)).strip().casefold()
    assert title_key not in titles, (p, titles.get(title_key))
    assert desc_key not in descriptions, (p, descriptions.get(desc_key))
    titles[title_key] = p
    descriptions[desc_key] = p
    urls.add(url)
    for attrs,body in re.findall(r'<form\b([^>]*)>(.*?)</form>',text,re.S|re.I):
        if 'data-netlify' not in attrs: continue
        form = re.search(r'\bname="([^"]+)"',attrs)[1]
        assert 'name="form-name" value="'+form+'"' in body, p
        if re.search(r'\\b(enquiry|provider-form)\\b', attrs, re.I):
            assert not re.search(r'>\\s*Your enquiry\\s*<', body, re.I), p
            assert not re.search(r'<button\\b[^>]*type=["\\\']submit["\\\'][^>]*>\\s*Send enquiry\\s*</button>', body, re.I), p
        forms += 1
locs = [el.text for el in ElementTree.parse(root/'sitemap.xml').iterfind('.//{*}loc')]
assert sorted(urls) == sorted(locs) and len(urls)>1200
assert not (root/'CNAME').exists()
assert (root/'robots.txt').read_text().splitlines() == ['User-agent: *','Allow: /','Disallow: /scripts/','Disallow: /data/','Disallow: /docs/', 'Sitemap: '+site+'/sitemap.xml']
print(count,'files',len(urls),'indexable URLs',forms,'Netlify forms including analytics',digest.hexdigest())
, desc_match.group(1), re.I), p
    if name.startswith('accommodation/stays/') and re.search(r'\\bReview pending\\b', text, re.I):
        head = text.split('</head>',1)[0]
        assert not re.search(r'\\b(?:our review|reviewed by Surfbooker|Surfbooker review|reviews?\\b)', head, re.I), p
    assert text.count('id="main"') == 1 and text.count('href="#main"') == 1, p
    if name.startswith(('guides/','surf-lessons/','surf-hire/','surf-shops/')):
        assert not re.search(r'class=["\\\'][^"\\\']*\\b(?:dg-nav|dg-jump|dg-hero-intro|dg-hero-actions)\\b', text, re.I), p
        assert not re.search(r'\\bcompare (?:surf schools|schools|surf shops|surf hire|surf lessons)\\b', text, re.I), p
    url = site+'/'+name.removesuffix('index.html')
    assert url not in urls and text.count('rel="canonical"') == 1, p
    urls.add(url)
    for attrs,body in re.findall(r'<form\b([^>]*)>(.*?)</form>',text,re.S|re.I):
        if 'data-netlify' not in attrs: continue
        form = re.search(r'\bname="([^"]+)"',attrs)[1]
        assert 'name="form-name" value="'+form+'"' in body, p
        if re.search(r'\\b(enquiry|provider-form)\\b', attrs, re.I):
            assert not re.search(r'>\\s*Your enquiry\\s*<', body, re.I), p
            assert not re.search(r'<button\\b[^>]*type=["\\\']submit["\\\'][^>]*>\\s*Send enquiry\\s*</button>', body, re.I), p
        forms += 1
locs = [el.text for el in ElementTree.parse(root/'sitemap.xml').iterfind('.//{*}loc')]
assert sorted(urls) == sorted(locs) and len(urls)>1200
assert not (root/'CNAME').exists()
assert (root/'robots.txt').read_text().splitlines() == ['User-agent: *','Allow: /','Disallow: /scripts/','Disallow: /data/','Disallow: /docs/', 'Sitemap: '+site+'/sitemap.xml']
print(count,'files',len(urls),'indexable URLs',forms,'Netlify forms including analytics',digest.hexdigest())
