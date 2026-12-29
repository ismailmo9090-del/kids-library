#!/usr/bin/env python3
"""Find a sound in seconds:  python3 tools/find.py "sahi jawab"  |  pop  |  kahani  |  neend"""
import json, os, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYN = {
 "sahi": "correct ding confirmation jeet", "jawab": "correct ding question quiz",
 "galat": "wrong error buzzer", "khushi": "happy cheerful celebration",
 "khel": "playful happy game", "padhai": "learning school abc class",
 "ginti": "numbers counting learning", "hasi": "funny cartoon comedy laughter",
 "kahani": "story adventure mystery", "neend": "lullaby calm sleep bedtime",
 "jeet": "celebration win applause jingle", "janwar": "animal", "barish": "rain weather",
 "gaadi": "vehicle car train traffic", "jaadu": "magic sparkle", "chidiya": "bird",
 "billi": "cat meow", "haathi": "elephant", "murga": "rooster", "ghanti": "bell ding doorbell",
 "taali": "applause clap", "shuruaat": "intro", "ant": "outro", "sawal": "question quiz",
 "bacche": "kids children playful", "samundar": "ocean waves", "kitaab": "book story",
}
def norm(s):
    return unicodedata.normalize("NFKD", s.lower())
def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    q = norm(" ".join(sys.argv[1:]))
    terms = set(q.replace("-", " ").split())
    for t in list(terms):
        terms.update(SYN.get(t, "").split())
    data = json.load(open(os.path.join(ROOT, "catalog.json"), encoding="utf-8"))
    scored = []
    for e in data:
        hay = norm(" ".join([e["file"], e["type"], e["category"], e["title"], e["creator"],
                             e["licence"], " ".join(e["tags"])]))
        score = sum(3 if t in norm(e["title"]) or t in " ".join(e["tags"]) else 1
                    for t in terms if t and t in hay)
        if score: scored.append((score, e))
    scored.sort(key=lambda x: (-x[0], x[1]["file"]))
    if not scored:
        print("Kuch nahi mila / no match. Try: pop, sahi jawab, kahani, neend, janwar, jaadu"); return 1
    for score, e in scored[:20]:
        print(f'{e["file"]}  |  {e["title"]}  |  {e["licence"]}  |  {e["duration_seconds"]}s  |  tags: {", ".join(e["tags"][:8])}')
    return 0
if __name__ == "__main__":
    sys.exit(main())
