# Game Bug Audit — 2026-12-30 (59 games, ek-ek check)

Method: har game ke multi-frame screenshots (hook/mid/action/finish,
level 1/50/100 + theme/lang spot checks), autoplay full score, manual
drag/scrub controls, console errors, broken images, SVG/emoji/hand scan.
Regression guard: `python3 tools/check_games.py` (static + runtime).

## Shape-sorter "hand / middle finger" — root cause

19 frames (t=0.5–40, level 1/50/100, seeds, themes, thumbnail) me koi
literal hand/finger SVG, emoji ya hand element NAHI mila. Bot cursor
pink ring + white dot hai, haath nahi. Sabse plausible wajah: right-edge
prop cluster — potted-plant ke do lambe nukeele teal patte + lamp ka
safed hissa + panda ke kaale pair, chhote size par utha hua finger/hand
silhouette jaisa padta tha. Fix: plant/lamp/circle-square character props
hata diye, books + phool rakhe, panda frame ke andar. Button-aakar game
ke scissors (finger loops) + dress SVG props bhi hata diye. Ab kisi game
me hand/finger/body icon nahi hai — check script static scan se rokta hai.

## Shared engine fixes (sab games par asar)

- Progress candy tube bottom labels/buttons ke upar chadhta tha →
  tube ab HUD ke neeche top par hai; trays (opts/bins) bottom:42px.
- "Drag karo!/Ragdo!" hint chip Hindi label dhakta tha → chip card ke
  upar (top:-20px).
- Hook me mascot na ho to finish object (treasure chest/cake/lion) hero
  ke upar aata tha → ab hamesha animal mascot.
- Rang-milao ke option colour blobs blank the (glyph:'' falsy) →
  mini.js condition fix, blobs dikhte hain.
- Resolver aliases: soccer-ball/sun/sunflower/bird/hamster/honey/gift/
  maple-leaf/peanuts/rain-cloud/snowman/wave/bell ab render/sprite par
  jaate hain, Twemoji SVG par nahi.
- CSS syntax errors (stray `}` / stray quote) memory/odd/spot/pattern
  me fix.
- render_game.py Chromium profile /tmp me leak karta tha (512MB bhar
  gaya) → close() me profile delete.

## SVG heroes hataye (runtime check se verify)

baja-bajao (accordion/trumpet/saxophone/guitar/piano/banjo/notes →
drum/violin/radio/music-player renders + phool), barf top-hat → bucket,
beej peanuts → corn + kali/phool alag (yellow-flower/sunflower),
big-small/odd/spot rainbow/star/snowflake/hibiscus → moon/sunflower/
snow-pine/red-flower, button scissors/dress → books/lamp, doctor tooth
→ original glossy tooth illustration + germs ke cartoon face hataye,
akshar Nose → Night/moon, kamra t-shirt/jeans/cap/teddy/guitar/backpack
→ tools/toys renders, kachra package-box → newspaper, mausam cartoon
kid → boy sprite, traffic cartoon kid → boy sprite, titli caterpillar →
original segmented illustration, vehicle auto-rickshaw (asset nahi) →
truck/van, whack hamster → mouse render, rocket ringed-planet → rocket.

Exceptions (original shaded illustrations, koi Twemoji nahi): kapde-rang
ke garments (rang hi seekh hai, realistic asset nahi), mausam ke kapde
art, JCB excavator scene (driver face/arm hataya), dal-chawal grains/
sticks, doctor tooth, titli illi. Body-parts/family game games me hai
hi nahi; cards me body/family ab bhi Twemoji hai (asset nahi mila).

## Per-game audit table

