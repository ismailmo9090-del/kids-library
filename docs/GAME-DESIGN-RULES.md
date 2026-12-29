# Kids Game Design Rules — pehle seekho, phir banao

> **Why this file exists:** Owner verdict on the current games was blunt — UI/UX
> "bilkul achha nahi, clean nahi, bahut ghatiya". The order was: first LEARN
> how good kids games are made, then rebuild. This document is that learning,
> turned into enforceable specs. Every agent building or reviewing a game in
> this repo must follow it. If a screenshot breaks a rule here, the game is
> not done — fix the game, not the rule.
>
> Scope: ages **3–7** (pre-readers to early readers), browser games rendered
> both live and as deterministic video via headless Chromium `step()`.
> Language of this doc: professional English with Hinglish asides, so any
> agent (or human) can apply it without guessing.

---

## 1. Golden rules (numbered — each with WHY + concrete spec)

### Rule 1 — One screen, one goal, one obvious next action
**WHY:** Young kids have short attention and no mental model of menus.
Multiple competing goals = confusion = random tapping.
**SPEC:** Each screen has exactly **1 primary goal**. Limit visible choices to
**3–5 per screen**; Toca Boca's clean feel comes from minimal options and
shallow navigation [Ungrammary]. If you cannot say the goal in one short
sentence ("Tap the red apple"), the screen is doing too much — split it.

### Rule 2 — Tap targets are HUGE, and spaced far apart
**WHY:** Ages 3–5 have gross-motor control only; they press with the full
finger pad, often at an angle, sometimes with multiple fingers [Gapsy].
**SPEC:**
- Ages 3–5: minimum **2 cm × 2 cm** touch target — NN/g recommends this,
  4× the adult 1 cm target [NN/g]. In CSS terms at typical densities that is
  roughly **75×75 px minimum** [Smashing], better **90–120 px** for the main
  action in a 1280×720 scene.
