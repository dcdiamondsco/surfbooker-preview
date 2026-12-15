"""Regression tests for release-only markup normalisation."""
import unittest
from unittest.mock import patch

# release.py selects the repository as its working directory at import time.
with patch("os.chdir"):
    from release import normalise_editorial_markup

SHARED = '<a class="sb-skip-link" href="#main">Skip to content</a>'
LEGACY = '<a class="skip-link" href="#main">Skip to content</a>'
MAIN = '<main id="main" tabindex="-1"></main>'


class EditorialMarkupTests(unittest.TestCase):
    def test_enquiry_labels_do_not_change_delivery_fields(self):
        source = (
            '<form name="hotel" method="POST" action="/thanks/" data-netlify="true" '
            'netlify-honeypot="bot-field"><input name="form-name" value="hotel">'
            '<input name="bot-field"><label for="message"><span>Your enquiry</span></label>'
            '<textarea id="message" name="message" rows="6" required></textarea>'
            "<button class='primary' type='submit'>Send enquiry</button></form>"
        )
        expected = source.replace(">Your enquiry<", ">Message<").replace(
            ">Send enquiry<", ">Submit<"
        )
        self.assertEqual(normalise_editorial_markup("accommodation/stays/hotel/index.html", source), expected)

    def test_does_not_change_unrelated_forms_or_property_cards(self):
        source = (
            '<a href="/contact/">Send enquiry</a><form class="newsletter">'
            '<label>Your enquiry</label><button type="submit">Send enquiry</button></form>'
        )
        self.assertEqual(normalise_editorial_markup("accommodation/index.html", source), source)

    def test_keeps_one_accessible_skip_link_in_destination_pages(self):
        self.assertEqual(normalise_editorial_markup("guides/bay/index.html", SHARED + LEGACY + MAIN), SHARED + MAIN)

    def test_does_not_remove_only_skip_link_or_touch_unverified_markup(self):
        for name, source in (
            ("guides/bay/index.html", LEGACY + MAIN),
            ("guides/bay/index.html", SHARED + LEGACY),
            ("contact/index.html", SHARED + LEGACY + MAIN),
        ):
            with self.subTest(name=name, source=source):
                self.assertEqual(normalise_editorial_markup(name, source), source)


if __name__ == "__main__":
    unittest.main()
