#!/usr/bin/env python3
"""Make a 1280x720 title card: background + big text + optional icon/sprite.

Examples:
  python3 tools/make_title_card.py --text "ABC Seekho!" \
      --background assets/backgrounds/bg-sky-clouds.png \
      --icon assets/sprites/animals/sprite-animals-dog.png \
      --out examples/title-card.png
  python3 tools/make_title_card.py --text "Seb" --subtitle "A for Apple" \
      --color "#FFD93D" --out /tmp/card.png

Icon can be PNG/WebP/JPG. SVG icons need CairoSVG (pip install cairosvg);
without it the script says so plainly instead of failing silently.
Font defaults to the first font in assets/fonts/, else DejaVu Sans Bold.
"""
import argparse, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_font(explicit=None):
    if explicit:
        return explicit if os.path.isabs(explicit) else os.path.join(ROOT, explicit)
    fonts = sorted(glob.glob(os.path.join(ROOT, "assets/fonts/*.ttf")))
    # prefer a rounded kid font for titles
    for pref in ("baloo", "fredoka", "comic"):
        for f in fonts:
            if pref in os.path.basename(f).lower():
                return f
    if fonts:
        return fonts[0]
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        if os.path.exists(p):
            return p
    return None


def load_icon(path, size=420):
    from PIL import Image
    p = path if os.path.isabs(path) else os.path.join(ROOT, path)
    if p.lower().endswith(".svg"):
        try:
            import cairosvg, io
        except ImportError:
            sys.exit("SVG icon ke liye CairoSVG chahiye: pip install cairosvg\n"
                     "Ya PNG sprite use karo (assets/sprites/).")
        png = cairosvg.svg2png(url=p, output_width=size, output_height=size)
        return Image.open(io.BytesIO(png)).convert("RGBA")
    img = Image.open(p).convert("RGBA")
    img.thumbnail((size, size))
    return img


def fit_font(draw, text, font_path, max_width, start=150):
    from PIL import ImageFont
    size = start
    while size > 24:
        font = ImageFont.truetype(font_path, size) if font_path else ImageFont.load_default()
        try:
            font.set_variation_by_name("Bold")  # variable fonts (Baloo/Fredoka)
        except Exception:
            pass
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 6
    return font


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--text", required=True)
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--background", default="", help="PNG/WebP/JPG background image")
    ap.add_argument("--color", default="#4ECDC4", help="solid colour if no background")
    ap.add_argument("--icon", default="", help="PNG sprite or SVG icon")
    ap.add_argument("--font", default="")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    from PIL import Image, ImageDraw
    W, H = 1280, 720
    if args.background:
        bg = args.background if os.path.isabs(args.background) else os.path.join(ROOT, args.background)
        img = Image.open(bg).convert("RGB")
        # centre-crop to 16:9 then resize
        scale = max(W / img.width, H / img.height)
        img = img.resize((round(img.width * scale), round(img.height * scale)))
        x = (img.width - W) // 2
        y = (img.height - H) // 2
        img = img.crop((x, y, x + W, y + H))
    else:
        img = Image.new("RGB", (W, H), args.color)

    icon = load_icon(args.icon) if args.icon else None
    text_cx = W // 2
    if icon:
        img.paste(icon, (W - icon.width - 60, (H - icon.height) // 2), icon)
        text_cx = (W - icon.width - 60) // 2 + 30

    draw = ImageDraw.Draw(img)
    font_path = find_font(args.font or None)
    max_w = (W - icon.width - 140) if icon else W - 120
    font = fit_font(draw, args.text, font_path, max_w)
    # white pill behind text for readability on busy backgrounds
    tw = draw.textlength(args.text, font=font)
    th = font.size if hasattr(font, "size") else 60
    sub_h = 70 if args.subtitle else 0
    box = [text_cx - tw / 2 - 36, H / 2 - th / 2 - 30 - sub_h / 2,
           text_cx + tw / 2 + 36, H / 2 + th / 2 + 30 + sub_h / 2]
    draw.rounded_rectangle(box, radius=36, fill=(255, 255, 255))
    draw.text((text_cx, H / 2 - sub_h / 2), args.text, font=font,
              fill=(43, 45, 66), anchor="mm")
    if args.subtitle:
        sfont = fit_font(draw, args.subtitle, font_path, max_w, start=64)
        draw.text((text_cx, H / 2 + th / 2 + 6), args.subtitle, font=sfont,
                  fill=(255, 107, 107), anchor="mm")

    out = args.out if os.path.isabs(args.out) else os.path.join(ROOT, args.out)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out)
    print(f"Saved {out} ({img.width}x{img.height}, {os.path.getsize(out)//1024} KB)")


if __name__ == "__main__":
    main()
