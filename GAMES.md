# GAMES — 59 renderable kids games (agent autoplay se video banaye)

Har game original code hai, repo ke CC0/CC BY/OFL assets use karta hai,
offline chalta hai (koi CDN/internet nahi), 1280x720 stage, mouse/touch se
khel sakte ho, aur **autoplay mode** me bot khud sahi khelta hai — wahi
video ban jata hai. Har `seed` se naya version (alag sawal/order/rang),
matlab ek game se dher saari alag videos.

## Chalana / render karna

```bash
# Browser me khelo (file kholo ya local server):
#   games/abc-balloon-pop/index.html
# Bot ko khelte dekho:
#   games/abc-balloon-pop/index.html?autoplay=1&seed=7
# Video render karo (Chromium + FFmpeg, koi pip install nahi):
python3 tools/render_game.py abc-balloon-pop --seed 7 --out work/abc.mp4
python3 tools/render_game.py catch-the-fruit --seed 3 \
  --bgm bgm/01-happy-playful/bgm-happy-001_carefree_kevin-macleod_cc-by.mp3 \
  --out work/catch.mp4
# Saare games ke 12s preview (compilation ke liye):
python3 tools/render_all_games.py
# Saare games autoplay-check + thumbnail:
python3 tools/render_game.py --verify-all
```

Options: `--seed N` naya version, `--seconds 30` fixed lambai (warna
celebration tak + 2.5s), `--speed 1.5` tez, `--fps 30`, `--bgm <file>`
halki BGM mix. Thumbnail har game ke folder me `thumbnail.png` hai.

## Theme / BG system — ek game, 50+ alag videos

Har game me `?theme=` (ya `?bg=`) se poora background, decor, palette aur
UI rang badal jata hai. **16 themes:** jungle, underwater, space-stars,
farm, beach, snow, candy, rainbow, classroom, city-road, sunset, night,
park, desert, mountain, festival.
Saath me `?palette=` (rainbow/ocean/candy/forest/royal/sunny),
`?lang=en|hi|hinglish`, `?level=1|2|3` (speed), `?seed=` (sawal/order).

**Variation maths (sach):** 16 theme x 6 palette x 3 lang x 3 level
= 864 combos, seed aur 60 BGM alag se. Har combo barabar achha nahi hota,
isliye ready-made **50 presets per game** diye hain —
`games/presets.json` (59 x 50 = 2,950 configs, levels 1..100 spread), har preset me theme,
palette, lang, level, seed, BGM file, Hinglish+English video title aur
thumbnail text. Presets sirf seed se alag nahi hain — theme/lang/level/
BGM sab rotate hote hain. Naye games judne par presets dobara banao:
`python3 tools/video_presets.py`.

```bash
# Ek preset video (sab kuch preset se):
python3 tools/render_game.py --preset abc-balloon-pop:7
# Ek saath 5 preset videos:
python3 tools/render_game.py --presets abc-balloon-pop:1-5
# Apni marzi ka theme/lang/level:
python3 tools/render_game.py animal-quiz --theme underwater --lang hi --level 2 --seed 42 --out work/animal.mp4
# Browser me: games/animal-quiz/index.html?autoplay=1&theme=candy&lang=en
```

**50 videos ek game se, step-by-step:** (1) `games/presets.json` kholo,
game ke 50 presets dekho; (2) `--presets <game>:1-5` jaise batch render
karo (har video ~90s render is VM par); (3) har video ka title preset ke
`title_hinglish`/`title_english` se, thumbnail text `thumbnail_text` se;
(4) voiceover/SFX baad me layer karo (render me BGM preset se aati hai).

## 3D quality upgrade

Games me emoji ki jagah **102 3D renders** (`assets/3d-renders/`, 512x512
transparent WebP, kul ~1 MB) aur best sprites istemal hote hain — janwar,
phal, gaadiyan sab 3D type dikhte hain. Dobara render:
`python3 tools/render_3d_icons.py` (vendored Three.js, offline).
Search: `python3 tools/find.py "3d kutta"`.

## Naye trending-format games (32 naye, kul 54)

Research note: dal-chawal/anaaj sorting asli preschool activity hai —
mile hue anaaj ko rang/aakar se katoriyon me alag karna fine-motor +
early maths sikhata hai (sources: learnwithplay.in
dal sorting bowls; ilchipilchi.com Montessori dal/rice sorting;
babyjunctions.in early maths 3-5). Kids video ke proven formats —
satisfying sorting, mystery/surprise reveal, colour-mixing science,
counting real objects, search-and-find, craft builds
(fkdigitalmedia.com kids YouTube formats) — har format ka game version:

