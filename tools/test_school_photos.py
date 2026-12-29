import unittest
from destination_photos import file, photos
from school_photos import add_school_photos

class SchoolPhotos(unittest.TestCase):
    def test_plain_card_gets_its_beach_photo_once(self):
        html = '<a class="listing-card" href="/surf-schools/cornish-wave/"><div class="lc-body"><h3>Cornish Wave</h3></div></a>'
        out = add_school_photos(html)
        self.assertIn(file(photos['towan-newquay'], 800), out)
        self.assertEqual(add_school_photos(out), out)

    def test_old_photo_is_replaced_and_text_kept(self):
        html = ('<div class="listing-card static-listing-card">\n<div class="listing-image-wrap">\n<img src="/old.jpg" alt="Old"></div>'
                '<div class="listing-card-body"><div><h3>OA</h3></div><a href="/surf-schools/oa-surf-club/">View</a></div></div><p>After</p>')
        out = add_school_photos(html)
        self.assertNotIn('old.jpg', out)
        self.assertIn('<h3>OA</h3>', out)
        self.assertTrue(out.endswith('</div></div><p>After</p>'))
        self.assertEqual(out.count('<img'), 1)

    def test_own_photo_and_other_businesses(self):
        self.assertIn('/images/north-devon-surf-school.webp', add_school_photos(
            '<article class="listing-card"><a href="/surf-schools/north-devon-surf-school/">View</a></article>'))
        loose = add_school_photos('<article class="listing-card"><h3>Discovery</h3><p>Text</p><a href="/surf-schools/discovery-surf-school/">View</a></article>')
        self.assertIn('<div class="school-card-copy"><h3>', loose)
        self.assertTrue(loose.endswith('</a></div></article>'))
        self.assertEqual(add_school_photos(loose), loose)
        cafe = '<article class="listing-card"><img src="/cafe.webp" alt="Cafe"><h3>Cafe</h3></article>'
        self.assertEqual(add_school_photos(cafe), cafe)

    def test_school_without_a_photo_stops_the_build(self):
        with self.assertRaises(ValueError):
            add_school_photos('<a class="listing-card" href="/surf-schools/new-school/"></a>')

if __name__ == '__main__':
    unittest.main()
