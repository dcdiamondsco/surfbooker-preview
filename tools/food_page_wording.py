"""Food and drink venue pages: no repeated place name, and useful Google wording (David, 2 January 2027).

python3 tools/food_page_wording.py [checkout]   Safe to run again. Run it after adding opening times or a menu.
- The big title is "Name, Place". The address line under it leaves out any place the title already says.
- "Getting there" does not give the full address a second time.
- The Google title says "Menu", "Opening Times" or both, only when the page really has them,
  and the description leads with the days and times.
- Places David has tried keep the title and description in reviewed_wording.py.
"""
from html import escape, unescape
from pathlib import Path
import re
import sys

from reviewed_wording import is_reviewed

TAIL = re.compile(r': (?:Honest )?(?:Review|Menu|Opening Times)\b.*$|\s*\|\s*Surfbooker\s*$')
DAYS = 'Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split()
DAY_ROW = re.compile(rf'(?:Every day|(?:{"|".join(DAYS)})(?:(?:, | and | to )(?:{"|".join(DAYS)}))*)')
TIME = re.compile(r'\d ?[ap]m\b|\bnoon\b|\bmidnight\b', re.I)
SENTENCE_END = re.compile(r'(?<=[.!?])(?<!Ho!)(?<!St\.)\s+')
H1 = re.compile(r'(<h1[^>]*>)(.*?)(</h1>\s*<p class="sb-hero-address">)(.*?)(</p>)', re.S)
LIMIT = 158


def plain(text):
    return re.sub(r'\s+', ' ', unescape(re.sub(r'<[^>]+>', '', text))).strip()


def short_address(title, address):
    """Under 'The Hart Inn, Sandsend', 'East Row, Sandsend, North Yorkshire YO21 3SU' loses 'Sandsend'."""
    postcode = re.search(r'\s+[A-Z]{1,2}\d[A-Z\d]?\s\d[A-Z]{2}$', address)
    if not postcode:
        return address
    parts = [part.strip() for part in address[:postcode.start()].split(',')]
    _, comma, place = title.rpartition(', ')
    said = (lambda part: part.casefold() == place.casefold()) if comma else (
        lambda part: re.search(rf'(?<!\w){re.escape(part)}(?!\w)', title, re.I))
    kept = [part for part in parts if not said(part)]
    return ', '.join(kept) + ' ' + postcode[0].strip().replace(' ', '\u00a0') if kept else address


def hours_rows(text):
    found = re.search(r'<dl class="food-hours">(.*?)</dl>', text, re.S)
    return [(plain(a), plain(b)) for a, b in re.findall(r'<dt>(.*?)</dt>\s*<dd>(.*?)</dd>', found[1], re.S)] if found else []


def has_times(text):
    return any(TIME.search(times) for _, times in hours_rows(text))


def has_menu(text):
    return bool(re.search(r'<section class="food-section" id="menu"', text))


def opening(rows):
    """One short line of opening times, or '' when the rows are not a plain week."""
    week = [(day, times) for day, times in rows if DAY_ROW.fullmatch(day)]
    food = [(re.sub('^Food, ', '', day), times) for day, times in rows if day.startswith('Food, ')]
    if len(week) + len(food) != len(rows):
        return ''
    start = 'Open'
    if not [1 for _, times in week if times != 'Closed']:
        week, start = food, 'Food served'
    if not all(DAY_ROW.fullmatch(day[0].upper() + day[1:]) for day, _ in week):
        return ''
    open_rows = [(d, t) for d, t in week if t != 'Closed']
    if not open_rows or any(not TIME.search(t) for _, t in open_rows):
        return ''
    line = ', '.join(f'{d} {t[0].lower() + t[1:]}' for d, t in open_rows).replace('Every day', 'every day').replace('Monday to Sunday', 'every day')
    line = re.sub('|'.join(DAYS), lambda m: m[0][:3], line)
    return f'{start} {line}.'


def description(intro, rows, times, menu):
    sentences = SENTENCE_END.split(intro)
    what = 'See the menu and opening times.' if times and menu else 'See the menu.' if menu else 'See the opening times.'
    line = opening(rows) if times else ''
    starts = ([f'See the menu. {line}'] if menu else [line]) if line else []
    starts.append(what)
    for start in starts:
        if len(f'{start} {sentences[0]}') <= LIMIT:
            text = f'{start} {sentences[0]}'
            for sentence in sentences[1:]:
                if len(f'{text} {sentence}') > LIMIT:
                    break
                text += f' {sentence}'
            return text
    return ''


def reword(text):
    head = H1.search(text)
    if not head or 'food-venue-page' not in text:
        return text
    address = plain(head[4])
    old_title = unescape(re.search(r'<title>(.*?)</title>', text, re.S)[1])
    base = old_title
    while TAIL.search(base):
        base = TAIL.sub('', base)
    shorter = escape(short_address(plain(head[2]), address), quote=False).replace('\u00a0', '&nbsp;')
    text = text.replace(head[0], head[1] + head[2] + head[3] + shorter + head[5], 1)
    line = re.escape(re.sub(r'\s+', ' ', head[4].strip()))
    text = re.sub(rf' The address is {line}\.(?=</p>| )', '', text)

    if is_reviewed(text):  # wording is in reviewed_wording.py
        return text
    times, menu = has_times(text), has_menu(text)
    if not (times or menu) and not re.search(r'Menu|Opening Times', old_title):
        return text
    parts = ['Review'] * ('Review' in old_title) + ['Menu'] * menu + ['Opening Times'] * times
    tail = ': ' + ', '.join(parts[:-1]) + ' & ' + parts[-1] if len(parts) > 1 else ': ' + parts[0] if parts else ''
    title = base + tail
    if len(title) <= 48:
        title += ' | Surfbooker'
    prose = re.search(r'<div class="food-prose">\s*<p>(.*?)</p>', text, re.S)
    new = description(plain(prose[1]), hours_rows(text), times, menu) if prose and (times or menu) else ''
    old_description = re.search(r'<meta name="description" content="([^"]*)"', text)[1]
    text = text.replace(f'<title>{re.search(r"<title>(.*?)</title>", text, re.S)[1]}</title>', f'<title>{escape(title, quote=False)}</title>', 1)
    if new:
        text = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + escape(new), text, count=1)
    # The page's own structured data repeats the title and description.
    def schema(block):
        import json
        out = block[0]
        for old, fresh in ((old_title, title), (unescape(old_description), new)):
            if fresh:
                for ascii_ in (True, False):
                    for key in ('name', 'description'):
                        a = f'"{key}":{json.dumps(old, ensure_ascii=ascii_)}'
                        out = out.replace(a, f'"{key}":{json.dumps(fresh, ensure_ascii=ascii_)}', 1) if '"@type":"WebPage"' in out else out
        return out
    return re.sub(r'<script type="application/ld\+json">.*?</script>', schema, text, flags=re.S)


def main(root):
    changed = 0
    for page in sorted((root / 'food-drink').glob('*/*/index.html')):
        text = page.read_text(encoding='utf-8')
        new = reword(text)
        if new != text:
            page.write_text(new, encoding='utf-8')
            changed += 1
    print(changed, 'pages reworded')


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parents[1])
