import unittest
from destination_photos import file, photos
from repeat_photos import differs_only_by_spares, page_photos, repeats, swap_repeats

hero = f'<html><body><figure class="dg-hero-media"><img src="{file(photos["fistral"], 1200)}" alt="Fistral"></figure><h1>Fistral</h1>'
link = f'<a class="plan-card" href="/guides/fistral/"><h3>Guide</h3><img src="{file(photos["fistral"], 800)}" alt="Fistral"></a>'

class RepeatPhotos(unittest.TestCase):
    def test_header_keeps_its_photo_and_links_change(self):
        page = hero + link + link
        out = swap_repeats('guides/fistral/index.html', page)
        self.assertTrue(repeats(page))
        self.assertFalse(repeats(out))
        self.assertTrue(out.startswith(hero))
        self.assertEqual(out.count('/img/spare/fistral-1-960.webp"'), 1)
        self.assertEqual(len(page_photos(out)), 3)
        self.assertEqual(swap_repeats('guides/fistral/index.html', out), out)
        self.assertTrue(differs_only_by_spares(out, page))
        self.assertFalse(differs_only_by_spares(out, page.replace('Guide', 'Other')))

    def test_page_without_repeats_is_unchanged(self):
        self.assertEqual(swap_repeats('index.html', hero), hero)

if __name__ == '__main__':
    unittest.main()
