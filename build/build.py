#!/usr/bin/env python3
"""Build dist/FDE_Handbook.html from chapters/*.md and appendices/*.md.

Standard library only. Markdown and Mermaid render in the browser (marked + mermaid from a CDN),
so the HTML needs internet access the first time it is opened.

Usage:  python3 build/build.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "FDE_Handbook.html"
TITLE = "Forward Deployed: The Complete Handbook for AI Forward Deployed Engineers"


def collect():
    docs = []
    for folder in ("chapters", "appendices"):
        for path in sorted((ROOT / folder).glob("*.md")):
            text = path.read_text(encoding="utf-8")
            m = re.search(r"^#\s+(.+)$", text, re.M)
            title = m.group(1).strip() if m else path.stem
            words = len(re.findall(r"\b\w+\b", re.sub(r"```.*?```", "", text, flags=re.S)))
            docs.append({"id": path.stem, "title": title, "md": text, "words": words})
    return docs


TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#fbfaf7;--fg:#1f2328;--muted:#5b6470;--accent:#0f6e6e;--card:#fff;--line:#e4e1da;--code:#f3f1ec}
@media (prefers-color-scheme:dark){:root{--bg:#15181c;--fg:#e6e6e6;--muted:#9aa3ad;--accent:#5cc8c8;--card:#1d2126;--line:#2c3138;--code:#22272e}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.7 Georgia,'Iowan Old Style',serif}
nav{position:fixed;top:0;left:0;bottom:0;width:300px;overflow:auto;padding:24px 18px;border-right:1px solid var(--line);font:14px/1.5 system-ui,sans-serif;background:var(--card)}
nav h2{font-size:15px;margin:0 0 12px}nav a{display:block;color:var(--muted);text-decoration:none;padding:4px 6px;border-radius:6px}
nav a:hover{background:var(--code);color:var(--fg)}nav small{color:var(--muted)}
main{margin-left:300px;padding:40px clamp(20px,5vw,72px);max-width:980px}
article{border-bottom:1px solid var(--line);padding-bottom:48px;margin-bottom:48px}
h1,h2,h3{font-family:system-ui,sans-serif;line-height:1.25}h1{color:var(--accent)}
a{color:var(--accent)}code{background:var(--code);padding:1px 5px;border-radius:4px;font-size:.9em}
pre{background:var(--code);padding:14px;border-radius:8px;overflow:auto}pre code{background:none;padding:0}
blockquote{margin:16px 0;padding:10px 16px;border-left:4px solid var(--accent);background:var(--card);border-radius:0 8px 8px 0}
table{border-collapse:collapse;width:100%;font:15px/1.5 system-ui,sans-serif;margin:16px 0}
th,td{border:1px solid var(--line);padding:7px 10px;vertical-align:top;text-align:left}th{background:var(--code)}
pre.mermaid{background:var(--card);text-align:center}
@media (max-width:900px){nav{position:static;width:auto;border-right:0;border-bottom:1px solid var(--line)}main{margin-left:0}}
</style></head><body>
<nav><h2>__TITLE__</h2><div id="toc"></div></nav>
<main id="book"></main>
<script id="data" type="application/json">__DATA__</script>
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<script type="module">
import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
const docs = JSON.parse(document.getElementById("data").textContent);
const esc = s => s.replace(/[&<>]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));
marked.use({renderer:{code(tok, langArg){
  const text = typeof tok === "object" ? tok.text : tok;
  const lang = typeof tok === "object" ? tok.lang : langArg;
  if ((lang||"").trim() === "mermaid") return `<pre class="mermaid">${esc(text)}</pre>`;
  return false;
}}});
const book = document.getElementById("book"), toc = document.getElementById("toc");
for (const d of docs){
  const a = document.createElement("article"); a.id = d.id; a.innerHTML = marked.parse(d.md); book.appendChild(a);
  const l = document.createElement("a"); l.href = "#"+d.id; l.innerHTML = `${esc(d.title)} <small>· ${d.words.toLocaleString()} words</small>`; toc.appendChild(l);
}
const dark = matchMedia("(prefers-color-scheme: dark)").matches;
mermaid.initialize({startOnLoad:false, theme: dark ? "dark" : "default", securityLevel:"strict"});
await mermaid.run({querySelector:"pre.mermaid"});
</script></body></html>
"""


def main():
    docs = collect()
    data = json.dumps(docs, ensure_ascii=False).replace("</", "<\\/")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(TEMPLATE.replace("__TITLE__", TITLE).replace("__DATA__", data), encoding="utf-8")
    total = sum(d["words"] for d in docs)
    for d in docs:
        print(f"{d['words']:>7,}  {d['id']}")
    print(f"{total:>7,}  TOTAL ({len(docs)} files) -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
