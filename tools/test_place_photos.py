import unittest
from place_photos import add_place_photos

class PlacePhotos(unittest.TestCase):
    def check(self, text, photos):
        done = add_place_photos(text)
        self.assertEqual(done.count('<img'), photos)
        self.assertEqual(add_place_photos(done), done)
        return done

    def test_nearby_area(self):
        self.check('<a class="base-link" href="/accommodation/newquay/"><span>Newquay</span></a>', 1)

    def test_accommodation_link(self):
        self.check('<aside class="sb-accommodation-crosslink" aria-label="x"><span>Plan where to stay</span><a href="/accommodation/newquay/">Explore accommodation in Newquay</a></aside>', 1)

    def test_nearby_beaches_become_cards(self):
        done = self.check('<div class="info-grid"><div class="info-card"><span class="small-label">Nearby</span><h3>Nearby beaches</h3><p><a href="/surf-hire/croyde/">Croyde</a> (5 minutes), <a href="/surf-hire/saunton/">Saunton Sands</a>.</p></div>\n</div>', 2)
        self.assertNotIn('info-card', done)

    def test_unknown_stay_fails(self):
        with self.assertRaises(ValueError):
            add_place_photos('<a class="listing-card" href="/accommodation/stays/no-such-stay/">x</a>')

if __name__ == '__main__':
    unittest.main()
