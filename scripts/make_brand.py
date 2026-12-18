#!/usr/bin/env python3
"""Brand art: the app icon, the DOCS QUEST wordmark, the title-screen backdrop and the README banner.

Everything is drawn pixel by pixel with Pillow (no fonts, no external assets except the landmark and hero
sprites already in assets/). Run:  python3 -I scripts/make_brand.py

Writes
  assets/logo.png          wordmark used on the title screen
  assets/title-bg.png      320x180 dusk scene behind the title screen (the hero is drawn live on top)
  assets/icon.png          32x32 master icon
  assets/banner.png        1280x640 README / social card
  site/favicon.ico  site/icon-192.png  site/icon-512.png  site/apple-touch-icon.png  site/manifest.webmanifest
and embeds the logo, backdrop and favicon into site/index.html between the BRAND / ICON markers.
"""
import base64, io, json, math, pathlib, random, re, sys
from PIL import Image, ImageDraw

root = pathlib.Path(__file__).resolve().parent.parent
A, S = root / "assets", root / "site"

def hx(s):
    s = s.lstrip("#"); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def thr(x, y): return (BAYER[y % 4][x % 4] + .5) / 16

# ------------------------------------------------------------------ 5x7 pixel letters (only what the art needs)
G = {
 "A": [".111.", "1...1", "1...1", "11111", "1...1", "1...1", "1...1"], "B": ["1111.", "1...1", "1...1", "1111.", "1...1", "1...1", "1111."],
 "C": [".1111", "1....", "1....", "1....", "1....", "1....", ".1111"], "D": ["1111.", "1...1", "1...1", "1...1", "1...1", "1...1", "1111."],
 "E": ["11111", "1....", "1....", "1111.", "1....", "1....", "11111"], "G": [".1111", "1....", "1....", "1..11", "1...1", "1...1", ".1111"],
 "H": ["1...1", "1...1", "1...1", "11111", "1...1", "1...1", "1...1"], "I": ["11111", "..1..", "..1..", "..1..", "..1..", "..1..", "11111"],
 "J": ["..111", "...1.", "...1.", "...1.", "...1.", "1..1.", ".11.."], "N": ["1...1", "11..1", "11..1", "1.1.1", "1..11", "1..11", "1...1"],
 "O": [".111.", "1...1", "1...1", "1...1", "1...1", "1...1", ".111."], "Q": [".111.", "1...1", "1...1", "1...1", "1.1.1", "1..1.", ".11.1"],
 "R": ["1111.", "1...1", "1...1", "1111.", "1.1..", "1..1.", "1...1"], "S": [".1111", "1....", "1....", ".111.", "....1", "....1", "1111."],
 "T": ["11111", "..1..", "..1..", "..1..", "..1..", "..1..", "..1.."], "U": ["1...1", "1...1", "1...1", "1...1", "1...1", "1...1", ".111."],
 "Y": ["1...1", "1...1", ".1.1.", "..1..", "..1..", "..1..", "..1.."], "1": ["..1..", ".11..", "..1..", "..1..", "..1..", "..1..", ".111."],
 "6": [".111.", "1....", "1....", "1111.", "1...1", "1...1", ".111."], "-": [".....", ".....", ".....", "11111", ".....", ".....", "....."],
 " ": ["...", "...", "...", "...", "...", "...", "..."]}

def text_mask(text, scale):
    cols = []
    for ch in text:
        g = G[ch]; cols.append(g)
    w = sum(len(g[0]) + 1 for g in cols) - 1
    m = Image.new("L", (w * scale, 7 * scale), 0); px = m.load(); x0 = 0
    for g in cols:
        for y, row in enumerate(g):
            for x, c in enumerate(row):
                if c == "1":
                    for dy in range(scale):
                        for dx in range(scale): px[(x0 + x) * scale + dx, y * scale + dy] = 255
        x0 += len(g[0]) + 1
    return m