| Video format | Games |
|---|---|
| Anaaj/material sorting | dal-chawal-alag-karo, moti-rang-sorting, kachra-alag-karo, sabzi-phal-bazaar-sorting, kapde-rang-sorting, button-aakar-sorting, sikke-ginti-sorting, kamra-saaf-karo |
| Kila/build | kila-banao, kile-ka-khazana, tower-blocks, ret-ka-kila, barf-ka-aadmi, domino-girao, marble-run |
| Cooking/pretend | ice-cream-banao, pizza-banao, cake-sajao, juice-banao, doctor-daant-saaf, car-wash, bazaar-shopping, janwar-nahlao |
| Surprise/science/discovery | surprise-anda-kholo, rang-milao, doobega-tairega, beej-se-phool, titli-life-cycle, machli-pakdo, jcb-khudai-khazana, rocket-grah, ball-pit-rang-dhoondo |

Sab games theme/lang/level/seed/autoplay + 50 presets ke saath aate hain.

## Dal-Chawal Alag Karo — asli mechanic

Ek badi steel tray me **sirf 2 type ke daane mixed** hote hain
(chana+chawal, rajma+matar, sarso+bajra... kul 16 grain types:
chawal, arhar/moong/masoor/urad dal, chana, kala chana, rajma, matar,
sarso, makka, gehun, bajra, til, moongphali, lobia — seed pair chunta
hai). **Do sticks** daana pinch karke uthate hain aur uske apne bowl
me dalte hain; dono bowls counter ke saath bharte dikhte hain.
Level 1: 16 daane, alag dikhne wale pair. Level 2: 22. Level 3: 28,
milte-julte pair (moong+masoor, til+chawal). Manual: daana tap karo,
phir sahi bowl tap karo; galat bowl par daana wapas tray me.

## Real gameplay audit — har game ka physical core action (zero tolerance)

User ka rule: koi game "bas card click karte raho" nahi rehna chahiye.
Neeche har 59 game ka core action hai. Drag games me tap fallback sirf
accessibility ke liye hai (tap-select → tap-target), primary action drag
hai; pop/flip/hit games me target physically move/flip/hit hota hai.

