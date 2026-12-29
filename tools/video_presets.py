#!/usr/bin/env python3
"""Generate games/presets.json — 50 ready video presets per game.

Har preset: game, seed, theme, palette, lang, level, bgm, titles.
Theme/palette/lang/level/BGM rotate hote hain (sirf seed nahi badalta),
isliye ek game se 50 sach me alag videos banti hain.
  python3 tools/video_presets.py                 # writes games/presets.json
  python3 tools/video_presets.py --out /tmp/presets-59.json --include-planned
      # proposal incl. games still being built (no index.html yet)
  python3 tools/render_game.py --preset abc-balloon-pop:7
  python3 tools/render_game.py --presets abc-balloon-pop:1-5
"""
import argparse, glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = ["jungle","underwater","space-stars","farm","beach","snow","candy",
 "rainbow","classroom","city-road","sunset","night","park","desert",
 "mountain","festival"]
PALETTES = ["rainbow","ocean","candy","forest","royal","sunny"]
LANGS = ["hinglish","en","hi"]
THEME_HI = {"jungle":"Jungle","underwater":"Paani ke Andar","space-stars":"Space",
 "farm":"Khet","beach":"Beach","snow":"Barf","candy":"Candy","rainbow":"Indradhanush",
 "classroom":"Classroom","city-road":"Sheher","sunset":"Sunset","night":"Raat",
 "park":"Park","desert":"Registaan","mountain":"Pahad","festival":"Mela"}
# slug -> (hinglish naam, english naam, topic)
NAMES = {
 "abc-balloon-pop":("ABC Gubbara Phodo","ABC Balloon Pop","Alphabet"),
 "number-balloon-pop":("Number Gubbara Phodo","Number Balloon Pop","Numbers 1-20"),
 "counting-fruits":("Phal Gino","Counting Fruits","Counting"),
 "alphabet-train":("ABC Train","Alphabet Train","Alphabet Order"),
 "bubble-pop-colours":("Rang-Birange Bulbule","Bubble Pop Colours","Colours"),
 "colour-match":("Rang Milao","Colour Match","Colour Names"),
 "shape-sorter":("Aakar Milao","Shape Sorter","Shapes"),
 "pattern-complete":("Pattern Poora Karo","Pattern Complete","Patterns"),
 "animal-quiz":("Janwar Pehchano","Animal Quiz","Animals"),
 "shadow-match":("Parchhai Milao","Shadow Match","Matching"),
 "memory-match-animals":("Janwar Yaad Game","Memory Match Animals","Memory"),
 "feed-the-animal":("Janwar ko Khilao","Feed the Animal","Animals and Food"),
 "odd-one-out":("Alag Wala Dhundho","Odd One Out","Observation"),
 "big-small-sort":("Bada ya Chhota","Big or Small","Size"),
 "vehicle-quiz":("Gaadi Pehchano","Vehicle Quiz","Vehicles"),
 "spot-the-difference":("Farak Dhundho","Spot the Difference","Observation"),
 "memory-match-fruits":("Phal Yaad Game","Memory Match Fruits","Memory"),
 "catch-the-fruit":("Phal Pakdo","Catch the Fruit","Fruits"),
 "whack-a-mole":("Hamster ko Pakdo","Whack-a-Hamster","Reaction"),
 "maze-monkey-banana":("Bandar ka Rasta","Monkey Maze","Problem Solving"),
 "simon-colours":("Rang Yaad Rakho","Simon Colours","Memory Sequence"),
 "fruit-slice-tap":("Phal Phodo","Fruit Splash","Fruits"),
 "dal-chawal-alag-karo":("Dal Chawal Alag Karo","Sort the Dal and Rice","Sorting"),
 "moti-rang-sorting":("Moti Rang Sorting","Bead Colour Sorting","Sorting"),
 "kachra-alag-karo":("Kachra Alag Karo","Recycling Sorting","Sorting"),
 "sabzi-phal-bazaar-sorting":("Sabzi Phal Bazaar","Market Sorting","Sorting"),
 "kapde-rang-sorting":("Kapde Rang Sorting","Laundry Colour Sorting","Sorting"),
 "button-aakar-sorting":("Button Aakar Sorting","Button Shape Sorting","Sorting"),
 "sikke-ginti-sorting":("Sikke Ginti Sorting","Coin Counting Sorting","Counting"),
 "kila-banao":("Kila Banao","Build the Castle","Building"),
 "kile-ka-khazana":("Kile ka Khazana","Castle Treasure","Shapes"),
 "tower-blocks":("Tower Blocks","Stack the Tower","Building"),
 "ret-ka-kila":("Ret ka Kila","Sand Castle","Building"),
 "barf-ka-aadmi":("Barf ka Aadmi","Snowman Builder","Building"),
 "ice-cream-banao":("Ice Cream Banao","Make Ice Cream","Cooking"),
 "pizza-banao":("Pizza Banao","Make Pizza","Cooking"),
 "cake-sajao":("Cake Sajao","Decorate the Cake","Cooking"),
 "juice-banao":("Juice Banao","Make Juice","Cooking"),
 "doctor-daant-saaf":("Daant Saaf Karo","Brush the Teeth","Pretend Play"),
 "car-wash":("Car Wash","Car Wash","Pretend Play"),
 "bazaar-shopping":("Bazaar Shopping","Market Shopping","Counting"),
 "kamra-saaf-karo":("Kamra Saaf Karo","Tidy the Room","Sorting"),
 "janwar-nahlao":("Janwar Nahlao","Pet Bath Time","Pretend Play"),
 "surprise-anda-kholo":("Surprise Anda Kholo","Surprise Eggs","Discovery"),
 "rang-milao":("Rang Milao Lab","Colour Mixing Lab","Science"),
 "doobega-tairega":("Doobega ya Tairega","Sink or Float","Science"),
 "beej-se-phool":("Beej se Phool","Seed to Flower","Nature"),
 "titli-life-cycle":("Titli Life Cycle","Butterfly Life Cycle","Nature"),
 "machli-pakdo":("Machli Pakdo","Fishing Letters","Letters"),
 "jcb-khudai-khazana":("JCB Khudai Khazana","Excavator Treasure Dig","Discovery"),
 "domino-girao":("Domino Girao","Domino Run","Building"),
 "marble-run":("Marble Run","Marble Run","Building"),
 "rocket-grah":("Rocket aur Grah","Rocket and Planets","Space"),
 "ball-pit-rang-dhoondo":("Ball Pit me Dhundho","Ball Pit Search","Search and Find"),
 "machli-pakdo":("Machli Pakdo","Fishing Letters","Letters"),
 "jcb-khudai-khazana":("JCB Khudai Khazana","Excavator Treasure Dig","Discovery"),
 "rocket-grah":("Rocket aur Grah","Rocket and Planets","Space"),
 "peekaboo-darwaza":("Peekaboo Darwaza","Peekaboo Doors","Animals"),
 "akshar-tracing":("Akshar Tracing","Letter Tracing","Hindi Letters"),
 "mausam-kapde":("Mausam ke Kapde","Weather Clothes","Weather"),
 "baja-bajao":("Baja Bajao","Play the Instruments","Music"),
 "traffic-light-road":("Traffic Light Road","Traffic Light Road","Road Safety"),
}
PLANNED = ["peekaboo-darwaza","akshar-tracing","mausam-kapde","baja-bajao",
           "traffic-light-road"]