def styled(mask, light, mid, dark, edge, shadow, ext=3, out=2):
    """Fill a text mask with a 3-tone gradient, a lit top edge, a dark outline and a hard extruded shadow."""
    w, h = mask.size; pad = out + ext + 1
    img = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0)); px = img.load(); mp = mask.load()
    def on(x, y): return 0 <= x < w and 0 <= y < h and mp[x, y] > 0
    # outline + extrusion silhouette
    for y in range(-pad, h + pad):
        for x in range(-pad, w + pad):
            near = any(on(x + dx, y + dy) for dx in range(-out, out + 1) for dy in range(-out, out + 1))
            ext_hit = any(on(x + dx, y - e + dy) for e in range(1, ext + 1) for dx in range(-out, out + 1) for dy in range(-out, out + 1))
            if near: px[x + pad, y + pad] = edge + (255,)
            elif ext_hit: px[x + pad, y + pad] = edge + (255,)
    for y in range(h + ext):
        for x in range(w):
            if on(x, y - ext) and not on(x, y): px[x + pad, y + pad] = shadow + (255,)   # extruded side
    for y in range(h):
        for x in range(w):
            if on(x, y):
                t = y / (h - 1)
                c = mix(light, mid, t / .55) if t < .55 else mix(mid, dark, (t - .55) / .45)
                if not on(x, y - 1): c = mix(c, (255, 255, 255), .55)                 # lit top edge
                elif not on(x - 1, y) : c = mix(c, (255, 255, 255), .22)
                elif not on(x + 1, y) or not on(x, y + 1): c = mix(c, (0, 0, 0), .22)
                px[x + pad, y + pad] = c + (255,)
    return img

