"""Render every ```mermaid block in chapters/ and appendices/ with Mermaid 11 in headless Chromium; report errors.

Needs: pip install playwright && playwright install chromium   (network access for the Mermaid CDN)
Run from the repo root:  python3 build/check_mermaid.py [mermaid-version]   (default 11; test older versions too,
because GitHub's Markdown renderer uses its own, older Mermaid)
"""
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
diagrams = []
for f in sorted(list((ROOT / "chapters").glob("*.md")) + list((ROOT / "appendices").glob("*.md"))):
    s = f.read_text(encoding="utf-8")
    for m in re.finditer(r"```mermaid\n(.*?)```", s, re.S):
        diagrams.append({"file": f"{f.parent.name}/{f.name}", "line": s[:m.start()].count("\n") + 1, "code": m.group(1)})

HTML = """<!doctype html><html><body><script type="module">
import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@__VER__/dist/mermaid.esm.min.mjs";
mermaid.initialize({startOnLoad:false, securityLevel:"strict"});
window.checkAll = async (items) => { const out = [];
  for (let i = 0; i < items.length; i++) {
    try { await mermaid.render("d" + i, items[i]); out.push(null); }
    catch (e) { out.push(String(e && e.message ? e.message : e).slice(0, 400)); }
    document.querySelectorAll('[id^="dd"], #d' + i).forEach(n => n.remove()); }
  return out; };
window.ready = true;
</script></body></html>"""

if __name__ == "__main__":
    import sys
    version = sys.argv[1] if len(sys.argv) > 1 else "11"
    with sync_playwright() as p:
        browser = p.chromium.launch(); page = browser.new_page()
        page.set_content(HTML.replace("__VER__", version)); page.wait_for_function("window.ready === true", timeout=60000)
        results = page.evaluate("items => window.checkAll(items)", [d["code"] for d in diagrams])
        browser.close()
    errors = [(d, e) for d, e in zip(diagrams, results) if e]
    print(f"mermaid@{version}: rendered {len(diagrams)} diagrams, errors: {len(errors)}")
    for d, e in errors:
        print(f"--- {d['file']}:{d['line']}\n{e}\n")
    raise SystemExit(1 if errors else 0)
