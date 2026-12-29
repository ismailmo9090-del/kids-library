#!/usr/bin/env python3
"""Split-card generator — symbol card ALAG, object/example card ALAG, word card ALAG.

Combined cards (assets/cards) waise ke waise rehte hain; ye pack unke saath
permutation ke liye hai: ek hi letter ke symbol ko alag example, alag style ke
saath jodkar har video fresh lagta hai. Jodne ke liye tools/combine_cards.py,
aur kaun-sa-symbol kis example se juda hai ye assets/cards-split/pairs.json me hai.

Structure: assets/cards-split/<set>/<kind>/<style>/split-<set>-<kind>-<style>-<slug>.webp
Kinds: symbol | object | word.  Sab cards 1280x720 WebP.
Styles wahi hain jo tools/make_cards.py ke hain (backgrounds/fonts wahi se reuse).
Pictures: repo ke 3D renders (CC0) pehle, phir sprites (CC0), Twemoji icons
(CC BY 4.0) sirf last resort; jahan koi asset nahi wahan simple flat drawn
picture (CC0). Naam alag ho to ALIASES stem ko render/sprite stem se jodta hai
(aeroplane -> airplane render, train -> train-engine render, ...).
Staging: KIDS_REPO_ROOT / KIDS_SPLIT_OUT env se repo read-only padhkar output
kahin aur likh sakte ho; bina env ke repo ke andar wala purana behaviour hai.
Fonts: Baloo 2 (English + Devanagari ank), Hind Bold (Devanagari) — dono OFL.

Examples:
  python3 tools/make_split_cards.py --all                 # poora pack + pairs.json
  python3 tools/make_split_cards.py --set abc             # sirf ek set
  python3 tools/make_split_cards.py --dry-run             # sirf counts, kuch nahi likhta
  python3 tools/make_split_cards.py --all --fragment /tmp/split-cards-fragment.json

Needs: Pillow + CairoSVG (pip install pillow cairosvg).
"""
import argparse, hashlib, io, json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.environ.get("KIDS_REPO_ROOT") or \
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# make_cards repo ke tools/ me hai (staging me script kahin aur ho sakta hai)
for _p in (os.path.join(ROOT, "tools"),
           os.path.dirname(os.path.abspath(__file__))):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from make_cards import (bg, fit_font, text_center, PALETTE, DARK, draw_shape,
                        icon_image, is_hindi, COLOURS, SHAPES, DAYS, MONTHS,
                        NUM_WORDS, HINDI_NUM, deva_num, SETS as COMBINED_SETS)

OUT_ROOT = os.environ.get("KIDS_SPLIT_OUT") or \
    os.path.join(ROOT, "assets", "cards-split")
W, H = 1280, 720

# ------------------------------------------------------------- style plan --
SYMBOL_STYLES_6 = ["rainbow-bold", "pastel-soft", "chalkboard", "candy-dots", "jungle", "space-stars"]
SYMBOL_STYLES_4 = ["rainbow-bold", "pastel-soft", "chalkboard", "jungle"]
OBJECT_STYLES_3 = ["rainbow-bold", "pastel-soft", "photo-icon-big"]
OBJECT_STYLES_2 = ["rainbow-bold", "pastel-soft"]
WORD_STYLES_2 = ["rainbow-bold", "chalkboard"]
WORD_STYLES_3 = ["rainbow-bold", "pastel-soft", "chalkboard"]
TENS_STYLES = ["notebook-lines", "geometric-shapes"]

# ---------------------------------------------------------- asset lookup ---
_index = None
def asset_index():
    """stem -> (kind, path); kind in render|icon|sprite. Stem = naam bina
    prefix/category ke, jaise assets/icons/animals/icon-animals-dog.svg -> 'dog'."""
    global _index
    if _index is None:
        _index = {}
        for kind, sub, prefix in [("render", "assets/3d-renders", "3d-render-"),
                                  ("icon", "assets/icons", "icon-"),
                                  ("sprite", "assets/sprites", "sprite-")]:
            base = os.path.join(ROOT, sub)
            for dp, _, files in os.walk(base):
                cat = os.path.basename(dp)
                for fn in files:
                    stem = os.path.splitext(fn)[0]
                    for p in (prefix + cat + "-", prefix):
                        if stem.startswith(p):
                            stem = stem[len(p):]; break
                    _index.setdefault(stem, {})[kind] = os.path.join(dp, fn)
    return _index

# stem -> render/sprite stem, jahan card ka naam asset ke naam se alag hai.
# Sirf wahi alias jahan picture sach me wahi cheez hai (rocket -> spaceship
# NAHI: render brown sci-fi ship hai; fire -> campfire NAHI: render me sirf
# patthar ka ghera hai, aag nahi; sunflower -> yellow-flower NAHI: geometric
# tulip hai; man/woman/boy/girl -> character sprites NAHI: gusse wale cartoon
# chehre hain, Twemoji se bhi zyada hasne-layak).
ALIASES = {
    "aeroplane": "airplane",      # render (jet / vimaan / vehicles)
    "train": "train-engine",      # render (rail / injan / vehicles)
    "fire-engine": "fire-truck",  # render (damkal)
    "evergreen-tree": "pine-tree",  # render (xmas tree / van)
    "full-moon": "moon-full",     # sprite (chaand)
    "honey": "honey-jar",         # sprite (shahad)
    "blue-book": "red-book",      # sprite (kitaab; open-book sprite sirf outline hai)
    "open-book": "books",         # render (gyaan)
    "palette": "paint-palette",   # sprite (rang)
    "dove": "pigeon",            # render (kabootar)
    "ball": "soccer-ball",       # render (gend/football)
}
# (stem, kind) jo quality ki wajah se kabhi nahi chunna: sun sprite sirf ek
# halka peela ghera hai (safed panel par gayab), bone sprite bina outline ke
# cream hai (safed par gayab) — inke liye Twemoji icon hi saaf padhta hai.
# key -> keys alias bhi nahi: 94px sprite me brown tag haavi hai, chaabi dhundli.
REJECT = {("sun", "sprite"), ("bone", "sprite")}
RESOLVER_ORDER = ["render", "sprite", "icon"]   # Twemoji sirf last resort

def resolve_stem(stem):
    return ALIASES.get(stem, stem)

