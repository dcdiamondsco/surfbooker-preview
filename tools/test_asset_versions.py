"""Stylesheets and scripts must carry a version that follows their content."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# release.py selects the repository as its working directory at import time.
with patch("os.chdir"):
    from release import version_assets


class AssetVersionTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "a.css").write_text("a{}")
        (self.root / "b.js").write_text("1")

    def test_adds_and_replaces_versions(self):
        plain = '<link rel="stylesheet" href="/a.css"><script src="/b.js" defer></script>'
        done = version_assets(plain, self.root)
        self.assertRegex(done, r'href="/a\.css\?v=[0-9a-f]{10}"')
        self.assertRegex(done, r'src="/b\.js\?v=[0-9a-f]{10}"')
        self.assertEqual(version_assets(done, self.root), done)
        self.assertEqual(version_assets(plain.replace("a.css", "a.css?v=old"), self.root), done)

    def test_changes_when_the_file_changes(self):
        page = '<link rel="stylesheet" href="/a.css">'
        before = version_assets(page, self.root)
        (self.root / "a.css").write_text("a{color:red}")
        self.assertNotEqual(version_assets(page, self.root), before)

    def test_leaves_other_links_alone(self):
        page = '<link href="https://fonts.googleapis.com/css2?family=X"><a href="/a.css">x</a><link rel="icon" href="/i.png">'
        self.assertEqual(version_assets(page, self.root), page)


if __name__ == "__main__":
    unittest.main()
