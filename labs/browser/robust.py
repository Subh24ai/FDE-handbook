"""Hybrid: semantic locators (labels, roles, header names) instead of positions; read the row named 'Status'."""
import re
def robust_status(page, base, claim):
    page.goto(base)
    page.get_by_label(re.compile(r"claim", re.I)).fill(claim)
    page.get_by_role("button", name=re.compile(r"search|find", re.I)).click()
    if page.locator("#err").count(): return "NOT FOUND"
    row = page.locator("tr", has=page.locator("th", has_text=re.compile(r"^\s*status\s*$", re.I)))
    return row.locator("td").inner_text()
def guard(page):
    """Navigation allow-list: block anything outside the lookup flow (e.g. /admin/*)."""
    blocked = []
    def handler(route):
        if "/admin" in route.request.url: blocked.append(route.request.url); route.abort()
        else: route.continue_()
    page.route("**/*", handler); return blocked
