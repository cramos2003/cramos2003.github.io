import tempfile
import unittest
from pathlib import Path

from check_site import Page, check_javascript, check_reference


class SiteChecks(unittest.TestCase):
    def test_local_paths_and_anchors(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            html = root / "index.html"
            html.touch()
            (root / "style.css").touch()
            page = Page()
            page.feed('<main id="work"></main>')
            for value in ("#work", "style.css?v=1", "/"):
                self.assertIsNone(check_reference(root, html, page, "a", "href", value))
            for value in ("#missing", "absent.css", "../outside.html"):
                self.assertIsNotNone(check_reference(root, html, page, "a", "href", value))

    def test_url_and_tab_safeguards(self):
        root = Path.cwd()
        html = root / "index.html"
        page = Page()
        page.feed('<a target="_blank">Open</a><button onclick="">Button</button>')
        self.assertEqual(len(page.errors), 2)
        self.assertIsNotNone(check_reference(root, html, page, "img", "src", "http://example.org/a.png"))
        self.assertIsNotNone(check_reference(root, html, page, "script", "src", "https://example.org/a.js"))
        self.assertIsNone(check_reference(root, html, page, "a", "href", "https://example.org/"))

    def test_script_parsing(self):
        page = Page()
        page.feed('<script type="module">export const n = 1;</script>')
        _, kind, source = page.scripts[0]
        self.assertIsNone(check_javascript(source, kind == "module"))
        self.assertIsNotNone(check_javascript("const = 1;", False))


if __name__ == "__main__":
    unittest.main()
