# AGENT-GUIDE — kids video ke liye sound kaise chunna hai

Ye private library hai. Video banate time BGM/SFX yahin se lo; bahar se
random copyrighted music mat uthao, aur YouTube Audio Library ke files ko
repo me kabhi mat daalo (standalone distribution mana hai — guide dekho).

## Chunne ka tareeka (har scene ke liye)

1. Scene ka mood ek shabd me socho: khushi, padhai, hasi, kahani, neend, jeet.
2. `python3 tools/find.py "<shabd>"` chalao — Hinglish bhi chalega:
   `sahi jawab`, `galat jawab`, `kahani`, `neend`, `janwar`, `jaadu`,
   `barish`, `gaadi`, `pop`, `taali`.
   Ya `catalog.json` padh kar `tags` / `category` se match karo.
3. BGM category guide:
   - Khel / dance / khushi wala scene: `bgm/01-happy-playful`
   - ABC, ginti, padhai, class: `bgm/02-learning-abc-numbers`
   - Comedy / cartoon harkat: `bgm/03-funny-cartoon`
   - Kahani, mystery, khoj: `bgm/04-adventure-story`
   - Neend, shaant, bedtime: `bgm/05-calm-lullaby`
   - Intro, outro, jeet, celebration: `bgm/06-intro-outro-celebration`
4. SFX moments:
   - Button / chunav / pop: `sfx/01-pop-click`
   - Scene badalna / sweep: `sfx/02-whoosh-transition`
   - Sahi jawab / jeet / taali / ghanti: `sfx/03-ding-correct-celebration`
   - Galat jawab (error), boing, hasi: `sfx/04-boing-funny-cartoon`
   - Janwar ki awaaz: `sfx/05-animals`
   - Barish, samundar, mausam: `sfx/06-nature-weather`
   - Train, gaadi, siren, horn: `sfx/07-vehicles`
   - Jaadu, chamak, kitaab, sikke: `sfx/08-magic-sparkle`

## Volume guidance

- BGM hamesha awaaz (voiceover) ke **neeche** rakho: aam taur par voice se
  lagbhag 18-24 dB neeche (editor me BGM track volume ~10-20% se shuru karo,
  phir kaan se check karo — bacche ko shabd saaf sunai dene chahiye).
- Intro/outro me BGM thoda tez chal sakta hai jab koi bol nahi raha ho.
- SFX chhote aur saaf rakho; ek moment par ek hi bada SFX, BGM ko us pal
  halka sa duck (neeche) kar do taaki ding/pop saaf sune.
- Poora video ek hi BGM par mat chalao agar scene ka mood badal raha hai;
  mood badle to category badlo, crossfade 0.5-1 second rakho.

## Credit rule (lazmi)

- CC BY file use ki (saari BGM CC BY hai) to uski exact credit line
  `ATTRIBUTIONS.md` se copy karke video description me daalna **lazmi** hai.
- CC0 / public domain SFX ke liye credit zaroori nahi.
- Kaunsi file kahan use hui, ye video ke notes me likh lo taaki copyright
  claim aaye to `catalog.json` se licence + source link dikha sako.
  "Kabhi claim nahi aayega" aisa daava kabhi mat karo.

## Nayi file jodni ho to

Sirf CC0 / public domain / CC BY file jodo (NC/ND/SA nahi), naam is pattern
par rakho `bgm-<mood>-NNN_<title>_<creator>_cc-by.mp3` ya
`sfx-<type>-NNN_<title>_<creator>_cc0.mp3`, aur `catalog.json`,
`catalog.csv`, `CATALOG.md`, `ATTRIBUTIONS.md` update karo.
