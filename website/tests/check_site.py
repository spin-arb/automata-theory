"""Check routes, reachability, search, local references and the deployment boundary."""
from html.parser import HTMLParser
import json
import os
import subprocess
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build import CONCEPTS, EXCLUSIONS, RECORDS, SITE  # noqa: E402


root = SITE / "_build"
prefix = "/automata-theory/"
canonical = "https://spin-arb.github.io" + prefix

expected = {"index.html", "404.html", "sources/index.html", "catalogue/index.html"}
expected.update(slug + "/index.html" for slug in CONCEPTS)
expected.update(record.page.removesuffix(".md") + "/index.html" for record in RECORDS.values())


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links, self.ids, self.canonical = [], set(), None
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if "id" in data:
            self.ids.add(data["id"])
        if tag in {"a", "link", "script", "img"}:
            self.links.extend(data[key] for key in ("href", "src") if key in data)
        if tag == "link" and data.get("rel") == "canonical":
            self.canonical = data["href"]


def local_target(path, link):
    url = urlsplit(link)
    if (url.scheme or url.netloc) and url.netloc != "spin-arb.github.io":
        return None, url
    if not url.path:
        target = path
    elif url.path.startswith(prefix):
        target = root / unquote(url.path.removeprefix(prefix))
    else:
        target = path.parent / unquote(url.path)
    target = target.resolve()
    assert target.is_relative_to(root), (path, link, target)
    if target.is_dir():
        target /= "index.html"
    return target, url


pages = {path.resolve(): Page(path) for path in root.rglob("*.html")}
assert {path.relative_to(root).as_posix() for path in pages} == expected
assert not (root / "CNAME").exists()
for path in root.rglob("*"):
    assert path.relative_to(root).parts[0] not in {"research", "library", "frontier", ".github"} or path.is_dir()
    assert path.suffix not in {".pdf", ".ps", ".gz", ".toml", ".py", ".tsv", ".md", ".djvu"}

for path, page in pages.items():
    if path.name != "404.html":
        route = path.relative_to(root).as_posix().removesuffix("index.html")
        assert page.canonical == canonical + route, (path, page.canonical)
    for link in page.links:
        target, url = local_target(path, link)
        if target is None:
            continue
        assert target.is_file(), (path, link, target)
        if url.fragment and target in pages:
            assert unquote(url.fragment) in pages[target].ids, (path, link)

# Every published record is reachable by following links from the home page.
home = (root / "index.html").resolve()
seen, queue = {home}, [home]
while queue:
    path = queue.pop()
    for link in pages[path].links:
        target, _ = local_target(path, link)
        if target in pages and target not in seen:
            seen.add(target)
            queue.append(target)
record_pages = {(root / record.page.removesuffix(".md") / "index.html").resolve() for record in RECORDS.values()}
assert not record_pages - seen, sorted(str(p) for p in record_pages - seen)

# Every record is in the search index under its route, with its identifier searchable.
items = json.loads((root / "search.json").read_text())["items"]
indexed = {}
for item in items:
    indexed.setdefault(item["location"].split("#", 1)[0], []).append(item.get("text", "") + item.get("title", ""))
for record in RECORDS.values():
    route = record.page.removesuffix(".md") + "/"
    assert route in indexed, route
    assert any(record.meta["id"] in text for text in indexed[route]), (route, record.meta["id"])

# The catalogue lists every record.
catalogue = (root / "catalogue/index.html").resolve()
listed = {target for link in pages[catalogue].links if (target := local_target(catalogue, link)[0])}
assert record_pages <= listed, sorted(str(p) for p in record_pages - listed)

print(f"Verified {len(pages)} public routes ({len(RECORDS)} records, {len(EXCLUSIONS)} withheld), "
      "reachability, search, canonical metadata, links, anchors and deployment boundary.")

if not os.environ.get("AUTOMATA_THEORY_DISCOVERY_CLONE"):
    subprocess.run([sys.executable, str(Path(__file__).with_name("check_discovery.py"))], check=True)
