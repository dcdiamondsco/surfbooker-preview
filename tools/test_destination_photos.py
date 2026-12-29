import unittest
from destination_photos import add_destination_photos, file, photos

class DestinationPhotos(unittest.TestCase):
    def test_index_card_uses_the_beach_photo_and_keeps_its_overlay(self):
        html = "<article class=\"guide-card\" style=\"background-image:linear-gradient(red,blue),url('/old.webp')\"><a href=\"/guides/fistral/\">Fistral</a></article>"
        out = add_destination_photos('guides/cornwall/index.html', html)
        self.assertIn('linear-gradient(red,blue)', out)
        self.assertIn(file(photos['fistral'], 800), out)
        self.assertNotIn('/old.webp', out)

    def test_lessons_link_card_keeps_its_activity_photo(self):
        html = '<a class="plan-card" href="/surf-lessons/fistral/"><img src="/lesson.webp" alt="Lesson"></a>'
        self.assertEqual(add_destination_photos('accommodation/newquay/index.html', html), html)

    def test_header_share_image_and_second_run(self):
        html = ('<head><meta property="og:image" content="https://surfbooker.com/old.jpg"></head><body>'
                '<figure class="dg-hero-media"><img src="/old.webp" alt=""></figure><h1>Surf lessons</h1></body>')
        out = add_destination_photos('surf-lessons/fistral/index.html', html)
        self.assertNotIn('old.', out)
        self.assertEqual(add_destination_photos('surf-lessons/fistral/index.html', out), out)

    def test_other_places_are_left_alone(self):
        html = '<a class="location-card" href="/accommodation/bude/"><img src="/bude.webp" alt="Bude"></a>'
        self.assertEqual(add_destination_photos('accommodation/cornwall/index.html', html), html)

if __name__ == '__main__':
    unittest.main()