def main():
    ap = argparse.ArgumentParser(description="Generate video presets (50/game).")
    ap.add_argument("--out", default=os.path.join(ROOT,"games","presets.json"))
    ap.add_argument("--include-planned", action="store_true",
                    help="include planned games without index.html yet")
    a = ap.parse_args()
    games = sorted(d for d in os.listdir(os.path.join(ROOT,"games"))
                   if os.path.isfile(os.path.join(ROOT,"games",d,"index.html")))
    if a.include_planned:
        games = sorted(set(games) | set(PLANNED))
    bgms = sorted(os.path.relpath(p,ROOT) for p in glob.glob(os.path.join(ROOT,"bgm","*","*.mp3")))
    presets = []
    for gi,slug in enumerate(games):
        hi,en,topic = NAMES.get(slug,(slug.replace("-"," ").title(),slug.replace("-"," ").title(),"Kids Learning"))
        for i in range(50):
            theme = THEMES[(i+gi) % len(THEMES)]
            lang = LANGS[(i//2+gi) % len(LANGS)]
            level = (i*2 + gi) % 100 + 1  # 1..100 spread, distinct per preset
            presets.append({
              "id": f"{slug}:{i+1}", "game": slug, "n": i+1,
              "seed": 1000 + gi*137 + i*17,
              "theme": theme, "palette": PALETTES[(i+gi) % len(PALETTES)],
              "lang": lang, "level": level,
              "bgm": bgms[(i*7+gi*3) % len(bgms)],
              "title_hinglish": f"{hi} Level {level} {THEME_HI[theme]} Style | {topic} Game Bacchon ke Liye #{i+1}",
              "title_english": f"{en} Level {level} {theme.replace('-',' ').title()} Theme | {topic} Game for Kids #{i+1}",
              "thumbnail_text": f"{hi}!" if lang!="en" else f"{en}!",
            })
    out = a.out
    with open(out,"w") as f: json.dump(presets,f,ensure_ascii=False,indent=1)
    print(f"{len(presets)} presets ({len(games)} games x 50) -> {out}")
    # validate
    from collections import Counter
    c = Counter(p["game"] for p in presets)
    assert all(v>=50 for v in c.values()), c
    assert all(os.path.isfile(os.path.join(ROOT,p["bgm"])) for p in presets)
    assert all(p["theme"] in THEMES and p["lang"] in LANGS and 1 <= p["level"] <= 100 for p in presets)
    for slug in games:  # every game's 50 presets cover 50 distinct levels
        lv = [p["level"] for p in presets if p["game"] == slug]
        assert len(set(lv)) == 50 and min(lv) >= 1 and max(lv) <= 100, (slug, lv)
    print("validation OK")
if __name__=="__main__":
    main()
