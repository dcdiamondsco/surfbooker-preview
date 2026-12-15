"""HTML-aware checks used by the static release verifier."""
from html import unescape
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit


class FormLabels(HTMLParser):
    """Recognise both explicit and wrapping labels without changing form HTML."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.labels = []
        self.controls = []
        self.active = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == 'label':
            self.labels.append((attrs.get('for'), []))
            self.active.append(len(self.labels) - 1)
        elif tag in ('input', 'textarea', 'select'):
            if (attrs.get('type') or '').lower() in ('hidden', 'submit', 'button', 'reset', 'checkbox'):
                return
            self.controls.append((attrs, tuple(self.active), self.get_starttag_text()))

    def handle_endtag(self, tag):
        if tag == 'label' and self.active:
            self.active.pop()

    def handle_data(self, data):
        for index in self.active:
            self.labels[index][1].append(data)

    def unlabelled(self):
        explicit = {target for target, text in self.labels if target and ''.join(text).strip()}
        for attrs, wrapped, markup in self.controls:
            cid = attrs.get('id')
            if any((attrs.get(key) or '').strip() for key in ('aria-label', 'aria-labelledby')):
                continue
            if cid and cid in explicit:
                continue
            if any(target is None and ''.join(text).strip()
                   for target, text in (self.labels[index] for index in wrapped)):
                continue
            yield markup


def unlabelled_form_controls(html):
    parser = FormLabels()
    parser.feed(html)
    parser.close()
    return list(parser.unlabelled())


def local_target(root, site, page, href):
    """Resolve a link from its containing page, not from the site root."""
    current = site + '/' + page.relative_to(root).as_posix().removesuffix('index.html')
    address = urlsplit(urljoin(current, unescape(href)))
    if address.scheme not in ('http', 'https') or address.netloc not in ('surfbooker.com', 'www.surfbooker.com'):
        return None
    target = root / unquote(address.path).lstrip('/')
    if target.is_dir() or not target.suffix:
        target /= 'index.html'
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'Link escapes release output: {href!r}')
    return target, unquote(address.fragment)


class PageReferences(HTMLParser):
    """Collect real DOM references, not apparent tags inside script strings."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.assets = []
        self.ids = set()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        if tag == 'a' and attrs.get('href'):
            self.links.append(attrs['href'])
        if tag in ('img', 'script', 'source') and attrs.get('src'):
            self.assets.append(attrs['src'])


def page_references(html):
    parser = PageReferences()
    parser.feed(html)
    parser.close()
    return parser
