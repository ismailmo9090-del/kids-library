# AGENT-TOOLS — halka (lightweight) system, tools kahan se milenge

Ye library isiliye banayi gayi hai taaki ek **halke system par chalne wala
agent** bina bade software ke kids videos bana sake. Saare assets pehle se
repo me hain (BGM, SFX, icons, sprites, 3D models, backgrounds, cards,
fonts) — agent ko sirf neeche wale chhote tools chahiye. Sab free/open-source
hain, official source se lo.

## Tools ki list

| Tool | Kaam | Kahan se milega (official) | Install (Linux) | Wazan (andaaza) |
|---|---|---|---|---|
| **Python 3** | saare `tools/*.py` chalana | python.org / distro repo | `sudo apt install python3 python3-pip` | system me aam taur par pehle se hota hai |
| **FFmpeg** | video render, BGM/SFX mix, MP4 banana | ffmpeg.org | `sudo apt install ffmpeg` | halka-medium; video ka asal kaam yahi karta hai |
| **Pillow** | title card, thumbnail, image resize/optimize | pypi.org/project/Pillow | `pip install Pillow` | halka |
| **CairoSVG** | SVG icon ko PNG banana (jab sprite na ho) | pypi.org/project/CairoSVG | `pip install cairosvg` (system par libcairo chahiye: `sudo apt install libcairo2`) | halka-medium |
| **resvg** (CairoSVG ka alternative) | SVG -> PNG, tez | github.com/linebender/resvg | release binary download karo | ek chhoti binary |
| **Three.js / model-viewer** | 3D model (GLB) browser me dikhana/record karna | threejs.org / modelviewer.dev | CDN script ya `npm install three` | browser me chalta hai, install halka |
| **trimesh** (optional) | 3D model check/convert (OBJ -> GLB) | pypi.org/project/trimesh | `pip install trimesh` | halka-medium |
| **Chromium / Chrome** | games render karna (headless, autoplay bot) | chromium.org / google.com/chrome | `sudo apt install chromium` (ya `pip install playwright && playwright install chromium` — cached browser auto-detect hota hai) | medium; sirf render ke time chalta hai |
| **ImageMagick** (optional) | batch image convert/resize | imagemagick.org | `sudo apt install imagemagick` | halka-medium |

**Mat use karo:** yt-dlp ya kisi ripper se YouTube Audio Library / dusron ke
tracks nikalna — library ke files repo me daalna aur standalone baantna unki
terms me mana hai (dekho `YOUTUBE-AUDIO-LIBRARY-GUIDE.md`). Is repo ke
CC0/CC BY assets hi use karo; CC BY ka credit description me lazmi hai
(`ATTRIBUTIONS.md`).

## Minimal agent workflow (exact commands)

Repo clone karke usi folder se chalao:

```bash
# 1) Scene ke hisaab se asset dhundho (Hinglish chalega)
python3 tools/find.py "kutta"
python3 tools/find.py "seb"
python3 tools/find.py "3d gaadi"
python3 tools/find.py "kahani"
python3 tools/find.py "sahi jawab"

# 2) Title card banao (background + icon/sprite + text)
python3 tools/make_title_card.py --text "ABC Seekho!" \
  --background assets/backgrounds/bg-sky-clouds.png \
  --icon assets/sprites/animals/<sprite-file>.png \
  --out work/title.png

# 3) Cards/images ka slideshow + BGM (BGM apne aap halka/ducked rahega)
python3 tools/slideshow.py --folder assets/cards/alphabet --seconds 3 \
  --bgm bgm/02-learning-abc-numbers/<bgm-file>.mp3 \
  --out work/abc-video.mp4

# Ya chuni hui images ke saath, shuruaat me ding SFX:
python3 tools/slideshow.py --images work/title.png assets/cards/alphabet/<card>.png \
  --seconds 3 --bgm <bgm.mp3> --sfx <ding.mp3> --out work/video.mp4
```

3D model use karna ho to GLB file ko Three.js/model-viewer page me load
karke browser recording/screenshot lo, ya trimesh se check karo ki model
sahi khulta hai. Model ke saath texture files hon to unhe alag mat karo.

## Volume aur credit ke niyam

- BGM voice se lagbhag 18-24 dB neeche (`slideshow.py` default volume 0.18).
- Ek moment par ek hi bada SFX; sahi jawab par ding, galat par error/boing.
- CC BY file (saari BGM, Twemoji icons) use ki to exact credit line
  `ATTRIBUTIONS.md` se video description me daalna **lazmi** hai.
- CC0 / public domain / apne generated cards-backgrounds par credit zaroori
  nahi, phir bhi catalog me source record hai.

## Games render karna (halka tareeka)

Games (`games/<slug>/index.html`) bina build step, bina npm, bina internet
chalte hain — sirf repo files. Render tool Python stdlib se headless
Chromium ko CDP par frame-by-frame chalata hai (deterministic: har frame
game-time aage badhta hai, isliye halke system par bhi video smooth banta
hai), frames FFmpeg ko jaate hain, BGM halki mix hoti hai.

```bash
python3 tools/render_game.py abc-balloon-pop --seed 7 --out work/abc.mp4
python3 tools/render_game.py maze-monkey-banana --seed 5 --seconds 30 \
  --bgm bgm/04-adventure-story/<file>.mp3 --out work/maze.mp4
python3 tools/render_game.py abc-balloon-pop --thumbnail --at 8
python3 tools/render_all_games.py        # sab games ke 12s preview
python3 tools/render_game.py --verify-all  # autoplay check + thumbnails
```

Options: `--seed` naya version, `--seconds` fixed lambai, `--speed 1.5`
tez khel, `--fps 30`. Ek 30s video render hone me halke system par
kareeb 1-2 minute lag sakte hain (screenshot capture ki speed par hai).
