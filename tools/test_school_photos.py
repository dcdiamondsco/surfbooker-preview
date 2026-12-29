import unittest
from destination_photos import photos
from repeat_photos import spares
from school_photos import add_business_photos, add_school_photos

class SchoolPhotos(unittest.TestCase):
    def test_plain_card_gets_its_beach_photo_once(self):
        html = '<a class="listing-card" href="/surf-schools/cornish-wave/"><div class="lc-body"><h3>Cornish Wave</h3></div></a>'
        out = add_school_photos(html)
        self.assertTrue(any(s['image'] in out for s in spares['towan-newquay']))
        self.assertNotIn(photos['towan-newquay']['image'], out)
        self.assertEqual(add_school_photos(out), out)

    def test_tile_shows_only_the_name(self):
        html = ('<div class="listing-card static-listing-card">\n<div class="listing-image-wrap">\n<img src="/old.jpg" alt="Old"></div>'
                '<div class="listing-card-body"><div><h3>OA</h3><p>Blurb</p></div><a href="/surf-schools/oa-surf-club/">View</a></div></div><p>After</p>')
        out = add_school_photos(html)
        self.assertNotIn('old.jpg', out)
        self.assertNotIn('Blurb', out)
        self.assertNotIn('View', out)
        self.assertTrue(out.startswith('<a class="listing-card has-school-photo" href="/surf-schools/oa-surf-club/">'))
        self.assertTrue(out.endswith('<h3>OA</h3></div></a><p>After</p>'))
        self.assertEqual(out.count('<img'), 1)
        self.assertEqual(add_school_photos(out), out)

    def test_own_photo_and_other_businesses(self):
        self.assertIn('/images/north-devon-surf-school.webp', add_school_photos(
            '<article class="listing-card"><h3>NDSS</h3><a href="/surf-schools/north-devon-surf-school/">View</a></article>'))
        cafe = '<article class="listing-card"><img src="/cafe.webp" alt="Cafe"><h3>Cafe</h3></article>'
        self.assertEqual(add_school_photos(cafe), cafe)

    def test_plain_rows_become_tiles(self):
        plain = ('<div class="dg-rows">\n  <div class="dg-row">\n    <div><h3>{}</h3><span class="dg-row-type">{}</span></div>\n'
                 '    <span></span>\n    <p>Details</p>\n  </div>\n</div>')
        page = 'surf-hire/saunton/index.html'
        out = add_business_photos(page, plain.format('Saunton Surf Hire', 'Board &amp; wetsuit hire'))
        self.assertTrue(any(s['image'] in out for s in spares['saunton']))
        self.assertIn('class="dg-rows business-tiles"', out)
        self.assertIn('<h3>Saunton Surf Hire</h3></div></div></div>', out)
        self.assertNotIn('Details', out)
        self.assertEqual(add_business_photos(page, out), out)
        # One photo per business, whichever beach page it is on.
        self.assertIn('/img/spare/croyde-', add_business_photos(page, plain.format('Saltrock', 'Surf clothing shop')))
        cafe = plain.format('Beach Cafe', 'Café')
        self.assertEqual(add_business_photos(page, cafe), cafe)

    def test_school_without_a_photo_stops_the_build(self):
        with self.assertRaises(ValueError):
            add_school_photos('<a class="listing-card" href="/surf-schools/new-school/"></a>')

if __name__ == '__main__':
    unittest.main()
