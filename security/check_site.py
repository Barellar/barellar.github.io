"""Security policy checks for this site's HTML pages.

    python3 security/check_site.py [folder]

Exits with status 1 if any page breaks a rule. Standard library only.
"""
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.csp = None
        self.ids = set()
        self.links = []
        self.problems = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        line = self.getpos()[0]
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "meta" and (attrs.get("http-equiv") or "").lower() == "content-security-policy":
            self.csp = attrs.get("content") or ""
        if tag == "style" or "style" in attrs:
            self.problems.append((line, "inline style"))
        if tag == "script":
            if not attrs.get("src"):
                self.problems.append((line, "inline script"))
            elif urlsplit(attrs["src"]).netloc:
                self.problems.append((line, f"script from another site: {attrs['src']}"))
        for name in attrs:
            if name.startswith("on"):
                self.problems.append((line, f"inline event handler: {name}"))
        for name in ("href", "src"):
            if attrs.get(name):
                self.links.append((line, attrs[name]))


def check_policy(csp):
    if csp is None:
        return ["no Content-Security-Policy"]
    rules = {}
    for part in csp.split(";"):
        if part.split():
            name, *values = part.split()
            rules[name.lower()] = values
    problems = []
    if rules.get("default-src") != ["'none'"]:
        problems.append("policy must start from default-src 'none'")
    if rules.get("script-src", ["'self'"]) != ["'self'"]:
        problems.append("policy must only allow this site's own scripts")
    if any("unsafe" in value for values in rules.values() for value in values):
        problems.append("policy contains an unsafe- exception")
    return problems


def check_site(root):
    root = Path(root).resolve()
    pages = {path: Page(path.read_text(encoding="utf-8")) for path in sorted(root.rglob("*.html"))}
    found = [] if pages else ["no HTML pages found"]
    for path, page in pages.items():
        name = path.relative_to(root)
        found += [f"{name}: {problem}" for problem in check_policy(page.csp)]
        problems = list(page.problems)
        for line, link in page.links:
            url = urlsplit(link)
            if url.scheme in ("http", "javascript", "data"):
                problems.append((line, f"unsafe link: {link}"))
            if url.scheme or url.netloc:
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if target.is_dir():
                target /= "index.html"
            if not target.is_relative_to(root) or not target.exists():
                problems.append((line, f"broken link: {link}"))
            elif url.fragment and target in pages and url.fragment not in pages[target].ids:
                problems.append((line, f"broken link: {link}"))
        found += [f"{name}:{line}: {problem}" for line, problem in sorted(problems)]
    return len(pages), found


if __name__ == "__main__":
    count, problems = check_site(sys.argv[1] if len(sys.argv) > 1 else ".")
    print("\n".join(problems) if problems else f"{count} pages checked, no problems")
    sys.exit(1 if problems else 0)
