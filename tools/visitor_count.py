"""Google Analytics on every page (master plan BIZ-007).

285 lessons, hire and shop pages were built without it, so their visitors were
not counted. release.py adds it to any page that lacks it. To refresh the
preview branch as well, run: python3 tools/visitor_count.py <folder>
Safe to run twice.
"""
import re
import sys
from pathlib import Path

TAG_ID = 'G-VTE8HWZG0S'
TAG = f'''  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id={TAG_ID}"></script>
  <script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());

  gtag('config', '{TAG_ID}');
  </script>
'''
head_end = re.compile(r'[ \t]*</head>', re.I)
redirect = re.compile(r'<meta[^>]*http-equiv="refresh"', re.I)


def add_visitor_count(text):
    if TAG_ID in text or redirect.search(text):
        return text
    return head_end.sub(lambda m: TAG + m[0], text, count=1)


if __name__ == '__main__':
    changed = 0
    for page in Path(sys.argv[1]).rglob('*.html'):
        old = page.read_text()
        new = add_visitor_count(old)
        if new != old:
            page.write_text(new)
            changed += 1
    print(f'Visitor counting added to {changed} pages')
