#!/usr/bin/env python3
"""Insert held venue menus into the matching food pages."""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from venue_menus import load_menus, render_menu

ROOT = Path(__file__).resolve().parents[1]
CSS = '  <link rel="stylesheet" href="/venue-menus.css">\n'
JS = '<script src="/venue-menus.js"></script>\n'
EXISTING = re.compile(
    r'\s*<section\b[^>]*(?:data-menu-status=|venue-menu-fallback)[^>]*>.*?</section>',
    re.S | re.I,
)
INSERT_BEFORE = [
    re.compile(r'<section\b[^>]*aria-labelledby="location-heading"', re.I),
    re.compile(r'<section\b[^>]*>\s*<div class="food-shell[^"]*">\s*<div class="food-location', re.I),
    re.compile(r'<h2[^>]*>Getting there</h2>', re.I),
    re.compile(r'<section\b[^>]*aria-labelledby="faq-heading"', re.I),
    re.compile(r'<section\b[^>]*food-nearby', re.I),
]


def insert_assets(html):
    if "/venue-menus.css" not in html:
        html = html.replace("</head>", CSS + "</head>", 1)
    if "/venue-menus.js" not in html:
        html = html.replace("</body>", JS + "</body>", 1)
    return html


def insert_menu(html, block):
    html = EXISTING.sub("", html)
    for pattern in INSERT_BEFORE:
        match = pattern.search(html)
        if not match:
            continue
        if pattern.pattern.startswith("<h2"):
            start = html.rfind("<section", 0, match.start())
            if start == -1:
                continue
            return html[:start] + block + "\n\n    " + html[start:]
        return html[:match.start()] + block + "\n\n    " + html[match.start():]
    raise ValueError("no insertion point")


def main():
    menus = load_menus()["venues"]
    for page, menu in menus.items():
        path = ROOT / page
        html = path.read_text()
        html = insert_assets(html)
        html = insert_menu(html, render_menu(menu))
        path.write_text(html)
        print("updated", page)


if __name__ == "__main__":
    main()
