# Kids Library — public BGM, SFX, games aur kids-video assets library

Ye **public** library hai, apne agent aur kids videos banane ke liye — taaki
video banate time BGM, sound effects, icons, sprites, 3D models, backgrounds,
cards aur fonts turant mil jayein, halke system par bhi.
A public library of kids-video assets for an agent on a lightweight system:
music, sound effects, icons, sprites, 3D models, backgrounds, learning
cards and fonts, organised so the right asset is found in seconds.

**Kul 5,132 catalogued assets + 59 games (har game 100 levels, 16 themes + 50 video presets = 2,950 presets):**
- **60 BGM** (6 category, har me 10)
- **91 sound effects** (8 category)
- **532 SVG icons** (Twemoji, CC BY 4.0)
- **287 PNG sprites** (transparent, CC0)
- **102 3D models** (GLB, low-poly)
- **16 backgrounds + 1,378 cards** (ABC 8 styles, numbers, Hindi
  swar/vyanjan/matra/ginti, rang, aakar, janwar, phal, sabzi, gaadi,
  shareer, parivaar, din-mahine, ulte shabd, tracing — 13 styles,
  1280×720; poori list `CARDS.md`, generator `tools/make_cards.py`)
- **4 kid fonts** (Baloo 2, Fredoka, Comic Neue, Hind Bold Devanagari — OFL)
- **102 3D renders** (`assets/3d-renders/` — GLB models ki transparent
  512x512 WebP tasveerein, games/videos me seedha lagao)
- **59 kids games** (`games/` — ABC, ginti, janwar, phal, rang, aakar,
  gaadi, memory, maze…; autoplay bot khud khelta hai, seed badlo = nayi video)

Har file ka naam alag aur khud samjhane wala hai, jaise
`bgm-happy-001_carefree_kevin-macleod_cc-by.mp3`,
`icon-animals-dog.svg`, `3d-vehicles-bus.glb`.

## Turant asset kaise dhundhein / Find in seconds

1. **Find tool (sabse tez):** `python3 tools/find.py "kutta"`
   Try: `seb`, `bus`, `cycle`, `aam`, `3d gaadi`, `abc`, `hindi ka`,
   `varnamala`, `matra`, `sabzi`, `abc rainbow`, `kahani`,
   `sahi jawab`, `neend`, `janwar`, `jaadu`. Hindi/Hinglish bhi chalta hai.
   Type naam likho to sirf wahi type milega: `icon seb`, `3d bus`, `bgm khushi`.
2. **Folder:** neeche wale category folders kholo.
3. **Catalog:** `CATALOG.md`, ya `catalog.json` / `catalog.csv` me search.
4. **GitHub search:** file naam ka hissa search karo, jaise `boing`, `mango`, `bus`.

## Video banana (halka system)

Pehle `AGENT-TOOLS.md` padho — kaunsa tool kahan se milega (FFmpeg, Python,
Pillow, CairoSVG, Three.js), install commands aur poora workflow.
Phir `AGENT-GUIDE.md` — kis video type (ABC, ginti, janwar, phal, gaadi,
kahani) ke liye kaunsa icon/sprite/3D + BGM + SFX chunna hai.

```bash
python3 tools/make_title_card.py --text "ABC Seekho!" \
  --background assets/backgrounds/bg-sky-clouds.png --out work/title.png
python3 tools/slideshow.py --folder assets/cards/alphabet --seconds 3 \
  --bgm bgm/02-learning-abc-numbers/bgm-learning-001_wallpaper_kevin-macleod_cc-by.mp3 \
  --out work/abc-video.mp4
```

## Games — bot khelega, video ban jayegi

59 original games `games/` me hain (poori list + title ideas: `GAMES.md`).
Mouse/touch se khelo, ya autoplay me bot sahi khelta hai aur wahi render
ho jata hai. Har seed = alag sawal/order = nayi video.

```bash
python3 tools/find.py "ginti game"
python3 tools/render_game.py abc-balloon-pop --seed 7 --out work/abc.mp4
python3 tools/render_game.py catch-the-fruit --seed 3 \
  --bgm bgm/01-happy-playful/bgm-happy-001_carefree_kevin-macleod_cc-by.mp3 \
  --out work/catch.mp4
python3 tools/render_all_games.py   # sabke 12s preview, compilation ke liye
```

Sirf Chromium + FFmpeg chahiye, koi pip install / npm / internet nahi
(detail `AGENT-TOOLS.md` me).

