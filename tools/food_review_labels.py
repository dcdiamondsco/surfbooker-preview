"""Add the small "Review pending" label to the header photo of every food and drink
venue page we have not reviewed ourselves (David, 30 Dec 2026). The eight pages with
his own review and photos are left alone."""
import pathlib, re, sys

REVIEWED = {
    'westward-ho/cabana', 'westward-ho/tea-on-the-green', 'westward-ho/the-pier-house',
    'westward-ho/the-waterfront-inn', 'westward-ho/morans', 'instow/the-instow-arms',
    'clevedon/teatro-lounge', 'haverfordwest/forbidden-florist',
}
LABEL = ('      <aside class="food-review-status" aria-label="Independent review status">'
         '<strong>Review pending</strong></aside>\n')

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
done = skipped = 0
for p in sorted((root / 'food-drink').glob('*/*/index.html')):
    slug = '/'.join(p.parts[-3:-1])
    text = p.read_text(encoding='utf-8')
    if 'class="food-venue-page' not in text:
        continue
    if slug in REVIEWED or slug.endswith('-live-version'):
        skipped += 1
        continue
    if 'food-review-status' in text:
        continue
    marker = '    <div class="food-hero-content">'
    assert text.count(marker) == 1, p
    p.write_text(text.replace(marker, LABEL + marker), encoding='utf-8')
    done += 1
print(f'label added to {done} pages, {skipped} reviewed pages left alone')
