import unittest

from site_footer import FOOTER, use_site_footer


class SiteFooterTest(unittest.TestCase):
    def test_old_footer_is_replaced_and_the_rest_is_kept(self):
        page = '<main>A</main><footer class="sb-site-footer"><a href="/x/">X</a></footer><script></script>'
        result = use_site_footer(page)
        self.assertEqual(result, '<main>A</main>' + FOOTER + '<script></script>')
        self.assertEqual(use_site_footer(result), result)


if __name__ == '__main__':
    unittest.main()