## Folder map

- `bgm/` — 01-happy-playful, 02-learning-abc-numbers, 03-funny-cartoon,
  04-adventure-story, 05-calm-lullaby, 06-intro-outro-celebration (10-10)
- `sfx/` — 01-pop-click 16, 02-whoosh-transition 12,
  03-ding-correct-celebration 17, 04-boing-funny-cartoon 16, 05-animals 8,
  06-nature-weather 4, 07-vehicles 6, 08-magic-sparkle 12
- `assets/icons/` — animals 84, fruits-food 65, vehicles 45,
  nature-weather 50, school-objects-tools 95, emotions-body 65,
  shapes-symbols 54, people-activities 29, music-sports 45 (SVG)
- `assets/sprites/` — animals 39, fruits-food 34, vehicles 25, nature 45,
  objects-tools 76, characters-shapes 68 (transparent PNG)
- `assets/3d/` — animals 22, fruits-food 23, vehicles 19, nature 15,
  objects-tools 23 (GLB)
- `assets/backgrounds/` — 16 scenes (sky, park, rainbow, classroom,
  underwater, farm, road-city, beach, jungle, snow, sunset…)
- `assets/cards/` — 1,378 cards: purane alphabet/numbers (46) +
  `<set>/<style>/` packs (1,332) — ABC, numbers, Hindi varnamala/matra/
  ginti, rang, aakar, janwar, phal, sabzi, gaadi, shareer, parivaar,
  din-mahine, ulte shabd, tracing (`CARDS.md`)
- `assets/fonts/` — Baloo 2, Fredoka, Comic Neue, Hind Bold (Devanagari)
- `games/` — 59 games + levels.json (100 levels/game) + `_shared/` engine + har game ka `thumbnail.png`
- `tools/` — find.py, make_cards.py, make_title_card.py, slideshow.py,
  render_game.py,
  render_all_games.py
- `examples/` — title card, slideshow MP4, `examples/games/` me 3 game videos
- `licenses/` — har pack ki licence file

## Licence rules — sach, bina badha-chadha kar

- **CC0 / Public domain** (Kenney, OpenClipart, Quaternius, kuch Wikimedia,
  apne generated backgrounds/cards): credit zaroori nahi, commercial video
  me bhi use kar sakte ho.
- **CC BY** (saari BGM Kevin MacLeod, Twemoji icons, kuch SFX/3D): use kar
  sakte ho, lekin **video description me credit dena lazmi hai** —
  ready copy-paste lines `ATTRIBUTIONS.md` me hain.
- **Fonts OFL 1.1** hain — video/thumbnail me use kar sakte ho.
- Koi bhi file ke liye "kabhi copyright claim nahi aayega" ki absolute
  guarantee koi nahi de sakta — galat automated claim kabhi kabhi aa sakta
  hai. Isiliye har file ki licence + source `catalog.json` me likha hai:
  claim aaye to wahi dikha kar dispute kar sakte ho.
- NC / ND / SA licence wali files aur copyrighted characters is repo me
  **nahi** daale gaye hain.

### Credit copy-paste (example)

```text
"Carefree" Kevin MacLeod (incompetech.com)
Licensed under Creative Commons: By Attribution 4.0 License
http://creativecommons.org/licenses/by/4.0/
Icons: Twemoji (https://github.com/jdecked/twemoji) — CC BY 4.0
```

## YouTube Audio Library warning

YouTube Audio Library ke files is repo me **nahi** hain aur nahi daalne
chahiye: unki terms music files ko videos se alag standalone distribute /
make available karna mana karti hain. Audio Library se seedha apne video ke
liye download karke use karna alag baat hai; uske liye
`YOUTUBE-AUDIO-LIBRARY-GUIDE.md` dekho.

## Sources

- BGM: Kevin MacLeod / incompetech.com — CC BY 4.0 (official catalog verified)
- SFX: Kenney CC0 packs + Wikimedia Commons CC0/PD/CC BY
- Icons: Twemoji (jdecked/twemoji) — graphics CC BY 4.0
- Sprites: Kenney CC0 2D packs + OpenClipart CC0 (fruits/food)
- 3D: Kenney CC0 kits + Quaternius CC0 (bus/bicycle) + Poly Pizza (motorcycle
  CC0, airplane CC BY 3.0)
- Backgrounds/cards: original, code-generated — CC0
- Fonts: Google Fonts — SIL OFL 1.1
