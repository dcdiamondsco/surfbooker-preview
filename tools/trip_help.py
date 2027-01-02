"""The "Need help?" button above the footer (David, 29 Dec 2026).

It links to /surf-trip-help/, where visitors can ask anything about a trip.
Pages for business owners, legal pages and pages with their own general form
do not carry it. Safe to run twice on the same page.
"""
import re

HELP_PAGE = 'surf-trip-help/index.html'
LABEL = 'Need help?'
NOT_ON = ('surf-trip-help/', 'contact/', 'list-your-', 'claim-or-update-a-listing/',
          'how-we-list-businesses/', 'privacy/', 'terms/', 'image-credits/')
BUTTON = f'<aside class="sb-trip-help" aria-label="Help with a surf trip"><a href="/surf-trip-help/">{LABEL}</a></aside>'
footer = re.compile(r'[ \t]*<footer class="sb-site-footer">')


def add_trip_help(name, text):
    if name.startswith(NOT_ON) or 'class="sb-trip-help"' in text:
        return text
    return footer.sub(lambda m: f'  {BUTTON}\n{m[0]}', text, count=1)
