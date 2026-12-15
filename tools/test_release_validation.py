import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from release_validation import local_target, page_references, unlabelled_form_controls


class FormLabelsTests(unittest.TestCase):
    def test_implicit_and_explicit_labels(self):
        self.assertEqual(unlabelled_form_controls(
            '<label><span>Message</span><textarea name="message"></textarea></label>'
            '<input id="email"><label for="email">Email</label>'
            '<p class="sr-only"><label>Leave blank<input name="bot-field"></label></p>'
        ), [])

    def test_empty_or_wrong_labels_are_not_accepted(self):
        self.assertEqual(unlabelled_form_controls(
            '<label for="other">Email<input id="email"></label>'
            '<label><input id="name"> </label>'
            '<input id="unspecified" aria-label="">'
        ), ['<input id="email">', '<input id="name">', '<input id="unspecified" aria-label="">'])

    def test_aria_and_hidden_field_handling(self):
        self.assertEqual(unlabelled_form_controls(
            '<input aria-label="Name"><input type="hidden" name="form-name">'
        ), [])


class LocalTargetsTests(unittest.TestCase):
    def test_same_page_fragment_and_relative_asset(self):
        with TemporaryDirectory() as name:
            root = Path(name)
            current = root / 'guides' / 'beach' / 'index.html'
            site = 'https://surfbooker.com'
            self.assertEqual(local_target(root, site, current, '#parking'), (current, 'parking'))
            self.assertEqual(local_target(root, site, current, './hero.webp'), (current.parent / 'hero.webp', ''))
            self.assertEqual(local_target(root, site, current, '../other/'), (current.parent.parent / 'other/index.html', ''))
            self.assertIsNone(local_target(root, site, current, 'https://example.org/other'))


class PageReferencesTests(unittest.TestCase):
    def test_script_template_is_not_a_static_link(self):
        page = page_references(
            "<script>const marker = '<a href=\"${spot.url}\">Spot</a>';</script>"
            "<a href='#surf'>Surf</a><section id='surf'><img src='/beach.webp'></section>"
        )
        self.assertEqual(page.links, ['#surf'])
        self.assertEqual(page.assets, ['/beach.webp'])
        self.assertEqual(page.ids, {'surf'})


if __name__ == '__main__':
    unittest.main()
