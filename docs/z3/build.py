"""Build z3.pdf from the slides in this folder (needs Google Chrome and, for the font, the internet).

    uv run python docs/z3/build.py        # set CHROME if it is not in the default macOS location

One slide = one file in slides/, in the order given by deck.json; deck.css is shared. Speaker notes
are in each slide's <aside> and are left out of the PDF. The slides come from a Claude Slides deck,
where pictures have /_blob/ addresses: IMAGES maps those to the files in img/.
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
IMAGES = {"e4922a1a634368c4a3622a14c962b0fa": "overdue.png", "bbae55a810a35ef99353831e0ab308fd": "routes.png",
          "755369b17702e8738a6060b28969ed19": "card.png", "1751d99c757f9590f747a0a90ce19010": "arch.png"}
ARROW = ('<svg class="arr" viewBox="0 0 44 24"><path d="M0 12H40M30 4L41 12L30 20" fill="none" '
         'stroke="#46525F" stroke-width="3"/></svg>')
BASE = """
@page { size: 1920px 1080px; margin: 0 }
* { margin: 0; -webkit-print-color-adjust: exact }
body > section { width: 1920px; height: 1080px; overflow: hidden; box-sizing: border-box; position: relative;
                 break-after: page }
body > section:last-of-type { break-after: auto }
aside { display: none }
table { border-collapse: separate; border-spacing: 0; border: solid #0003; border-width: 2px 0 0 2px }
th, td { padding: .35em .6em; text-align: left; border: solid #0003; border-width: 0 2px 2px 0 }
"""

deck = json.loads((HERE / "deck.json").read_text())
slides = "".join((HERE / "slides" / f"{s}.html").read_text() for s in deck["order"])
for blob, name in IMAGES.items():
    slides = slides.replace(f"/_blob/{blob}", (HERE / "img" / name).as_uri())
slides = slides.replace('<x-connector class="arr"></x-connector>', ARROW)
fonts = "".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck["faces"].values())
html = (f'<!doctype html><html lang="pl"><meta charset="utf-8"><title>{deck["title"]}</title>{fonts}'
        f'<style>{BASE}{(HERE / "deck.css").read_text()}</style><body>{slides}')
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    page = Path(tmp) / "deck.html"
    page.write_text(html)
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={tmp}/profile", "--allow-file-access-from-files",
                    "--no-pdf-header-footer", "--virtual-time-budget=8000", f"--print-to-pdf={HERE / 'z3.pdf'}",
                    page.as_uri()], check=True, stderr=subprocess.DEVNULL)
print(f"{len(deck['order'])} slides -> {HERE / 'z3.pdf'}")