- Ages 6–8: **50–60 pt** minimum; ages 3–5: **60–80 pt** [Gapsy].
- Gap between two tappable things: **at least 24 px** in-scene (research
  floors are 8–12 px for older kids [MyLilStartup]; for 3–5 go wider —
  accidental neighbour taps are the #1 frustration).
- Invisible hit area may be **10–20% larger** than the visible art.
  Accept slightly out-of-bounds touches as hits [TIDRC].
- Keep tappables **away from screen edges** (kids grip edges; edge touches
  are usually accidental) and avoid relying on bottom-edge buttons [Smashing].

### Rule 3 — No reading required to play (pre-reader first)
**WHY:** For ages 3–5 text is visual noise, not instruction [Gapsy].
**SPEC:** Instructions = **voice + animation + icon**, never a paragraph.
Show a ghost-hand / pulsing target demonstrating the gesture. Any text that
exists is a bonus label of **1–3 words**, large (see type scale §2). If the
sound is off and the child cannot read, the game must still be playable by
looking at it.

### Rule 4 — Every tap answers within ~100 ms, in sight AND sound
**WHY:** Children expect feedback on *every* action [Smashing]; cause and
effect must be immediate and obvious for preschoolers [Gapsy].
**SPEC:** Any tap — even on a non-interactive object — produces a visible
reaction (wiggle/pop/sparkle) **and** a short sound, starting within
**100 ms** [Projects House]. Dead taps feel broken. Bigger event = bigger
feedback (see juice timings §2.5).

### Rule 5 — No punishment, no fail state, no timer pressure
**WHY:** Top calm apps (Pok Pok, Sago Mini) use zero timers, zero scores,
zero punitive fail states; mistakes reveal new play instead [EdTech Award;
Peabody]. Punishment teaches kids to stop exploring.
**SPEC:** Wrong answer = gentle wiggle + encouraging sound + try again.
Never: red X buzzer, lives, countdown, "game over", score loss. Progress is
shown as filled stars/objects collected, not as a symbolic progress bar for
under-5s [TIDRC].

### Rule 6 — Colour discipline: max 3 hero colours per screen (+ neutrals)
**WHY:** "Avoid interface designs with lots of different colors or shades"
for ages 2–7 [TIDRC]. Rainbow-everything is exactly what makes a screen look
"ghatiya"/cheap. Strong kids brands use a **restricted palette confidently**:
calm base + 1–2 saturated accents [Squareko].
**SPEC:** Per screen: **1 background colour family (60%) + 1 secondary (30%)
+ 1 accent (10%)** — the 60-30-10 rule [Belmans4Kids] — plus white/ink for
text and outlines. The accent colour is reserved for the tappable/goal
element so colour itself teaches "tap this". Never put full-saturation red +
yellow + blue together at equal weight. Pair colour meaning with an icon or
shape (colour-blind safety) [Children's Playful tokens].

### Rule 7 — Chunky, rounded, toy-like shapes; one consistent outline/shadow language
**WHY:** Rounded geometry reads as safe and graspable; consistent visual
language is what audits praise in Toca Boca / Khan Academy Kids [Medium
audit]. Mixed styles (one flat icon, one glossy 3D render, one emoji, one
photo) instantly look amateur.
**SPEC:** Corner radius **20–32 px** on cards/buttons [Children's Playful].
One art style per game: same outline weight (or none), same shadow
direction, same saturation level across ALL sprites. If an asset doesn't
match the style, recolour/re-render it or don't use it.

### Rule 8 — Whitespace is a feature, not empty failure
**WHY:** Negative space gives eyes rest and makes content stand out;
hierarchy + alignment + whitespace = professional feel [Belmans4Kids;
Tazi]. Clutter is the main visual complaint against weak kids apps.
**SPEC:** At least **35–45% of the frame is calm background** (sky, wall,
floor, soft gradient) with nothing tappable in it. Elements align to a grid
(§2.1). If everything is big and bright, nothing is the hero.

### Rule 9 — One hero, clearly biggest (visual hierarchy)
**WHY:** The eye must know where to look first; most important = biggest
[Belmans4Kids].
**SPEC:** The hero (character / goal object) occupies **25–45% of frame
height** and is at least **1.5× larger** than any secondary object. HUD
(score, buttons, title) stays in a thin band — **≤12% of frame height**
total. Background is lower contrast / lighter saturation than foreground
(see §3).

### Rule 10 — A character is present and reacts
**WHY:** Memorable, inviting characters are a hallmark of Khan Academy Kids
[Medium audit]; Sago Mini characters show feelings so actions have visible
consequences [Art-first studios]. A faceless grid of objects feels like a
worksheet.
**SPEC:** One mascot/character per game, on screen most of the time, with at
minimum: idle animation (breathing/blink), happy reaction, encouraging
reaction. Character looks at / points toward the goal (gaze cueing).

### Rule 11 — Consistent affordances: tappable things always look tappable
**WHY:** Kids learn by pattern, not by reading labels. Visually differentiate
clickable elements from the rest of the screen [TIDRC]; same colours/shapes
for similar actions builds familiarity [Ungrammary].
**SPEC:** Across all games in this repo: primary button = same shape, same
"pressable" look (thick bottom edge / soft shadow that compresses on press).
Decorative background objects never use the accent colour or button shape.
Home/back button always in the same corner, same icon.

### Rule 12 — Motion is eased, bouncy, and short — never linear, never slow
**WHY:** Constant-speed motion looks mechanical; easeOutBack popups and
easeOutCubic slides feel alive [PlayKovo]. Juice must be tied to an event
and short — particles live under a second [KidsCode].
**SPEC:** Use the timing table in §2.5. No animation blocks input for more
than **600 ms** (celebration max ~1.5 s, skippable by tap). No slow zooms,
no long fades. Idle motion is subtle (2–4 px bob), not distracting.

### Rule 13 — Sound is half the game feel
**WHY:** Feedback through sight + sound + motion; sound is often half the
feel [Santoshi]. Every action gets a sound, even menu clicks [PlayKovo].
**SPEC:** Tap = soft pop; correct = happy chime/arpeggio; wrong = gentle
low "boing"/wiggle sound (never a harsh buzzer); win = 1–2 s jingle +
confetti. Background music low under voice, ducked during instruction.
Volume-normalise all SFX so nothing jumps out painfully loud.

### Rule 14 — Sessions are bite-size; celebration is earned and visible
**WHY:** Khan Academy Kids lessons of 3–5 minutes raised completion
[Ungrammary]; Duolingo ABC uses ~5-minute sessions [Peabody].
**SPEC:** One game round = **30–90 seconds** of play, then a celebration
moment (confetti, stars, character dance, jingle), then an obvious
"play again / next" big button. Celebration is the reward — not points
text a 4-year-old can't read.

### Rule 15 — Forgiving input: accept sloppy gestures
**WHY:** Kids have difficulty with finger continuity while dragging; accept
partial gesture completion, long taps (up to seconds), and target offsets
[TIDRC].
**SPEC:** Drag = also works as tap-tap (tap object, tap destination).
No double-tap, long-press, pinch, or two-finger gestures as required input.
Dragged object sticks to finger with a generous snap radius (**≥40 px**)
to its target.

### Rule 16 — Design for a 2-year age band, not "kids" in general
**WHY:** Focus on a two-year age range, max [Smashing]; a 4-year-old and a
10-year-old need different targets, text, and challenge.
**SPEC:** Every game declares its band (3–5 or 5–7) in its config/README.
3–5: no text dependence, 3 choices max, targets ≥90 px. 5–7: short labels
OK, up to 5 choices, targets ≥64 px.

### Rule 17 — Calm beats carnival (stimulation budget)
**WHY:** High-stimulation apps borrow casino patterns — constant rewards,
frantic motion [Little Wheels]. Calm apps (Sago Mini, Pok Pok, Khan Kids)
win parent trust and look more polished.
**SPEC:** One thing animates strongly at a time. No flashing, no strobe,
no screen shake for kids except a tiny 2–3 px, 100 ms wobble on big
landings (or skip shake entirely — safer). Particles: **8–20 per burst**,
gone in <1 s, never covering the next goal [PlayKovo; KidsCode].

### Rule 18 — Thumbnail test: readable at 160×90
**WHY:** Our games become YouTube videos; parents/kids choose by thumbnail.
If the hero and goal aren't readable tiny, the composition is cluttered.
**SPEC:** Screenshot shrunk to **160×90 px**: hero recognisable, goal object
recognisable, title (if any) ≤3 words readable. Fail = simplify scene.

---

## 2. Design system specs (the numbers agents must use)

Reference scene: **1280×720** (16:9). Scale proportionally for other sizes;
use relative units (%, vmin) in code, not hard-coded px, but check against
these numbers at 1280×720.

### 2.1 Spacing grid
- Base unit: **8 px**. All margins/padding/gaps are multiples of 8.
- Screen safe margin: **32 px** (48 px preferred) on all sides — nothing
  tappable inside the outer 24 px edge strip.
- Gap between tappables: **≥24 px** (3–5 band: ≥32 px).
- Card padding: **24–32 px**. Gap between cards in a row: **24 px**.

### 2.2 Type scale (at 1280×720)
Research floors: large text 18–19 px minimum for kids [Smashing]; ≥14 pt
for early readers [TIDRC; Ungrammary]; headings much larger. Our scene is
big, so we go well above floors:

| Role | Size | Weight | Notes |
|---|---|---|---|
| Game title | 56–72 px | 700–800 | ≤3 words, sentence case |
| Instruction label | 36–44 px | 700 | 1–3 words only, paired with icon/voice |
| Button label | 32–40 px | 700 | Verb or noun, one word preferred |
| Score / counter | 32–40 px | 700 | Numerals big; pair with star/object icons |
| Small caption (parent-facing only) | ≥20 px | 500 | Never needed to play |

- **One font family per game**, rounded sans with infant letterforms
  (single-story `a`/`g` where possible), generous letter spacing, no
  serifs, no decorative/cursive faces [Tazi]. Good OFL choices already in
  repo: **Baloo 2, Fredoka, Comic Neue** (check Hindi/Devanagari coverage
  separately — Hind for Devanagari).
- Never ALL-CAPS for instructions (hurts early-reader recognition) [Tazi].
- Text contrast ≥ **4.5:1** against its background; dark ink (e.g. deep
  navy `#2B2D42`) on light fills, white only on saturated dark fills
  [Children's Playful tokens]. Bright yellow/green/red are fill colours,
  never text colours on white.

### 2.3 Palette rule
- Per screen: **3 hero colours max** (60-30-10) + white + ink. (§1 Rule 6)
- Per game: define a palette of **5–6 colours total** in one config object;
  every sprite/UI element draws from it. No ad-hoc hex values in game code.
- Background: soft/desaturated version of the secondary colour (pastel sky,
  warm cream `#FFF9EC`-style base works well [Children's Playful]).
- Accent = tappable/goal only. Success green and reward yellow are
  reserved meanings — don't use them decoratively elsewhere.
- Saturation discipline: foreground saturated, background 30–50% less
  saturated and lighter, so heroes pop without outlines everywhere.

### 2.4 Shadow / depth
- One light direction for the whole game (top-left), one shadow style.
- Cards/buttons: soft shadow `0 6px 0 rgba(0,0,0,.15)` (chunky "toy" edge)
  **or** `0 8px 24px rgba(0,0,0,.12)` (soft float) — pick one per game.
- Pressed state: translateY(+4 px) + shadow shrinks — button physically
  compresses. This is the affordance kids learn.
- Ground shadow under characters/objects: soft ellipse, 20–30% opacity —
  grounds them in the scene; floating-without-shadow = cheap look.
- No neon glows, no heavy gradients on every element, no drop shadows on
  text except a subtle one for title-over-scene legibility.

### 2.5 Button / card anatomy
- Primary button: min **200×80 px** (or circle Ø ≥96 px for icon-only),
  radius **24–32 px**, icon + ≤2-word label, chunky bottom edge (6 px
  darker shade of fill).
- Choice cards: min **180×180 px**, radius 28 px, one big image (≥60% of
  card), label strip at bottom if needed. Selected state: scale 1.05 +
  accent ring 6 px. Correct: green ring + star burst. Wrong: wiggle only.
- Icon-only buttons (home, sound, replay): Ø **72–88 px** circles, same
  corner every game (home top-left, sound top-right), icon ≥40 px.
- Disabled/locked states: avoid entirely for 3–5; for 5–7 use desaturated
  + lock icon, never grey-text-only.

### 2.6 Animation timings table

| Event | Duration | Easing | Spec |
|---|---|---|---|
| Tap press (button/object) | 80–120 ms down, 150–250 ms release | easeOut / easeOutBack | Scale to 0.94–0.96, spring back |
| Object pop-in (appear) | 250–400 ms | easeOutBack (overshoot ~1.1) | Scale 0.6→1.05→1.0, fade in first 100 ms |
| Slide/enter screen element | 300–450 ms | easeOutCubic | Stagger siblings by 40–60 ms |
| Exit element | 200–300 ms | easeInCubic | Faster out than in |
| Correct answer feedback | 400–700 ms | easeOutBack | Scale pulse 1.15, star/sparkle burst 8–16 particles |
| Wrong answer feedback | 350–500 ms | easeInOut (wiggle ±6°, 2 cycles) | No colour punishment, gentle sound |
| Squash on landing | 200–300 ms | spring back | scaleX 1.2 / scaleY 0.8 → 1.0 [PlayKovo] |
| Stretch on jump/take-off | 150–250 ms | easeOut | scaleX 0.85 / scaleY 1.2 |
| Anticipation (before jump/throw) | 100–180 ms | easeIn | Small crouch opposite direction first |
| Idle bob/breathe | 1.6–2.4 s loop | sine in-out | ±3 px, subtle; blink every 2.5–4 s |
| Particle burst life | 400–900 ms | easeOut, gravity light | <1 s always [KidsCode] |
| Confetti celebration | 1.2–2.0 s | gravity + flutter | Skippable by tap; input not blocked after 600 ms |
| Scene transition | 350–500 ms | easeInOutCubic | One style per game (slide or circle wipe) |
| Hint pulse (after idle) | starts after 3–5 s idle [TIDRC] | sine | Goal gently pulses / ghost hand shows gesture |

Easing cheat-sheet: popups `easeOutBack`, slides `easeOutCubic`, exits
`easeInCubic` [PlayKovo]. Linear easing only for continuous loops
(conveyor, water) — never for UI.

---

## 3. Scene composition rules

1. **Hero size:** main character/goal = **25–45% of frame height**
   (180–320 px tall at 720p). Secondary objects ≤60% of hero height.
2. **HUD budget:** title + score + corner buttons together ≤**12% of frame
   height** (≈86 px band) and ≤10% of frame area. No side panels eating
   play space. If HUD needs more, the game is over-designed.
3. **Whitespace:** 35–45% calm background. Play objects live in the centre
   70% of the frame; margins stay breathing room.
4. **Background vs foreground:** background = 2–3 large soft shapes
   (hills, clouds, wall) in desaturated tones, **no small detail, no
   tappable-looking objects**. Foreground = saturated, outlined/shadowed,
   clearly separate layer. A child must instantly see what is "in the game"
   vs "wallpaper". Visually complex backgrounds confuse interaction [TIDRC].
5. **Ground line:** one clear horizon/floor line; objects sit ON it with
   contact shadows. Floating objects only if the theme is sky/space/water.
6. **Reading direction:** goal flow left→right (drag source left, target
   right) matching early reading direction; character gaze points at goal.
7. **Choice layout:** 3 choices = one row, equal size, equal gaps. Never
   make the correct answer bigger/brighter by accident — equal visual
   weight, position randomised across rounds.
8. **One focal point per moment:** during instruction, dim/quiet everything
   except the goal (slight scale-up or spotlight ring), then release.
9. **Safe zones:** nothing important in outer 5% of frame (video cropping,
   TV overscan, gripping fingers).

### What top apps actually do (patterns only — never copy assets/branding)
- **Khan Academy Kids:** calming visuals, intuitive navigation, memorable
  characters, strong scaffolding, 3–5 min lessons [Medium audit;
  Ungrammary]. Pattern: *calm base + character guide + tiny steps.*
- **Toca Boca:** muted-but-saturated consistent illustration, real-world
  scenes, minimal options, shallow navigation, zero text UI, everything
  draggable and reactive [Medium audit; Art-first studios]. Pattern:
  *the scene IS the interface; no chrome.*
- **Sago Mini:** open-ended pretend play, no scores/timers, characters with
  feelings, no reading needed [Peabody]. Pattern: *reactions, not results.*
- **Pok Pok:** Montessori wooden-toy look, non-verbal, zero timers/scores/
  reward loops, ultra-calm [Peabody; EdTech Award]. Pattern: *restraint is
  the polish — fewer, better objects.*
- **Lingokids:** bright friendly design, bite-size activities — but high
  stimulation / heavy reward loops [Little Wheels]. Pattern to take:
  *bite-size structure*; pattern to avoid: *casino pacing.*
- **Duolingo ABC:** ~5-min guided sessions, big tracing targets, friendly
  character, ad-free [Peabody]. Pattern: *one skill, one gesture, done.*
- **CBeebies games:** short games picked from a simple island/map hub
  [Peabody]. Pattern: *visual hub, one tap to play, no menus.*

Common thread: **minimal UI chrome, one scene, big hero, restricted
palette, character presence, instant reaction to everything.** That is the
quality bar. Our games looked "ghatiya" because of the opposite: clutter,
mixed styles, small targets, text instructions, dead taps, rainbow palette.

---

## 4. Quality checklist (reviewer pass/fail on a screenshot + 30 s play)

A game ships only if **every** box passes. Reviewer checks an actual
screenshot (not code) plus one recorded round.

**Composition & cleanliness**
- [ ] One goal obvious within 2 seconds of looking
- [ ] Hero 25–45% of frame height, clearly the biggest thing
- [ ] HUD ≤12% of frame height; no side panels
- [ ] ≥35% calm background; background has no tappable-looking clutter
- [ ] ≤3 hero colours + white/ink; accent only on goal/tappables
- [ ] One art style everywhere (outline, shadow, saturation match)
- [ ] Ground line + contact shadows; nothing floats accidentally
- [ ] Thumbnail test: hero + goal recognisable at 160×90

**Interaction**
- [ ] All targets ≥75 px (3–5 band ≥90 px), gaps ≥24 px, none at edges
- [ ] Choices per screen ≤5 (3–5 band ≤3)
- [ ] Playable with sound off and without reading
- [ ] Every tap (even on scenery) reacts visibly + audibly <100 ms
- [ ] Drag also works as tap-tap; snap radius generous
- [ ] No timer, lives, buzzer, red-X, or any punishment
- [ ] Idle 3–5 s triggers a gentle hint (pulse/ghost hand)

**Motion & sound**
- [ ] No linear-eased UI motion; popups use easeOutBack-type overshoot
- [ ] Press states compress (scale/shadow), correct = burst, wrong = wiggle
- [ ] Particles 8–20/burst, <1 s, never hide the next goal
- [ ] Character idles (bob/blink), reacts happy + encouraging
- [ ] Celebration moment exists, ≤2 s, skippable; round length 30–90 s
- [ ] SFX on every action, volume-normalised, music ducked under voice

**Type & text**
- [ ] One rounded font family; title ≤3 words; labels 1–3 words
- [ ] No text below 20 px; instruction text ≥36 px at 720p
- [ ] Contrast ≥4.5:1; no bright-yellow-on-white text; no ALL-CAPS instructions

**Technical (browser/video)**
- [ ] Deterministic: same seed + same `step()` calls = same frames
- [ ] No `Math.random()` / wall-clock time in game logic (seeded RNG only)
- [ ] Loads fast, no layout shift, fonts/assets preloaded before first frame
- [ ] Works at 1280×720 and scales cleanly (relative units)

---

## 5. Browser-game craft (how to build it right)

### Canvas vs DOM — pick per game type
- **DOM/CSS** for card/choice/tap games with few dozen elements: free
  hit-testing, CSS transitions, text layout, accessibility [HTML5 Games
  Studio]. Most of our sorting/matching/quiz games belong here.
- **Canvas 2D** for many moving objects, particles, physics, trails:
  immediate-mode redraw, cost scales with pixels/draw calls, handles
  hundreds of sprites [HTML5 Games Studio].
- **Hybrid is fine:** DOM HUD/buttons over a canvas scene.
- DOM pitfalls: animating `top/left/width` triggers layout thrash — animate
  **`transform` and `opacity` only**. Reading layout (`offsetTop`) right
  after writing styles forces synchronous reflow [HTML5 Games Studio].
- Canvas pitfalls: you own hit-testing and text rendering; pre-render
  sprites, pool particles (allocation spikes = jank) [PlayKovo].

### Sprite animation
- Prefer **transform animation of whole sprites** (squash/stretch, bob,
  tilt) over frame-by-frame for simple characters — cheaper and smoother.
- Frame animation: 8–12 fps is enough for kids' characters; use sprite
  sheets / texture atlases, one image per character.
- Anchor point at **feet** for squash/stretch so characters don't lift off
  the ground [Santoshi]. Volume preservation: scaleX × scaleY ≈ 1
  (1.2 × 0.83), stretch tall = thin, squash wide = flat [KidsCode].

### Juice recipe (per event, in order)
1. Anticipation (100–180 ms crouch/wind-up) → 2. Action with easing →
3. Impact feedback: squash + 8–20 particles + sound, same frame →
4. Settle with overshoot. Bigger event = bigger juice; juice with no
cause is noise [KidsCode]. Hit-stop (30–80 ms freeze) only for the single
biggest moment, if at all, for this age group [PlayKovo].

### Deterministic rendering for video (`step()`)
Our games render to video via headless Chromium stepping. Rules:
- Game state advances **only** via `step(dt)` with fixed dt (e.g. 1/30 s).
  No `requestAnimationFrame` wall-clock, no `Date.now()`, no
  `performance.now()` in logic.
- **Seeded RNG** (e.g. mulberry32) passed in config; `Math.random()` banned
  in game code. Same seed ⇒ identical video, every render.
- CSS transitions/animations are **not** step-deterministic — drive all
  motion from JS state in `step()` and write final transforms each frame,
  or use Web Animations API with `currentTime` set manually per step.
- Preload all assets + fonts and await `document.fonts.ready` before
  frame 0; a font swap mid-video ruins determinism and looks broken.
- Audio is rendered/mixed separately from the visual step loop; schedule
  SFX from the same event list the step loop emits (event log with
  timestamps), so sound and picture never drift.

### Performance / lightweight
- Budget: game folder ideally **< 5 MB**, first frame < 2 s on a cheap
  phone. Compress sprites (WebP/PNG-8), reuse one atlas, lazy-load nothing
  mid-round.
- Pool particles/objects; avoid allocations inside the frame loop.
- Cap particle count, shadow blur, and full-screen filters — these are the
  usual mobile killers. Test at 1280×720 in headless Chromium and eyeball
  frame time; 60 fps live, exact frames in step mode.

---

## 6. Asset sources — licences for a PUBLIC repo (redistribution!)

**Critical context:** this repo is **public**, so committing a raw asset file
= redistributing it. "Free to use in a game" is NOT enough — the licence
must allow **redistributing the file itself**. That single test kills most
"free asset" sites. Only **CC0** (no conditions) and **CC BY / OFL**
(credit/notice conditions) pass cleanly. Everything else needs per-asset
proof before it enters the repo.

### Licence traps (memorise these)
- **NC (NonCommercial):** banned — repo/videos may earn. Never commit.
- **ND (NoDerivatives):** banned — we recolour/resize/crop everything.
- **SA (ShareAlike):** avoid — derivatives must carry the same licence;
  contaminates packs. (OpenMoji is CC BY-SA — that's why Twemoji is used.)
- **GPL on art:** unclear application to game art; OpenGameArt itself warns
  closed/commercial projects to understand it fully [Propsmith]. Avoid.
- **"Free" custom licences** (Pixabay, Mixkit, Freepik, Flaticon, ZapSplat,
  YouTube Audio Library, CraftPix, store licences): almost all allow use
  *inside a finished work* but **ban standalone redistribution** — exactly
  what a public repo does. See table.
- **No licence stated = no permission.** A download button is not a licence
  [SpriteSheetGen].
- **Quaternius warning:** older packs say CC0, but the site's newer
  Quaternius Asset License (QAL) allows commercial use with no credit yet
  **forbids reselling/sharing the models themselves** — including in a
  public repository [GetCarve; Blended BORIS]. **Check each pack page
  before committing; QAL packs must NOT be committed raw.** (Existing
  Quaternius files in this repo should be re-checked pack by pack.)

### Sources table

| Source | Licence (verify per asset!) | Best for | Quality notes | Traps |
|---|---|---|---|---|
| **Kenney** (kenney.nl) | **CC0** for all asset-page assets; attribution optional, logo excluded [Window Workshop; Oryn] | 2D sprites, UI kits, 3D low-poly kits, fonts, SFX | Clean, consistent style across packs — solves style-mismatch; very recognisable | Don't use Kenney logo; some character packs are pose sets, not animation cycles [SpriteSheetGen] |
| **OpenGameArt** (opengameart.org) | Per asset: CC0 / CC BY / CC BY-SA / OGA-BY / GPL [Propsmith] | Community 2D/3D/music/SFX, older classics | Mixed quality; filter hard | **Filter CC0 only** for this repo; SA/GPL/NC entries must not slip in |
| **Quaternius** (quaternius.com) | CC0 on most older packs; **QAL on newer packs** [GetCarve; VibeGamer] | Stylised 3D characters, animals, villages, animated models | Lovely chunky low-poly, great for kids | QAL = no redistribution of files → **do not commit QAL packs raw**; check pack page every time |
| **Poly Pizza** (poly.pizza) | Per model: **CC0 or CC BY** (older Google Poly models often CC BY 3.0) [VibeGamer; Propsmith] | Finding one specific low-poly object fast (10,700+ models) | Mixed artists = mixed styles; check silhouette/scale | CC BY models need credit in ATTRIBUTIONS; bundles can mix licences [Blended BORIS] |
| **itch.io** (itch.io/game-assets) | **No site-wide licence** — per pack, creator-set [Oryn] | Pixel art, sprites, SFX/music packs, UI | Huge range; top CC0 packs are excellent | Use CC0 filter to find candidates, then read the pack page — description can add conditions; free tier may be non-commercial sample of paid pack [Oryn] |
| **Twemoji** (github.com/jdecked/twemoji) | Graphics **CC BY 4.0**, code MIT [Aimran; Twigum] | Emoji-style icons: animals, food, vehicles, faces (SVG) | Flat, consistent, instantly readable | Credit required (already in ATTRIBUTIONS); Apple emoji have NO free licence — never use [Aimran] |
| **Google Fonts** (fonts.google.com) | Mostly **SIL OFL 1.1** (some Apache 2.0) [Kurums] | Rounded display fonts: Baloo 2, Fredoka, Comic Neue; Hind (Devanagari) | Professional, hinted, subsettable | OFL: don't sell font alone, keep licence text with font, renamed derivatives stay OFL [ProIcons] |
| **Freesound** (freesound.org) | Per sound: CC0 / CC BY / CC BY-NC etc. [YiYiYi] | Real-world SFX: pops, chimes, animals, nature | Huge library, variable quality/loudness | **Filter CC0 only**; CC BY needs per-sound credit; NC banned; account needed to download |
| Kevin MacLeod / incompetech | CC BY 4.0 (per track) | Kids BGM loops | Consistent, loopable | Credit per track in ATTRIBUTIONS + video description |
| **Pixabay** | Pixabay Content License | — (do not commit) | Good stock media | **Standalone redistribution banned**; use inside a finished video only, never raw in repo [Swarmify; Lucky Graphics] |
| **Mixkit** | Mixkit Free / Restricted per item | — (do not commit) | Good SFX/music | "Can't redistribute on its own, as stock, in a tool or template, or with source files" [Swarmify] |
| **Freepik / Flaticon** | Custom; free tier needs attribution | — (do not commit) | Huge icon/vector library | Attribution + standalone redistribution not allowed for repo use [IdealNeo] |
| **ZapSplat** | Standard licence; free = credit required | — (do not commit) | 150k+ SFX | Must be embedded in finished production; standalone redistribution banned [ConvertStuff; Yiha] |
| **YouTube Audio Library** | YouTube Audio Library licence / CC per track | BGM inside YouTube videos only | Content-ID safe on YouTube | Terms forbid distributing files on their own [Sonilo] — **never commit raw files** (see YOUTUBE-AUDIO-LIBRARY-GUIDE.md) |

### Asset intake procedure (every new asset, no exceptions)
1. Open the asset's own page; read the licence there (not a listicle).
2. Licence must be **CC0, CC BY, or OFL** (fonts). Anything else → stop.
3. Record in ATTRIBUTIONS.md: name, author, source URL, licence + version,
   date downloaded, changes made [Window Workshop credits-file practice].
4. Style-check against the game palette/style (§2.3, Rule 7): recolour to
   palette, match outline/shadow, normalise scale and loudness (audio).
5. Prefer one source/style family per game (e.g. all Kenney, or all
   Twemoji + our cards) over mixing five styles that clash.

---

## 7. Sources

Kids UX / design research:
- NN/g, Design for Kids Based on Physical Development — https://www.nngroup.com/articles/children-ux-physical-development/
- Smashing Magazine, A Practical Guide to Designing for Children — https://www.smashingmagazine.com/2024/02/practical-guide-design-children/
- Gapsy Studio, UX Design for Kids — https://gapsystudio.com/blog/ux-design-for-kids/
- Soni et al., TIDRC Framework (touchscreen recommendations for children) — https://init.cise.ufl.edu/wp-content/uploads/sites/775/2019/04/TIDRC-Framework-soni-et-al-IDC19-final.pdf
- Ungrammary, Designing for Kids: UX Tips for Children Apps — https://www.ungrammary.com/post/designing-for-kids-ux-design-tips-for-children-apps
- Medium/Bootcamp, Visual design audit of popular children's apps — https://medium.com/design-bootcamp/what-are-the-kids-seeing-a-ux-audit-of-10-popular-childrens-apps-6969c8ddb51c
- Little Wheels, Calm Tech vs Dopamine Loops — https://littlewheels.app/learn/industry-analysis/calm-tech-vs-dopamine-loops
- Peabody, Best apps for preschoolers / companies — https://peabody.kids/resources/lists/best-apps-for-preschoolers-2026
- Tazi Graphics, Designing resources for young children — https://www.tazi.graphics/designing-resources-for-children/
- Belmans4Kids, Design guidelines (60-30-10, hierarchy, whitespace) — https://www.belmans4kids.com/design-guidelines-for-graphic
- Squareko, Kid-friendly design (restricted palette) — https://www.squareko.com/template-guide/kids-squarespace-template
- Children's Playful design tokens — https://claude-design-skills.convoke.software/styles/childrens-playful
- Projects House, Kids' app UX (100 ms feedback) — https://www.projects-house.com/articles/app-development/kids-app-ux-for-connected-toys/
- MyLilStartup, Mobile design for kid websites — https://mylilstartup.com/blogs/kids-business/ultimate-guide-mobile-design-for-kid-websites
- Art-first studios research (Toca Boca / Sago Mini patterns) — https://github.com/dwigy/repo/blob/HEAD/docs/research/art-first-studios.md

Game feel / browser craft:
- KidsCode, What is game juice — https://kidscode.games/guide/game-feel/juice/
- PlayKovo, Game feel for small browser games — https://developer.playkovo.com/developers/blog/game-feel-juice-for-browser-games
- Santoshi Games, Game feel: make every action satisfying — https://santoshicreation.in/learn/building-better-feedback-loops
- HTML5 Games Studio, Canvas vs SVG vs DOM — https://html5gamesstudio.com/guides/canvas-vs-svg-vs-dom

Asset licences (checked against source summaries, Dec 2026 — always re-verify on the asset's own page):
- Window Workshop, Free game assets for commercial use (Kenney CC0) — https://windowworkshopstudios.com/blog/free-game-assets-for-commercial-use
- Oryn, Free sprite sheets / itch.io assets licence guides — https://oryn.dev/blog/free-sprite-sheets and https://oryn.dev/blog/itch-io-assets
- SpriteSheetGen, Free sprite sheet resources — https://spritesheetgen.com/guides/free-sprite-sheet-resources/
- Blended BORIS, Free 3D models compared by licence — https://blendedboris.com/our-blog/tpost/free-3d-models-for-games
- GetCarve, Free CC0 3D model sites (Quaternius QAL warning) — https://www.getcarve.app/guides/free-cc0-3d-model-sites
- VibeGamer, Free low-poly 3D models (Poly Pizza / OpenGameArt licences) — https://vibegamer.io/blog/free-low-poly-3d-models
- Propsmith, Where to find free 3D models in 2026 — https://propsmith.app/guides/free-3d-models-for-games
- Aimran, Icon licences (Twemoji CC BY, OFL) — https://blog.aimran.es/en/articles/icon-licences-mit-cc-by-cc0-what-you-can-use-in-a-commercial-project/
- ProIcons, Icon licenses explained — https://proicons.com/guides/icon-licenses/
- Swarmify, Free sound effects websites (Mixkit/Pixabay standalone ban) — https://swarmify.com:443/blog/free-sound-effects-websites/
- Lucky Graphics, Free stock videos licence guide (Pixabay standalone test) — https://lucky.graphics/learn/free-stock-videos-commercial-use-guide-2026/
- IdealNeo, Free stock assets (Freepik/Flaticon attribution) — https://idealneo.com/free-stock-assets/
- Sonilo, YouTube Audio Library alternatives (standalone ban) — https://sonilo.com/blog/comparisons/youtube-audio-library-alternatives-2026
- ConvertStuff, Free SFX/music sites compared (ZapSplat) — https://www.convertstuff.online/guides/best-free-sound-effects-music-sites
- Kurums, Free stock/icons/fonts compared (Google Fonts OFL) — https://kurums.com/free-stock-photos-icons-fonts/

*Note: licence terms change. This file records what sources said when
researched (2026-12-29); the asset's own page on download day is the final
authority. This is practical guidance, not legal advice.*

## 8. Attraction & retention — baccha ruke aur dekhta rahe (2026-12-29 deep polish)

User verdict ke baad joda gaya: layout alag hona kaafi nahi, game ko pehle
2 second me rokna aur har second kuch hota dikhna chahiye.

- **First-2-seconds hook:** screen khulte hi title/character bounce-in
  (squash-stretch), sparkle sweep, scene reveal. Static pehla frame = skip.
  Browser games me pehle 10 second hi tay karte hain ki player rukega ya
  band karega; ghost-hand/coaching se bina text padhe samajh aana chahiye
  (PN Scripts, "Making a Browser Game Feel Good").
- **Har action ka jawab (juice stack):** sahi tap par ek saath sound +
  visual burst + number/star jo counter tak ude. Feedback action se lamba
  nahi, kuch sau ms. Galat par saza nahi — funny wobble, character ka
  surprised reaction, phir hint.
- **Anticipation > result:** reveal se pehle chhota sa rukna (darwaza
  khatkhat, anda hilna, light yellow) tension banata hai; result ekdum
  de dene se moment mar jata hai. Delay chhota aur shaped rakho.
- **Character reaction:** badi aankhein, khushi par jump/cheer, galti par
  hairan tilt. Baccha chehre se judta hai, card se nahi.
- **Idle life:** screen kabhi static nahi — bobbing, blink, floating
  particles, halka parallax. Ruki hui screen video me "band" lagti hai.
- **Progress dikhai de:** jar bharta, raasta jalta, tower badhta — sirf
  number nahi. Ant ke paas "bas ek aur" wala near-complete feel.
- **Collectible/streak:** lagatar sahi par combo popup, star collection;
  chhoti jeet bhi celebrate karo, finish sabse bada moment.
- **Rhythm:** autoplay bot ki timing ek lay me rakho — action, reaction,
  chhota pause; na ghisatna, na bhaagna. Sound-visual sync rakho.

Sources: PN Scripts — https://blog.pnscripts.com/making-a-browser-game-feel-good ;
game-feel/juice stack — https://learning.nepa-ai.com/256-aesthetics-juice-game-feel ;
anticipation/reveal pacing — https://www.jpost.com/business-and-innovation/tech-and-start-ups/article-913281 ;
kids format ideas (peekaboo, guess-the-sound, dress-up) — https://clipytoons.com/guides/kids-youtube-video-ideas

## 9. Real gameplay — physical core action (2026-12-29 user verdict)

User ka saaf verdict: "click karne pe JCB khud shuru ho gaya; click karne
pe JCB aage badhe, bucket se khode. Real jaise games hote hain waise banao.
Bas 2D type bana diya, click karne pe khul jata hai — bacche nahi rukenge."
Aur: "koi bhi game ye nahi rehna chahiye bas sab me card click karte raho.
Jo game jaise banta hai waise banna chahiye."

**Audit (pehle ki haalat):** 59 games me se 31 shared MINI templates par the
(sort/build/choice/order/reveal/tapTargets) — sab ka core verb ek hi tha:
sahi card tap karo, cheez khul/ud jati hai. Custom 28 me bhi zyadaatar
tap-correct-option hi tha. Layout/scene alag hona gameplay nahi hai.

**Rule — har game ka PHYSICAL core action:** player lagatar kuch *karta*
hai — move, drag, dig, scrub, pour, stack, aim, reel, steer, swipe,
trace, knock, drive. Quiz/learning goal rehta hai, lekin jawab card tap
se nahi, action se milta hai (character jawab tak jata hai, cheez drag
karke sahi jagah girti hai, gaadi chalti hai, bucket khodta hai).
Autoplay bot wahi physical action visibly karta hai (cursor drag path,
vehicle movement, scrub zig-zag) — video me "khelna" dikhna chahiye,
"khulna" nahi.

**Research se seekha:**
- Direct manipulation: object hamesha dikhai de, usi par physical gesture
  se action ho, feedback turant mile (Shneiderman). Grab-and-drag hi
  bacche ke liye "main kar raha hoon" wala feel hai.
- Lekin drag 3-6 saal ke liye sabse mushkil gesture hai (sustained hold +
  path + precise release). Isliye: **bade snap-zone, generous drop
  radius, tap fallback** (tap-select phir tap-target bhi chale), ghost-hand
  demo, galat drop par cheez spring-back — saza kabhi nahi. NN/g: young
  kids ke liye ≥2cm targets, tap+drag dono allow karo.
- Construction/vehicle toddler apps (Little Diggers, My Machines,
  Little Builders) ka pattern: drag bucket into dirt, load truck, hold
  big button to drive, scrub sponge to wash, crane swing+release, bade
  arrow buttons, machine goal ke paas khud park ho jati hai taaki chhote
  haath ko aim na karna pade. JCB game isi pattern par hai.
- Sorting me touch-hold-drag-release hi core motor task hai, classification
  uske andar chhupa hai (waste-sorting virtual lab study, 5-6 saal):
  drag distance, release precision aur reject-and-return feedback hi
  seekh hai — card tap se ye gayab ho jata hai.

**Engine support (games/_shared/kids.js):** `KG.makeDraggable` (pointer
drag, snap-zone highlight, spring-back), `KG.makeScrubbable` (ragadne se
progress), bot ke liye `KG.botDrag` (cursor cheez utha ke arc path par le
jata hai), `KG.botScrub` (zig-zag ragad), `KG.botPath` (steer/swipe/reel
path). Har naya game inhi se bane; naya template tabhi jab core verb
sach me naya ho.

**Zero-tolerance audit:** GAMES.md me har 59 game ki table hai — game,
physical core action, manual control, bot action. Jo game ab bhi
"tap-correct-card" hai, wo done nahi hai.

Sources:
- Toddler UI/drag research — https://www.sundargautam.com.np/blog/designing-ui-for-toddlers-ux-lessons/
- Kinder (3-6) interaction research — https://math.kilowatto.com/en/research/mc-20-ui-ages-3-6-kinder/
- Gesture simplicity for kids — https://www.abdullahgamedev.com/bible/topics/gesture-simplicity/
- Sesame Workshop preschool touch best practices — https://regmedia.co.uk/2012/12/19/sesame_street_best_practices.pdf
- Little Diggers (drag bucket, drive, scrub wash) — https://apps.apple.com/sn/app/little-diggers/id6817076523
- My Machines: Building Site (excavator arrows, auto-park) — https://apps.apple.com/sn/app/my-machines-building-site/id6834106237
- Little Builders for Kids — https://apps.apple.com/us/app/little-builders-for-kids/id875242534?platform=ipad
- Waste-sorting drag motor study — https://e-journal.undikma.ac.id/index.php/jurnalkependidikan/article/view/22468
