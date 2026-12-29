# Learning Cards — ABC, ginti, Hindi varnamala aur sab topic, kai styles me

**1,332 naye cards** (1280×720 WebP) `assets/cards/<set>/<style>/` me,
purane 46 cards (`alphabet/`, `numbers/`) ke alawa. Har card original
code-generated hai (CC0); jahan picture hai wo repo ka Twemoji icon hai
(CC BY 4.0 — credit `ATTRIBUTIONS.md` me ready hai). Hindi text Hind Bold
(OFL) + Baloo 2 se bana hai, matra/conjunct sahi shaping ke saath.

## Sets × styles

| Set | Naam | Styles | Style list | Cards |
|---|---|---|---|---|
| abc | ABC Alphabet | 8 | rainbow-bold, pastel-soft, chalkboard, notebook-lines, candy-dots, jungle, underwater, space-stars | 208 |
| numbers | Numbers 1-20 | 6 | rainbow-bold, pastel-soft, chalkboard, candy-dots, space-stars, geometric-shapes | 120 |
| numbers-0-100 | Numbers 0-100 | 2 | rainbow-bold, notebook-lines | 40 |
| hindi-swar | Hindi Swar | 6 | rainbow-bold, pastel-soft, chalkboard, jungle, farm, photo-icon-big | 78 |
| hindi-vyanjan | Hindi Vyanjan | 6 | rainbow-bold, pastel-soft, chalkboard, jungle, farm, photo-icon-big | 216 |
| hindi-matra | Hindi Matra | 3 | rainbow-bold, chalkboard, notebook-lines | 36 |
| hindi-ginti | Hindi Ginti 1-20 | 4 | rainbow-bold, pastel-soft, candy-dots, geometric-shapes | 80 |
| colours | Colours / Rang | 3 | rainbow-bold, pastel-soft, photo-icon-big | 36 |
| shapes | Shapes / Aakar | 3 | rainbow-bold, geometric-shapes, photo-icon-big | 30 |
| animals | Animals / Janwar | 3 | jungle, pastel-soft, photo-icon-big | 72 |
| fruits | Fruits / Phal | 3 | farm, candy-dots, photo-icon-big | 54 |
| vegetables | Vegetables / Sabzi | 3 | farm, pastel-soft, photo-icon-big | 54 |
| vehicles | Vehicles / Gaadi | 3 | rainbow-bold, space-stars, photo-icon-big | 42 |
| body-parts | Body Parts / Shareer | 3 | pastel-soft, notebook-lines, photo-icon-big | 48 |
| family | Family / Parivaar | 3 | pastel-soft, balloon-party, photo-icon-big | 30 |
| days-months | Days & Months / Din-Mahine | 3 | rainbow-bold, notebook-lines, geometric-shapes | 57 |
| opposites | Opposite Words / Ulte Shabd | 3 | rainbow-bold, pastel-soft, geometric-shapes | 36 |
| tracing-abc | Tracing ABC | 1 | tracing-outline | 26 |
| tracing-numbers | Tracing Numbers | 1 | tracing-outline | 20 |
| tracing-hindi | Tracing Hindi Varnamala | 1 | tracing-outline | 49 |

Kul styles **13**: rainbow-bold, pastel-soft, chalkboard, notebook-lines,
candy-dots, jungle, underwater, space-stars, farm, geometric-shapes,
balloon-party, photo-icon-big, tracing-outline. Har style har set par
generator se ban sakta hai — pre-rendered pack sirf ready-made hissa hai.

## Khud cards banao (generator)

```bash
pip install pillow cairosvg   # cairosvg picture icons ke liye; bina uske text-only card banega
python3 tools/make_cards.py --list
python3 tools/make_cards.py --set hindi-vyanjan --style rainbow-bold --out work/cards
python3 tools/make_cards.py --set abc --style chalkboard --size 1080x1920 --out work/shorts
python3 tools/make_cards.py --set sabzi  # galat naam par --list se sahi set dekho (vegetables)
python3 tools/make_cards.py --all --out assets/cards   # poora pack dobara
```

Dhundo: `python3 tools/find.py "hindi ka"`, `"varnamala"`, `"matra"`,
`"rang card"`, `"sabzi"`, `"abc rainbow"`, `"tracing hindi"`.

## Video ideas (style badlo = nayi video)

- **ABC:** "ABC Song Rainbow Style", "A for Apple Chalkboard Class",
  "Underwater ABC", "Space ABC Adventure" — har style ek poori video.
- **Numbers:** "1 to 20 Counting Stars", "Numbers 0 to 100 Notebook Style",
  ginti ke stars gin kar bolo.
- **Hindi:** "क से कबूतर Varnamala", "Swar Geet Jungle Style",
  "Matra Seekho — का कि की", "Hindi Ginti १ से २०".
- **Topic:** "Rang Pehchano", "Aakar Seekho", "Janwaron ke Naam",
  "Phal aur Sabzi", "Gaadiyon ke Naam", "Shareer ke Hisse",
  "Din aur Mahine", "Ulte Shabd".
- **Tracing:** "ABC Likhna Seekho", "Hindi Akshar Tracing" — card screen
  par rakho, voice me akshar bolte jao.
- **Shorts:** generator se `--size 1080x1920` par wahi set banao,
  ek card = ek Short, ya 5-5 cards ki series.

Slideshow video ke liye: `tools/slideshow.py --folder assets/cards/abc/rainbow-bold ...`
(detail `AGENT-GUIDE.md` / `AGENT-TOOLS.md` me).