_pic_cache = {}
def picture(asset, px=640):
    """asset spec -> RGBA Image (trimmed) ya None.
    Spec: 'stem' | 'render:stem' | 'icon:stem' | 'sprite:stem' | 'draw:name'
          | 'shape:name' | 'swatch:#rrggbb' | 'pair:specA+specB'"""
    if not asset:
        return None
    if asset in _pic_cache:
        return _pic_cache[asset]
    img = None
    if asset.startswith("draw:"):
        img = draw_special(asset[5:], px)
    elif asset.startswith("shape:"):
        img = Image.new("RGBA", (px, px), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        shape_colours = {"circle": (255, 87, 87), "square": (52, 152, 219),
                         "triangle": (46, 204, 113), "rectangle": (255, 159, 67),
                         "star": (241, 196, 15), "heart": (231, 76, 60),
                         "oval": (155, 89, 182), "diamond": (26, 188, 156),
                         "pentagon": (255, 107, 178), "hexagon": (52, 152, 219)}
        draw_shape(d, asset[6:], px // 2, px // 2,
                   int(px * (0.33 if asset[6:] in ("oval", "rectangle") else 0.42)),
                   shape_colours.get(asset[6:], PALETTE[4]))
    elif asset.startswith("swatch:"):
        img = draw_swatch(asset[7:], px)
    elif asset.startswith("pair:"):
        img = draw_pair(asset[5:], px)
    else:
        kind, stem = (asset.split(":", 1) + [None])[:2] if ":" in asset else (None, asset)
        if kind is None:
            stem, kind = asset, None
        stem = resolve_stem(stem)
        entry = asset_index().get(stem, {})
        # 'icon:' force ab nahi chalta — render/sprite mile to wahi hero hoga.
        # Explicit render:/sprite: pehle, baaki resolver order me fallback.
        if kind in ("render", "sprite"):
            order = [kind] + [k for k in RESOLVER_ORDER if k != kind]
        else:
            order = RESOLVER_ORDER
        order = [k for k in order if (stem, k) not in REJECT]
        for k in order:
            if k not in entry:
                continue
            if k == "icon":
                img = icon_image(stem, px)
                if img is None:  # icon_image ka apna index kabhi stem miss kare to seedha file se
                    try:
                        import cairosvg
                        png = cairosvg.svg2png(url=entry[k], output_width=px, output_height=px)
                        img = Image.open(io.BytesIO(png)).convert("RGBA")
                    except Exception:
                        img = None
            else:
                img = Image.open(entry[k]).convert("RGBA")
            if img is not None:
                break
    if img is not None:
        bbox = img.getbbox()
        if bbox:
            img = img.crop(bbox)
    _pic_cache[asset] = img
    return img

def draw_swatch(hexcol, px):
    c = tuple(int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    img = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    m = int(px * 0.06)
    d.ellipse([m, m, px - m, px - m], fill=c + (255,),
              outline=(210, 215, 225, 255), width=max(4, px // 90))
    # glossy highlight
    d.ellipse([px * 0.24, px * 0.16, px * 0.52, px * 0.38], fill=(255, 255, 255, 90))
    return img

def draw_pair(spec, px):
    """Do pictures side-by-side; 'big:'/'small:'/'tall:' prefix size badalta hai."""
    parts = spec.split("+")
    canvas = Image.new("RGBA", (px * 2, px), (0, 0, 0, 0))
    for i, part in enumerate(parts[:2]):
        scale, sub = 0.92, part
        for pre, sc in (("big:", 0.98), ("small:", 0.45), ("tall:", 0.98), ("short:", 0.5)):
            if part.startswith(pre):
                scale, sub = sc, part[len(pre):]; break
        pic = picture(sub, px)
        if pic is None:
            continue
        box = int(px * scale)
        pic = fit_to(pic, (box, box))
        x = i * px + (px - pic.width) // 2
        y = px - pic.height - int(px * 0.04)   # zameen ek line par
        canvas.alpha_composite(pic, (x, y))
    return canvas

# ------------------------------------------------------- drawn specials ----
def draw_special(name, px):
    """Jahan repo me koi asset nahi, wahan simple flat drawn picture (CC0)."""
    img = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    u = px / 640.0
    def line(pts, fill, wdt=14):
        d.line([(x * u, y * u) for x, y in pts], fill=fill, width=max(3, int(wdt * u)), joint="curve")
    if name == "umbrella":
        cols = [(255, 87, 87), (255, 205, 56), (52, 152, 219), (46, 204, 113), (155, 89, 182)]
        for i, c in enumerate(cols):
            d.pieslice([40 * u, 60 * u, 600 * u, 560 * u], 180 + i * 36, 180 + (i + 1) * 36, fill=c + (255,))
        for i in range(6):  # scalloped kinara
            x = 40 + i * 93.3
            d.ellipse([x * u, 285 * u, (x + 93) * u, 345 * u], fill=(255, 255, 255, 255))
            d.ellipse([x * u, 278 * u, (x + 93) * u, 338 * u], fill=cols[min(i, 4)] + (255,))
        line([(320, 55), (320, 520)], (90, 70, 60, 255), 16)
        d.arc([320 * u, 440 * u, 430 * u, 560 * u], 0, 180, fill=(90, 70, 60, 255), width=max(3, int(16 * u)))
        d.ellipse([305 * u, 35 * u, 335 * u, 70 * u], fill=(255, 205, 56, 255))
    elif name == "xylophone":
        cols = [(255, 87, 87), (255, 159, 67), (255, 205, 56), (46, 204, 113),
                (26, 188, 156), (52, 152, 219), (155, 89, 182), (255, 107, 178)]
        for i, c in enumerate(cols):
            x = 60 + i * 66; top = 120 + i * 22; bot = 540 - i * 22
            d.rounded_rectangle([x * u, top * u, (x + 54) * u, bot * u], radius=int(16 * u), fill=c + (255,))
            for yy in (top + 34, bot - 34):
                d.ellipse([(x + 19) * u, (yy - 8) * u, (x + 35) * u, (yy + 8) * u], fill=(255, 255, 255, 230))
        line([(150, 560), (300, 300)], (160, 105, 60, 255), 13)
        line([(520, 560), (420, 320)], (160, 105, 60, 255), 13)
        d.ellipse([272 * u, 262 * u, 330 * u, 320 * u], fill=(231, 76, 60, 255))
        d.ellipse([392 * u, 282 * u, 450 * u, 340 * u], fill=(52, 152, 219, 255))
    elif name == "zigzag":
        pts = [(110, 70), (440, 215), (195, 345), (525, 565)]
        line(pts, (255, 159, 67, 255), 52)
        line(pts, (255, 205, 56, 255), 30)
    elif name == "bangle":
        for r, c, wdt in [(235, (212, 175, 55), 54), (235, (255, 220, 110), 20)]:
            d.ellipse([(320 - r) * u, (320 - r) * u, (320 + r) * u, (320 + r) * u],
                      outline=c + (255,), width=max(3, int(wdt * u)))
        for a in range(0, 360, 30):
            x, y = 320 + 235 * math.cos(math.radians(a)), 320 + 235 * math.sin(math.radians(a))
            d.ellipse([(x - 17) * u, (y - 17) * u, (x + 17) * u, (y + 17) * u],
                      fill=(231, 76, 60, 255), outline=(255, 255, 255, 255), width=max(2, int(4 * u)))
    elif name == "flag":
        line([(150, 60), (150, 590)], (120, 90, 70, 255), 18)
        d.ellipse([128 * u, 38 * u, 172 * u, 82 * u], fill=(255, 205, 56, 255))
        for i, c in enumerate([(255, 140, 60), (255, 255, 255), (46, 170, 80)]):
            y0 = 95 + i * 78
            d.polygon([(160 * u, y0 * u), (540 * u, (y0 + 26) * u),
                       (540 * u, (y0 + 104) * u), (160 * u, (y0 + 78) * u)], fill=c + (255,))
        d.ellipse([320 * u, 158 * u, 390 * u, 228 * u], outline=(52, 90, 200, 255), width=max(3, int(9 * u)))
    elif name == "trident":
        gold, dark = (240, 180, 40, 255), (190, 130, 20, 255)
        line([(320, 90), (320, 590)], gold, 30)
        d.polygon([(320 * u, 30 * u), (282 * u, 150 * u), (358 * u, 150 * u)], fill=gold)
        for sx in (150, 490):
            d.arc([(min(sx, 320)) * u, 130 * u, (max(sx, 320)) * u, 430 * u],
                  90 if sx < 320 else 0, 270 if sx < 320 else 180, fill=gold, width=max(3, int(28 * u)))
            d.polygon([(sx * u, 70 * u), ((sx - 36) * u, 190 * u), ((sx + 36) * u, 190 * u)], fill=gold)
        line([(215, 430), (425, 430)], dark, 22)
    elif name == "horizon":
        d.ellipse([230 * u, 190 * u, 410 * u, 370 * u], fill=(255, 190, 60, 255))
        for a in range(200, 345, 24):
            x1, y1 = 320 + 130 * math.cos(math.radians(a)), 280 + 130 * math.sin(math.radians(a))
            x2, y2 = 320 + 175 * math.cos(math.radians(a)), 280 + 175 * math.sin(math.radians(a))
            line([(x1, y1), (x2, y2)], (255, 160, 50, 255), 16)
        d.polygon([(20 * u, 560 * u), (200 * u, 400 * u), (380 * u, 560 * u)], fill=(70, 160, 90, 255))
        d.polygon([(280 * u, 560 * u), (470 * u, 420 * u), (620 * u, 560 * u)], fill=(46, 130, 75, 255))
        d.rectangle([0, 545 * u, px, 590 * u], fill=(60, 140, 80, 255))
    elif name == "papaya":
        d.ellipse([170 * u, 60 * u, 470 * u, 590 * u], fill=(255, 140, 50, 255))
        d.ellipse([205 * u, 100 * u, 435 * u, 550 * u], fill=(255, 170, 80, 255))
        d.ellipse([265 * u, 190 * u, 375 * u, 460 * u], fill=(255, 220, 170, 255))
        rnd = random.Random(7)
        for _ in range(46):
            x, y = rnd.uniform(285, 355), rnd.uniform(215, 435)
            d.ellipse([(x - 9) * u, (y - 12) * u, (x + 9) * u, (y + 12) * u], fill=(70, 55, 45, 255))
        d.ellipse([300 * u, 38 * u, 345 * u, 78 * u], fill=(70, 150, 70, 255))
    elif name == "cauliflower":
        for a in range(0, 360, 40):
            x, y = 320 + 150 * math.cos(math.radians(a)), 470 + 80 * math.sin(math.radians(a))
            d.ellipse([(x - 95) * u, (y - 60) * u, (x + 95) * u, (y + 60) * u], fill=(80, 180, 90, 255))
        rnd = random.Random(3)
        for _ in range(60):
            x, y = rnd.gauss(320, 105), rnd.gauss(300, 95)
            r = rnd.uniform(38, 66)
            d.ellipse([(x - r) * u, (y - r) * u, (x + r) * u, (y + r) * u],
                      fill=(250, 248, 235, 255), outline=(225, 218, 195, 255), width=max(2, int(4 * u)))
    elif name == "peas":
        d.polygon([(90 * u, 520 * u), (200 * u, 180 * u), (330 * u, 120 * u),
                   (300 * u, 480 * u), (180 * u, 570 * u)], fill=(70, 175, 85, 255))
        for i in range(5):
            x, y = 215 + i * 8, 205 + i * 68
            d.ellipse([(x - 52) * u, (y - 52) * u, (x + 52) * u, (y + 52) * u],
                      fill=(140, 220, 120, 255), outline=(70, 160, 80, 255), width=max(2, int(5 * u)))
            d.ellipse([(x - 30) * u, (y - 34) * u, (x - 4) * u, (y - 10) * u], fill=(220, 250, 200, 220))
        for x, y in [(430, 480), (520, 420), (475, 545)]:
            d.ellipse([(x - 48) * u, (y - 48) * u, (x + 48) * u, (y + 48) * u],
                      fill=(140, 220, 120, 255), outline=(70, 160, 80, 255), width=max(2, int(5 * u)))
    elif name == "radish":
        d.polygon([(320 * u, 600 * u), (215 * u, 330 * u), (425 * u, 330 * u)],
                  fill=(255, 225, 232, 255), outline=(240, 120, 145, 255))
        d.ellipse([200 * u, 230 * u, 440 * u, 420 * u], fill=(240, 90, 110, 255))
        d.ellipse([235 * u, 265 * u, 405 * u, 400 * u], fill=(255, 205, 218, 255))
        for dx, tilt in [(-70, -50), (0, 0), (70, 50)]:
            d.polygon([((320 + dx) * u, 260 * u), ((320 + dx + tilt - 42) * u, 70 * u),
                       ((320 + dx + tilt + 42) * u, 70 * u)], fill=(70, 175, 85, 255))
    elif name == "ginger":
        blobs = [(320, 330, 150), (205, 400, 105), (440, 395, 110), (255, 235, 95), (400, 240, 90)]
        for x, y, r in blobs:
            d.ellipse([(x - r) * u, (y - r * 0.82) * u, (x + r) * u, (y + r * 0.82) * u],
                      fill=(232, 196, 140, 255), outline=(198, 155, 95, 255), width=max(2, int(6 * u)))
        for x, y, r in blobs:
            d.arc([(x - r * 0.55) * u, (y - r * 0.4) * u, (x + r * 0.55) * u, (y + r * 0.4) * u],
                  15, 165, fill=(198, 155, 95, 255), width=max(2, int(7 * u)))
    elif name == "chilli":
        d.polygon([(190 * u, 150 * u), (300 * u, 210 * u), (470 * u, 430 * u), (540 * u, 580 * u),
                   (430 * u, 520 * u), (240 * u, 300 * u), (160 * u, 210 * u)], fill=(225, 45, 45, 255))
        line([(215, 215), (400, 440)], (255, 130, 120, 220), 26)
        d.polygon([(150 * u, 190 * u), (230 * u, 110 * u), (330 * u, 160 * u),
                   (280 * u, 240 * u), (180 * u, 250 * u)], fill=(60, 165, 80, 255))
        line([(245, 130), (300, 55)], (50, 140, 70, 255), 22)
    elif name == "arrows":
        for cx, col, up in [(200, (46, 204, 113), True), (440, (52, 152, 219), False)]:
            if up:
                d.polygon([(cx * u, 80 * u), ((cx - 95) * u, 270 * u), ((cx + 95) * u, 270 * u)], fill=col + (255,))
                d.rectangle([(cx - 42) * u, 270 * u, (cx + 42) * u, 560 * u], fill=col + (255,))
            else:
                d.polygon([(cx * u, 560 * u), ((cx - 95) * u, 370 * u), ((cx + 95) * u, 370 * u)], fill=col + (255,))
                d.rectangle([(cx - 42) * u, 80 * u, (cx + 42) * u, 370 * u], fill=col + (255,))
    elif name == "zoo":
        for i, stem in enumerate(["elephant", "lion", "monkey"]):
            pic = picture(stem, 400)
            if pic:
                pic = fit_to(pic, (400, 400))
                img.alpha_composite(pic, (int((30 + i * 205) * u), int((640 - pic.height / u - 60) * u)))
        for x in range(40, 620, 72):  # baad (fence)
            d.rectangle([x * u, 535 * u, (x + 20) * u, 625 * u], fill=(170, 120, 75, 255))
        d.rectangle([20 * u, 558 * u, 620 * u, 578 * u], fill=(190, 135, 85, 255))
        d.rectangle([20 * u, 598 * u, 620 * u, 618 * u], fill=(190, 135, 85, 255))
    elif name == "near-far":
        big = picture("tree", 520); small = picture("tree", 200)
        if big:
            b = fit_to(big, (520, 520))
            img.alpha_composite(b, (int(30 * u), int(600 * u) - b.height))
        if small:
            s = fit_to(small, (170, 170))
            img.alpha_composite(s, (int(470 * u), int(600 * u) - s.height))
        d.rectangle([0, 598 * u, px, 618 * u], fill=(120, 200, 110, 255))
    elif name == "lips":
        d.polygon([(70 * u, 320 * u), (210 * u, 215 * u), (320 * u, 275 * u),
                   (430 * u, 215 * u), (570 * u, 320 * u), (450 * u, 445 * u),
                   (320 * u, 490 * u), (190 * u, 445 * u)], fill=(225, 60, 85, 255))
        line([(85, 322), (320, 345), (555, 322)], (160, 30, 55, 255), 15)
        d.ellipse([205 * u, 255 * u, 320 * u, 305 * u], fill=(255, 150, 165, 200))
    elif name == "pill":
        # pill sprite sirf 40x40 ka dhaba hai; capsule saaf padhta hai
        d.rounded_rectangle([110 * u, 235 * u, 530 * u, 405 * u], radius=int(85 * u),
                            fill=(255, 107, 107, 255))
        d.pieslice([110 * u, 235 * u, 280 * u, 405 * u], 90, 270, fill=(255, 255, 255, 255))
        d.rectangle([195 * u, 235 * u, 320 * u, 405 * u], fill=(255, 255, 255, 255))
        d.rounded_rectangle([110 * u, 235 * u, 530 * u, 405 * u], radius=int(85 * u),
                            outline=(205, 205, 215, 255), width=max(3, int(8 * u)))
        d.line([320 * u, 242 * u, 320 * u, 398 * u], fill=(205, 205, 215, 255),
               width=max(3, int(8 * u)))
        d.ellipse([150 * u, 262 * u, 300 * u, 300 * u], fill=(255, 255, 255, 110))
    elif name == "empty-plate":
        d.ellipse([90 * u, 190 * u, 550 * u, 470 * u], fill=(245, 248, 252, 255),
                  outline=(190, 200, 215, 255), width=max(3, int(10 * u)))
        d.ellipse([160 * u, 240 * u, 480 * u, 420 * u], outline=(205, 215, 230, 255),
                  width=max(3, int(8 * u)))
    return img

# ------------------------------------------------------------ rendering ----
def seed_of(*parts):
    return int(hashlib.md5("|".join(map(str, parts)).encode()).hexdigest()[:8], 16)

def canvas(style, seed):
    img, panel, ink = bg(style, W, H, seed)
    d = ImageDraw.Draw(img, "RGBA")
    if panel:
        d.rounded_rectangle([64, 54, W - 64, H - 54], radius=46, fill=panel + (240,))
    return img, d, ink

def ink_for(style, ink, accent):
    if style == "chalkboard":
        return (255, 240, 170)
    if style in ("space-stars", "underwater"):
        return (255, 255, 255)
    return accent

def render_symbol(style, seed, text=None, asset=None, calendar=None):
    """Sirf symbol — koi word nahi, koi example nahi."""
    img, d, ink = canvas(style, seed)
    accent = PALETTE[seed % len(PALETTE)]
    if calendar is not None:
        draw_calendar(img, d, calendar, accent)
        return img
    if asset:
        pic = picture(asset)
        if pic:
            paste_fit(img, pic, (W // 2, H // 2), (880, 560))
            return img
    f = fit_font(d, text, 1020, 540 if len(text) <= 2 else 420)
    # Devanagari upar ki rekha ki wajah se thoda neeche rakho
    cy = H // 2 + (26 if is_hindi(text) else 0)
    stroke = 7 if style in ("space-stars", "underwater") else 0
    text_center(d, W // 2, cy, text, f, ink_for(style, ink, accent),
                stroke=stroke, stroke_fill=(40, 40, 90) if stroke else None)
    return img

def render_object(style, seed, asset=None, count=None, count_asset=None):
    """Sirf picture — koi text bilkul nahi."""
    img, d, ink = canvas(style, seed)
    if style == "photo-icon-big":
        # plain white par seeded soft halo — har card apni pehchan rakhta hai
        accent = PALETTE[seed % len(PALETTE)]
        r = 282 + seed % 64
        d.ellipse([W // 2 - r, H // 2 - r, W // 2 + r, H // 2 + r],
                  fill=accent + (34,), outline=accent + (110,), width=6)
        rnd = random.Random(seed)
        for _ in range(14):
            x, y = rnd.randrange(70, W - 70), rnd.randrange(60, H - 60)
            if (x - W // 2) ** 2 + (y - H // 2) ** 2 > (r + 26) ** 2:
                d.ellipse([x - 9, y - 9, x + 9, y + 9],
                          fill=PALETTE[rnd.randrange(len(PALETTE))] + (120,))
    if count is not None:
        draw_counting(img, d, count, count_asset)
        return img
    pic = picture(asset)
    if pic:
        img = paste_hero(img, pic)
    return img

def paste_hero(img, pic):
    """Hero object BADA: aam taur par ~540px uncha (card ki chaudi ka ~42%,
    unchai ka 75%), chaudi picture 1080px tak; neeche soft ground ellipse +
    halki silhouette shadow taaki hero panel par tika lage, chipka nahi.
    Panel (64,54)-(1216,666) ke andar rehta hai — overlap nahi."""
    img = img.convert("RGBA")
    wide = pic.width > pic.height * 1.25
    p = fit_to(pic, (1080, 540) if wide else (860, 540))
    cx, cy = W // 2, 340
    x, y = cx - p.width // 2, cy - p.height // 2
    # ground ellipse (hero ke pairon ke neeche, blurred)
    gw, gh = int(p.width * 0.66), 52
    ground = Image.new("RGBA", (gw + 60, gh + 60), (0, 0, 0, 0))
    ImageDraw.Draw(ground).ellipse([30, 30, gw + 30, gh + 30], fill=(30, 35, 60, 52))
    ground = ground.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(ground, (cx - ground.width // 2, y + p.height - 38))
    # soft silhouette shadow
    shadow = Image.new("RGBA", p.size, (25, 30, 55, 255))
    shadow.putalpha(p.getchannel("A").point(lambda a: int(a * 0.30)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    img.alpha_composite(shadow, (x, y + 18))
    img.alpha_composite(p, (x, y))
    return img.convert("RGB")

def render_word(style, seed, main, sub=None, colour=None):
    """Sirf word — main bada, sub (doosri bhasha/Hinglish) chhota neeche.
    colour diya ho (colours set) to word usi rang me likhta hai."""
    img, d, ink = canvas(style, seed)
    accent = PALETTE[seed % len(PALETTE)]
    col = colour if colour else ink_for(style, ink, accent)
    # halka rang (yellow/white/golden) safed par padhne ke liye gehra outline
    stroke = 3 if colour and sum(colour) > 560 and style != "chalkboard" else 0
    if sub:
        f = fit_font(d, main, 1040, 300)
        text_center(d, W // 2, 300 + (18 if is_hindi(main) else 0), main, f, col,
                    stroke=stroke, stroke_fill=(120, 110, 90) if stroke else None)
        bw = min(560, max(220, int(d.textlength(main, font=f) * 0.62)))
        d.rounded_rectangle([W // 2 - bw // 2, 462, W // 2 + bw // 2, 480], radius=9,
                            fill=(255, 205, 56) if style == "chalkboard" else accent)
        sf = fit_font(d, sub, 900, 118)
        text_center(d, W // 2, 548 + (8 if is_hindi(sub) else 0), sub, sf,
                    (255, 255, 240) if style == "chalkboard" else ink)
    else:
        f = fit_font(d, main, 1040, 340)
        text_center(d, W // 2, H // 2 + (20 if is_hindi(main) else 0), main, f, col,
                    stroke=stroke, stroke_fill=(120, 110, 90) if stroke else None)
    return img

def fit_to(pic, box):
    """Box me fit karo — chhoti picture ko bada bhi karo (3D renders chhote hote hain)."""
    scale = min(box[0] / pic.width, box[1] / pic.height)
    return pic.resize((max(1, round(pic.width * scale)),
                       max(1, round(pic.height * scale))), Image.LANCZOS)

def paste_fit(img, pic, centre, box):
    p = fit_to(pic, box)
    img.paste(p, (centre[0] - p.width // 2, centre[1] - p.height // 2), p)

def draw_calendar(img, d, label, accent):
    x0, y0, x1, y1 = W // 2 - 265, 92, W // 2 + 265, 628
    d.rounded_rectangle([x0 + 10, y0 + 14, x1 + 10, y1 + 14], radius=36, fill=(0, 0, 0, 42))
    d.rounded_rectangle([x0, y0, x1, y1], radius=36, fill=(255, 255, 255),
                        outline=(215, 222, 235), width=5)
    d.rounded_rectangle([x0, y0, x1, y0 + 108], radius=36, fill=accent)
    d.rectangle([x0, y0 + 62, x1, y0 + 108], fill=accent)
    for cx in (x0 + 92, x1 - 92):
        d.rounded_rectangle([cx - 15, y0 - 34, cx + 15, y0 + 42], radius=15,
                            fill=(90, 100, 125))
        d.ellipse([cx - 17, y0 + 28, cx + 17, y0 + 62], fill=(255, 255, 255))
    f = fit_font(d, label, 440, 330)
    text_center(d, W // 2, 352, label, f, DARK)
    for r in range(2):
        for c in range(7):
            cx, cy = x0 + 62 + c * 68, 520 + r * 58
            d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13],
                      fill=PALETTE[(r * 7 + c) % len(PALETTE)] + (170,))

def draw_counting(img, d, n, asset):
    """Thik N objects — ginti saaf dikhe, numeral bilkul nahi."""
    if n == 0:
        pic = picture("draw:empty-plate")
        paste_fit(img, pic, (W // 2, H // 2), (820, 570))
        return
    pic = picture(asset)
    cols = n if n <= 3 else 3 if n <= 6 else 5
    rows = math.ceil(n / cols)
    area_w, area_h = 1040, 520
    cell = min(area_w // cols, area_h // rows)
    box = int(cell * 0.9)
    grid_w, grid_h = cols * cell, rows * cell
    x0, y0 = (W - grid_w) // 2, (H - grid_h) // 2
    last_row = n - (rows - 1) * cols
    for i in range(n):
        r, c = divmod(i, cols)
        row_cols = last_row if r == rows - 1 else cols
        row_x0 = (W - row_cols * cell) // 2
        cx, cy = row_x0 + c * cell + cell // 2, y0 + r * cell + cell // 2
        p = fit_to(pic, (box, box))
        img.paste(p, (cx - p.width // 2, cy - p.height // 2), p)

# ----------------------------------------------------------------- data ----
# example: (slug, english, hindi, hinglish, asset)
ABC = {
 "A": [("apple", "Apple", "सेब", "seb", "apple"),
       ("aeroplane", "Aeroplane", "हवाई जहाज", "hawai jahaz", "airplane"),
       ("ant", "Ant", "चींटी", "cheenti", "ant")],
 "B": [("ball", "Ball", "गेंद", "gend", "soccer-ball"),
       ("banana", "Banana", "केला", "kela", "banana"),
       ("bear", "Bear", "भालू", "bhalu", "bear")],
 "C": [("cat", "Cat", "बिल्ली", "billi", "cat"),
       ("cow", "Cow", "गाय", "gaay", "cow"),
       ("car", "Car", "कार", "car", "car")],
 "D": [("dog", "Dog", "कुत्ता", "kutta", "dog"),
       ("duck", "Duck", "बतख", "batakh", "duck"),
       ("drum", "Drum", "ढोल", "dhol", "drum")],
 "E": [("elephant", "Elephant", "हाथी", "haathi", "elephant"),
       ("egg", "Egg", "अंडा", "anda", "egg"),
       ("eagle", "Eagle", "चील", "cheel", "eagle")],
 "F": [("fish", "Fish", "मछली", "machli", "fish"),
       ("frog", "Frog", "मेंढक", "mendhak", "frog"),
       ("fox", "Fox", "लोमड़ी", "lomdi", "fox")],
 "G": [("grapes", "Grapes", "अंगूर", "angoor", "grapes"),
       ("goat", "Goat", "बकरी", "bakri", "goat"),
       ("giraffe", "Giraffe", "जिराफ़", "jiraf", "giraffe")],
 "H": [("horse", "Horse", "घोड़ा", "ghoda", "horse"),
       ("hat", "Hat", "टोपी", "topi", "top-hat"),
       ("helicopter", "Helicopter", "हेलीकॉप्टर", "helicopter", "helicopter")],
 "I": [("ice-cream", "Ice Cream", "आइसक्रीम", "ice cream", "ice-cream"),
       ("island", "Island", "द्वीप", "dweep", "desert-island"),
       ("ink-pen", "Ink Pen", "कलम", "kalam", "fountain-pen")],
 "J": [("juice", "Juice", "जूस", "juice", "juice-box"),
       ("jet", "Jet", "जेट विमान", "jet vimaan", "icon:aeroplane"),
       ("jar", "Jar", "मर्तबान", "martbaan", "honey-jar")],
 "K": [("kite", "Kite", "पतंग", "patang", "kite"),
       ("kangaroo", "Kangaroo", "कंगारू", "kangaroo", "kangaroo"),
       ("key", "Key", "चाबी", "chaabi", "key")],
 "L": [("lion", "Lion", "शेर", "sher", "lion"),
       ("lemon", "Lemon", "नींबू", "neembu", "lemon"),
       ("lamp", "Lamp", "दीपक", "deepak", "lamp")],
 "M": [("monkey", "Monkey", "बंदर", "bandar", "monkey"),
       ("mango", "Mango", "आम", "aam", "mango"),
       ("moon", "Moon", "चाँद", "chaand", "full-moon")],
 "N": [("nose", "Nose", "नाक", "naak", "nose"),
       ("notebook", "Notebook", "कॉपी", "copy", "notebook"),
       ("narwhal", "Narwhal", "नारव्हेल", "narwhal", "narwhal")],
 "O": [("orange", "Orange", "संतरा", "santra", "orange"),
       ("owl", "Owl", "उल्लू", "ullu", "owl"),
       ("octopus", "Octopus", "ऑक्टोपस", "octopus", "octopus")],
 "P": [("parrot", "Parrot", "तोता", "tota", "parrot"),
       ("penguin", "Penguin", "पेंगुइन", "penguin", "penguin"),
       ("pineapple", "Pineapple", "अनानास", "ananaas", "pineapple")],
 "Q": [("queen", "Queen", "रानी", "rani", "crown"),
       ("question-mark", "Question Mark", "प्रश्न चिह्न", "prashn chihn", "question-mark"),
       ("quill", "Quill", "पंख", "pankh", "feather")],
 "R": [("rabbit", "Rabbit", "खरगोश", "khargosh", "rabbit"),
       ("rainbow", "Rainbow", "इंद्रधनुष", "indradhanush", "rainbow"),
       ("rocket", "Rocket", "रॉकेट", "rocket", "rocket")],
 "S": [("sun", "Sun", "सूरज", "sooraj", "sun"),
       ("snake", "Snake", "साँप", "saanp", "snake"),
       ("strawberry", "Strawberry", "स्ट्रॉबेरी", "strawberry", "strawberry")],
 "T": [("tiger", "Tiger", "बाघ", "baagh", "tiger"),
       ("tomato", "Tomato", "टमाटर", "tamatar", "tomato"),
       ("train", "Train", "रेलगाड़ी", "relgaadi", "train")],
 "U": [("uniform", "Uniform", "वर्दी", "vardi", "martial-arts-uniform"),
       ("uncle", "Uncle", "चाचा", "chacha", "man"),
       ("utensils", "Utensils", "बर्तन", "bartan", "fork-and-knife")],
 "V": [("violin", "Violin", "वायलिन", "violin", "violin"),
       ("van", "Van", "वैन", "van", "van"),
       ("volcano", "Volcano", "ज्वालामुखी", "jwaalamukhi", "volcano")],
 "W": [("whale", "Whale", "व्हेल", "whale", "whale"),
       ("watermelon", "Watermelon", "तरबूज", "tarbooz", "watermelon"),
       ("watch", "Watch", "घड़ी", "ghadi", "watch")],
 "X": [("xylophone", "Xylophone", "ज़ाइलोफ़ोन", "xylophone", "draw:xylophone"),
       ("xmas-tree", "Xmas Tree", "क्रिसमस पेड़", "christmas ped", "evergreen-tree"),
       ("x-ray", "X-ray", "एक्स-रे", "x-ray", "bone")],
 "Y": [("yo-yo", "Yo-Yo", "यो-यो", "yo-yo", "yo-yo"),
       ("yacht", "Yacht", "नौका", "nauka", "sailboat"),
       ("yellow", "Yellow", "पीला", "peela", "swatch:#f1c40f")],
 "Z": [("zebra", "Zebra", "ज़ेबरा", "zebra", "zebra"),
       ("zigzag", "Zigzag", "ज़िगज़ैग", "zigzag", "draw:zigzag"),
       ("zoo", "Zoo", "चिड़ियाघर", "chidiyaghar", "draw:zoo")],
}

# counting ke object types: (slug, english, hindi, hinglish, asset)
COUNT_TYPES = [
 ("apple", "Apples", "सेब", "seb", "apple"), ("star", "Stars", "तारे", "taare", "star"),
 ("fish", "Fish", "मछलियाँ", "machliyaan", "fish"), ("banana", "Bananas", "केले", "kele", "banana"),
 ("duck", "Ducks", "बतखें", "batakhen", "duck"), ("ball", "Balls", "गेंदें", "gendein", "soccer-ball"),
 ("butterfly", "Butterflies", "तितलियाँ", "titliyaan", "butterfly"),
 ("orange", "Oranges", "संतरे", "santre", "orange"), ("chick", "Chicks", "चूज़े", "chooze", "chick"),
 ("flower", "Flowers", "फूल", "phool", "sunflower"), ("grapes", "Grapes", "अंगूर", "angoor", "grapes"),
 ("car", "Cars", "कारें", "kaarein", "car"),
]
TENS = [(10, "Ten", "दस"), (20, "Twenty", "बीस"), (30, "Thirty", "तीस"), (40, "Forty", "चालीस"),
        (50, "Fifty", "पचास"), (60, "Sixty", "साठ"), (70, "Seventy", "सत्तर"),
        (80, "Eighty", "अस्सी"), (90, "Ninety", "नब्बे"), (100, "Hundred", "सौ")]

# hindi varna: (slug, varna, group, [(slug, hindi word, hinglish, asset), ...])
HINDI_VARNA = [
 ("a", "अ", "swar", [("anda", "अंडा", "anda", "egg"), ("ajgar", "अजगर", "ajgar", "snake")]),
 ("aa", "आ", "swar", [("aam", "आम", "aam", "mango"), ("aalu", "आलू", "aalu", "potato"),
                      ("aag", "आग", "aag", "fire")]),
 ("i", "इ", "swar", [("injan", "इंजन", "injan", "train"),
                     ("indradhanush", "इंद्रधनुष", "indradhanush", "rainbow")]),
 ("ee", "ई", "swar", [("eent", "ईंट", "eent", "bricks"),
                      ("eid-ka-chaand", "ईद का चाँद", "eid ka chaand", "full-moon")]),
 ("u", "उ", "swar", [("ullu", "उल्लू", "ullu", "owl"), ("uphaar", "उपहार", "uphaar", "gift"),
                     ("udan-tashtari", "उड़न तश्तरी", "udan tashtari", "flying-saucer")]),
 ("oo", "ऊ", "swar", [("oon", "ऊन", "oon", "sheep"), ("oont", "ऊँट", "oont", "camel")]),
 ("ri", "ऋ", "swar", [("rishi", "ऋषि", "rishi", "old-man")]),
 ("e", "ए", "swar", [("edi", "एड़ी", "edi", "foot"), ("ambulance", "एम्बुलेंस", "ambulance", "ambulance")]),
 ("ai", "ऐ", "swar", [("ainak", "ऐनक", "ainak", "glasses"), ("airavat", "ऐरावत", "airavat", "elephant")]),
 ("o", "ओ", "swar", [("os", "ओस", "os", "droplet"), ("ola", "ओला", "ola", "snowflake")]),
 ("au", "औ", "swar", [("aurat", "औरत", "aurat", "woman"), ("auzaar", "औजार", "auzaar", "toolbox"),
                      ("aushadhi", "औषधि", "aushadhi", "draw:pill")]),
 ("am", "अं", "swar", [("angoor", "अंगूर", "angoor", "grapes"), ("anda", "अंडा", "anda", "egg")]),
 ("ah", "अः", "swar", [("dukh", "दुःख", "dukh", "sad-face")]),
 ("ka", "क", "vyanjan", [("kabootar", "कबूतर", "kabootar", "dove"), ("kela", "केला", "kela", "banana"),
                         ("kitaab", "किताब", "kitaab", "blue-book")]),
 ("kha", "ख", "vyanjan", [("khargosh", "खरगोश", "khargosh", "rabbit"),
                          ("khidki", "खिड़की", "khidki", "window")]),
 ("ga", "ग", "vyanjan", [("gaay", "गाय", "gaay", "cow"), ("gaajar", "गाजर", "gaajar", "carrot"),
                         ("gend", "गेंद", "gend", "soccer-ball")]),
 ("gha", "घ", "vyanjan", [("ghadi", "घड़ी", "ghadi", "alarm-clock"), ("ghar", "घर", "ghar", "house-1"),
                          ("ghoda", "घोड़ा", "ghoda", "horse")]),
 ("nga", "ङ", "vyanjan", [("kangan", "कङ्गन", "kangan", "draw:bangle")]),
 ("cha", "च", "vyanjan", [("chaand", "चाँद", "chaand", "full-moon"), ("chidiya", "चिड़िया", "chidiya", "bird"),
                          ("chooha", "चूहा", "chooha", "mouse")]),
 ("chha", "छ", "vyanjan", [("chhatri", "छतरी", "chhatri", "draw:umbrella"),
                           ("chhipkali", "छिपकली", "chhipkali", "lizard")]),
 ("ja", "ज", "vyanjan", [("jahaaz", "जहाज", "jahaaz", "ship"), ("joota", "जूता", "joota", "running-shoe")]),
 ("jha", "झ", "vyanjan", [("jhanda", "झंडा", "jhanda", "draw:flag"), ("jheenga", "झींगा", "jheenga", "shrimp")]),
 ("nya", "ञ", "vyanjan", [("chanchal", "चञ्चल", "chanchal", "butterfly")]),
 ("tta", "ट", "vyanjan", [("tamaatar", "टमाटर", "tamaatar", "tomato"), ("topi", "टोपी", "topi", "cap")]),
 ("ttha", "ठ", "vyanjan", [("thanda", "ठंडा", "thanda", "snowflake"),
                           ("thahraav", "ठहराव", "thahraav", "bus-stop")]),
 ("dda", "ड", "vyanjan", [("damru", "डमरू", "damru", "long-drum"),
                          ("dibba", "डिब्बा", "dibba", "package-box")]),
 ("ddha", "ढ", "vyanjan", [("dhol", "ढोल", "dhol", "drum")]),
 ("nna", "ण", "vyanjan", [("baan", "बाण", "baan", "bow-and-arrow")]),
 ("ta", "त", "vyanjan", [("tarbooz", "तरबूज", "tarbooz", "watermelon"), ("taara", "तारा", "taara", "star"),
                         ("titli", "तितली", "titli", "butterfly")]),
 ("tha", "थ", "vyanjan", [("tharmas", "थरमस", "tharmas", "bottle"),
                          ("thaila", "थैला", "thaila", "school-backpack")]),
 ("da", "द", "vyanjan", [("doodh", "दूध", "doodh", "milk"), ("darwaaza", "दरवाजा", "darwaaza", "door")]),
 ("dha", "ध", "vyanjan", [("dhanush", "धनुष", "dhanush", "bow-and-arrow"),
                          ("dharti", "धरती", "dharti", "earth-asia")]),
 ("na", "न", "vyanjan", [("naav", "नाव", "naav", "sailboat"), ("naariyal", "नारियल", "naariyal", "coconut")]),
 ("pa", "प", "vyanjan", [("patang", "पतंग", "patang", "kite"), ("ped", "पेड़", "ped", "tree"),
                         ("paanda", "पांडा", "paanda", "panda")]),
 ("pha", "फ", "vyanjan", [("phool", "फूल", "phool", "red-flower"), ("phal", "फल", "phal", "apple")]),
 ("ba", "ब", "vyanjan", [("bakri", "बकरी", "bakri", "goat"), ("bandar", "बंदर", "bandar", "monkey"),
                         ("bas", "बस", "bas", "bus")]),
 ("bha", "भ", "vyanjan", [("bhaalu", "भालू", "bhaalu", "bear"), ("bhed", "भेड़", "bhed", "sheep")]),
 ("ma", "म", "vyanjan", [("machli", "मछली", "machli", "fish"), ("mor", "मोर", "mor", "peacock"),
                         ("mez", "मेज", "mez", "table")]),
 ("ya", "य", "vyanjan", [("yagya", "यज्ञ", "yagya", "fire"), ("yantra", "यंत्र", "yantra", "gear")]),
 ("ra", "र", "vyanjan", [("rail", "रेल", "rail", "train"), ("roti", "रोटी", "roti", "bread"),
                         ("rang", "रंग", "rang", "palette")]),
 ("la", "ल", "vyanjan", [("lomdi", "लोमड़ी", "lomdi", "fox"), ("laddoo", "लड्डू", "laddoo", "candy")]),
 ("va", "व", "vyanjan", [("van", "वन", "van", "evergreen-tree"), ("vimaan", "विमान", "vimaan", "icon:aeroplane")]),
 ("sha", "श", "vyanjan", [("sher", "शेर", "sher", "lion"), ("shahad", "शहद", "shahad", "honey")]),
 ("shha", "ष", "vyanjan", [("shatkon", "षट्कोण", "shatkon", "shape:hexagon"),
                           ("shatpad", "षट्पद", "shatpad", "bee")]),
 ("sa", "स", "vyanjan", [("seb", "सेब", "seb", "apple"), ("saanp", "साँप", "saanp", "snake"),
                         ("sooraj", "सूरज", "sooraj", "sun")]),
 ("ha", "ह", "vyanjan", [("hawai-jahaaz", "हवाई जहाज", "hawai jahaaz", "airplane"),
                         ("haathi", "हाथी", "haathi", "elephant"), ("hiran", "हिरण", "hiran", "deer")]),
 ("ksha", "क्ष", "vyanjan", [("kshama", "क्षमा", "kshama", "folded-hands"),
                            ("kshitij", "क्षितिज", "kshitij", "draw:horizon")]),
 ("tra", "त्र", "vyanjan", [("trishool", "त्रिशूल", "trishool", "draw:trident"),
                           ("tribhuj", "त्रिभुज", "tribhuj", "shape:triangle")]),
 ("gya", "ज्ञ", "vyanjan", [("gyaani", "ज्ञानी", "gyaani", "old-man"),
                           ("gyaan", "ज्ञान", "gyaan", "open-book")]),
]

# topics: combined pack ke data se, kuch asset overrides ke saath
TOPIC_ASSET_OVERRIDE = {
 "papaya": "draw:papaya", "cauliflower": "draw:cauliflower", "peas": "draw:peas",
 "radish": "draw:radish", "ginger": "draw:ginger", "chilli": "draw:chilli",
 "head": "grinning-face", "mouth": "draw:lips", "giraffe": "giraffe", "pumpkin": "pumpkin",
}
TOPIC_DROP = {"body-parts": {"hair", "neck", "finger", "leg"},
              "family": {"boy", "girl"}}   # boy/girl family role nahi; brother/sister hain
TOPIC_HINGLISH = {
 "dog": "kutta", "cat": "billi", "cow": "gaay", "elephant": "haathi", "lion": "sher",
 "tiger": "baagh", "monkey": "bandar", "rabbit": "khargosh", "horse": "ghoda",
 "duck": "batakh", "fish": "machli", "parrot": "tota", "owl": "ullu", "frog": "mendhak",
 "bear": "bhalu", "zebra": "zebra", "giraffe": "jiraf", "panda": "panda",
 "penguin": "penguin", "snake": "saanp", "turtle": "kachhua", "butterfly": "titli",
 "goat": "bakri", "pig": "suar", "apple": "seb", "banana": "kela", "mango": "aam",
 "orange": "santra", "grapes": "angoor", "watermelon": "tarbooz", "pineapple": "ananaas",
 "strawberry": "strawberry", "pear": "naashpaati", "peach": "aadu", "lemon": "neembu",
 "cherries": "cherry", "kiwi": "kiwi", "coconut": "naariyal", "melon": "kharbooza",
 "blueberries": "blueberry", "avocado": "avocado", "papaya": "papita",
 "potato": "aalu", "tomato": "tamatar", "carrot": "gaajar", "onion": "pyaaz",
 "cucumber": "kheera", "corn": "makka", "broccoli": "broccoli", "eggplant": "baingan",
 "bell-pepper": "shimla mirch", "garlic": "lahsun", "mushroom": "mushroom",
 "leafy-green": "paalak", "cauliflower": "phool gobhi", "peas": "matar",
 "pumpkin": "kaddu", "radish": "mooli", "ginger": "adrak", "chilli": "mirch",
 "car": "car", "bus": "bas", "bicycle": "cycle", "motorcycle": "motorcycle",
 "train": "relgaadi", "aeroplane": "hawai jahaaz", "ship": "jahaaz", "boat": "naav",
 "tractor": "tractor", "ambulance": "ambulance", "fire-engine": "damkal",
 "police-car": "police car", "auto-rickshaw": "auto", "helicopter": "helicopter",
 "eye": "aankh", "ear": "kaan", "nose": "naak", "mouth": "munh", "tongue": "jeebh",
 "tooth": "daant", "hand": "haath", "foot": "pair", "arm": "baanh", "brain": "dimaag",
 "heart": "dil", "head": "sir", "mother": "maa", "father": "pita", "baby": "baccha",
 "grandfather": "dada", "grandmother": "dadi", "brother": "bhai", "sister": "behen",
 "family": "parivaar",
}
OPPOSITE_ASSETS = {
 "big-small": "pair:big:elephant+small:mouse", "hot-cold": "pair:sun+snowflake",
 "day-night": "pair:sun+full-moon", "up-down": "draw:arrows",
 "fast-slow": "pair:rocket+snail", "happy-sad": "pair:grinning-face+sad-face",
 "open-close": "pair:unlocked+locked", "near-far": "draw:near-far",
 "tall-short": "pair:tall:giraffe+short:chick", "wet-dry": "pair:droplet+sun",
 "heavy-light": "pair:elephant+feather", "inside-outside": "pair:house-1+tree",
}
# set -> (picture kind, word styles ki ginti)
TOPIC_PLAN = {
 "colours": ("symbol", 3), "shapes": ("symbol", 3), "animals": ("object", 2),
 "fruits": ("object", 2), "vegetables": ("object", 2), "vehicles": ("object", 2),
 "body-parts": ("object", 2), "family": ("object", 3), "days-months": ("symbol", 2),
 "opposites": ("object", 3),
}

# ------------------------------------------------------------- plan build --
def rel_path(set_name, kind, style, slug):
    return f"assets/cards-split/{set_name}/{kind}/{style}/split-{set_name}-{kind}-{style}-{slug}.webp"

def asset_source(asset):
    """Picture kahan se aayi — licence ke liye."""
    if not asset:
        return "text"
    if asset.startswith(("draw:", "shape:", "swatch:")):
        return "drawn"
    if asset.startswith("pair:"):
        srcs = []
        for p in asset[5:].split("+"):
            if p.split(":")[0] in ("big", "small", "tall", "short"):
                p = p.split(":", 1)[1]
            srcs.append(asset_source(p))
        uniq = sorted(set(srcs), key=lambda k: RESOLVER_ORDER.index(k)
                      if k in RESOLVER_ORDER else 9)
        return "+".join(uniq)
    kind, stem = (asset.split(":", 1) if ":" in asset else (None, asset))
    stem = resolve_stem(stem)
    entry = asset_index().get(stem, {})
    if kind in ("render", "sprite"):
        order = [kind] + [k for k in RESOLVER_ORDER if k != kind]
    else:
        order = RESOLVER_ORDER
    for k in order:
        if k in entry and (stem, k) not in REJECT:
            return k
    return "missing"

class Plan:
    def __init__(self):
        self.jobs = []          # har card ek job
        self.pairs = {}         # set -> symbol_key -> entry
    def symbol_entry(self, set_name, key, label, extra=None):
        e = self.pairs.setdefault(set_name, {}).setdefault(
            key, {"label": label, "symbol_cards": {}, "word_cards": {}, "examples": {}})
        if extra:
            e.update(extra)
        return e
    def add(self, set_name, kind, style, slug, title, tags, spec, asset=None):
        path = rel_path(set_name, kind, style, slug)
        self.jobs.append(dict(set=set_name, kind=kind, style=style, slug=slug,
                              title=title, tags=tags, spec=spec, asset=asset, file=path))
        return path
    def add_symbol(self, set_name, key, label, styles, spec, title, tags, asset=None, extra=None):
        e = self.symbol_entry(set_name, key, label, extra)
        for st in styles:
            e["symbol_cards"][st] = self.add(set_name, "symbol", st, key,
                                             f"{title} symbol card ({st})", tags, spec, asset)
        return e
    def add_word(self, set_name, key, styles, main, sub, title, tags, entry=None,
                 slug=None, colour=None):
        for st in styles:
            p = self.add(set_name, "word", st, slug or key,
                         f"{title} word card ({st})", tags, ("word", main, sub, colour))
            if entry is not None:
                entry["word_cards"][st] = p
    def add_example(self, set_name, key, ex_slug, english, hindi, hinglish,
                    obj_styles, obj_spec, obj_title, obj_tags, asset,
                    word_styles=None, word_main=None, word_sub=None):
        e = self.pairs[set_name][key]
        ex = e["examples"].setdefault(ex_slug, {
            "english": english, "hindi": hindi, "hinglish": hinglish,
            "object_cards": {}, "word_cards": {}})
        for st in obj_styles:
            ex["object_cards"][st] = self.add(
                set_name, "object", st, f"{key}-{ex_slug}" if set_name != "topics" else ex_slug,
                f"{obj_title} object card ({st})", obj_tags, obj_spec, asset)
        if word_styles:
            for st in word_styles:
                ex["word_cards"][st] = self.add(
                    set_name, "word", st, f"{key}-{ex_slug}",
                    f"{obj_title} word card ({st})", obj_tags, ("word", word_main, word_sub, None))
        return ex

def build_plan():
    plan = Plan()
    # ---- ABC
    for letter, examples in ABC.items():
        tags = ["abc", "alphabet", "akshar", letter.lower(), f"letter {letter.lower()}"]
        plan.add_symbol("abc", letter.lower(), f"{letter}{letter.lower()}", SYMBOL_STYLES_6,
                        ("symbol", f"{letter}{letter.lower()}", None, None),
                        f"Letter {letter}{letter.lower()}", tags,
                        extra={"letter": letter})
        for slug, eng, hin, hing, asset in examples:
            etags = tags + [slug, eng.lower(), hing, hin, "example"]
            plan.add_example("abc", letter.lower(), slug, eng, hin, hing,
                             OBJECT_STYLES_3, ("object", asset, None, None),
                             f"{letter} for {eng}", etags, asset,
                             WORD_STYLES_2, eng, hin)
    # ---- Numbers 0-20 + tens
    for n in range(0, 21):
        tags = ["numbers", "ginti", "counting", str(n), NUM_WORDS[n].lower(), HINDI_NUM[n]]
        e = plan.add_symbol("numbers", str(n), str(n), SYMBOL_STYLES_6,
                            ("symbol", str(n), None, None), f"Number {n}", tags,
                            extra={"number": n, "english": NUM_WORDS[n], "hindi": HINDI_NUM[n]})
        plan.add_word("numbers", str(n), WORD_STYLES_2, NUM_WORDS[n], HINDI_NUM[n],
                      f"Number {n} {NUM_WORDS[n]}", tags, entry=e)
        for t in range(2):
            slug, eng, hin, hing, asset = COUNT_TYPES[(n * 2 + t) % len(COUNT_TYPES)]
            if n == 0:
                eng, hin, hing, asset = "Nothing", "कुछ नहीं", "kuch nahi", "draw:empty-plate"
                slug = ["empty-plate", "nothing"][t]
            plan.add_example("numbers", str(n), slug, eng, hin, hing,
                             OBJECT_STYLES_2, ("object", None, n, asset),
                             f"{n} {eng} counting", tags + [slug, hing, "counting objects"], asset)
    for n, eng, hin in TENS:
        key = f"tens-{n}"
        tags = ["numbers", "ginti", "tens", str(n), eng.lower(), hin]
        e = plan.add_symbol("numbers", key, str(n), TENS_STYLES,
                            ("symbol", str(n), None, None), f"Number {n}", tags,
                            extra={"number": n, "english": eng, "hindi": hin, "tens": True})
        plan.add_word("numbers", key, TENS_STYLES, eng, hin,
                      f"Number {n} {eng}", tags, entry=e)
    # ---- Hindi varna
    for slug, varna, group, examples in HINDI_VARNA:
        tags = ["hindi", "varnamala", group, varna, slug]
        plan.add_symbol("hindi-varna", slug, varna, SYMBOL_STYLES_4,
                        ("symbol", varna, None, None), f"Hindi varna {varna}", tags,
                        extra={"varna": varna, "group": group})
        for eslug, hin, hing, asset in examples:
            etags = tags + [eslug, hing, hin, "example"]
            plan.add_example("hindi-varna", slug, eslug, None, hin, hing,
                             OBJECT_STYLES_3, ("object", asset, None, None),
                             f"{varna} se {hin}", etags, asset,
                             WORD_STYLES_2, hin, hing)
    # ---- Hindi ginti 1-20
    for n in range(1, 21):
        deva = deva_num(n)
        tags = ["hindi", "ginti", "numbers", deva, str(n), HINDI_NUM[n]]
        e = plan.add_symbol("hindi-ginti", str(n), deva, SYMBOL_STYLES_4,
                            ("symbol", deva, None, None), f"Hindi number {deva}", tags,
                            extra={"number": n, "hindi": HINDI_NUM[n]})
        plan.add_word("hindi-ginti", str(n), WORD_STYLES_2, HINDI_NUM[n], NUM_WORDS[n],
                      f"Hindi number {deva} {HINDI_NUM[n]}", tags, entry=e)
        slug, eng, hin, hing, asset = COUNT_TYPES[(n * 3 + 1) % len(COUNT_TYPES)]
        plan.add_example("hindi-ginti", str(n), slug, eng, hin, hing,
                         OBJECT_STYLES_2, ("object", None, n, asset),
                         f"{deva} {hin} counting", tags + [slug, hing, "counting objects"], asset)
    # ---- Topics
    for set_name, (pic_kind, n_word_styles) in TOPIC_PLAN.items():
        word_styles = WORD_STYLES_3 if n_word_styles == 3 else WORD_STYLES_2
        items = topic_items(set_name)
        for slug, eng, hin, hing, asset, calendar in items:
            tags = [set_name, slug, eng.lower(), hing, hin]
            if pic_kind == "symbol":
                spec = ("symbol", None, asset, calendar)
                e = plan.add_symbol(set_name, slug, eng, OBJECT_STYLES_3, spec,
                                    eng, tags, asset=asset,
                                    extra={"english": eng, "hindi": hin, "hinglish": hing})
                colour = None
                if set_name == "colours" and asset and asset.startswith("swatch:#"):
                    colour = tuple(int(asset[8 + i:10 + i], 16) for i in (0, 2, 4))
                plan.add_word(set_name, slug, word_styles, eng, hin, eng, tags,
                              entry=e, colour=colour)
            else:
                e = plan.symbol_entry(set_name, slug, eng,
                                      {"english": eng, "hindi": hin, "hinglish": hing})
                ex = e["examples"].setdefault(slug, {
                    "english": eng, "hindi": hin, "hinglish": hing,
                    "object_cards": {}, "word_cards": {}})
                for st in OBJECT_STYLES_3:
                    ex["object_cards"][st] = plan.add(
                        set_name, "object", st, slug, f"{eng} object card ({st})",
                        tags, ("object", asset, None, None), asset)
                plan.add_word(set_name, slug, word_styles, eng, hin, eng, tags, entry=e)
    return plan

def topic_items(set_name):
    """(slug, english, hindi, hinglish, asset, calendar_label) list."""
    if set_name == "colours":
        return [(s, eng, hin, hin, "swatch:#%02x%02x%02x" % c, None)
                for s, eng, hin, c in COLOURS]
    if set_name == "shapes":
        hing = {"circle": "gola", "square": "varg", "triangle": "tribhuj",
                "rectangle": "aayat", "star": "taara", "heart": "dil", "oval": "andaakaar",
                "diamond": "heera", "pentagon": "panchbhuj", "hexagon": "shatkon"}
        return [(s, eng, hin, hing[s], f"shape:{sh}", None) for s, eng, hin, sh in SHAPES]
    if set_name == "days-months":
        hing_days = {"monday": "somvaar", "tuesday": "mangalvaar", "wednesday": "budhvaar",
                     "thursday": "guruvaar", "friday": "shukravaar", "saturday": "shanivaar",
                     "sunday": "ravivaar"}
        out = [(s, eng, hin, hing_days[s], None, eng[0]) for s, eng, hin in DAYS]
        out += [(s, eng, hin, s, None, str(i + 1))
                for i, (s, eng, hin) in enumerate(MONTHS)]
        return out
    if set_name == "opposites":
        hing = {"big-small": "bada chhota", "hot-cold": "garam thanda", "day-night": "din raat",
                "up-down": "upar neeche", "fast-slow": "tez dheere", "happy-sad": "khush udaas",
                "open-close": "khula band", "near-far": "paas door", "tall-short": "lamba chhota",
                "wet-dry": "geela sookha", "heavy-light": "bhaari halka",
                "inside-outside": "andar baahar"}
        return [(it["slug"], it["big"], it["sub"], hing[it["slug"]],
                 OPPOSITE_ASSETS[it["slug"]], None)
                for it in COMBINED_SETS["opposites"][1]]
    out = []
    for it in COMBINED_SETS[set_name][1]:
        if it["slug"] in TOPIC_DROP.get(set_name, set()):
            continue
        asset = TOPIC_ASSET_OVERRIDE.get(it["slug"], it["icon"] or it["slug"])
        out.append((it["slug"], it["big"], it["sub"],
                    TOPIC_HINGLISH.get(it["slug"], it["slug"]), asset, None))
    return out

# ------------------------------------------------------- maths / fragment --
def permutation_maths(plan):
    p = plan.pairs
    def ex_count(set_name):
        return sum(len(e["examples"]) for e in p[set_name].values())
    abc_ex = ex_count("abc")
    hindi_ex = ex_count("hindi-varna")
    maths = {
      "abc": {"letters": 26, "examples_per_letter": 3, "symbol_styles": 6,
              "object_styles": 3, "word_styles": 2,
              "combined_frames_with_word": abc_ex * 6 * 3 * 2,
              "combined_frames_symbol_object_only": abc_ex * 6 * 3,
              "formula": "26 letters x 3 examples x 6 symbol styles x 3 object styles x 2 word styles"},
      "numbers_counting": {"numbers": 21, "counting_types_per_number": 2,
              "symbol_styles": 6, "object_styles": 2, "word_styles": 2,
              "combined_frames_with_word": 21 * 2 * 6 * 2 * 2,
              "formula": "21 numbers (0-20) x 2 counting types x 6 x 2 x 2"},
      "numbers_tens": {"tens_values": 10, "symbol_styles": 2, "word_styles": 2,
              "combined_frames_symbol_word": 10 * 2 * 2,
              "formula": "10 tens (10-100) x 2 symbol styles x 2 word styles (no object card)"},
      "hindi_varna": {"varna": len(p["hindi-varna"]), "examples_total": hindi_ex,
              "symbol_styles": 4, "object_styles": 3, "word_styles": 2,
              "combined_frames_with_word": hindi_ex * 4 * 3 * 2,
              "formula": f"{hindi_ex} examples x 4 symbol styles x 3 object styles x 2 word styles"},
      "hindi_ginti": {"numbers": 20, "counting_types_per_number": 1,
              "symbol_styles": 4, "object_styles": 2, "word_styles": 2,
              "combined_frames_with_word": 20 * 1 * 4 * 2 * 2,
              "formula": "20 numbers x 1 counting type x 4 x 2 x 2"},
      "topics": {},
    }
    topic_total = 0
    for set_name, (pic_kind, n_word) in TOPIC_PLAN.items():
        items = len(p[set_name])
        frames = items * 3 * n_word
        topic_total += frames
        maths["topics"][set_name] = {"items": items, "picture_styles": 3,
                                     "word_styles": n_word, "combined_frames": frames}
    maths["topics_total_combined_frames"] = topic_total
    maths["grand_total_combined_frames"] = (
        maths["abc"]["combined_frames_with_word"] +
        maths["numbers_counting"]["combined_frames_with_word"] +
        maths["numbers_tens"]["combined_frames_symbol_word"] +
        maths["hindi_varna"]["combined_frames_with_word"] +
        maths["hindi_ginti"]["combined_frames_with_word"] + topic_total)
    maths["note"] = ("Ek combined frame = ek symbol card + ek object card + ek word card "
                     "ka ek specific style-combination. Sequence order ya video length "
                     "badalne se bane extra variants is ginti me nahi hain.")
    return maths

def counts_of(plan):
    counts = {}
    for j in plan.jobs:
        counts.setdefault(j["set"], {}).setdefault(j["kind"], {})
        counts[j["set"]][j["kind"]][j["style"]] = \
            counts[j["set"]][j["kind"]].get(j["style"], 0) + 1
    totals = {s: sum(sum(v.values()) for v in kinds.values())
              for s, kinds in counts.items()}
    return counts, totals

def render_job(job):
    seed = seed_of(job["set"], job["kind"], job["style"], job["slug"])
    spec = job["spec"]
    if spec[0] == "symbol":
        return render_symbol(job["style"], seed, text=spec[1], asset=spec[2], calendar=spec[3])
    if spec[0] == "object":
        return render_object(job["style"], seed, asset=spec[1], count=spec[2], count_asset=spec[3])
    return render_word(job["style"], seed, spec[1], spec[2],
                       colour=spec[3] if len(spec) > 3 else None)

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true", help="poora pack + pairs.json + fragment")
    ap.add_argument("--set", help="sirf ek set render karo (pairs.json nahi chhuega)")
    ap.add_argument("--dry-run", action="store_true", help="counts + asset check, kuch likho mat")
    ap.add_argument("--only-style", help="--all ke saath: sirf ye style dobara render karo, "
                                         "baaki cards disk se size lekar fragment update hoga")
    ap.add_argument("--fragment", default="/tmp/split-cards-fragment.json")
    ap.add_argument("--quality", type=int, default=80)
    a = ap.parse_args()
    plan = build_plan()
    counts, totals = counts_of(plan)
    # asset check: har picture spec resolve honi chahiye
    missing = sorted({j["asset"] for j in plan.jobs
                      if j["asset"] and asset_source(j["asset"]) == "missing"} |
                     {j["spec"][3] for j in plan.jobs
                      if j["spec"][0] == "object" and j["spec"][3]
                      and asset_source(j["spec"][3]) == "missing"})
    print("Sets:", {s: totals[s] for s in sorted(totals)})
    print("TOTAL cards:", len(plan.jobs))
    if missing:
        print("MISSING ASSETS:", missing)
    if a.dry_run:
        print(json.dumps(permutation_maths(plan), indent=1, ensure_ascii=False))
        return 1 if missing else 0
    if not (a.all or a.set):
        ap.print_help(); return 2
    jobs = plan.jobs if a.all else [j for j in plan.jobs if j["set"] == a.set]
    if not jobs:
        print("set nahi mila:", a.set); return 2
    entries, total_bytes, rendered = [], 0, 0
    for i, job in enumerate(jobs, 1):
        # pairs.json ke path hamesha assets/cards-split/... rehte hain;
        # staging me asal file OUT_ROOT ke neeche usi relative naam se jati hai
        rel = os.path.relpath(job["file"], "assets/cards-split")
        path = os.path.join(OUT_ROOT, rel)
        if not (a.only_style and job["style"] != a.only_style and os.path.exists(path)):
            img = render_job(job)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            img.save(path, "WEBP", quality=a.quality, method=4)
            rendered += 1
        size = os.path.getsize(path); total_bytes += size
        src = asset_source(job["asset"] or (job["spec"][3] if job["spec"][0] == "object" else None))
        licence = "CC BY 4.0 (Twemoji picture) + CC0 (card)" if "icon" in src.split("+") else "CC0"
        entries.append({
            "file": job["file"], "type": "card-split", "category": job["set"],
            "set": job["set"], "kind": job["kind"], "style": job["style"],
            "title": job["title"], "tags": job["tags"], "licence": licence,
            "credit": "Twemoji (CC BY 4.0)" if "icon" in src.split("+") else None,
            "picture_source": src, "width": W, "height": H, "size_bytes": size,
        })
        if i % 250 == 0:
            print(f"  {i}/{len(jobs)} ...")
    print(f"Rendered {rendered} cards ({len(jobs)} total), {total_bytes/1048576:.1f} MB")
    if a.all:
        pairs_doc = {
            "version": 1, "card_size": [W, H],
            "about": ("Split cards: symbol, object/example aur word alag-alag. "
                      "Har set me symbol -> examples -> {object_cards, word_cards} "
                      "style ke hisaab se; symbol_cards/word_cards symbol level par bhi. "
                      "Jodne ke liye: python3 tools/combine_cards.py --help"),
            "styles": {"symbol_6": SYMBOL_STYLES_6, "symbol_4": SYMBOL_STYLES_4,
                       "object_3": OBJECT_STYLES_3, "object_2": OBJECT_STYLES_2,
                       "word_2": WORD_STYLES_2, "word_3": WORD_STYLES_3,
                       "tens": TENS_STYLES},
            "sets": plan.pairs,
        }
        os.makedirs(OUT_ROOT, exist_ok=True)
        with open(os.path.join(OUT_ROOT, "pairs.json"), "w", encoding="utf-8") as f:
            json.dump(pairs_doc, f, ensure_ascii=False, indent=1)
        fragment = {
            "generated_by": "tools/make_split_cards.py --all",
            "total_cards": len(entries), "total_bytes": total_bytes,
            "counts": counts, "set_totals": totals,
            "permutation_maths": permutation_maths(plan),
            "entries": entries,
        }
        with open(a.fragment, "w", encoding="utf-8") as f:
            json.dump(fragment, f, ensure_ascii=False, indent=1)
        print("pairs.json + fragment:", a.fragment)
    return 0

if __name__ == "__main__":
    sys.exit(main())
