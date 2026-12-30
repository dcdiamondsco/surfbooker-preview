"""Held venue menus must stay off the release output."""
import unittest
from unittest.mock import patch

from venue_menus import apply_release_menus, load_menus, render_menu


class VenueMenuHoldTests(unittest.TestCase):
    def test_every_menu_starts_held(self):
        menus = load_menus()["venues"]
        self.assertEqual(
            set(menus),
            {
                "food-drink/instow/the-instow-arms/index.html",
                "food-drink/westward-ho/cabana/index.html",
                "food-drink/clevedon/teatro-lounge/index.html",
                "food-drink/westward-ho/the-pier-house/index.html",
                "food-drink/westward-ho/tea-on-the-green/index.html",
                "food-drink/westward-ho/the-waterfront-inn/index.html",
            },
        )
        self.assertTrue(all(menu["status"] == "held" for menu in menus.values()))

    def test_listing_pages_have_no_menu_block(self):
        from pathlib import Path
        for page in (
            "food-drink/croyde/the-thatch/index.html",
            "food-drink/croyde/cafe-croyde-bay/index.html",
            "food-drink/westward-ho/morans/index.html",
        ):
            text = Path(page).read_text()
            self.assertNotIn("data-menu-status", text)
            self.assertNotIn("venue-menus", text)

    def test_shared_partial_is_not_a_published_page(self):
        from pathlib import Path
        self.assertTrue(Path("partials/venue-menu.html").is_file())
        self.assertIn('data-menu-status="held"', Path("partials/venue-menu.html").read_text())

    def test_release_strips_held_menu_and_keeps_official_link(self):
        page = "food-drink/instow/the-instow-arms/index.html"
        menu = load_menus()["venues"][page]
        source = "<html><body>" + render_menu(menu) + "</body></html>"
        self.assertIn('data-menu-status="held"', source)
        self.assertIn("Seafood boil", source)
        released = apply_release_menus(page, source)
        self.assertNotIn('data-menu-status="held"', released)
        self.assertNotIn("rwts-menu-list", released)
        self.assertNotIn("Seafood boil", released)
        self.assertIn("venue-menu-fallback", released)
        self.assertIn(menu["official_menu_url"], released)

    def test_approved_menu_is_kept(self):
        page = "food-drink/instow/the-instow-arms/index.html"
        menu = dict(load_menus()["venues"][page], status="approved")
        source = "<html><body>" + render_menu(menu) + "</body></html>"
        with patch("venue_menus.load_menus", return_value={"venues": {page: menu}}):
            released = apply_release_menus(page, source)
        self.assertIn('data-menu-status="approved"', released)
        self.assertIn("Seafood boil", released)
        self.assertNotIn("venue-menu-fallback", released)


if __name__ == "__main__":
    unittest.main()