| Game | Physical core action | Manual control | Autoplay bot |
|---|---|---|---|
| `abc-balloon-pop` | Aim + pop wandering balloon | tap moving balloon | cursor chases + pops |
| `akshar-tracing` | Finger trace letter path | drag along dotted path | botPath traces path |
| `alphabet-train` | Drag letter ticket onto coach | drag ticket | botDrag ticket→coach, train drives |
| `animal-quiz` | Drag name stone to animal | drag stone | botDrag stone→animal |
| `baja-bajao` | Rhythm timing hit | hit instrument on beat | timed hit, note flies |
| `ball-pit-rang-dhoondo` | Scrub/dig through ball pit | ragdo sponge se | bot scrub zig-zag |
| `barf-ka-aadmi` | Drag snow parts, stack snowman | drag piece to scene | botDrag piece→scene, drop-bounce |
| `bazaar-shopping` | Drag item to shopping answer | drag hero/item | botDrag |
| `beej-se-phool` | Drag stages into numbered pots | drag card→slot | botDrag card→slot |
| `big-small-sort` | Drag item into big/small basket | drag item | botDrag item→basket |
| `bubble-pop-colours` | Aim + pop drifting bubble | tap moving bubble | cursor chases + pops |
| `button-aakar-sorting` | Drag button into shape jar | drag button | botDrag button→jar |
| `cake-sajao` | Drag decoration onto cake | drag piece | botDrag piece→cake |
| `car-wash` | Scrub foam/mud off car | sponge ragdo | bot scrub, foam clears |
| `catch-the-fruit` | Steer basket under falling fruit | drag basket / arrow keys | botPath steers basket |
| `colour-match` | Drag paint blob, pour into pot | drag blob | botDrag blob→pot, pot fills |
| `counting-fruits` | Drag fruits one-by-one into crate | drag each fruit | botDrag each fruit, count badges |
| `dal-chawal-alag-karo` | Sticks pinch-carry grain to bowl | drag grain, sticks follow | sticks pinch/carry/drop |
| `doctor-daant-saaf` | Scrub germs off tooth | brush ragdo | bot scrub, germs clear |
| `domino-girao` | Drag domino into numbered slot | drag domino | botDrag domino→slot |
| `doobega-tairega` | Drag object into sink/float tank zone | drag hero card | botDrag hero→zone, splash |
| `feed-the-animal` | Drag food plate to mouth | drag plate | botDrag plate→mouth, chew |
| `fruit-slice-tap` | Swipe blade slices flying fruit | swipe | botPath swipe, halves fly |
| `ice-cream-banao` | Drag scoops onto cone stack | drag scoop | botDrag scoop→cone |
| `janwar-nahlao` | Scrub pet in tub, bubbles | ragdo | bot scrub |
| `jcb-khudai-khazana` | Drive JCB, bucket digs, dump in truck | Aage/Peeche/Khodo/Daalo buttons | bot presses buttons, JCB drives/digs/dumps |
| `juice-banao` | Drag fruit, juice fills glass | drag piece | botDrag piece→glass |
| `kachra-alag-karo` | Drag litter into dustbin | drag item | botDrag item→bin |
| `kamra-saaf-karo` | Drag toys to shelf bins | drag item | botDrag item→shelf |
| `kapde-rang-sorting` | Drag clothes into colour basket | drag garment | botDrag garment→basket |
| `kila-banao` | Drag castle pieces, stack fort | drag piece | botDrag piece→scene |
| `kile-ka-khazana` | Scrub/rub chest cover open (crack stages) | ragdo / 3 tap-crack | bot scrub zig-zag |
| `machli-pakdo` | Drag fish/answer to pond hero | drag option | botDrag option→hero |
| `marble-run` | Drag ramp pieces into place | drag piece | botDrag piece→scene |
| `mausam-kapde` | Drag clothes onto kid | drag clothing | botDrag clothing→kid |
| `maze-monkey-banana` | Monkey walks step-by-step | swipe direction / D-pad | bot swipe, monkey walks |
| `memory-match-animals` | Deal + flip cards, pair flies to shelf | tap card to flip | bot flips pair, shelf collects |
| `memory-match-fruits` | Deal + flip cards, pair flies to shelf | tap card to flip | bot flips pair, shelf collects |
| `moti-rang-sorting` | Drag bead into colour bin | drag bead | botDrag bead→bin |
| `number-balloon-pop` | Aim + pop wandering balloon in order | tap moving balloon | cursor chases + pops |
| `odd-one-out` | Drag odd plate into basket | drag plate | botDrag plate→basket |
| `pattern-complete` | Drag bead onto string slot | drag bead | botDrag bead→slot |
| `peekaboo-darwaza` | Knock 3x + drag door open | knock, drag door | bot knocks + drags open |
| `pizza-banao` | Drag toppings onto pizza base | drag topping | botDrag topping→pizza |
| `rang-milao` | Drag paint colour into mixing bowl | drag colour | botDrag colour→bowl |
| `ret-ka-kila` | Drag sand pieces, stack castle | drag piece | botDrag piece→scene |
| `rocket-grah` | Drag planet into orbit slot | drag planet | botDrag planet→slot |
| `sabzi-phal-bazaar-sorting` | Drag produce into crates | drag item | botDrag item→crate |
| `shadow-match` | Drag animal onto its shadow | drag disc | botDrag disc→shadow |
| `shape-sorter` | Drag piece into matching hole | drag piece | botDrag piece→hole, drop-through |
| `sikke-ginti-sorting` | Drag coin into coin jar | drag coin | botDrag coin→jar |
| `simon-colours` | Hit pads in rhythm sequence | hit pad | bot hits pads in sequence |
| `spot-the-difference` | Drag magnifier lens, dwell on difference | drag lens | botPath scans, stops on difference |
| `surprise-anda-kholo` | Rub egg, crack stages, hatch | ragdo / 3 tap-crack | bot scrub zig-zag |
| `titli-life-cycle` | Drag stage cards into slots | drag card | botDrag card→slot |
| `tower-blocks` | Drag blocks, stack tower | drag block | botDrag block→scene, wobble |
| `traffic-light-road` | Hold GO pedal, drive, brake at red | hold GO / STOP | bot holds GO, car drives/stops |
| `vehicle-quiz` | Drag sign board to vehicle | drag sign | botDrag sign→vehicle |
| `whack-a-mole` | Hammer follows pointer, swing hit | move + press hammer | botPath hammer + swing |

## Har game ki alag pehchan (identity system)

