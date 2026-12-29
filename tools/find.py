#!/usr/bin/env python3
"""Find any asset in seconds.

Examples:
  python3 tools/find.py "sahi jawab"
  python3 tools/find.py kutta
  python3 tools/find.py seb
  python3 tools/find.py "3d gaadi"
  python3 tools/find.py "render seb"
  python3 tools/find.py abc
  python3 tools/find.py kahani
Types you can name in the query: bgm, sfx, icon, sprite, 3d, 3d-render
(render), background, card, font, game. "3d" matches both the model and
its transparent render; "model" = model only, "render" = render only.
"""
import json, os, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SYN = {
    "sahi": "correct ding confirmation jeet", "jawab": "correct ding question quiz",
    "galat": "wrong error buzzer", "khushi": "happy cheerful celebration",
    "padhai": "learning school abc class",
    "ginti": "numbers counting learning", "hasi": "funny cartoon comedy laughter",
    "kahani": "story adventure mystery", "neend": "lullaby calm sleep bedtime",
    "jeet": "celebration win applause jingle", "jaadu": "magic sparkle",
    "taali": "applause clap", "shuruaat": "intro", "ant": "outro",
    "sawal": "question quiz", "bacche": "kids children playful",
    "nach": "dance party happy",
    "janwar": "animal", "kutta": "dog puppy", "billi": "cat kitten",
    "gaay": "cow", "batakh": "duck", "murgi": "chicken hen", "murga": "rooster chicken",
    "ghoda": "horse", "haathi": "elephant", "sher": "lion", "bagh": "tiger",
    "bandar": "monkey", "khargosh": "rabbit bunny", "mendhak": "frog",
    "machli": "fish", "chidiya": "bird", "titli": "butterfly", "bhalu": "bear",
    "suar": "pig", "bakri": "goat", "bhed": "sheep", "ullu": "owl",
    "hiran": "deer", "kacchua": "turtle", "saanp": "snake", "chuha": "mouse rat",
    "phal": "fruit", "seb": "apple", "kela": "banana", "aam": "mango",
    "angoor": "grapes", "santra": "orange", "tarbooz": "watermelon",
    "ananas": "pineapple", "nashpati": "pear", "aadu": "peach", "nimbu": "lemon",
    "gajar": "carrot", "aloo": "potato", "tamatar": "tomato", "mirch": "pepper chili",
    "makka": "corn", "roti": "bread", "anda": "egg", "doodh": "milk",
    "mithaas": "cake candy sweet", "janamdin": "birthday cake celebration",
    "gaadi": "vehicle car", "cycle": "bicycle bike",
    "bike": "motorcycle bicycle", "hawai": "aeroplane airplane plane",
    "jahaz": "aeroplane ship boat", "naav": "boat ship",
    "suraj": "sun sunny", "chand": "moon night", "taara": "star",
    "barish": "rain weather", "badal": "cloud", "indradhanush": "rainbow",
    "barf": "snow winter", "ped": "tree", "phool": "flower",
    "samundar": "ocean waves sea beach", "nadi": "river water",
    "pahad": "mountain", "jungle": "forest jungle tree",
    "kitaab": "book story", "kainchi": "scissors",
    "hathoda": "hammer tool", "auzaar": "tool tools", "chaabi": "key",
    "ghanti": "bell ding doorbell", "gubbara": "balloon", "tohfa": "gift present",
    "gend": "ball", "kursi": "chair", "mez": "table desk", "ghar": "house home",
    "abc": "alphabet letter learning card", "akshar": "alphabet letter",
    "rang": "colour color shapes", "aakar": "shape shapes circle square triangle",
    "dil": "heart love", "chehra": "face emotion", "khush": "happy smile face",
    "tasveer": "icon sprite background card", "photo": "icon sprite background",
    "game": "game khel", "khel": "game khel playful", "gubbara": "balloon game pop",
    "balloon": "balloon game pop", "yaadash": "memory game", "pakdo": "catch game",
    "phodo": "pop game balloon bubble", "milao": "match game", "dhundho": "find game spot odd",
    "hindi": "hindi varnamala swar vyanjan matra ginti card",
    "varnamala": "hindi swar vyanjan varnamala card",
    "swar": "hindi swar varnamala card", "vyanjan": "hindi vyanjan varnamala card",
    "matra": "hindi matra card", "sabzi": "vegetables sabzi card",
    "rainbow": "rainbow rainbow-bold card", "card": "card cards",
    "cards": "card cards", "tracing": "tracing card worksheet likhna",
    "likhna": "tracing card worksheet", "shareer": "body shareer card",
    "parivaar": "family parivaar card", "mahine": "months mahine card",
    "ulta": "opposites ulta-shabd card",
}

TYPE_WORDS = {"bgm", "sfx", "icon", "sprite", "3d", "background", "card", "font", "game",
              "music", "sound", "model", "render"}

# Type word -> catalog types it allows. "3d" deliberately covers both the
# GLB model and its transparent WebP render, so "3d kutta" returns the
# render first (path order) and the model right after it.
TYPE_ALIASES = {"music": {"bgm"}, "sound": {"sfx"}, "model": {"3d"},
                "3d": {"3d", "3d-render"}, "render": {"3d-render"}}


def norm(s):
    return unicodedata.normalize("NFKD", str(s).lower())


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    q = norm(" ".join(sys.argv[1:]))
    type_filter = None
    # "3d-render" / "3d render" is one type word; catch it before the
    # hyphen split below turns it into "3d" + "render".
    for phrase in ("3d-render", "3d render"):
        if phrase in q:
            type_filter = {"3d-render"}
            q = q.replace(phrase, " ")
    raw_terms = [t for t in q.replace("-", " ").replace("_", " ").split() if t]
    for t in raw_terms:
        if t in TYPE_WORDS:
            type_filter = TYPE_ALIASES.get(t, {t})
    terms = set(raw_terms)
    for t in list(terms):
        terms.update(SYN.get(t, "").split())
    score_terms = terms - TYPE_WORDS
    if not score_terms:
        score_terms = terms

    with open(os.path.join(ROOT, "catalog.json"), encoding="utf-8") as f:
        data = json.load(f)

    scored = []
    for e in data:
        if type_filter and e.get("type") not in type_filter:
            continue
        title = norm(e.get("title", ""))
        tags = " ".join(e.get("tags", []))
        hay = norm(" ".join([e.get("file", ""), e.get("type", ""), e.get("category", ""),
                             e.get("title", ""), e.get("creator", ""),
                             e.get("licence", ""), tags]))
        score = 0
        for t in score_terms:
            if not t:
                continue
            if t in title.split() or t in tags.split():
                score += 3
            elif t in hay:
                score += 1
        if score:
            scored.append((score, e))
    scored.sort(key=lambda x: (-x[0], x[1]["file"]))
    if not scored:
        print("Kuch nahi mila / no match. Try: kutta, seb, bus, cycle, abc, "
              "sahi jawab, kahani, neend, 3d gaadi")
        return 1
    for score, e in scored[:20]:
        extra = ""
        if e.get("duration_seconds"):
            extra = f'  |  {e["duration_seconds"]}s'
        elif e.get("dimensions"):
            extra = f'  |  {e["dimensions"]}'
        elif e.get("format"):
            extra = f'  |  {e["format"]}'
        print(f'{e["file"]}  |  {e["type"]}  |  {e["title"]}  |  {e["licence"]}{extra}'
              f'  |  tags: {", ".join(e.get("tags", [])[:8])}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
