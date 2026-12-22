"""Take README screenshots of the built site. Run from the repo root after build-site:
    uv run --with playwright python scripts/screenshots.py _site docs/img
Uses your installed Google Chrome (no Playwright browser download)."""

import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

site, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(site))
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8799), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:8799/"
KOTTI = {"latitude": 52.4995, "longitude": 13.418}


def shot(browser, name, *, geo=False, base=None, then=None, size=(1100, 650)):
    ctx = browser.new_context(
        viewport={"width": size[0], "height": size[1]},
        device_scale_factor=2,
        geolocation=KOTTI if geo else None,
        permissions=["geolocation"] if geo else [],
    )
    if base:
        ctx.add_init_script(f"localStorage.setItem('basemap', {base!r})")
    page = ctx.new_page()
    page.goto(URL)
    page.wait_for_selector("text=Refreshes every")
    page.add_style_tag(content="#locstatus{display:none}")  # headless has no location to show
    page.wait_for_timeout(2500 if geo else 1500)  # tiles + locate animation
    if then:
        then(page)
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(800)
    page.screenshot(path=str(out / f"{name}.jpg"), type="jpeg", quality=82)
    print("saved", name)
    ctx.close()


def open_popup(page):
    pins = page.locator(".pin:not(.stale)")
    box = page.viewport_size
    for i in range(pins.count()):  # pick a pin near the middle so the popup fits
        b = pins.nth(i).bounding_box()
        if b and 350 < b["x"] < box["width"] - 450 and 300 < b["y"] < box["height"] - 120:
            pins.nth(i).click()
            return


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    shot(browser, "overview")
    shot(browser, "nearby", geo=True, then=open_popup)
    shot(browser, "dark", geo=True, base="Dark")
    shot(browser, "satellite", geo=True, base="Satellite")
    shot(browser, "help", then=lambda pg: pg.click("#helpbtn"))
    shot(browser, "mobile", geo=True, size=(390, 760))
    browser.close()
srv.shutdown()
