"""Regression tests for release-only markup normalisation."""
import unittest
from unittest.mock import patch

# release.py selects the repository as its working directory at import time.
with patch("os.chdir"):
    import release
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



    def test_removes_only_retired_destination_blocks(self):
        retired = (
            '<nav class="dg-nav"><a href="/guides/">Guides</a></nav>'
            '<nav class="dg-jump"><div><a href="#surf">Surf</a></div></nav>'
            '<p class="dg-hero-intro">Old intro</p>'
            '<div class="dg-hero-actions"><a href="#surf">Compare schools</a></div>'
        )
        retained = (
            '<figure class="dg-hero-media"><img src="/beach.jpg" alt=""></figure>'
            '<main id="main"><section id="surf"><a href="/guides/">Guides</a></section></main>'
        )
        self.assertEqual(normalise_editorial_markup("guides/bay/index.html", retired + retained), retained)
        self.assertEqual(normalise_editorial_markup("contact/index.html", retired + retained), retired + retained)

    def test_changes_comparison_copy_but_not_link_attributes_or_script_data(self):
        head = '<meta name="description" content="Compare surf hire and check tides.">'
        link = '<a href="/surf-lessons/bay/" data-note="Compare surf schools">Compare schools</a>'
        script = '<script type="application/ld+json">{"name":"Compare schools"}</script>'
        result = normalise_editorial_markup("guides/bay/index.html", head + link + script)
        self.assertEqual(result, head.replace("Compare surf hire", "Find surf hire")
                         + link.replace(">Compare schools<", ">Find surf schools<") + script)

    def test_accommodation_listing_links_use_the_accommodation_page(self):
        source = '<a class="button" href="/list-your-accommodation/">List your accommodation</a>'
        self.assertEqual(normalise_editorial_markup("contact/index.html", source),
                         source.replace("/list-your-accommodation/", "/list-your-business/accommodation/"))

    def test_listing_links_use_the_page_for_the_business_type(self):
        footer = '<a href="/list-your-school/">List or upgrade your surf school</a>'
        update = '<a href="/list-your-school/">Add or update your listing</a>'
        result = normalise_editorial_markup("surf-lessons/bay/index.html", footer + update)
        self.assertEqual(result, '<a href="/list-your-business/">List your business</a>'
                         '<a href="/list-your-business/surf-school/">Add or update your listing</a>')

    def test_only_featured_profiles_keep_their_website_link(self):
        name = "surf-schools/example/index.html"
        website = '<a class="button" href="https://www.example.co.uk/">Website</a>'
        other = '<a href="https://www.example.com/">Other</a>'
        self.assertEqual(release.render(name, website + other, "/surf-schools/example/"), "WebsiteOther")
        with patch.dict(release.featured_websites, {name: "https://www.example.co.uk/"}):
            self.assertEqual(release.render(name, website + other, "/surf-schools/example/"),
                             '<a href="https://www.example.co.uk/" rel="sponsored noopener">Website</a>Other')


if __name__ == "__main__":
    unittest.main()
