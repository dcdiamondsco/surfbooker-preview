import unittest

from visitor_count import TAG_ID, add_visitor_count


class VisitorCountTest(unittest.TestCase):
    def test_added_once_inside_the_head(self):
        result = add_visitor_count('<head><title>A</title></head><body></body>')
        self.assertEqual(result.count(f"gtag('config', '{TAG_ID}')"), 1)
        self.assertLess(result.index(TAG_ID), result.index('</head>'))
        self.assertEqual(add_visitor_count(result), result)

    def test_redirect_pages_are_left_alone(self):
        page = '<head><meta http-equiv="refresh" content="0;url=/x/"></head>'
        self.assertEqual(add_visitor_count(page), page)


if __name__ == '__main__':
    unittest.main()