Design rules pehle seekhe gaye, phir rebuild hua:
`docs/GAME-DESIGN-RULES.md` (18 golden rules, design system, quality
checklist, asset licences). Har game ka apna HUD style (10: wood sign,
cloud bubble, chalkboard, ribbon, ticket, speech bubble, road sign,
candy label, kitchen tag, minimal), apna scene/layout, apna mascot
(ya koi nahi) aur apna finish style (trophy/fireworks/jar/parade/
medal/cake/rocket/garden/ocean/stars) — same moon/dog/prompt-bar
sab par nahi hai. Theme badalne se background/mood badalta hai,
game ki pehchan bani rehti hai — isiliye 50 presets/game asli hain.

| Category | Scene identities |
|---|---|
| Learning | ABC open-sky balloons, number sunset zigzag path, alphabet train station+coaches, bubble underwater pond, counting orchard crate, colour paint pot+blobs, shape chalkboard holes, pattern bead garland |
| Quiz/memory | animal jungle spotlight+stones, vehicle road-signs, shadow sunset silhouette, odd-one picnic blanket, big/small woven baskets, feed-animal food tray, spot-difference framed pictures, memory green paw-felt vs pink fruit table |
| Action | catch-fruit tree canopy+basket, whack grass holes, hedge maze, simon stage curtains+pads, fruit-splash flying fruits |
| Sorting | dal-chawal tray+sticks+bowls, moti jewellery velvet, kachra park dustbins, kapde clothesline, button sewing hoop, sikke piggy counter coins, sabzi-phal market crates, kamra room shelf |
| Build | kila hill castle, khazana cave chests, tower blocks, ret-kila beach, snowman, domino track, marble ramps |
| Cooking/pretend | ice-cream parlour arch+shelves, pizza base, cake stand, juice glass, doctor big tooth clinic, car-wash garage, janwar tub, bazaar stall |
| Discovery | surprise nest eggs, rang mixing bowl, doobega glass tank, beej garden pots, titli giant leaf, machli pond rod, JCB construction mounds, rocket planet orbit, ball-pit |

## Saare games

| Game | Seekh / Learning | Age | Kaise khelein | Suggested BGM |
|---|---|---|---|---|
| **ABC Balloon Pop** (ABC Gubbara Phodo)<br>`games/abc-balloon-pop/` | English alphabet letters | 3-6 | Pop the balloon with the letter shown in the prompt. | `bgm/02-learning-abc-numbers` |
| **Number Balloon Pop** (Number Gubbara Phodo)<br>`games/number-balloon-pop/` | Number sequence 1-20 | 3-6 | Pop balloons in number order. | `bgm/02-learning-abc-numbers` |
| **Counting Fruits** (Phal Gino)<br>`games/counting-fruits/` | Counting objects 2-10 | 3-6 | Count the fruits and tap the right number. | `bgm/02-learning-abc-numbers` |
| **Alphabet Train** (ABC Train)<br>`games/alphabet-train/` | Alphabet order A-Z | 4-7 | Choose the missing letter to complete the train. | `bgm/02-learning-abc-numbers` |
| **Bubble Pop Colours** (Rang-Birange Bulbule)<br>`games/bubble-pop-colours/` | Colours | 3-6 | Pop only the bubbles of the colour named. | `bgm/01-happy-playful` |
| **Colour Match** (Rang Milao)<br>`games/colour-match/` | Colour names English+Hindi | 3-6 | Tap the ball whose colour matches the prompt. | `bgm/01-happy-playful` |
| **Shape Sorter** (Aakar Milao)<br>`games/shape-sorter/` | Shapes: circle square triangle star heart | 3-6 | Tap the hole that matches the shape shown. | `bgm/02-learning-abc-numbers` |
| **Pattern Complete** (Pattern Poora Karo)<br>`games/pattern-complete/` | Patterns and logic | 5-8 | Choose what comes next in the pattern. | `bgm/02-learning-abc-numbers` |
| **Animal Quiz** (Janwar Pehchano)<br>`games/animal-quiz/` | Animal names English+Hindi | 3-7 | Look at the animal and tap its name. | `bgm/03-funny-cartoon` |
| **Shadow Match** (Parchhai Milao)<br>`games/shadow-match/` | Visual matching | 4-7 | Whose shadow is this? Tap the matching picture. | `bgm/04-adventure-story` |
| **Memory Match Animals** (Janwar Yaad Game)<br>`games/memory-match-animals/` | Memory and matching | 4-8 | Flip cards and find animal pairs. | `bgm/04-adventure-story` |
| **Feed the Animal** (Janwar ko Khilao)<br>`games/feed-the-animal/` | Animals and their food | 3-6 | Give the animal the food it is asking for. | `bgm/03-funny-cartoon` |
| **Odd One Out** (Alag Wala Dhundho)<br>`games/odd-one-out/` | Observation and categories | 4-7 | Tap the one picture that is different. | `bgm/02-learning-abc-numbers` |
| **Big or Small** (Bada ya Chhota)<br>`games/big-small-sort/` | Size comparison | 3-6 | Is it big or small? Tap the right basket. | `bgm/02-learning-abc-numbers` |
| **Vehicle Quiz** (Gaadi Pehchano)<br>`games/vehicle-quiz/` | Vehicles and where they go | 3-7 | Answer vehicle questions: name, flies, water, siren. | `bgm/01-happy-playful` |
| **Spot the Difference** (Farak Dhundho)<br>`games/spot-the-difference/` | Observation | 5-8 | Two pictures, one difference. Tap it! | `bgm/04-adventure-story` |
| **Memory Match Fruits** (Phal Yaad Game)<br>`games/memory-match-fruits/` | Memory and fruit names | 4-8 | Flip cards and find fruit pairs. | `bgm/01-happy-playful` |
| **Catch the Fruit** (Phal Pakdo)<br>`games/catch-the-fruit/` | Hand-eye coordination, fruit names | 3-7 | Move the basket and catch falling fruits. | `bgm/01-happy-playful` |
| **Whack-a-Mole** (Mole ko Pakdo)<br>`games/whack-a-mole/` | Reaction and counting hits | 4-8 | Tap the mole when it pops up! | `bgm/03-funny-cartoon` |
| **Monkey Maze** (Bandar ka Rasta)<br>`games/maze-monkey-banana/` | Problem solving, directions | 5-8 | Help the monkey reach the banana through the maze. | `bgm/04-adventure-story` |
| **Simon Colours** (Rang Yaad Rakho)<br>`games/simon-colours/` | Memory sequence, colours | 5-8 | Watch the colours flash, then repeat the order. | `bgm/06-intro-outro-celebration` |
| **Fruit Splash** (Phal Phodo)<br>`games/fruit-slice-tap/` | Reaction, fruit names | 4-8 | Tap fruits in the air to splash them! | `bgm/03-funny-cartoon` |

