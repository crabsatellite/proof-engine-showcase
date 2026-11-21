"""Exercise the shipped example locally with Playwright Chromium."""

from pathlib import Path

from playwright.sync_api import sync_playwright


def check_page(browser, url, width):
    page = browser.new_page(viewport={"width": width, "height": 850})
    errors = []
    requests = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda request: requests.append(request.url))
    page.goto(url)
    assert page.locator("body").evaluate("(body) => body.scrollWidth <= innerWidth")
    grow = page.get_by_role("button", name="Make it bigger")
    shrink = page.get_by_role("button", name="Make it smaller")
    assert shrink.is_disabled()
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.textContent") == "Go to the result"
    page.keyboard.press("Tab")
    assert grow.evaluate("(target) => target === document.activeElement")
    for size in range(1, 9):
        assert page.locator(".tile").count() == size**2
        assert page.locator(".new").count() == 2 * size - 1
        assert page.locator("#total").inner_text().endswith(f"= {size**2} tiles.")
        if size < 8:
            page.keyboard.press("Enter")
    assert grow.is_disabled()
    assert shrink.evaluate("(target) => target === document.activeElement")
    for size in range(7, 0, -1):
        page.keyboard.press("Enter")
        assert page.locator(".tile").count() == size**2
        assert page.locator(".new").count() == 2 * size - 1
    assert shrink.is_disabled()
    assert grow.evaluate("(target) => target === document.activeElement")
    page.get_by_role("link", name="Go to the result").click()
    assert page.url.endswith("#result")
    page.get_by_text("Try a size outside the picture", exact=True).click()
    answer = page.get_by_text("That is 21 tiles", exact=False)
    assert not answer.is_visible()
    page.get_by_text("Check your reasoning", exact=True).click()
    assert answer.is_visible()
    assert not [request for request in requests if request.startswith(("http:", "https:"))]
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    import sys

    page = Path(sys.argv[1]).resolve().as_uri()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, args=["--mute-audio"])
        for width in (320, 1100):
            check_page(browser, page, width)
        print(f"Chromium {browser.version}: both widths, all sizes, keyboard and offline use passed.")
        browser.close()
