"""Render the Z3 deck (slides/*.html in deck.json order, styled by deck.css) to a PDF with headless Chrome.

    python3 docs/z3/deck/build.py [out.pdf]      # default: docs/z3/deck/z3.pdf

The slides were made in a Claude Slides artifact; this folder is its exported copy. Images point at
files in the repo (../maps, ../fig, img/), so `docs/z3/maps.py` must have been run first. Speaker
notes sit in each slide's <aside> (hidden in the PDF) and are collected in speaker-notes.md.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / "z3.pdf"
CHROME = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium") or \
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PAGE = """
@page { size: 1920px 1080px; margin: 0 }
* { margin: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact }
body { counter-reset: page }
body > section { width: 1920px; height: 1080px; overflow: hidden; box-sizing: border-box; position: relative;
                 break-after: page }
body > section:last-of-type { break-after: auto }
aside { display: none }
.rise { animation: none !important }
"""

deck = json.loads((HERE / "deck.json").read_text())
slides = "".join((HERE / "slides" / f"{s}.html").read_text() for s in deck["order"])
fonts = "".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck["faces"].values())
html = (f'<!doctype html><html lang="pl"><meta charset="utf-8"><base href="{HERE.as_uri()}/">'
        f'<title>{deck["title"]}</title>{fonts}<style>{PAGE}{(HERE / "deck.css").read_text()}</style><body>{slides}')
with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp) / "deck.html"
    page.write_text(html)
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={tmp}/profile", "--allow-file-access-from-files",
                    "--no-pdf-header-footer", "--virtual-time-budget=8000", f"--print-to-pdf={OUT}",
                    page.as_uri()], check=True, stderr=subprocess.DEVNULL)
print(f"{len(deck['order'])} slides -> {OUT}")
