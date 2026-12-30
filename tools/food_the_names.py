"""Pubs and inns that should read "The <name>" (David, 30 Dec 2026). Run from the
repository root on the release source or the preview's main; safe to run again."""
import pathlib, re, sys

NAMES = ['Thatched Inn', 'Heavitree Arms', 'Joiners Arms', 'White Hart Inn', 'Mariners Arms',
         'White Lion Inn', 'Coach And Horses Inn', 'Bay View Inn', 'Smugglers’ Den Inn',
         'Crealock Arms', 'Bolingey Inn', 'Cross Inn', 'Seiners Arms', 'Westleigh Inn']

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
pattern = {n: re.compile(r'(?<![Tt]he )(?<!-)\b' + re.escape(n)) for n in NAMES}
changed = 0
for page in sorted(root.glob('**/*.html')):
    if any(part in ('dist', '.git', 'docs') for part in page.parts):
        continue
    text = old = page.read_text(encoding='utf-8')
    for name, rx in pattern.items():
        text = rx.sub('The ' + name, text)
    if text != old:
        page.write_text(text, encoding='utf-8')
        changed += 1
print(f'{changed} pages now say "The" in front of those names')
