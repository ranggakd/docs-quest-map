#!/usr/bin/env python3
"""Embed assets/*.png into site/index.html as CSS custom properties (data URIs).

The page ships as one self-contained file (it also runs as a Claude artifact, which
cannot load sibling files), so the PNG sources in assets/ are inlined between the
UI-ASSETS markers. Run `make assets` after redrawing any PNG.
"""
import base64, json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
page = root / "site" / "index.html"
names = {"btn": "btn.png", "btn-down": "btn-down.png", "bg": "bg-tile.png"}

def uri(p):
    return "url(data:image/png;base64," + base64.b64encode((root / "assets" / p).read_bytes()).decode() + ")"

block = "/*UI-ASSETS:begin*/:root{" + ";".join(f"--ui-{k}:{uri(v)}" for k, v in names.items()) + "}/*UI-ASSETS:end*/"
html = page.read_text(encoding="utf-8")
pat = re.compile(r"/\*UI-ASSETS:begin\*/.*?/\*UI-ASSETS:end\*/", re.S)
if not pat.search(html):
    sys.exit("UI-ASSETS markers not found in site/index.html")
html = pat.sub(lambda _: block, html)

# sprite rows (landmarks + hero) from assets/sprites.json, written by scripts/make_sprites.mjs
spr = json.loads((root / "assets" / "sprites.json").read_text())
sblock = "/*SPRITES:begin*/const SPR=" + json.dumps(spr, separators=(",", ":")) + ";/*SPRITES:end*/"
spat = re.compile(r"/\*SPRITES:begin\*/.*?/\*SPRITES:end\*/", re.S)
if not spat.search(html):
    sys.exit("SPRITES markers not found in site/index.html")
html = spat.sub(lambda _: sblock, html)
page.write_text(html, encoding="utf-8")
print("embedded", ", ".join(names.values()), f"({len(block)//1024} KB) + sprites ({len(sblock)//1024} KB)")
