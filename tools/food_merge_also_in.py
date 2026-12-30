"""Show the other places in the same town as photo cards with the rest of the nearby
places, instead of a line of text under them (David, 30 Dec 2026).

Re-runnable: a page whose "Also in <town>" sentence has already been folded into the
cards is left alone. Run from the repository root, on the release source or on the
preview's main.
"""
import pathlib, re, sys

CARD = ('<article class="food-review-card">\n'
        '            <a class="food-review-card-image" href="{href}" tabindex="-1" aria-hidden="true">\n'
        '              {img}\n'
        '            </a>\n'
        '            <div class="food-review-card-copy"><h3><a href="{href}">{name}</a></h3></div>\n'
        '          </article>')


def hero_img(page: pathlib.Path) -> str | None:
    """The header photo of a venue page, as a card-sized <img>."""
    text = page.read_text(encoding='utf-8')
    header = re.search(r'<header class="food-hero">(.*?)</header>', text, re.S)
    if not header:
        return None
    img = re.search(r'<img\b[^>]*>', header.group(1))
    if not img:
        return None
    tag = img.group(0)
    for attr in ('fetchpriority', 'sizes', 'loading', 'decoding'):
        tag = re.sub(rf'\s{attr}="[^"]*"', '', tag)
    extra = ' sizes="(max-width: 700px) 50vw, 400px"' if 'srcset=' in tag else ''
    return tag[:-1].rstrip() + extra + ' loading="lazy" decoding="async">'


def main(root: pathlib.Path) -> None:
    changed = missing = 0
    for page in sorted((root / 'food-drink').glob('*/*/index.html')):
        text = page.read_text(encoding='utf-8')
        sentence = re.search(r'<p>Also in [^<]*?: (.*?)\.</p>', text, re.S)
        if 'food-area-link' not in text or not sentence:
            continue
        links = re.findall(r'<a class="food-inline-link" href="([^"]+)">([^<]+)</a>', sentence.group(1))
        cards = []
        for href, name in links:
            target = root / href.strip('/') / 'index.html'
            img = hero_img(target) if target.exists() else None
            if not img:
                missing += 1
                continue
            cards.append(CARD.format(href=href, img=img, name=name))
        if not cards:
            continue
        start = text.rfind('<section', 0, text.find('nearby-heading'))
        end = text.find('</section>', start)
        # The beach guide card stays last, so the places go in front of it.
        guide = text.rfind('<article', start, text.rfind('/guides/', start, end))
        last = (guide if guide > start
                else text.rfind('</article>', start, end) + len('</article>'))
        assert last > start, page
        text = text[:last] + '\n          ' + '\n          '.join(cards) + text[last:]
        text = text.replace(sentence.group(0), '')
        page.write_text(text, encoding='utf-8')
        changed += 1
    print(f'{changed} pages: the other places in the town are now cards'
          + (f'; {missing} links had no header photo and stay as they are' if missing else ''))


main(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.'))
