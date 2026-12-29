"""Run with: python3 -m unittest discover security"""
import tempfile
import unittest
from pathlib import Path

from check_site import check_site

POLICY = "default-src 'none'; script-src 'self'"


class CheckSite(unittest.TestCase):
    def problems(self, body, policy=POLICY):
        with tempfile.TemporaryDirectory() as folder:
            meta = f'<meta http-equiv="Content-Security-Policy" content="{policy}">' if policy else ""
            Path(folder, "index.html").write_text(meta + body, encoding="utf-8")
            Path(folder, "app.js").write_text("", encoding="utf-8")
            return check_site(folder)[1]

    def assertCaught(self, text, body="", **options):
        self.assertTrue(any(text in p for p in self.problems(body, **options)), text)

    def test_safe_page_passes(self):
        self.assertEqual(self.problems('<p id="a"></p><a href="#a">x</a><script src="app.js?v=1"></script>'), [])

    def test_weak_or_missing_policy(self):
        self.assertCaught("no Content-Security-Policy", policy=None)
        self.assertCaught("default-src", policy="script-src 'self'")
        self.assertCaught("own scripts", policy="default-src 'none'; script-src *")
        self.assertCaught("unsafe-", policy=POLICY + "; style-src 'unsafe-inline'")

    def test_inline_code(self):
        self.assertCaught("inline script", "<script>alert(1)</script>")
        self.assertCaught("inline event handler", '<img src="app.js" onerror="alert(1)">')
        self.assertCaught("inline style", '<p style="color:red">x</p>')

    def test_untrusted_sources(self):
        self.assertCaught("another site", '<script src="https://cdn.example/x.js"></script>')
        self.assertCaught("unsafe link", '<a href="http://example.com">x</a>')
        self.assertCaught("unsafe link", '<a href="javascript:alert(1)">x</a>')

    def test_broken_links(self):
        self.assertCaught("broken link", '<a href="missing.html">x</a>')
        self.assertCaught("broken link", '<a href="#missing">x</a>')


if __name__ == "__main__":
    unittest.main()