## Har game ke video title ideas + render command

### ABC Balloon Pop — ABC Gubbara Phodo (`abc-balloon-pop`)
- Seekh: English alphabet letters | Age: 3-6 | Pop the balloon with the letter shown in the prompt.
- Render: `python3 tools/render_game.py abc-balloon-pop --seed 7 --bgm bgm/02-learning-abc-numbers/<koi-bgm>.mp3 --out work/abc-balloon-pop.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/abc-balloon-pop/thumbnail.png`
- Title ideas:
  - ABC Balloon Pop Game | Bacchon ke liye Alphabet Game
  - Pop the Letter! A B C D Learning Game for Kids
  - Gubbara Phodo ABC Seekho | Kids Learning Video

### Number Balloon Pop — Number Gubbara Phodo (`number-balloon-pop`)
- Seekh: Number sequence 1-20 | Age: 3-6 | Pop balloons in number order.
- Render: `python3 tools/render_game.py number-balloon-pop --seed 7 --bgm bgm/02-learning-abc-numbers/<koi-bgm>.mp3 --out work/number-balloon-pop.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/number-balloon-pop/thumbnail.png`
- Title ideas:
  - Number Balloon Pop 1 to 20 | Counting Game for Kids
  - Ginti Seekho Gubbare Phod Kar | 1-20 Numbers Game
  - Pop Numbers in Order | Kids Maths Game

### Counting Fruits — Phal Gino (`counting-fruits`)
- Seekh: Counting objects 2-10 | Age: 3-6 | Count the fruits and tap the right number.
- Render: `python3 tools/render_game.py counting-fruits --seed 7 --bgm bgm/02-learning-abc-numbers/<koi-bgm>.mp3 --out work/counting-fruits.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/counting-fruits/thumbnail.png`
- Title ideas:
  - Count the Fruits | Ginti Game for Kids
  - Kitne Phal Hain? Counting 1-10 for Children
  - Fruit Counting Game | Bacchon ki Ginti

### Alphabet Train — ABC Train (`alphabet-train`)
- Seekh: Alphabet order A-Z | Age: 4-7 | Choose the missing letter to complete the train.
- Render: `python3 tools/render_game.py alphabet-train --seed 7 --bgm bgm/02-learning-abc-numbers/<koi-bgm>.mp3 --out work/alphabet-train.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/alphabet-train/thumbnail.png`
- Title ideas:
  - Alphabet Train Game | Missing Letter A-Z
  - ABC Train Chali | Bacchon ke liye Alphabet Game
  - Find the Missing Letter | Kids Train Game

