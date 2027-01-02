"""One footer for every page (David, 2 Jan 2027, DES-005).

Change FOOTER here and every page gets it at the next build. To refresh the
preview branch as well, run: python3 tools/site_footer.py <folder>
Safe to run twice. The look is the "one footer" block at the end of
site-navigation.css.
"""
import re
import sys
from pathlib import Path

FOOTER = '''<footer class="sb-site-footer">
    <nav class="sb-footer-group" aria-label="Visitor links">
      <a href="/explore.html">Explore</a>
      <a href="/surf-lessons/">Lessons</a>
      <a href="/surf-hire/">Surfboard Hire</a>
      <a href="/surf-shops/">Surf Shops</a>
      <a href="/guides/">Beach Guides</a>
      <a href="/accommodation/">Accommodation</a>
      <a href="/food-and-drink/">Food &amp; Drink</a>
      <a href="/contact/">Contact</a>
    </nav>
    <nav class="sb-footer-group sb-footer-business" aria-label="Business links">
      <a href="/list-your-business/">List your business</a>
      <a href="/list-your-business/accommodation/">List your accommodation</a>
    </nav>
    <nav class="sb-footer-group" aria-label="Legal links">
      <a href="/privacy/">Privacy Policy</a>
      <a href="/terms/">Terms &amp; Conditions</a>
      <a href="/image-credits/">Image credits</a>
      <a href="/how-we-list-businesses/">How we list businesses</a>
    </nav>
    <p class="sb-footer-meta">&copy; 2027 Surfbooker. All rights reserved. <a href="mailto:hello@surfbooker.com">hello@surfbooker.com</a></p>
  </footer>'''
site_footer = re.compile(r'<footer class="sb-site-footer">.*?</footer>', re.S)


def use_site_footer(text):
    return site_footer.sub(lambda m: FOOTER, text)


if __name__ == '__main__':
    changed = 0
    for page in Path(sys.argv[1]).rglob('*.html'):
        old = page.read_text()
        new = use_site_footer(old)
        if new != old:
            page.write_text(new)
            changed += 1
    print(changed, 'pages changed')
