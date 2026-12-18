#!/usr/bin/env python3
"""The hero's boat: five views (back, back 3/4, side, front 3/4, front) drawn with 2:1 isometric steps.

The hull is a small 3D shape (a pointed bow, a flat stern, a rim, an inner wall and a floor) that is
projected for each heading with the same 2:1 tilt the old pixel-art isometric games used, so every direction
is its own drawing rather than a flipped copy. The page mirrors them for the left side. Each view comes in
two layers: `back` (the whole boat) and `front` (only the near rim and hull), so the hero is drawn between
them and stands inside the boat.

  python3 -I scripts/boat_gen.py   writes assets/boat-<view>.png and embeds the rows into site/index.html
"""
import json, math, pathlib, re, sys
from PIL import Image, ImageDraw

root = pathlib.Path(__file__).resolve().parent.parent
W, H = 48, 28
CX, CY = 24, 15            # the hero's feet sit near (CX, CY)
VIEWS = [("back", (0, -1)), ("back3q", (math.sqrt(.5), -math.sqrt(.5))), ("side", (1, 0)),
         ("front3q", (math.sqrt(.5), math.sqrt(.5))), ("front", (0, 1))]

def hx(s): s = s.lstrip("#"); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
C = dict(outline=hx("#17122a"), foam=hx("#cfeeff"), foam2=hx("#8fd3ee"), keel=hx("#4a2a14"), low=hx("#7a4a22"), mid=hx("#a8693a"), plank=hx("#6e4320"),
         rim=hx("#e0aa62"), rimhi=hx("#f7d08a"), wall=hx("#8a5a2a"), floor=hx("#3a2210"), seat=hx("#c98a46"),
         flag=hx("#7a47c2"), flaghi=hx("#c7a4ff"), pole=hx("#3a2a1a"), gem=hx("#8fe3a0"))
A, B = 20.0, 7.6           # half length, half beam
WALL = 5                   # wall height in pixels

def half_width(u, b):
    if u >= 0: return b * max(0.0, 1 - u ** 2.3) ** .72
    return b * (1 - .34 * (-u) ** 2.6)

def outline(a, b, u0=-1.0, u1=1.0, n=36):
    us = [u0 + (u1 - u0) * i / n for i in range(n + 1)]
    return [(u * a, -half_width(u, b)) for u in us] + [(u * a, half_width(u, b)) for u in reversed(us)]

def project(pts, f, z=0.0):
    fx, fy = f; nx, ny = -fy, fx
    out = []
    for (l, t) in pts:
        X, Y = l * fx + t * nx, l * fy + t * ny
        out.append((CX + X, CY + .5 * Y - z))      # 2:1 isometric: ground depth is halved
    return out

def mask(pts):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(round(x), round(y)) for x, y in pts], fill=255); return m

def paint(img, m, col):
    img.paste(Image.new("RGBA", (W, H), col), (0, 0), m)