### Bubble Pop Colours — Rang-Birange Bulbule (`bubble-pop-colours`)
- Seekh: Colours | Age: 3-6 | Pop only the bubbles of the colour named.
- Render: `python3 tools/render_game.py bubble-pop-colours --seed 7 --bgm bgm/01-happy-playful/<koi-bgm>.mp3 --out work/bubble-pop-colours.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/bubble-pop-colours/thumbnail.png`
- Title ideas:
  - Bubble Pop Colours Game | Rang Seekho Bacchon
  - Pop Red Bubbles Only! Colour Game for Kids
  - Rang Birange Bulbule Phodo | Kids Colour Video

### Colour Match — Rang Milao (`colour-match`)
- Seekh: Colour names English+Hindi | Age: 3-6 | Tap the ball whose colour matches the prompt.
- Render: `python3 tools/render_game.py colour-match --seed 7 --bgm bgm/01-happy-playful/<koi-bgm>.mp3 --out work/colour-match.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/colour-match/thumbnail.png`
- Title ideas:
  - Colour Match Game | Laal Neela Hara Peela
  - Rang Milao Game Bacchon ke liye
  - Learn Colours with Fun Game | Kids Video

### Shape Sorter — Aakar Milao (`shape-sorter`)
- Seekh: Shapes: circle square triangle star heart | Age: 3-6 | Tap the hole that matches the shape shown.
- Render: `python3 tools/render_game.py shape-sorter --seed 7 --bgm bgm/02-learning-abc-numbers/<koi-bgm>.mp3 --out work/shape-sorter.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/shape-sorter/thumbnail.png`
- Title ideas:
  - Shape Sorter Game | Circle Square Triangle Star
  - Aakar Milao | Shapes Game for Kids
  - Learn Shapes Playing Game | Bacchon ka Video

### Pattern Complete — Pattern Poora Karo (`pattern-complete`)
- Seekh: Patterns and logic | Age: 5-8 | Choose what comes next in the pattern.
- Render: `python3 tools/render_game.py pattern-complete --seed 7 --bgm bgm/02-learning-abc-numbers/<koi-bgm>.mp3 --out work/pattern-complete.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/pattern-complete/thumbnail.png`
- Title ideas:
  - Pattern Complete Game | What Comes Next?
  - Pattern Poora Karo | Smart Kids Logic Game
  - ABAB Pattern Game for Children

### Animal Quiz — Janwar Pehchano (`animal-quiz`)
- Seekh: Animal names English+Hindi | Age: 3-7 | Look at the animal and tap its name.
- Render: `python3 tools/render_game.py animal-quiz --seed 7 --bgm bgm/03-funny-cartoon/<koi-bgm>.mp3 --out work/animal-quiz.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/animal-quiz/thumbnail.png`
- Title ideas:
  - Animal Quiz | Janwar Pehchano Bacchon
  - Guess the Animal Game | Dog Cat Cow Duck
  - Janwaron ke Naam Seekho | Kids Quiz Video

### Shadow Match — Parchhai Milao (`shadow-match`)
- Seekh: Visual matching | Age: 4-7 | Whose shadow is this? Tap the matching picture.
- Render: `python3 tools/render_game.py shadow-match --seed 7 --bgm bgm/04-adventure-story/<koi-bgm>.mp3 --out work/shadow-match.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/shadow-match/thumbnail.png`
- Title ideas:
  - Shadow Match Game | Parchhai Kiski Hai?
  - Guess the Shadow | Kids Matching Game
  - Parchhai Milao Game Bacchon ke liye

### Memory Match Animals — Janwar Yaad Game (`memory-match-animals`)
- Seekh: Memory and matching | Age: 4-8 | Flip cards and find animal pairs.
- Render: `python3 tools/render_game.py memory-match-animals --seed 7 --bgm bgm/04-adventure-story/<koi-bgm>.mp3 --out work/memory-match-animals.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/memory-match-animals/thumbnail.png`
- Title ideas:
  - Memory Match Animals | Yaadash Game Bacchon
  - Find Animal Pairs | Memory Game for Kids
  - Janwar Jodi Milao | Kids Memory Video

### Feed the Animal — Janwar ko Khilao (`feed-the-animal`)
- Seekh: Animals and their food | Age: 3-6 | Give the animal the food it is asking for.
- Render: `python3 tools/render_game.py feed-the-animal --seed 7 --bgm bgm/03-funny-cartoon/<koi-bgm>.mp3 --out work/feed-the-animal.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/feed-the-animal/thumbnail.png`
- Title ideas:
  - Feed the Animal Game | Bandar ko Kela Do
  - Janwar ko Khilao | Cute Kids Game
  - Monkey Banana Rabbit Carrot | Animal Food Game

