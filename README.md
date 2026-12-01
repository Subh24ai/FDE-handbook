# Forward Deployed: The Complete Handbook for AI Forward Deployed Engineers

A book for GenAI engineers (about two years of experience, India-based or global) who want AI Forward Deployed Engineer / Applied AI Engineer roles at AI labs, product startups, enterprises and consultancies, or who deliver AI products to clients independently.

**52 chapters in 10 Parts plus Appendices A–H, with the experiment code in `labs/`**, following one fictional engagement (Sahyadri Mutual, a fictional insurer) from the first call to production. Every chapter has a mind map, concept sections, decisions and trade-offs, a build spec, an interview corner and checked sources.

## Read it

- **Single-file HTML:** open [`dist/FDE_Handbook.html`](dist/FDE_Handbook.html) in a browser (Markdown and Mermaid diagrams render from a CDN).
- **Markdown sources:** [`chapters/`](chapters/) and [`appendices/`](appendices/).
- Start with [`chapters/00-how-to-use-this-book.md`](chapters/00-how-to-use-this-book.md) for reading paths.

## Build

```bash
python3 build/make_appendices.py   # regenerates appendices B, D, E, F from the chapters
python3 build/build.py             # writes dist/FDE_Handbook.html
```

Both scripts use the Python standard library only.

Quality checks (optional):

```bash
python3 build/check_xrefs.py      # every 'Chapter N' reference points to an existing chapter
python3 build/check_mermaid.py    # renders every Mermaid diagram (needs playwright + chromium)
```

## Repository layout

| Path | Contents |
|---|---|
| `chapters/` | One Markdown file per chapter (`NN-slug.md`) |
| `appendices/` | A mind map, B glossary, C cheat sheets, D templates, E question bank, F reading list, G study plan, H stack tables |
| `build/` | Build, appendix-generation and checking scripts |
| `labs/` | The experiment scripts behind the chapters' measurements, mapped by chapter (see `labs/README.md`) |
| `dist/` | Generated HTML (don't edit by hand) |

## A note on accuracy

Fast-moving facts carry an "as of" date; unverified items are tagged ⚠. Experiments were run on one laptop with small local models and fictional data: read their numbers as illustrations of mechanisms, not general rates. Sahyadri Mutual, Anvaya Labs, Godavari Freight and their people are fictional.
