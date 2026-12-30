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
from release_indexing import NOINDEX_PAGES

ORIGIN = "https://surfbooker.com"
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.links, self.assets, self.schemas = {}, [], [], []
        self.title, self.h1, self.canonical, self.lang = "", 0, "", ""
        self.capture, self.buf, self.refresh, self.refresh_content, self.missing_alt = "", [], False, "", 0
        self.ids = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"): self.ids.append(a["id"])
        if tag == "html": self.lang = a.get("lang", "")
        if tag == "h1": self.h1 += 1
        if tag == "title" or (tag == "script" and "ld+json" in (a.get("type") or "").lower()):
            self.capture, self.buf = tag, []
        if tag == "meta":
            key = a.get("name") or a.get("property")
            if key: self.meta[key.lower()] = a.get("content", "")
            if a.get("http-equiv", "").lower() == "refresh":
                self.refresh, self.refresh_content = True, a.get("content", "")
            if key in ("og:image","twitter:image"): self.assets.append(a.get("content",""))
        if tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel: self.canonical = a.get("href", "")
            if a.get("href") and ({"stylesheet", "icon", "apple-touch-icon", "preload"} & set(rel)):
                self.assets.append(a.get("href", ""))
        if tag == "form" and a.get("action"): self.links.append(a["action"])
        if tag == "a": self.links.append(a.get("href", ""))
        if tag in ("img", "script", "source") and a.get("src"): self.assets.append(a["src"])
        if tag in ("img", "source") and a.get("srcset"):
            for part in a["srcset"].split(","):
                url = part.strip().split(" ")[0]
                if url: self.assets.append(url)
        if tag == "img" and "alt" not in a: self.missing_alt += 1
    def handle_data(self, data):
        if self.capture: self.buf.append(data)
    def handle_endtag(self, tag):
        if tag == self.capture:
            value = "".join(self.buf).strip()
            if tag == "title": self.title = value
            else: self.schemas.append(value)
            self.capture, self.buf = "", []

def div_delta(html):
    stripped = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    stripped = re.sub(r"<script\b[^>]*>.*?</script>", "", stripped, flags=re.I | re.S)
    stripped = re.sub(r"<style\b[^>]*>.*?</style>", "", stripped, flags=re.I | re.S)
    return len(re.findall(r"<div\b", stripped, re.I)) - len(re.findall(r"</div>", stripped, re.I))

