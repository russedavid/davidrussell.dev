"""Exercise the actual HTMX runtime against an already-running local server."""

import argparse
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright


def check(url, output=None):
    if urlparse(url).hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("Use a local server; this check does not exercise production.")
    if output:
        output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for label, width in (("desktop", 1440), ("phone", 390), ("narrow", 320)):
                page = browser.new_page(viewport={"width": width, "height": 900}, color_scheme="dark")
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(url + "/", wait_until="networkidle")
                assert page.locator("html").get_attribute("data-theme") == "light"
                assert page.locator("body").evaluate("e=>getComputedStyle(e).backgroundColor") == "rgb(247, 247, 231)"
                assert page.locator(".social-description").first.evaluate("e=>getComputedStyle(e).color") != "rgb(1, 114, 173)"
                assert page.locator(".social-card img").count() == 4
                for name, path in (("home", "/"), ("projects", "/projects"), ("story", "/projects/story-copilot"), ("career", "/projects/career-workbench"), ("otsc", "/projects/otsc"), ("blog", "/blog")):
                    page.goto(url + path, wait_until="networkidle")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (label, path)
                    assert page.locator("h1").count() == 1
                    assert page.evaluate("[...document.images].every(i=>i.complete && i.naturalWidth>0)")
                    assert not page.evaluate("[...document.querySelectorAll('main *')].filter(e=>e.getBoundingClientRect().width>100 && e.getBoundingClientRect().height>20 && getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)').map(e=>e.className)"), (label, path, "bright-white surface")
                    if output:
                        page.screenshot(path=str(output / f"{name}-{label}.png"), full_page=True)
                page.goto(url + "/projects/otsc", wait_until="networkidle")
                page.get_by_role("link", name="2. New requirement").click()
                page.get_by_text("Respect the receiver’s Retry-After delay", exact=True).wait_for()
                assert "retry_after" in page.locator(".sample-code").inner_text()
                before = page.locator(".sample-code").inner_text()
                page.get_by_role("link", name="3. No new information").click()
                page.get_by_text("Keep the current proposal", exact=True).wait_for()
                assert before == page.locator(".sample-code").inner_text()
                page.goto(url + "/projects/career-workbench", wait_until="networkidle")
                page.get_by_role("link", name="2. Correction", exact=True).click()
                page.get_by_text("Remove the unsupported reduction claim", exact=True).wait_for()
                assert page.locator(".historical-claim").count() == 1
                page.get_by_role("link", name="3. Revised profile", exact=True).click()
                page.get_by_text("Write the contribution that is supported", exact=True).wait_for()
                assert "across three branches" in page.locator(".career-artifact").inner_text()
                page.get_by_role("button", name="Use dark theme").click()
                assert page.locator("body").evaluate("e=>getComputedStyle(e).backgroundColor") == "rgb(24, 24, 22)"
                for name, path in (("home", "/"), ("story", "/projects/story-copilot")):
                    page.goto(url + path, wait_until="networkidle")
                    assert page.locator("html").get_attribute("data-theme") == "dark"
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (label, path, "dark")
                    if output:
                        page.screenshot(path=str(output / f"{name}-{label}-dark.png"), full_page=True)
                assert not errors, errors
                page.close()
                print(f"{label}: pages, layout, theme, and walkthrough passed")
            context = browser.new_context(java_script_enabled=False)
            page = context.new_page()
            page.goto(url + "/projects/otsc")
            page.get_by_role("link", name="2. New requirement").click()
            assert page.get_by_text("Respect the receiver’s Retry-After delay", exact=True).is_visible()
            page.goto(url + "/projects/career-workbench")
            page.get_by_role("link", name="2. Correction", exact=True).click()
            assert page.get_by_text("Remove the unsupported reduction claim", exact=True).is_visible()
            context.close()
            print("No-JavaScript walkthrough navigation passed")
        finally:
            browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8017")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    check(args.url.rstrip("/"), args.output)
