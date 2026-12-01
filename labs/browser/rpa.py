"""RPA-style bot: hard-coded selectors and positions, exactly as recorded against v1."""
from playwright.sync_api import sync_playwright
def rpa_status(page, base, claim):
    page.goto(base); page.fill("#clm", claim); page.click("#go")
    return page.inner_text("#result tr:nth-child(1) td")      # 'first row is status' (true in v1)
