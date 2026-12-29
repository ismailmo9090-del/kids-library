# Kids Library — private personal BGM + SFX library

Ye **private** repo hai, sirf apne personal use ke liye — taaki kids video banate
time BGM aur sound effects turant mil jayein, agent ko bhi aur insaan ko bhi.
This is a private, personal-use library of kids-video background music (BGM)
and sound effects (SFX), organised so the right sound is found in seconds.

**30 BGM tracks + 91 sound effects = 121 audio files.**
Har file ka naam alag aur khud samjhane wala hai, jaise
`bgm-happy-001_carefree_kevin-macleod_cc-by.mp3` aur
`sfx-pop-001_click-1_kenney_cc0.mp3`.

## Turant sound kaise dhundhein / Find a sound in seconds

1. **Find tool (sabse tez):** `python3 tools/find.py "sahi jawab"`
   Try: `pop`, `kahani`, `neend`, `janwar`, `jaadu`, `galat jawab`, `barish`, `gaadi`.
   Hindi/Hinglish words bhi chalte hain.
2. **Folder:** neeche wale category folders kholo.
3. **Catalog:** `CATALOG.md` padho, ya `catalog.json` / `catalog.csv` me search karo.
4. **GitHub search:** repo me file naam ka hissa search karo, jaise `boing` ya `lullaby`.

## Folder map

### BGM (`bgm/`)
- `01-happy-playful` — 5
- `02-learning-abc-numbers` — 5
- `03-funny-cartoon` — 5
- `04-adventure-story` — 5
- `05-calm-lullaby` — 5
- `06-intro-outro-celebration` — 5

### Sound effects (`sfx/`)
- `01-pop-click` — 16
- `02-whoosh-transition` — 12
- `03-ding-correct-celebration` — 17
- `04-boing-funny-cartoon` — 16
- `05-animals` — 8
- `06-nature-weather` — 4
- `07-vehicles` — 6
- `08-magic-sparkle` — 12

## Licence rules — sach, bina badha-chadha kar

- **CC0 / Public domain** files: credit zaroori nahi. Video me, commercial
  video me bhi use kar sakte ho. (Kenney SFX aur kuch Wikimedia Commons files.)
- **CC BY** files (saari BGM Kevin MacLeod ki hain, kuch SFX bhi): use kar
  sakte ho, lekin **video description me credit dena lazmi hai**. Neeche
  copy-paste block hai; har track ka ready credit `ATTRIBUTIONS.md` me hai.
- Koi bhi file ke liye "kabhi copyright claim nahi aayega" ki absolute
  guarantee koi nahi de sakta — galat automated claim kabhi kabhi aa sakta
  hai. Isiliye har file ki licence `catalog.json` me likhi hai: claim aaye to
  licence + source link dikha kar dispute kar sakte ho.
- NC / ND / SA licence wali files is repo me **nahi** daali gayi hain.

### Credit copy-paste (video description ke liye)

Jo BGM track use kiya, uski line `ATTRIBUTIONS.md` se copy karke description
me daal do. Example:

```text
"Carefree" Kevin MacLeod (incompetech.com)
Licensed under Creative Commons: By Attribution 4.0 License
http://creativecommons.org/licenses/by/4.0/
```

## YouTube Audio Library warning

YouTube Audio Library ke files is repo me **nahi** hain aur nahi daalne chahiye:
unki terms music files ko videos se alag standalone distribute / make
available karna mana karti hain — private repo me bhi. Audio Library se
seedha video ke liye download karke use karna alag baat hai; uske liye
`YOUTUBE-AUDIO-LIBRARY-GUIDE.md` dekho, jisme scene ke hisaab se search
terms diye hain.

## Agent ke liye

Agent pehle `AGENT-GUIDE.md` padhe: scene ke hisaab se BGM/SFX kaise chunna
hai, volume kitna rakhna hai, credit rule kya hai.

## Sources

- BGM: Kevin MacLeod / incompetech.com — CC BY 4.0 (official catalog se verified).
- SFX: Kenney (kenney.nl) CC0 packs — licence files `licenses/` folder me hain;
  aur Wikimedia Commons ki CC0 / public domain / CC BY files — har file ka
  source `catalog.json` me hai.
