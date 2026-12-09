"""Verify the built pages in Chromium under the project URL prefix."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import sys
from threading import Thread

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build import CONCEPTS, RECORDS, SITE, section_of  # noqa: E402


PREFIX = "/automata-theory"
routes = {"", "/sources/", "/catalogue/"}
routes.update(f"/{slug}/" for slug in CONCEPTS)
routes.update(f"/{record.page.removesuffix('.md')}/" for record in RECORDS.values())
# The outermost elements past the right edge that no scrolling or clipping box contains.
OVERFLOWING = """() => {
  const edge = window.innerWidth + 1;
  const contained = (element) => {
    for (let a = element.parentElement; a && a !== document.body; a = a.parentElement) {
      if (getComputedStyle(a).overflowX !== "visible") return true;
    }
    return false;
  };
  return [...document.body.querySelectorAll("*")]
    .filter((e) => e.getBoundingClientRect().right > edge && !contained(e)
      && e.parentElement.getBoundingClientRect().right <= edge)
    .slice(0, 5)
    .map((e) => `${e.tagName.toLowerCase()}.${[...e.classList].join(".")} `
      + `${Math.round(e.getBoundingClientRect().right)}px: ${e.textContent.trim().slice(0, 80)}`);
}"""
# A law reached through the sidebar on narrow screens: the first in navigation order.
LAW_SLUG, LAW = min(((slug, c) for slug, c in CONCEPTS.items() if section_of(c) == "Laws"),
                    key=lambda item: item[1]["label"].lower())


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if not path.startswith(PREFIX + "/"):
            return str(SITE / "_build" / "_outside_mount_")
        return super().translate_path(path.removeprefix(PREFIX))

    def log_message(self, *_):
        pass


def check():
    handler = partial(Handler, directory=str(SITE / "_build"))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as playwright:
        Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}{PREFIX}"
        chromium = os.environ.get("CHROMIUM", "/usr/bin/chromium")
        browser = playwright.chromium.launch(executable_path=None if chromium == "bundled" else chromium)
        screenshots = os.environ.get("AUTOMATA_THEORY_SCREENSHOTS")
        for width in (1440, 390, 320):
            page = browser.new_page(viewport={"width": width, "height": 900}, is_mobile=width < 500,
                                    has_touch=width < 500)
            failures = []
            page.on("pageerror", lambda error: failures.append(str(error)))
            page.on("response", lambda response: failures.append(response.url) if response.status >= 400 else None)
            page.on("requestfailed", lambda request: failures.append(request.url))
            formula_count = 0
            for route in sorted(routes):
                response = page.goto(base + (route or "/"), wait_until="networkidle")
                assert response and response.ok, (width, route)
                assert page.locator("main h1").count() == 1, (width, route)
                assert page.locator(".katex-error").count() == 0, (width, route, page.locator(".katex-error").all_text_contents())
                formulas = page.locator(".arithmatex")
                assert formulas.count() == formulas.locator("math").count(), (width, route)
                formula_count += formulas.count()
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), (
                    width, route, page.evaluate(OVERFLOWING))
                assert not failures, (width, route, failures)
                if screenshots and width != 320 and route in {"", "/catalogue/", f"/{LAW_SLUG}/"}:
                    name = route.strip("/").replace("/", "-") or "home"
                    page.screenshot(path=str(Path(screenshots) / f"{name}-{width}.png"))
            assert formula_count > 40, formula_count
            page.goto(base + "/", wait_until="networkidle")
            if width < 500:
                page.locator('.md-header label[for="__drawer"]').first.click()
                sidebar = page.locator(".md-sidebar--primary")
                sidebar.locator("label.md-nav__link", has_text="Laws").first.click()
                sidebar.get_by_role("link", name=LAW["label"], exact=True).click()
                page.wait_for_url(f"**/{LAW_SLUG}/")
                assert page.locator("main h1").count() == 1
            else:
                page.locator(".relation-grid").get_by_role("link", name="Laws", exact=True).click()
                page.wait_for_url("**/catalogue/#laws")
                assert page.locator("main h1").inner_text().startswith("Catalogue")
            print(f"Chromium {width}px: {len(routes)} pages and {formula_count} MathML expressions, with navigation")
            page.close()
        browser.close()
        server.shutdown()


if __name__ == "__main__":
    check()