def render(f):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rimlayer = Image.new("L", (W, H), 0); hullmask = Image.new("L", (W, H), 0)
    outer, inner, floor = outline(A, B), outline(A - 2.4, B - 1.9), outline(A - 4.5, B - 3.1)
    # foam ring on the water
    paint(img, mask(project(outline(A + 1.8, B + 1.6), f, -.5)), C["foam"])
    paint(img, mask(project(outline(A + .6, B + .6), f, -.5)), C["foam2"])
    for z in range(0, WALL + 1):
        col = C["keel"] if z == 0 else C["low"] if z < 2 else C["plank"] if z == 3 else C["mid"]
        m = mask(project(outer, f, z)); paint(img, m, col); hullmask.paste(255, (0, 0), m)
    # bow stem curling up, and a small stern post
    for z in range(WALL + 1, WALL + 4):
        m = mask(project(outline(A, B, .78, 1.0, 8), f, z)); paint(img, m, C["mid"] if z < WALL + 3 else C["rim"]); hullmask.paste(255, (0, 0), m)
    rim = mask(project(outer, f, WALL)); paint(img, rim, C["rim"])
    it = mask(project(inner, f, WALL)); paint(img, it, C["wall"])
    fl = mask(project(floor, f, WALL - 3)); fl.paste(0, (0, 0), Image.eval(it, lambda v: 255 - v)); paint(img, fl, C["floor"])
    # a seat across the boat
    fx, fy = f; nx, ny = -fy, fx
    seat = project([(1.2, -(B - 2)), (1.2, B - 2), (3.0, B - 2), (3.0, -(B - 2))], f, WALL - 2)
    sm = mask(seat); sm.paste(0, (0, 0), Image.eval(it, lambda v: 255 - v)); paint(img, sm, C["seat"])
    # light on the rim: the top-left half of the ring
    ring = Image.new("L", (W, H), 0); ring.paste(rim, (0, 0)); ring.paste(0, (0, 0), it)
    px, rp = img.load(), ring.load()
    for y in range(H):
        for x in range(W):
            if rp[x, y] and (x + y) % 2 == 0 and y < CY - 1: px[x, y] = C["rimhi"]
    # pennant on the stern post
    sx, sy = project([(-A, 0)], f, WALL)[0]
    top = (sx, sy - 9)
    d = ImageDraw.Draw(img)
    d.line([(round(sx), round(sy)), (round(top[0]), round(top[1]))], fill=C["pole"])
    tipx, tipy = top[0] - fx * 6, top[1] - fy * 3 + 1
    d.polygon([(round(top[0]), round(top[1])), (round(tipx), round(tipy)), (round(top[0] - fx * 2), round(top[1] + 3))], fill=C["flag"])
    d.point((round(top[0]), round(top[1])), fill=C["gem"])
    # keep a one pixel dark outline
    out = img.copy(); po, pi = out.load(), img.load()
    for y in range(H):
        for x in range(W):
            if pi[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < W and 0 <= Y < H and pi[X, Y][3] and pi[X, Y][:3] not in (C["foam"][:3], C["foam2"][:3]):
                        po[x, y] = C["outline"]; break
    # front layer: the near rim and hull, drawn after the hero
    keep = [C[k][:3] for k in ("keel", "low", "mid", "plank", "rim", "rimhi", "outline")]
    front = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pf = front.load()
    cut = CY - 1
    for y in range(cut, H):
        for x in range(W):
            if po[x, y][3] and po[x, y][:3] in keep: pf[x, y] = po[x, y]
    return out, front

def rows_of(im, pal):
    px = im.load(); rows = []
    for y in range(im.height):
        r = ""
        for x in range(im.width):
            p = px[x, y]
            if p[3] < 128: r += "."
            else:
                c = "#%02x%02x%02x" % p[:3]
                if c not in pal: pal[c] = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"[len(pal)]
                r += pal[c]
        rows.append(r)
    return rows

def main():
    pal, data = {}, {}
    for name, f in VIEWS:
        full, front = render(f)
        full.save(root / "assets" / f"boat-{name}.png")
        data[name] = {"back": rows_of(full, pal), "front": rows_of(front, pal)}
    spr = {"w": W, "h": H, "cx": CX, "cy": CY, "palette": {v: k for k, v in pal.items()}, "views": data}
    block = "/*BOAT:begin*/const BOATS=(()=>{const S=%s,o=[];for(const n of ['back','back3q','side','front3q','front'])o.push({back:fromRows(S.views[n].back,S.palette),front:fromRows(S.views[n].front,S.palette)});o.w=S.w;o.h=S.h;o.cx=S.cx;o.cy=S.cy;return o})();/*BOAT:end*/" % json.dumps(spr, separators=(",", ":"))
    page = root / "site" / "index.html"; html = page.read_text(encoding="utf-8")
    pat = re.compile(r"/\*BOAT:begin\*/.*?/\*BOAT:end\*/", re.S)
    if not pat.search(html): sys.exit("BOAT markers not found in site/index.html")
    page.write_text(pat.sub(lambda _: block, html), encoding="utf-8")
    # contact sheet
    sheet = Image.new("RGBA", (W * 5 * 4 + 40, H * 4 + 20), (24, 90, 130, 255))
    for i, (name, f) in enumerate(VIEWS):
        im = Image.open(root / "assets" / f"boat-{name}.png").resize((W * 4, H * 4), Image.NEAREST); sheet.alpha_composite(im, (10 + i * (W * 4 + 4), 10))
    sheet.save(root / "assets" / "boat-sheet.png"); print("boat views written and embedded")

if __name__ == "__main__":
    main()