### Odd One Out — Alag Wala Dhundho (`odd-one-out`)
- Seekh: Observation and categories | Age: 4-7 | Tap the one picture that is different.
- Render: `python3 tools/render_game.py odd-one-out --seed 7 --bgm bgm/02-learning-abc-numbers/<koi-bgm>.mp3 --out work/odd-one-out.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/odd-one-out/thumbnail.png`
- Title ideas:
  - Odd One Out Game | Alag Wala Kaun Sa Hai?
  - Spot the Different One | Kids Brain Game
  - Dhundho Alag Tasveer | Bacchon ka Game

### Big or Small — Bada ya Chhota (`big-small-sort`)
- Seekh: Size comparison | Age: 3-6 | Is it big or small? Tap the right basket.
- Render: `python3 tools/render_game.py big-small-sort --seed 7 --bgm bgm/02-learning-abc-numbers/<koi-bgm>.mp3 --out work/big-small-sort.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/big-small-sort/thumbnail.png`
- Title ideas:
  - Big or Small Game | Bada ya Chhota
  - Size Seekho Bacchon | Big Small Sorting Game
  - Bada Chhota Pehchano | Kids Learning Video

### Vehicle Quiz — Gaadi Pehchano (`vehicle-quiz`)
- Seekh: Vehicles and where they go | Age: 3-7 | Answer vehicle questions: name, flies, water, siren.
- Render: `python3 tools/render_game.py vehicle-quiz --seed 7 --bgm bgm/01-happy-playful/<koi-bgm>.mp3 --out work/vehicle-quiz.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/vehicle-quiz/thumbnail.png`
- Title ideas:
  - Vehicle Quiz | Gaadi Pehchano Bacchon
  - Car Bus Cycle Jahaz | Vehicles Game for Kids
  - Kaun Si Gaadi Udti Hai? Kids Quiz

### Spot the Difference — Farak Dhundho (`spot-the-difference`)
- Seekh: Observation | Age: 5-8 | Two pictures, one difference. Tap it!
- Render: `python3 tools/render_game.py spot-the-difference --seed 7 --bgm bgm/04-adventure-story/<koi-bgm>.mp3 --out work/spot-the-difference.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/spot-the-difference/thumbnail.png`
- Title ideas:
  - Spot the Difference | Farak Dhundho Bacchon
  - Picture me Kya Alag Hai? Kids Brain Game
  - Find the Difference Game for Children

### Memory Match Fruits — Phal Yaad Game (`memory-match-fruits`)
- Seekh: Memory and fruit names | Age: 4-8 | Flip cards and find fruit pairs.
- Render: `python3 tools/render_game.py memory-match-fruits --seed 7 --bgm bgm/01-happy-playful/<koi-bgm>.mp3 --out work/memory-match-fruits.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/memory-match-fruits/thumbnail.png`
- Title ideas:
  - Memory Match Fruits | Phal Jodi Milao
  - Find Fruit Pairs | Memory Game for Kids
  - Seb Kela Aam Yaad Game | Bacchon ka Video

### Catch the Fruit — Phal Pakdo (`catch-the-fruit`)
- Seekh: Hand-eye coordination, fruit names | Age: 3-7 | Move the basket and catch falling fruits.
- Render: `python3 tools/render_game.py catch-the-fruit --seed 7 --bgm bgm/01-happy-playful/<koi-bgm>.mp3 --out work/catch-the-fruit.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/catch-the-fruit/thumbnail.png`
- Title ideas:
  - Catch the Fruit Game | Phal Pakdo Bacchon
  - Tokri me Phal Girao | Kids Catching Game
  - Falling Fruits Catch Game for Children

### Whack-a-Mole — Mole ko Pakdo (`whack-a-mole`)
- Seekh: Reaction and counting hits | Age: 4-8 | Tap the mole when it pops up!
- Render: `python3 tools/render_game.py whack-a-mole --seed 7 --bgm bgm/03-funny-cartoon/<koi-bgm>.mp3 --out work/whack-a-mole.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/whack-a-mole/thumbnail.png`
- Title ideas:
  - Whack-a-Mole Game | Mole Pakdo Bacchon
  - Funny Mole Game for Kids | Tap Tap Tap
  - Mole Bahar Aaya Pakdo | Kids Funny Video

