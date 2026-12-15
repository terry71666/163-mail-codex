"""Local validation of the release website. No requests to mail servers."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re

ROOT = Path(__file__).resolve().parent
VERSION = "v2.0.0-beta.1"
PROJECT = "https://github.com/terry71666/163-mail-codex"
PREFIX = PROJECT + "/releases/download/" + VERSION + "/"
FILES = ["Mail163-Windows-x64.exe"]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.images = []
        self.tags = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        assert tag not in ("input", "form", "iframe", "script", "object", "textarea"), tag
        if "id" in values:
            assert values["id"] not in self.ids
            self.ids.add(values["id"])
        if tag == "a":
            self.links.append(values["href"])
        if tag == "img":
            self.images.append(values["src"])
            assert values.get("alt")
        if tag not in ("meta","br","img","link","hr"):
            self.tags.append(tag)

    def handle_endtag(self, tag):
        assert self.tags and self.tags.pop()==tag, tag


def check_site():
    html = (ROOT/"index.html").read_text("utf-8")
    page=Page()
    page.feed(html)
    page.close()
    assert not page.tags
    for url in page.links:
        if url.startswith("#"):
            assert url[1:] in page.ids
        else:
            assert urlsplit(url).scheme=="https"
    screenshots = [f"previews/{page}-{lang}.png" for page in ("setup", "help") for lang in ("zh", "en")]
    assert sorted(page.images) == sorted(["demo-en.gif","demo-zh.gif", *screenshots])
    for img in page.images:
        data = (ROOT/img).read_bytes()
        if img.endswith(".png"):
            assert data.startswith(b"\x89PNG\r\n\x1a\n") and data[16:24] == bytes.fromhex("000001ec0000027a")
        else:
            assert data.startswith(b"GIF8")
    assert "Mail163-macOS-" not in html and "Mail163.app" not in html
    expected=Counter({PREFIX+item:2 for item in FILES})
    assert Counter(link for link in page.links if "/releases/download/" in link)==expected
    for name in ("README.md","README.en.md"):
        doc=(ROOT/name).read_text("utf-8")
        lang = "en" if ".en." in name else "zh"
        for asset in screenshots:
            assert doc.count(asset) == int(asset.endswith("-" + lang + ".png"))
        for link in expected:
            assert doc.count(link)==1
        assert "install-windows.cmd" not in doc and "install-mac.command" not in doc
        for target in re.findall(r"\]\(([^)\n]+)\)",doc):
            if not target.startswith(("https://","#")):
                assert (ROOT/target).is_file(), target
    print("PASS bilingual README and guide, verified Windows EXE link in each language, local illustrations, no web login form")


if __name__ == "__main__":
    check_site()