def run(root, output, production):
    root = root.resolve()
    paths = sorted(p for p in root.rglob("*.html") if not any(x in {".git","node_modules","dist","_preview","tools","docs"} for x in p.relative_to(root).parts))
    pages, by_path = [], {}
    for path in paths:
        rel = path.relative_to(root).as_posix()
        url = ORIGIN + "/" + (rel[:-10] if rel.endswith("index.html") else rel)
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        page = Page()
        page.feed(text)
        page.close()
        pages.append((rel,url,page,text))
        by_path[rel] = rel
    ids = {rel:set(p.ids) for rel,_,p,_ in pages}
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
    for rel,url,p,_text in pages:
        for link in p.links:
            target = resolve(url,link)
            if target in by_path and target != rel: inbound[target] += 1
    titles = Counter(p.title.casefold() for _,_,p,_ in pages if p.title and not p.refresh)
    descriptions = Counter(p.meta.get("description","").casefold() for _,_,p,_ in pages if p.meta.get("description") and not p.refresh)
    rows=[]
    sitemap=set()
    sitemap_path=root/"sitemap.xml"
    if sitemap_path.exists():
        try: sitemap={n.text for n in ET.parse(sitemap_path).getroot().iter() if n.tag.split("}")[-1]=="loc"}
        except ET.ParseError: print("ERROR: invalid sitemap XML")
    for rel,url,p,text in pages:
        d=p.meta.get("description",""); flags=[]
        robots=p.meta.get("robots","").lower()
        if not p.refresh and rel!="404.html":
            if not p.title: flags.append("missing_title")
            elif titles[p.title.casefold()]>1: flags.append("duplicate_title")
            if not d: flags.append("missing_description")
            elif descriptions[d.casefold()]>1: flags.append("duplicate_description")
            if re.search(r"\b(?:and|with|including|or|the|to|for|its|a|an|across|from|near|beside|between|into|over|under|around|about|at|by|in|on|of)\.$",d,re.I): flags.append("possibly_truncated_description")
            if p.h1!=1: flags.append("h1_count")
            if not p.canonical: flags.append("missing_canonical")
            elif p.canonical!=url: flags.append("canonical_differs_from_path_review")
            if not p.lang: flags.append("missing_lang")
            # Businesses only reach the thank-you page from Stripe, after paying.
            if not inbound[rel] and rel not in ("index.html","list-your-business/thank-you/index.html"): flags.append("no_static_inbound_links_review")
            if production:
                if rel in NOINDEX_PAGES:
                    if "noindex" not in robots: flags.append("expected_noindex_missing")
                    if url in sitemap: flags.append("noindex_in_sitemap")
                elif "noindex" in robots:
                    flags.append("production_noindex_review")
                elif url not in sitemap:
                    flags.append("not_in_sitemap_review")
            if not production and "noindex" not in robots: flags.append("preview_noindex_missing_review")
        if p.refresh:
            flags.append("html_redirect_verify_production_http_status")
            match = re.search(r"url\s*=\s*(\S+)", p.refresh_content or "", re.I)
            target_href = match.group(1).strip("'\"") if match else ""
            dest = resolve(url, target_href) if target_href else None
            if not dest or not (root / dest).exists(): flags.append("redirect_target_missing")
        if p.missing_alt: flags.append("missing_img_alt")
        # Editorial trust: accommodation pages marked review-pending must not
        # present themselves as Surfbooker reviews in search-facing metadata.
        # Food/drink editorial reviews are assessed separately because a venue
        # can be genuinely visited without an accommodation stay.
        if rel.startswith("accommodation/stays/") and re.search(r'\bReview pending\b', text, re.I):
            search_copy = " ".join([p.title, p.meta.get("description",""), p.meta.get("og:title",""), p.meta.get("og:description",""), p.meta.get("twitter:title",""), p.meta.get("twitter:description","")])
            # 30 Dec 2026, David: stay titles use "Rooms, Reviews & Nearby Surf".
            checked = re.sub(r'Reviews & Nearby Surf', '', search_copy)
            if re.search(r'\b(?:our review|reviewed by Surfbooker|Surfbooker review|reviews?\b)', checked, re.I):
                flags.append("review_claim_conflicts_with_pending_status")
        if re.search(r'<form\b[^>]*(?:data-netlify|class=["\'][^"\']*(?:enquiry|provider-form))[^>]*>[\s\S]*?</form>', text, re.I):
            if re.search(r'>\s*Your enquiry\s*<', text, re.I): flags.append("legacy_enquiry_label")
            if re.search(r'<button\b[^>]*type=["\']submit["\'][^>]*>\s*Send enquiry\s*</button>', text, re.I): flags.append("legacy_submit_label")
        # Destination/location pages must not regress to the retired hidden UI or
        # marketplace-style comparison positioning. The release branch exports
        # reviewed static sources, so enforce this at the release gate.
        destination_page = rel.startswith(("guides/", "surf-lessons/", "surf-hire/", "surf-shops/"))
        if destination_page and re.search(r'class=["\'][^"\']*\b(?:dg-nav|dg-jump|dg-hero-intro|dg-hero-actions)\b', text, re.I):
            flags.append("legacy_destination_ui")
        # 29 Dec 2026, David: no "Skip to content" button on any page.
        if re.search(r'href=["\']#main["\']', text, re.I):
            flags.append("skip_link")
        if destination_page and re.search(r'\bcompare (?:surf schools|schools|surf shops|surf hire|surf lessons)\b', text, re.I):
            flags.append("comparison_positioning_review")
        dupes = sorted(i for i, n in Counter(p.ids).items() if n > 1)
        if dupes: flags.append("duplicate_id")
        delta = div_delta(text)
        if delta: flags.append("unclosed_div")
        lowered = text.lower()
        if "</html>" not in lowered or "</body>" not in lowered or "</head>" not in lowered:
            flags.append("missing_document_close")
        for raw in p.schemas:
            try: json.loads(raw)
            except ValueError: flags.append("invalid_jsonld")
        broken_links=sorted({t for h in p.links if (t:=resolve(url,h)) is not None and not (root/t).exists()})
        broken_assets=sorted({t for h in p.assets if (t:=resolve(url,h)) is not None and not (root/t).exists()})
        for href in p.links:
            if "#" not in href: continue
            target=resolve(url,href)
            fragment=unquote(urlsplit(href).fragment)
            if fragment and target in ids and fragment not in ids[target]:
                broken_links.append(href)
        if broken_links: flags.append("unresolved_local_links_review")
        if broken_assets: flags.append("unresolved_local_assets_review")
        rows.append(dict(path=rel,url_candidate=url,title=p.title,description=d,h1_count=p.h1,canonical=p.canonical,robots=robots,inbound_static_links=inbound[rel],sitemap_member=url in sitemap,flags=";".join(sorted(set(flags))),broken_links=";".join(broken_links),broken_assets=";".join(broken_assets),duplicate_ids=";".join(dupes),div_delta=delta))
    if not rows: raise SystemExit("No HTML files found")
    with output.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print(f"Audited {len(rows)} HTML files; {sum(bool(r['flags']) for r in rows)} with review flags. Output: {output}")
    counts = Counter(flag for row in rows for flag in row["flags"].split(";") if flag)
    for name, count in counts.most_common():
        print(f"  {count:5} {name}")
    robots_txt = (root / "robots.txt").read_text(encoding="utf-8") if (root / "robots.txt").exists() else ""
    print("robots.txt:", " ".join(robots_txt.split()))
    if not production and "Disallow: /" not in robots_txt:
        print("ERROR: preview robots.txt is missing Disallow: /")
    css_missing = []
    for css in root.rglob("*.css"):
        if any(part in {".git", "node_modules"} for part in css.parts): continue
        body = css.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", body):
            ref = match.group(1).strip()
            if ref.startswith(("#","data:", "http://", "https://", "//")): continue
            target = root / unquote(ref.lstrip("/")) if ref.startswith("/") else (css.parent / unquote(ref)).resolve()
            if not target.exists(): css_missing.append(f"{css.relative_to(root).as_posix()} -> {ref}")
    print(f"CSS url() local references missing: {len(css_missing)}")
    for item in css_missing[:20]: print(" ", item)
    print("Static checks only: HTTP status, external links and real-world facts require separate verification.")
    if production and (css_missing or any(row["flags"] for row in rows)):
        raise ValueError("Release audit failed")
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--production",action="store_true")
    args=parser.parse_args()
    run(args.root,args.output,args.production)