### Monkey Maze — Bandar ka Rasta (`maze-monkey-banana`)
- Seekh: Problem solving, directions | Age: 5-8 | Help the monkey reach the banana through the maze.
- Render: `python3 tools/render_game.py maze-monkey-banana --seed 7 --bgm bgm/04-adventure-story/<koi-bgm>.mp3 --out work/maze-monkey-banana.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/maze-monkey-banana/thumbnail.png`
- Title ideas:
  - Monkey Maze Game | Bandar ko Kela Dilao
  - Bhulbhulaiya me Rasta Dhundho | Kids Maze
  - Help Monkey Find Banana | Maze Game

### Simon Colours — Rang Yaad Rakho (`simon-colours`)
- Seekh: Memory sequence, colours | Age: 5-8 | Watch the colours flash, then repeat the order.
- Render: `python3 tools/render_game.py simon-colours --seed 7 --bgm bgm/06-intro-outro-celebration/<koi-bgm>.mp3 --out work/simon-colours.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/simon-colours/thumbnail.png`
- Title ideas:
  - Simon Colours Game | Rang Yaad Rakho
  - Repeat the Colour Pattern | Memory Game Kids
  - Dimaag wala Rang Game Bacchon ke liye

### Fruit Splash — Phal Phodo (`fruit-slice-tap`)
- Seekh: Reaction, fruit names | Age: 4-8 | Tap fruits in the air to splash them!
- Render: `python3 tools/render_game.py fruit-slice-tap --seed 7 --bgm bgm/03-funny-cartoon/<koi-bgm>.mp3 --out work/fruit-slice-tap.mp4`
- Seed badlo = nayi video (alag sawal/order). Thumbnail: `games/fruit-slice-tap/thumbnail.png`
- Title ideas:
  - Fruit Splash Game | Phal Phodo Bacchon
  - Tap the Flying Fruits | Kids Reaction Game
  - Hawa me Phal Phodo | Funny Fruit Game

## Credit yaad rakho
Game code original hai, lekin andar Twemoji icons (CC BY 4.0) aur BGM
(Kevin MacLeod, CC BY 4.0) use hote hain — video description me credit
lazmi hai, ready lines `ATTRIBUTIONS.md` me hain.

## Deep polish + 5 naye games + 100 levels (2026-12-29)

Attraction polish sab games me: opening hook (mascot jump-in + title bounce
+ sparkle, ~1.5s), idle life (theme particles, mascot bob/blink), juice
(correct burst + star counter tak + mascot cheer, galat par funny wobble,
combo x3+ popup, ghost-hand coaching pulse), progress candy tube, bada
finish celebration. 3D renders trim hue (frame fill 30% -> 86%) taaki
cheezein badi dikhein. Research: docs/GAME-DESIGN-RULES.md section 8.

Naye games (kul 59): peekaboo-darwaza (knock + awaaz hint + reveal),
akshar-tracing (dotted path + sparkle trail), mausam-kapde (mausam ke
hisaab se kapde), baja-bajao (dhun copy karo), traffic-light-road
(RUKO/TAIYAAR/CHALO crossing). Ye proven kids formats hain — peekaboo
anticipation, tracing, dress-up, musical instruments, traffic safety.

### 100 levels per game
`?level=1..100` — level CONTENT badalta hai (seeded item set/order/count),
tier 1-34 easy, 35-67 medium, 68-100 hard. `games/levels.json` me
59 x 100 = 5,900 entries (Hindi+English title, content summary, theme,
lang, seed). Dal-chawal: 16 anaaj ke 120 pairs easy->similar order me,
level 1 Rajma-Matar, 50 Makka-Moongphali, 100 Moong Dal-Gehun, daane
18->24. Maths: 100 levels x 16 themes x 3 lang = 4,800 combos per game
(seed/palette alag se). Sach: ye parametric content variation hai, 4,800
haath se design kiye levels nahi. Render: `python3 tools/render_game.py
<game> --level 50` ya preset `python3 tools/render_game.py --preset <game>:7`.

## Bug-audit regression check (2026-12-30) — push se pehle lazmi

Har game change ke baad ye chalao; fail ho to push mat karo:

```bash
python3 tools/check_games.py --static   # hand/body icon + emoji scan
python3 tools/check_games.py            # saare 59 autoplay + SVG hero + broken image + console error
python3 tools/check_games.py shape-sorter --level 100 --seed 42
```

Ye pakadta hai: cartoon SVG hero (3D render/sprite hona chahiye),
hand/finger/body icon, emoji, tooti asset path, console error, autoplay
full score par finish na hona. Poora audit: `docs/GAME-BUG-AUDIT.md`.
