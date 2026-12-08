"""Build docs/slides.pdf from the slide files in this folder.

Needs Playwright and Google Chrome:  python slides/make_pdf.py slides docs/slides.pdf
"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root = Path(sys.argv[1]).resolve(); out = sys.argv[2]
deck = json.loads((root / "deck.json").read_text())
css = (root / "deck.css").read_text()
slides = "\n".join((root / f"slides/{sid}.html").read_text() for sid in deck["order"])
html = f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400..700&family=Newsreader:ital,opsz,wght@0,6..72,400..700;1,6..72,400..700&display=swap" rel="stylesheet">
<style>@page{{size:1920px 1080px;margin:0}} html,body{{margin:0;padding:0}}
{css}
section{{width:1920px;height:1080px;box-sizing:border-box;overflow:hidden;page-break-after:always;break-after:page}}
aside{{display:none}}</style></head><body>{slides}</body></html>"""
(root / "print.html").write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    page = b.new_page(viewport={"width": 1920, "height": 1080})
    page.goto((root / "print.html").as_uri(), wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    page.pdf(path=out, width="1920px", height="1080px", print_background=True)
    b.close()
