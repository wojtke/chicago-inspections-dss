# Course documents: Wojciech's version (Z1–Z3)

This branch (`z1-z3-wojtek`) keeps Wojciech Jasiński's versions of the documents for the SWD course
(Systemy wspomagania decyzji, MiNI PW, winter 2026/27). They are written in Polish.

Piotr Iśtok wrote his own versions of the same documents at the same time. His were merged into
`final-product` through PR #1 (`docs/z1/karta-v3`, `docs/z2/z2.*`, `docs/z3/z3.pdf` and the slide
sources there). This branch starts from `final-product` before that merge (`cc6941c`). The app code is
the same on both branches; only `docs/` differs.

| Path | What it is |
|---|---|
| `z1/karta-v3.tex`, `.pdf` | Z1, decision-problem card: the version Wojciech submitted in LeON on 25.11.2026. Piotr's later edit of it, on `final-product`, is the one that was graded |
| `z1/karta.tex`, `karta-v2.tex` | earlier drafts of the same card (v1, v2) |
| `z1/karta-szkic.tex` | the first outline of the card |
| `z1/proces.tex`, `proces-schemat.tex` | the process the problem sits in, and its diagram as a standalone page |
| `z2/z2.tex`, `.pdf` | Z2 report: methods, tools, prototype, validation (12 pages) |
| `z2/analysis.py` → `z2/data/` | extra numbers for Z2: AHP weight sensitivity and a worked example day |
| `z2/fig/` | architecture and process diagrams (TikZ, with PDF and PNG exports) |
| `z3/deck/` | Z3 slides (16): `slides/*.html` in `deck.json` order, `deck.css`, screenshots in `img/`, `speaker-notes.md`, rendered `z3.pdf` |
| `z3/maps.py` → `z3/maps/` | the maps on the slides (SVG) and the numbers they quote (`facts.json`) |
| `z3/fig/architektura.*` | architecture diagram for the slides |
| `z3/obrona.md` | demo script and likely defence questions with answers |
| `z3/outline.md`, `z3/deck.md` | slide outline and draft slide text, from before the slides were made |

The slides were made as a Claude Slides artifact; `z3/deck/` is its exported copy, with image links
pointing at files in this repo.

## Rebuilding

All numbers come from the app's own pipeline, so run that first (about 20 minutes, mostly the replay):

```
uv run insp data && uv run insp train && uv run insp evaluate
uv run python docs/z2/analysis.py                      # docs/z2/data/
cd docs/z2 && pdflatex z2.tex && pdflatex z2.tex       # same for docs/z1/*.tex and the fig/*.tex diagrams
uv run python docs/z3/maps.py                          # docs/z3/maps/
python3 docs/z3/deck/build.py                          # docs/z3/deck/z3.pdf, needs Google Chrome
```

The LaTeX files take shared pieces from `docs/tech-report/` (logo, `data/numbers.tex`) and the app
screenshots in `docs/`.
