#!/usr/bin/env python3
"""Offline HTML audit; Python 3 standard library only. Run from checkout:
python tools/audit_site.py . --output /tmp/surfbooker-audit.csv
Use --production ONLY for actual production build. Does not alter site files.
"""
import argparse, csv, json, re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote, urljoin
from xml.etree import ElementTree as ET

ORIGIN = "https://surfbooker.com"
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.links, self.assets, self.schemas = {}, [], [], []
        self.title, self.h1, self.canonical, self.lang = "", 0, "", ""
        self.capture, self.buf, self.refresh, self.missing_alt = "", [], False, 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html": self.lang = a.get("lang", "")
        if tag == "h1": self.h1 += 1
        if tag == "title" or (tag == "script" and a.get("type") == "application/ld+json"):
            self.capture, self.buf = tag, []
        if tag == "meta":
            key = a.get("name") or a.get("property")
            if key: self.meta[key.lower()] = a.get("content", "")
            if a.get("http-equiv", "").lower() == "refresh": self.refresh = True
        if tag == "link":
            if "canonical" in a.get("rel", "").lower().split(): self.canonical = a.get("href", "")
            if "stylesheet" in a.get("rel", "").lower().split(): self.assets.append(a.get("href", ""))
        if tag == "a": self.links.append(a.get("href", ""))
        if tag in ("img", "script") and a.get("src"): self.assets.append(a["src"])
        if tag == "img" and "alt" not in a: self.missing_alt += 1
    def handle_data(self, data):
        if self.capture: self.buf.append(data)
    def handle_endtag(self, tag):
        if tag == self.capture:
            value = "".join(self.buf).strip()
            if tag == "title": self.title = value
            else: self.schemas.append(value)
            self.capture, self.buf = "", []

def run(root, output, production):
    root = root.resolve()
    paths = sorted(p for p in root.rglob("*.html") if not any(x in {".git","node_modules","_preview","tools","docs"} for x in p.relative_to(root).parts))
    pages, by_path = [], {}
    for path in paths:
        rel = path.relative_to(root).as_posix()
        url = ORIGIN + "/" + (rel[:-10] if rel.endswith("index.html") else rel)
        page = Page()
        page.feed(path.read_text(encoding="utf-8-sig", errors="replace"))
        pages.append((rel,url,page))
        by_path[rel] = rel
    inbound = Counter()
    def resolve(url, href):
        if not href: return None
        u = urlsplit(urljoin(url,href))
        if u.scheme not in ("http","https") or u.netloc not in ("surfbooker.com","www.surfbooker.com"): return None
        p = unquote(u.path).lstrip("/")
        target = root / p
        if target.is_dir(): target = target / "index.html"
        try: return target.resolve().relative_to(root).as_posix()
        except ValueError: return None
    for rel,url,p in pages:
        for link in p.links:
            target = resolve(url,link)
            if target in by_path and target != rel: inbound[target] += 1
    titles = Counter(p.title.casefold() for _,_,p in pages if p.title and not p.refresh)
    descriptions = Counter(p.meta.get("description","").casefold() for _,_,p in pages if p.meta.get("description") and not p.refresh)
    rows=[]
    sitemap=set()
    sitemap_path=root/"sitemap.xml"
    if sitemap_path.exists():
        try: sitemap={n.text for n in ET.parse(sitemap_path).getroot().iter() if n.tag.split("}")[-1]=="loc"}
        except ET.ParseError: print("ERROR: invalid sitemap XML")
    for rel,url,p in pages:
        d=p.meta.get("description",""); flags=[]
        robots=p.meta.get("robots","").lower()
        if not p.refresh and rel!="404.html":
            if not p.title: flags.append("missing_title")
            elif titles[p.title.casefold()]>1: flags.append("duplicate_title")
            if not d: flags.append("missing_description")
            elif descriptions[d.casefold()]>1: flags.append("duplicate_description")
            if re.search(r"\b(?:and|with|including|or|the|to|for|its|a|an)\.$",d,re.I): flags.append("possibly_truncated_description")
            if p.h1!=1: flags.append("h1_count")
            if not p.canonical: flags.append("missing_canonical")
            elif p.canonical!=url: flags.append("canonical_differs_from_path_review")
            if not p.lang: flags.append("missing_lang")
            if not inbound[rel] and rel!="index.html": flags.append("no_static_inbound_links_review")
            if production and "noindex" in robots: flags.append("production_noindex_review")
            if production and "noindex" not in robots and url not in sitemap: flags.append("not_in_sitemap_review")
            if not production and "noindex" not in robots: flags.append("preview_noindex_missing_review")
        if p.refresh: flags.append("html_redirect_verify_production_http_status")
        if p.missing_alt: flags.append("missing_img_alt")
        for raw in p.schemas:
            try: json.loads(raw)
            except ValueError: flags.append("invalid_jsonld")
        broken_links=sorted({t for h in p.links if (t:=resolve(url,h)) is not None and not (root/t).exists()})
        broken_assets=sorted({t for h in p.assets if (t:=resolve(url,h)) is not None and not (root/t).exists()})
        if broken_links: flags.append("unresolved_local_links_review")
        if broken_assets: flags.append("unresolved_local_assets_review")
        rows.append(dict(path=rel,url_candidate=url,title=p.title,description=d,h1_count=p.h1,canonical=p.canonical,robots=robots,inbound_static_links=inbound[rel],sitemap_member=url in sitemap,flags=";".join(sorted(set(flags))),broken_links=";".join(broken_links),broken_assets=";".join(broken_assets)))
    if not rows: raise SystemExit("No HTML files found")
    with output.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print(f"Audited {len(rows)} HTML files; {sum(bool(r['flags']) for r in rows)} with review flags. Output: {output}")
    print("Static checks only: redirects, JS-generated links, HTTP status, external links and real-world facts require separate verification.")
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--production",action="store_true")
    args=parser.parse_args()
    run(args.root,args.output,args.production)
