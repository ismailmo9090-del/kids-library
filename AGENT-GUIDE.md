# AGENT-GUIDE — kids video ke liye asset kaise chunna hai

Ye public library hai apne agent ke liye. Video banate time assets yahin se
lo; bahar se random copyrighted music/characters mat uthao, aur YouTube
Audio Library ke files repo me kabhi mat daalo (standalone distribution mana
hai — `YOUTUBE-AUDIO-LIBRARY-GUIDE.md` dekho). Tools kahan se milenge aur
video kaise render hoga: `AGENT-TOOLS.md`.

## Chunne ka tareeka

1. Scene ko ek-do shabd me socho: kutta, seb, bus, kahani, sahi jawab.
2. `python3 tools/find.py "<shabd>"` chalao — Hinglish chalega. Type chahiye
   to aage likho: `icon seb`, `sprite kutta`, `3d gaadi`, `bgm khushi`,
   `sfx ding`, `card abc`, `background barish`.
3. Ya `catalog.json` padh kar `type` + `category` + `tags` se match karo.

## Video type ke hisaab se (scene -> asset + BGM + SFX)

| Video type | Tasveer | BGM | SFX |
|---|---|---|---|
| ABC / akshar | `assets/cards/abc/<style>/` (8 styles) ya purana `assets/cards/alphabet/` | `bgm/02-learning-abc-numbers` | pop har letter par, ding sahi par |
| Ginti 1-20 | `assets/cards/numbers/<style>/` (stars ginti ke barabar), Hindi ginti `assets/cards/hindi-ginti/` | `bgm/02-learning-abc-numbers` | pop/tick har number, taali ant me |
| Janwar | `assets/3d/animals` ya `assets/sprites/animals` + icon | `bgm/01-happy-playful` | `sfx/05-animals` (billi, haathi, murga) + boing |
| Phal / khana | `assets/3d/fruits-food` + `assets/sprites/fruits-food` | `bgm/01-happy-playful` | pop, ding |
| Gaadi / vehicles | `assets/3d/vehicles` (car, bus, school bus, cycle, bike, train, hawai jahaz) + icon | `bgm/01-happy-playful` / adventure | `sfx/07-vehicles` horn/train, whoosh |
| Rang / aakar | `assets/icons/shapes-symbols` + `assets/sprites/characters-shapes` | `bgm/02-learning-abc-numbers` | pop, magic sparkle |
| Kahani / story | `assets/backgrounds/` scene + sprite/3D character | `bgm/04-adventure-story` | whoosh scene badalne par, jaadu |
| Hasi / cartoon | emotions icons + funny sprites | `bgm/03-funny-cartoon` | boing, galat jawab error, hasi |
| Neend / lullaby | `bg-stars-night` background + chand/taara icon | `bgm/05-calm-lullaby` | halka ding, koi tez SFX nahi |
| Intro / outro / jeet | title card (`tools/make_title_card.py`) | `bgm/06-intro-outro-celebration` | taali, celebration jingle |

## BGM category guide

- Khel / dance / khushi: `bgm/01-happy-playful`
- ABC, ginti, padhai: `bgm/02-learning-abc-numbers`
- Comedy / cartoon: `bgm/03-funny-cartoon`
- Kahani, mystery, khoj: `bgm/04-adventure-story`
- Neend, shaant, bedtime: `bgm/05-calm-lullaby`
- Intro, outro, jeet: `bgm/06-intro-outro-celebration`

## SFX moments

- Button / chunav / pop: `sfx/01-pop-click`
- Scene badalna / sweep: `sfx/02-whoosh-transition`
- Sahi jawab / jeet / taali / ghanti: `sfx/03-ding-correct-celebration`
- Galat jawab (error), boing, hasi: `sfx/04-boing-funny-cartoon`
- Janwar ki awaaz: `sfx/05-animals`
- Barish, samundar, mausam: `sfx/06-nature-weather`
- Train, gaadi, siren, horn: `sfx/07-vehicles`
- Jaadu, chamak, kitaab, sikke: `sfx/08-magic-sparkle`

## Volume guidance

- BGM hamesha awaaz (voiceover) ke **neeche**: voice se lagbhag 18-24 dB
  neeche (editor me BGM volume ~10-20% se shuru karo, kaan se check karo).
  `tools/slideshow.py` default BGM volume 0.18 rakhta hai.
- Intro/outro me BGM thoda tez chal sakta hai jab koi bol nahi raha ho.
- Ek moment par ek hi bada SFX; BGM ko us pal halka duck kar do.
- Mood badle to BGM category badlo, crossfade 0.5-1 second.

## Credit rule (lazmi)

- CC BY file use ki (saari BGM, Twemoji icons, kuch SFX/3D) to exact credit
  line `ATTRIBUTIONS.md` se video description me daalna **lazmi** hai.
- CC0 / public domain / OFL / apne cards-backgrounds par credit zaroori nahi.
- Kaunsi file kahan use hui, notes me likh lo — claim aaye to `catalog.json`
  se licence + source dikha sakte ho. "Kabhi claim nahi aayega" mat kaho.

## Nayi file jodni ho to

Sirf CC0 / public domain / CC BY / OFL / original file jodo (NC/ND/SA aur
copyrighted characters nahi), naam saaf rakho, aur `catalog.json`,
`catalog.csv`, `CATALOG.md`, `ATTRIBUTIONS.md` update karo.

## Games workflow (game video banana)

1. Game chuno: `python3 tools/find.py "ginti game"` / `"janwar game"` /
   `"balloon"`, ya `GAMES.md` ki table dekho (seekh, age, title ideas).
2. Preset chuno — `games/presets.json` me har game ke 50 ready presets
   (theme/palette/lang/level/seed/BGM/title). Ek game se 50 alag videos:
   `python3 tools/render_game.py --presets <slug>:1-5`. Apna theme bhi
   de sakte ho: `--theme underwater --lang hi --level 2` (16 themes).
   Thumbnail `games/<slug>/thumbnail.png` ready hai.
3. Render karo (bot khud sahi khelega, celebration par khatam):
   `python3 tools/render_game.py <slug> --seed 7 --bgm bgm/<category>/<file>.mp3 --out work/video.mp4`
4. Upar apni voiceover lagao (prompt padh kar bolo: "Pop the letter B!"),
   BGM pehle se halki (ducked) mix hai. SFX chahiye to `sfx/` se pop/ding
   sahi moments par alag se lagao.
5. Compilation chahiye to `python3 tools/render_all_games.py` se sabke
   12s preview bana kar jodo.
6. Description me CC BY credit lazmi (BGM + Twemoji icons):
   `ATTRIBUTIONS.md` se copy-paste karo.


## Learning cards (1,378)

Poori list, sets × styles table aur video ideas: `CARDS.md`. Style badlo =
nayi video (ABC rainbow / chalkboard / underwater / space...). Hindi ke
liye `assets/cards/hindi-swar/`, `hindi-vyanjan/`, `hindi-matra/`,
`hindi-ginti/`; topic ke liye colours/shapes/animals/fruits/vegetables/
vehicles/body-parts/family/days-months/opposites; likhna sikhane ke liye
`tracing-*`. Apna size/style chahiye to generator:
`python3 tools/make_cards.py --set hindi-vyanjan --style jungle --size 1080x1920 --out work/shorts`
(Shorts ke liye 1080x1920). Dhundo: `find.py "hindi ka"`, `"matra"`, `"sabzi"`.