| Game | Bug mila | Fix | Verified |
|---|---|---|---|
| abc-balloon-pop | balloon overlap, letter chhupta | spacing/hook check | check_games |
| akshar-tracing | nose SVG, bot pehle dots skip, slow | Night/moon, lastTrace seed, tez bot | 3/3 |
| alphabet-train | sign/clock overlap | prop positions | check_games |
| animal-quiz | "a Owl", stones cut | grammar an/a, opts upar | check_games |
| baja-bajao | 6 SVG instruments + notes | realistic instruments | 7/7 |
| ball-pit-rang-dhoondo | sponge cheese jaisa, title spelling | visual check | check_games |
| barf-ka-aadmi | labels cut, top-hat SVG, ghost assembled | tray upar, bucket hat | 6/6 |
| bazaar-shopping | transition card off-screen | frame check | check_games |
| beej-se-phool | kali=phool same, peanut seed | alag phool, corn seed | 5/5 |
| big-small-sort | rainbow SVG, mascot crop | moon render | 10/10 |
| bubble-pop-colours | flat fish, pale prompt | visual check | check_games |
| button-aakar-sorting | scissors/dress SVG, cat button par, labels cut | books/lamp, bins upar | 8/8 |
| cake-sajao | cards cut, bade toppings | tray upar (shared) | check_games |
| car-wash | hook chest car par, mud halka | hook mascot fix | check_games |
| catch-the-fruit | basket overflow | frame check | 10/10 |
| colour-match | Roman Hindi labels | Devanagari labels | check_games |
| counting-fruits | crate bada board, badge overlap | frame check | 4/4 |
| dal-chawal-alag-karo | hook cake thali par | hook mascot fix | check_games |
| doctor-daant-saaf | tooth SVG, germ face, hook lion | glossy tooth, face hataya | 6/6 |
| domino-girao | 6th domino chhupa, har domino 3 dots, Roman labels | grid upar, dots hataye, Devanagari | 6/6 |
| doobega-tairega | labels cut, tank tedha frame, maple SVG | opts upar, leaf render | 4/4 |
| feed-the-animal | mouth fixed centre (duck ke pairon par) | per-animal mouth positions | check_games |
| fruit-slice-tap | sun face overlap | frame check | 15/15 |
| ice-cream-banao | cards cut, ghost blob | tray upar (shared) | check_games |
| janwar-nahlao | dog tub se kata | dog chhota, tub neeche | check_games |
| jcb-khudai-khazana | swing me body gayab (scale 0), driver face | min scale 0.28, face hataya | check_games |
| juice-banao | glass 0/6 par bhara, labels cut | ghost fill fix, opts upar | 6/6 |
| kachra-alag-karo | package SVG, labels cut, duplicate props | newspaper, Devanagari bins | 8/8 |
| kamra-saaf-karo | 6 SVG kapde/khilone | tools/toys renders | 9/9 |
| kapde-rang-sorting | Hindi labels chhupe | hint chip upar (shared) | 8/8 |
| kila-banao | labels off-screen, fence cards par | props chhote/kinare | check_games |
| kile-ka-khazana | gift SVG, grey coin, chip labels par | chest render, chip upar | check_games |
| machli-pakdo | frame audit | — | check_games |
| marble-run | labels cut, bell SVG | tray upar, drum alias | check_games |
| mausam-kapde | cartoon kid face/body, double sun | boy sprite | 4/4 |
| maze-monkey-banana | monkey chhota, label sun par | frame check | check_games |
| memory-match-animals | CSS stray }, shelf micro-labels | CSS fix | check_games |
| memory-match-fruits | CSS stray } | CSS fix | check_games |
| moti-rang-sorting | labels dhake, spelling | chip/tray shared fix | check_games |
| number-balloon-pop | balloon overlap | frame check | check_games |
| odd-one-out | nature SVG pool, CSS stray } | renders, CSS fix | 6/6 |
| pattern-complete | fruit crop 132%, stray quote | 100%, CSS fix | check_games |
| peekaboo-darwaza | hint clue dhakta, "Batkh" | frame check | check_games |
| pizza-banao | HUD overlap, labels cut | tray upar (shared) | check_games |
| rang-milao | option blobs BLANK (blank cards) | mini.js glyph fix | 4/4 |
| ret-ka-kila | labels cut, bade props | tray upar (shared) | check_games |
| rocket-grah | ringed-planet SVG, Roman planet labels, sun slots par | rocket render, Devanagari, sun kinare | 6/6 |
| sabzi-phal-bazaar-sorting | chip Hindi label dhakta | chip upar (shared) | check_games |
| shadow-match | drag misalign frame | frame check | check_games |
| shape-sorter | plant/lamp/panda finger jaisa cluster | props hataye, panda andar | 8/8 |
| sikke-ginti-sorting | chip naam dhakta, mascot crop | chip upar (shared) | check_games |
| simon-colours | robot crop/grey | frame check | check_games |
| spot-the-difference | SVG pool, CSS stray }, magnifier label par | renders, CSS fix | 5/5 |
| surprise-anda-kholo | har ande par duplicate chip | chip upar (shared) | check_games |
| titli-life-cycle | caterpillar SVG, cards cut | original illi, tray upar | 4/4 |
| tower-blocks | cards/labels cut | tray upar (shared) | check_games |
| traffic-light-road | cartoon kid, bot finish nahi | boy sprite | 3/3 |
| vehicle-quiz | auto-rickshaw asset nahi, bell/wave SVG, hook lion | truck/van, drum/cloud, hook fix | 6/6 |
| whack-a-mole | hamster SVG | mouse render | 12/12 |

## Honest gaps

- Kuch games ke chhote visual issues (mascot crop, prop float, busy
  theme background, lang switch har label nahi badalta) frame audit me
  note hue; sabse bade (blank options, chhupa domino, kate labels,
  SVG heroes, hook object) fix hue, baaki chhote polish baaki hain.
- Memory/maze level 100 par content scaling halka hai.
- Cards (games nahi) me body-parts/family ab bhi Twemoji hai.
