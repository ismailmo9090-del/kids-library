#!/usr/bin/env python3
"""Split cards ko jodkar combined frame banao — symbol + object (+ word).

pairs.json (assets/cards-split/pairs.json) se symbol/example/style chunta hai,
isliye har baar fresh permutation mil sakta hai bina naye cards banaye.

Examples:
  # A + Apple, specific styles, 1280x720
  python3 tools/combine_cards.py --set abc --symbol a --example apple \
      --symbol-style chalkboard --object-style pastel-soft --out work/a-apple.webp

  # Hindi: क + कबूतर, word ke saath
  python3 tools/combine_cards.py --set hindi-varna --symbol ka --example kabootar --word

  # Shorts size 1080x1920 (symbol upar, object beech me, word neeche)
  python3 tools/combine_cards.py --set numbers --symbol 7 --example duck \
      --word --size 1080x1920 --out work/short-7.webp

  # Random fresh permutation (seed do to wahi dobara milega)
  python3 tools/combine_cards.py --random --seed 42 --word --out work/random.webp
  python3 tools/combine_cards.py --random --set abc --seed 7

  # Sequence: video ke liye alag-alag frames (symbol, phir object, phir word)
  python3 tools/combine_cards.py --set abc --symbol b --example banana \
      --layout sequence --word --out work/seq-b
  # -> work/seq-b-1-symbol.webp, work/seq-b-2-object.webp, work/seq-b-3-word.webp

  python3 tools/combine_cards.py --list            # sets / symbols / examples
  python3 tools/combine_cards.py --list --set abc

Layout:
  side-by-side  ek frame: landscape me symbol left + object right (+ word neeche strip),
                portrait me symbol upar + object beech me (+ word neeche).
  sequence      har card apna full frame, number ke saath — video me ek-ek karke dikhao.
Bina --word ke word card nahi judta. Topics (animals, fruits...) me example
wahi hota hai jo symbol hai, to --example chhod sakte ho.
"""
import argparse, json, os, random, sys
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = os.path.join(ROOT, "assets", "cards-split", "pairs.json")

def load_pairs():
    if not os.path.exists(PAIRS):
        sys.exit("pairs.json nahi mila — pehle chalao: python3 tools/make_split_cards.py --all")
    with open(PAIRS, encoding="utf-8") as f:
        return json.load(f)["sets"]

def pick(rnd, mapping, wanted, what):
    """Style chuno: wanted diya ho to wahi (galat ho to error), warna random."""
    if not mapping:
        return None, None
    if wanted:
        if wanted not in mapping:
            sys.exit(f"{what} style '{wanted}' available nahi. Options: {', '.join(sorted(mapping))}")
        return wanted, mapping[wanted]
    style = rnd.choice(sorted(mapping))
    return style, mapping[style]

def cover(img, w, h):
    """Centre-crop karke box bharo (card ka content beech me hota hai)."""
    scale = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))

def open_card(path):
    return Image.open(os.path.join(ROOT, path)).convert("RGB")

