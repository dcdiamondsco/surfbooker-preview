import tempfile, unittest
from pathlib import Path
from page_speed import add_speed, steady_fonts, without_speed

FONT = '<link href="https://fonts.googleapis.com/css2?family=X" rel="stylesheet">'


class PageSpeed(unittest.TestCase):
    def page(self, size):
        root = Path(tempfile.mkdtemp())
        (root / 'x-1200.webp').write_bytes(b'0' * size)
        (root / 'x-800.webp').write_bytes(b'0')
        text = ('<head><title>T</title><style>\n.hero{color:red;background:linear-gradient(1deg,rgba(0,0,0,.1),#000),url("/x-1200.webp") center}\n'
                '</style>' + FONT + '</head><body><header class="hero"></header>')
        return root, text, add_speed(text, root)

    def test_phones_get_the_small_photo(self):
        root, text, done = self.page(90_000)
        self.assertIn('href="/x-800.webp" media="(max-width: 700px)"', done)
        self.assertIn('body .hero{background-image:linear-gradient(1deg,rgba(0,0,0,.1),#000),url("/x-800.webp")}', done)
        self.assertEqual(add_speed(done, root), done)
        self.assertNotIn('body .hero{', without_speed(done))

    def test_small_photo_is_only_preloaded(self):
        done = self.page(10)[2]
        self.assertIn('<link rel="preload" as="image" href="/x-1200.webp" fetchpriority="high">', done)
        self.assertNotIn('x-800', done)

    def test_fonts_do_not_block(self):
        self.assertIn('media="print" onload', self.page(10)[2])

    def test_stand_in_fonts(self):
        done = steady_fonts('a{font:1em "Space Grotesk", sans-serif}')
        self.assertEqual(done, 'a{font:1em "Space Grotesk", SbArial, SbRoboto, sans-serif}')
        self.assertEqual(steady_fonts(done), done)


if __name__ == '__main__': unittest.main()
