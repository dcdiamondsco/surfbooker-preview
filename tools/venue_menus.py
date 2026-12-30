"""Held venue menus: preview shows them, the release build strips them.

Each venue has one status flag in data/venue-menus.json: "held" or "approved".
To publish a menu after David approves it, set that venue's status to
"approved" and rebuild. Held menus never appear in dist/.
"""
from html import escape
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "venue-menus.json"
HELD_BLOCK = re.compile(
    r'<section\b[^>]*\bdata-menu-status="held"[^>]*>.*?</section>',
    re.S | re.I,
)
APPROVED_BLOCK = re.compile(
    r'<section\b[^>]*\bdata-menu-status="approved"[^>]*>.*?</section>',
    re.S | re.I,
)
FALLBACK = re.compile(
    r'<section\b[^>]*\bvenue-menu-fallback\b[^>]*>.*?</section>',
    re.S | re.I,
)


def load_menus():
    return json.loads(DATA.read_text())


def official_urls():
    urls = {}
    for page, menu in load_menus()["venues"].items():
        urls[page] = menu["official_menu_url"]
    return urls


def credit_line(menu):
    raw_name = menu["venue_name"]
    possessive = raw_name + ("'" if raw_name.endswith("s") else "'s")
    name = escape(possessive)
    url = escape(menu["official_menu_url"], quote=True)
    checked = escape(menu["checked"])
    return (
        f'<p class="rwts-menu-credit">Based on {name} menu, checked {checked}. '
        f'Prices and dishes change, so see the '
        f'<a href="{url}" target="_blank" rel="noopener">official menu</a>. '
        f'Prices are a guide.</p>'
    )


def fallback_html(menu):
    url = escape(menu["official_menu_url"], quote=True)
    name = escape(menu["venue_name"])
    return (
        '<section class="food-section venue-menu-fallback">'
        '<div class="food-shell"><p>'
        f'See the <a href="{url}" target="_blank" rel="noopener">official menu for {name}</a> '
        'for current dishes and prices.'
        '</p></div></section>'
    )


def item_html(item):
    name = escape(item["name"])
    price = item.get("price")
    note = item.get("note")
    price_html = f'<span class="rwts-price">{escape(price)}</span>' if price else ""
    note_html = f'<span class="rwts-item-note">{escape(note)}</span>' if note else ""
    return f'<p><span class="rwts-item-head"><strong>{name}</strong>{price_html}</span>{note_html}</p>'


def render_menu(menu):
    status = menu["status"]
    if status not in {"held", "approved"}:
        raise ValueError(("bad menu status", menu.get("venue_name"), status))
    sections = []
    for section in menu["sections"]:
        items = "".join(item_html(item) for item in section["items"])
        note = f'<p class="rwts-menu-note">{escape(section["note"])}</p>' if section.get("note") else ""
        sections.append(
            f'<details class="rwts-details"><summary>{escape(section["title"])}</summary>'
            f'<div class="rwts-details-body">{note}<div class="rwts-menu-list">{items}</div></div>'
            f'</details>'
        )
    return (
        f'<section class="food-section venue-menus" data-menu-status="{status}" '
        f'data-menu-venue="{escape(menu["venue_name"], quote=True)}">'
        f'<div class="food-shell">'
        f'<h2>The menus</h2>'
        f'{"".join(sections)}'
        f'{credit_line(menu)}'
        f'</div></section>'
    )


def apply_release_menus(name, html):
    """Strip held menus from release output and leave a single official-menu line."""
    menus = load_menus()["venues"]
    menu = menus.get(name)
    if HELD_BLOCK.search(html):
        if not menu:
            raise ValueError((name, "held menu without data"))
        html = HELD_BLOCK.sub(fallback_html(menu), html, count=1)
    if 'data-menu-status="held"' in html:
        raise ValueError((name, "held menu still present"))
    return html


def held_menu_markers(html):
    return bool(
        'data-menu-status="held"' in html
        or "rwts-menu-list" in html
        or "venue-menus" in html
    )