def paste_panel(frame, img, box, mode="cover"):
    """Panel me card bithao. cover = centre-crop; contain = poora card,
    aas-paas usi card ka blurred background (word/counting crop nahi hota)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if mode == "cover":
        frame.paste(cover(img, w, h), (x0, y0))
    else:
        frame.paste(cover(img, w, h).filter(ImageFilter.GaussianBlur(28)), (x0, y0))
        scale = min(w / img.width, h / img.height)
        fitted = img.resize((round(img.width * scale), round(img.height * scale)),
                            Image.LANCZOS)
        frame.paste(fitted, (x0 + (w - fitted.width) // 2, y0 + (h - fitted.height) // 2))

def combine_frame(symbol_img, object_img, word_img, size):
    w, h = size
    frame = Image.new("RGB", (w, h), (255, 253, 245))
    if symbol_img is None:            # topics (animals...): object + word hi
        main_h = int(h * 0.72) if word_img else h
        panels = [(object_img, (0, 0, w, main_h), "cover")]
        if word_img:
            panels.append((word_img, (0, main_h, w, h), "contain"))
    elif object_img is None:          # tens/colours jaise: symbol + word hi
        main_h = int(h * 0.62) if word_img else h
        panels = [(symbol_img, (0, 0, w, main_h), "cover")]
        if word_img:
            panels.append((word_img, (0, main_h, w, h), "contain"))
    elif w >= h:                      # landscape side-by-side
        main_h = int(h * 0.68) if word_img else h
        panels = [(symbol_img, (0, 0, w // 2, main_h), "cover"),
                  (object_img, (w // 2, 0, w, main_h), "cover")]
        if word_img:
            panels.append((word_img, (0, main_h, w, h), "contain"))
    else:                             # portrait (Shorts): upar se neeche
        sym_h = int(h * 0.30)
        word_h = int(h * 0.22) if word_img else 0
        panels = [(symbol_img, (0, 0, w, sym_h), "contain"),
                  (object_img, (0, sym_h, w, h - word_h), "contain")]
        if word_img:
            panels.append((word_img, (0, h - word_h, w, h), "contain"))
    d = ImageDraw.Draw(frame)
    for img, box, mode in panels:
        paste_panel(frame, img, box, mode)
        d.rectangle([box[0], box[1], box[2] - 1, box[3] - 1],
                    outline=(255, 255, 255), width=6)
    return frame

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", help="abc | numbers | hindi-varna | hindi-ginti | colours | shapes | animals | fruits | vegetables | vehicles | body-parts | family | days-months | opposites")
    ap.add_argument("--symbol", help="symbol key, jaise a, 7, ka, tens-30, dog, monday")
    ap.add_argument("--example", help="example slug, jaise apple, kabootar, duck (topics me optional)")
    ap.add_argument("--symbol-style"); ap.add_argument("--object-style")
    ap.add_argument("--word-style")
    ap.add_argument("--word", action="store_true", help="word card bhi jodo")
    ap.add_argument("--layout", choices=["side-by-side", "sequence"], default="side-by-side")
    ap.add_argument("--size", default="1280x720", help="1280x720 ya 1080x1920 (Shorts)")
    ap.add_argument("--random", action="store_true", help="random permutation chuno")
    ap.add_argument("--seed", type=int, help="random ke liye seed (wahi seed = wahi permutation)")
    ap.add_argument("--out", default="work/combined.webp")
    ap.add_argument("--quality", type=int, default=88)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    sets = load_pairs()
    if a.list:
        for name in sorted(sets):
            if a.set and name != a.set:
                continue
            print(f"{name}: {len(sets[name])} symbols")
            for key, e in sets[name].items():
                ex = ", ".join(e["examples"]) or "-"
                print(f"  {key} ({e['label']}) examples: {ex}")
        return 0
    rnd = random.Random(a.seed)
    set_name = a.set or (rnd.choice(sorted(sets)) if a.random else None)
    if not set_name or set_name not in sets:
        ap.print_help()
        print("\n--set chahiye (ya --random). Sets:", ", ".join(sorted(sets)))
        return 2
    symbols = sets[set_name]
    symbol_key = a.symbol
    if symbol_key is None:
        if not a.random:
            print(f"--symbol chahiye. {set_name} symbols:", ", ".join(symbols))
            return 2
        symbol_key = rnd.choice(sorted(symbols))
    # 'A' jaisa bada akshar bhi chalega
    if symbol_key not in symbols and symbol_key.lower() in symbols:
        symbol_key = symbol_key.lower()
    if symbol_key not in symbols:
        print(f"symbol '{symbol_key}' {set_name} me nahi. Options:", ", ".join(symbols))
        return 2
    entry = symbols[symbol_key]
    examples = entry["examples"]
    example_key = a.example
    if example_key is None and examples:
        example_key = symbol_key if symbol_key in examples else \
            (rnd.choice(sorted(examples)) if a.random else None)
        if example_key is None:
            print(f"--example chahiye. {symbol_key} examples:", ", ".join(examples))
            return 2
    if example_key is not None and example_key not in examples:
        print(f"example '{example_key}' {set_name}/{symbol_key} me nahi. Options:",
              ", ".join(examples) or "-")
        return 2
    ex = examples.get(example_key, {}) if example_key else {}
    sym_style, sym_path = pick(rnd, entry["symbol_cards"], a.symbol_style, "symbol")
    obj_style, obj_path = pick(rnd, ex.get("object_cards", {}), a.object_style, "object")
    word_map = ex.get("word_cards") or entry.get("word_cards", {})
    word_style = word_path = None
    if a.word:
        word_style, word_path = pick(rnd, word_map, a.word_style, "word")
        if not word_path:
            print("is combination ke liye word card nahi hai"); return 2
    # topics object sets (animals, fruits...) me alag symbol card nahi hota:
    # wahan combined frame = object picture + word card.
    w, h = (int(x) for x in a.size.lower().split("x"))
    chosen = {"set": set_name, "symbol": symbol_key, "label": entry["label"],
              "example": example_key, "symbol_style": sym_style,
              "object_style": obj_style, "word_style": word_style,
              "layout": a.layout, "size": a.size}
    if ex:
        chosen["example_names"] = {k: ex.get(k) for k in ("english", "hindi", "hinglish")}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if a.layout == "sequence":
        base = a.out
        for ext in (".webp", ".png", ".jpg"):
            if base.lower().endswith(ext):
                base = base[:-len(ext)]; break
        frames = [("symbol", sym_path), ("object", obj_path)]
        if a.word:
            frames.append(("word", word_path))
        written = []
        for i, (kind, path) in enumerate(frames, 1):
            if not path:
                continue
            img = cover(open_card(path), w, h)
            out = f"{base}-{i}-{kind}.webp"
            img.save(out, "WEBP", quality=a.quality, method=4)
            written.append(out)
        chosen["written"] = written
    else:
        frame = combine_frame(open_card(sym_path) if sym_path else None,
                              open_card(obj_path) if obj_path else None,
                              open_card(word_path) if word_path else None, (w, h))
        frame.save(a.out, "WEBP", quality=a.quality, method=4)
        chosen["written"] = [a.out]
    print(json.dumps(chosen, ensure_ascii=False, indent=1))
    return 0

if __name__ == "__main__":
    sys.exit(main())