def make_logo():
    ed = hx("#17122a")
    d = styled(text_mask("DOCS", 3), hx("#e3d0ff"), hx("#9a6be0"), hx("#56308f"), ed, hx("#2a1650"))
    q = styled(text_mask("QUEST", 3), hx("#d6ffe2"), hx("#3fb36a"), hx("#237a4a"), ed, hx("#0f3d27"))
    W = max(d.width, q.width) + 4; H = d.height + q.height - 2 + 11
    logo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    logo.alpha_composite(d, ((W - d.width) // 2, 0))
    logo.alpha_composite(q, ((W - q.width) // 2, d.height - 4))
    # gold rule with a diamond under the wordmark
    y = H - 6; gold, gd = hx("#ffd23f"), hx("#b9801a")
    for x in range(10, W - 10):
        if abs(x - W // 2) > 5: logo.putpixel((x, y), gold + (255,)); logo.putpixel((x, y + 1), gd + (255,))
    cx = W // 2
    for dy, wd in ((-3, 0), (-2, 1), (-1, 2), (0, 3), (1, 2), (2, 1), (3, 0)):
        for dx in range(-wd, wd + 1): logo.putpixel((cx + dx, y + dy), (hx("#fff0a0") if dy <= 0 else gold) + (255,))
    return logo

# ------------------------------------------------------------------ the dusk scene (320x180)
W, H = 320, 180
HORIZON = 112
def gradient(stops, x, y):
    for (y0, c0), (y1, c1) in zip(stops, stops[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / max(1, y1 - y0)
            return c1 if t > thr(x, y) else c0
    return stops[-1][1]

def ridge(seed, base, amp, scale):
    r = random.Random(seed); p = [r.random() * 6.28 for _ in range(4)]
    return [base - amp * (.5 + .22 * math.sin(x / scale + p[0]) + .16 * math.sin(x / (scale * .43) + p[1]) + .1 * math.sin(x / (scale * .19) + p[2]) + .06 * math.sin(x / (scale * .09) + p[3])) for x in range(W)]

def make_scene(stars=True):
    im = Image.new("RGB", (W, H)); px = im.load(); rnd = random.Random(7)
    sky = [(0, hx("#0d0f2b")), (34, hx("#1b1550")), (64, hx("#2d1b69")), (86, hx("#56308f")), (98, hx("#7a47c2")), (106, hx("#c7a4ff")), (HORIZON, hx("#8fe3a0"))]
    for y in range(HORIZON + 1):
        for x in range(W): px[x, y] = gradient(sky, x, y)
    # moon with a dithered halo
    mx, my, mr = 236, 58, 15
    for y in range(my - 30, my + 31):
        for x in range(mx - 30, mx + 31):
            d = math.hypot(x - mx, y - my)
            if mr < d < 29 and (29 - d) / 14 * .55 > thr(x, y): px[x, y] = mix(px[x, y], hx("#c7a4ff"), .6)
            if d <= mr:
                c = hx("#f6f8ff")
                if math.hypot(x - mx + 5, y - my + 4) > mr - 1.5 and d > mr - 7: c = hx("#d8d2f0")
                px[x, y] = c
    for cx, cy, r in ((mx - 5, my - 4, 3), (mx + 6, my + 3, 4), (mx - 2, my + 8, 2), (mx + 4, my - 9, 2)):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r: px[x, y] = hx("#cfcbe6")
    if stars:
        for _ in range(70):
            x, y = rnd.randrange(W), rnd.randrange(0, 84)
            if math.hypot(x - mx, y - my) < 32: continue
            px[x, y] = hx("#f6f8ff") if rnd.random() < .5 else hx("#c7a4ff")
    # far mountains
    for seed, base, amp, scale, col, snow in ((3, 114, 30, 17, "#3a2068", True), (11, 116, 20, 11, "#2a1750", False)):
        rg = ridge(seed, base, amp, scale)
        for x in range(W):
            top = int(rg[x])
            for y in range(top, HORIZON + 2):
                px[x, y] = hx(col)
            if snow and top < HORIZON - 14:
                for y in range(top, top + 2): px[x, y] = hx("#c7a4ff")
    # sea
    sea = [(HORIZON + 1, hx("#2a6f7a")), (128, hx("#1a4d63")), (152, hx("#10273f")), (H, hx("#0d1a33"))]
    for y in range(HORIZON + 1, H):
        for x in range(W): px[x, y] = gradient(sea, x, y)
    for _ in range(260):
        x, y = rnd.randrange(W), rnd.randrange(HORIZON + 3, 150); l = rnd.randint(2, 6)
        for i in range(l): px[min(W - 1, x + i), y] = hx("#5fb8b0") if y < 130 else hx("#2a6f7a")
    for y in range(HORIZON + 2, 148):                                    # moon reflection
        w = 1 + (y - HORIZON) // 12
        for x in range(mx - w, mx + w + 1):
            if (x + y) % 3 and rnd.random() < .7: px[x, y] = hx("#f6f8ff") if (x * 7 + y) % 5 < 2 else hx("#c7a4ff")
    # island
    ix0, ix1, top0, bot = 36, 284, 140, 150
    prof = {}
    for x in range(ix0, ix1 + 1):
        t = (x - ix0) / (ix1 - ix0); h = math.sqrt(max(0, 1 - ((t - .5) * 2) ** 2)) * 17 + 3 * math.sin(x / 9.0) * (1 - abs(t - .5) * 1.6)
        prof[x] = top0 - h
    for x, ytop in prof.items():
        for y in range(int(ytop), bot + 2):
            depth = y - int(ytop)
            if y > bot - 2: c = hx("#e8d49a") if y == bot - 1 else hx("#b89a5a")
            elif depth < 1: c = hx("#c7f2a8")
            elif depth < 5: c = hx("#3fb36a") if (x + y) % 7 else hx("#8fe3a0")
            elif depth < 9: c = hx("#237a4a")
            else: c = hx("#2e4a3a") if (x + y) % 3 else hx("#3a5a44")
            px[x, y] = c
    # trees, then the road, then landmarks from back to front
    def tree(tx, ty, s=1):
        for i in range(5 * s):
            for dx in range(-(i // 2 + 1) * 1, (i // 2 + 1) + 1):
                if 0 <= tx + dx < W: px[tx + dx, ty - 9 * s + i * 2 // 1] = hx("#14543a") if (dx + i) % 3 else hx("#237a4a")
        px[tx, ty - 1] = hx("#4a3a2a"); px[tx, ty] = hx("#4a3a2a")
    for tx in (52, 60, 66, 78, 96, 118, 146, 180, 200, 224, 248, 262, 270):
        ty = int(prof[min(ix1, max(ix0, tx))]) + 7 + (tx * 3) % 6
        tree(tx, ty)
    road = [(160, 148), (150, 143), (170, 137), (148, 132), (172, 128), (160, 124)]
    for (xa, ya), (xb, yb) in zip(road, road[1:]):
        n = max(abs(xb - xa), abs(yb - ya))
        for i in range(n + 1):
            x, y = round(xa + (xb - xa) * i / n), round(ya + (yb - ya) * i / n)
            for dx in (-1, 0, 1):
                if 0 <= x + dx < W: px[x + dx, y] = hx("#e8d49a") if dx == 0 else hx("#b89a5a")
    return im, prof

def paste_lm(im, name, cx, base, shadow=True):
    sp = Image.open(A / f"lm-{name}.png").convert("RGBA"); bb = sp.getbbox()
    if shadow:
        d = ImageDraw.Draw(im, "RGBA"); w = (bb[2] - bb[0]) // 2
        d.ellipse((cx - w, base - 2, cx + w, base + 2), fill=(10, 24, 30, 110))
    im.paste(sp, (cx - 16, base - bb[3]), sp)

def make_bg(with_stars=False):
    im, prof = make_scene(stars=with_stars)
    for name, cx, base in (("tower", 160, 124), ("bastion", 112, 127), ("citadel", 208, 127), ("spire", 76, 133), ("codex", 246, 133),
                           ("forge", 132, 137), ("connect", 192, 138), ("build", 98, 142), ("village", 160, 146)):
        paste_lm(im, name, cx, base)
    # foreground hill
    px = im.load(); rnd = random.Random(21)
    for x in range(W):
        top = int(160 + 5 * math.sin(x / 41 + 1) + 3 * math.sin(x / 13) - 8 * math.exp(-((x - 160) / 70) ** 2) * -1)
        for y in range(top, H):
            t = (y - top) / max(1, H - top)
            px[x, y] = hx("#237a4a") if y == top else (hx("#14543a") if y < top + 3 else mix(hx("#0f3d27"), hx("#0a1a1c"), min(1, t * 1.4)))
        for _ in range(1):
            if rnd.random() < .25:
                for k in range(rnd.randint(2, 4)):
                    if top - k - 1 >= 0: px[x, top - k - 1] = hx("#3fb36a") if k else hx("#8fe3a0")
    # vignette
    for y in range(H):
        for x in range(W):
            d = max(abs(x - W / 2) / (W / 2), abs(y - H / 2) / (H / 2))
            if d > .82 and (d - .82) / .18 > thr(x, y): px[x, y] = mix(px[x, y], hx("#070820"), .55)
    return im

# ------------------------------------------------------------------ icon
def make_icon():
    n = 32; ic = Image.new("RGBA", (n, n), (0, 0, 0, 0)); px = ic.load()
    ed = hx("#17122a")
    def rr(x, y, r=6):
        dx = max(r - x, 0, x - (n - 1 - r)); dy = max(r - y, 0, y - (n - 1 - r))
        return dx * dx + dy * dy <= r * r + 1
    stops = [(0, hx("#2d1b69")), (14, hx("#56308f")), (24, hx("#7a47c2")), (31, hx("#8fe3a0"))]
    for y in range(n):
        for x in range(n):
            if rr(x, y): px[x, y] = gradient(stops, x, y) + (255,)
    for y in range(n):
        for x in range(n):
            if rr(x, y) and not (rr(x - 1, y) and rr(x + 1, y) and rr(x, y - 1) and rr(x, y + 1)): px[x, y] = ed + (255,)
    for (x, y) in ((6, 5), (24, 4), (27, 9), (4, 11)): px[x, y] = hx("#f6f8ff") + (255,)
    hero = Image.open(A / "hero-front-0.png").convert("RGBA").crop((5, 2, 27, 22))   # the head and a little collar
    ic.alpha_composite(hero, (5, 6))
    # jade ground line under the portrait
    for x in range(3, n - 3):
        if rr(x, 28): px[x, 28] = hx("#237a4a") + (255,); px[x, 27] = hx("#3fb36a") + (255,)
    return ic

# ------------------------------------------------------------------ outputs
def png_bytes(im):
    b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()
def data_uri(im): return "data:image/png;base64," + base64.b64encode(png_bytes(im)).decode()

def main():
    logo = make_logo(); logo.save(A / "logo.png")
    bg = make_bg(False); bg.save(A / "title-bg.png")
    icon = make_icon(); icon.save(A / "icon.png")
    for sz, name in ((192, "icon-192.png"), (512, "icon-512.png"), (180, "apple-touch-icon.png")):
        # solid background for the platform icons (some launchers fill transparency with black)
        big = icon.resize((sz, sz), Image.NEAREST) if sz % 32 == 0 else icon.resize((sz, sz), Image.NEAREST)
        big.save(S / name)
    ico16 = icon.resize((16, 16), Image.BOX)
    icon.save(S / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[ico16]) if False else icon.resize((48, 48), Image.NEAREST).save(S / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    (S / "manifest.webmanifest").write_text(json.dumps({
        "name": "Docs Quest Map", "short_name": "Docs Quest", "description": "A 16-bit overworld for learning a documentation site page by page.",
        "start_url": ".", "display": "standalone", "background_color": "#0d0f2b", "theme_color": "#0d0f2b",
        "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=2) + "\n")
    # banner: the backdrop (with stars), the hero from behind, the wordmark and a tagline
    sc = make_bg(True).crop((0, 20, W, H)); sc = sc.convert("RGBA")
    hero = Image.open(A / "hero-back-0.png").convert("RGBA"); sc.alpha_composite(hero, (144, 160 - 48 - 4 + 20 - 20))
    big = sc.resize((W * 4, (H - 20) * 4), Image.NEAREST)
    lg = logo.resize((logo.width * 3, logo.height * 3), Image.NEAREST); big.alpha_composite(lg, ((big.width - lg.width) // 2, 18))
    tag = styled(text_mask("A 16-BIT JOURNEY THROUGH ANY DOCS SITE", 1), hx("#fff7c8"), hx("#ffd23f"), hx("#e0a830"), hx("#17122a"), hx("#5a3a10"), ext=1, out=1)
    tag = tag.resize((tag.width * 3, tag.height * 3), Image.NEAREST); big.alpha_composite(tag, ((big.width - tag.width) // 2, 18 + lg.height - 2))
    big.convert("RGB").save(A / "banner.png")
    # embed into the page
    page = S / "index.html"; html = page.read_text(encoding="utf-8")
    brand = "/*BRAND:begin*/const BRAND={bg:'%s',logo:'%s',icon:'%s'};/*BRAND:end*/" % (data_uri(bg), data_uri(logo), data_uri(icon))
    pat = re.compile(r"/\*BRAND:begin\*/.*?/\*BRAND:end\*/", re.S)
    if not pat.search(html): sys.exit("BRAND markers not found in site/index.html")
    html = pat.sub(lambda _: brand, html)
    ip = re.compile(r"<!--ICON:begin-->.*?<!--ICON:end-->", re.S)
    if not ip.search(html): sys.exit("ICON markers not found in site/index.html")
    links = ('<!--ICON:begin--><link rel="icon" type="image/png" href="%s"><link rel="icon" href="favicon.ico" sizes="any"><link rel="apple-touch-icon" href="apple-touch-icon.png">'
             '<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0d0f2b"><!--ICON:end-->') % data_uri(icon)
    html = ip.sub(lambda _: links, html)
    page.write_text(html, encoding="utf-8")
    print("wrote logo, title-bg, icon, banner, favicon/PWA icons and embedded them in site/index.html")

if __name__ == "__main__":
    main()
