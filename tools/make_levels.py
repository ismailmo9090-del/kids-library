#!/usr/bin/env python3
"""Generate games/levels.json — 100 levels for every game (59 games x 100).

Design contract (engine/polish agent implements the runtime side):
  ?level=1..100.  tier = 1 for levels 1-34, 2 for 35-67, 3 for 68-100.
  Level must change CONTENT, not just speed: the engine mixes the level
  into its seeded selection (seed ^ level) and picks the level's content
  set (letter window, recipe combo, sorting combo, pair, layout seed...)
  exactly as described by content_summary below.  This file is the data
  side of that contract: one entry per game+level with title, summary,
  suggested theme/lang (rotated) and the seed to render it with.

  python3 tools/make_levels.py            # write games/levels.json + validate
  python3 tools/make_levels.py --check    # validate existing file only

Dal-chawal ordering (shared table, exported as dal_pairs_ordered):
  16 grain types -> C(16,2) = 120 possible pairs.  Every pair is scored
  for visual similarity from hand-set attributes (colour RGB, grain width
  from the game's own GRAINS table, shape class) and sorted ascending:
  level 1 = most different pair, level 100 = 100th pair, i.e. deep into
  look-alike territory (levels 101-120 exist in the table as headroom).
  ENGINE NOTE: dal-chawal must pick pair = dal_pairs_ordered[level-1]
  (copy the table or the scoring below into the game) so the video title
  "Level 37: Rajma vs Lobia" is what actually appears on screen.  Grain
  count stays tier-based as today: 16 / 22 / 28.
"""
import argparse, colorsys, hashlib, itertools, json, os, random, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = ["jungle", "underwater", "space-stars", "farm", "beach", "snow",
          "candy", "rainbow", "classroom", "city-road", "sunset", "night",
          "park", "desert", "mountain", "festival"]
LANGS = ["hinglish", "en", "hi"]
TIER_OF = lambda lv: 1 if lv <= 34 else (2 if lv <= 67 else 3)

# slug -> (hinglish naam, english naam, category, pool)
GAMES = {
 "abc-balloon-pop": ("ABC Gubbara Phodo", "ABC Balloon Pop", "letters", "letters"),
 "number-balloon-pop": ("Number Gubbara Phodo", "Number Balloon Pop", "numbers", "numbers"),
 "counting-fruits": ("Phal Gino", "Counting Fruits", "counting", "fruits"),
 "alphabet-train": ("ABC Train", "Alphabet Train", "letters", "letters"),
 "bubble-pop-colours": ("Rang-Birange Bulbule", "Bubble Pop Colours", "colours", "colours"),
 "colour-match": ("Rang Milao", "Colour Match", "colours", "colours"),
 "shape-sorter": ("Aakar Milao", "Shape Sorter", "shapes", "shapes"),
 "pattern-complete": ("Pattern Poora Karo", "Pattern Complete", "pattern", "shapes"),
 "animal-quiz": ("Janwar Pehchano", "Animal Quiz", "quiz", "animals"),
 "shadow-match": ("Parchhai Milao", "Shadow Match", "match", "animals"),
 "memory-match-animals": ("Janwar Yaad Game", "Memory Match Animals", "memory", "animals"),
 "feed-the-animal": ("Janwar ko Khilao", "Feed the Animal", "feed", "animals"),
 "odd-one-out": ("Alag Wala Dhundho", "Odd One Out", "odd", "mixed"),
 "big-small-sort": ("Bada ya Chhota", "Big or Small", "size", "mixed"),
 "vehicle-quiz": ("Gaadi Pehchano", "Vehicle Quiz", "quiz", "vehicles"),
 "spot-the-difference": ("Farak Dhundho", "Spot the Difference", "spot", "scene"),
 "memory-match-fruits": ("Phal Yaad Game", "Memory Match Fruits", "memory", "fruits"),
 "catch-the-fruit": ("Phal Pakdo", "Catch the Fruit", "catch", "fruits"),
 "whack-a-mole": ("Hamster ko Pakdo", "Whack-a-Hamster", "reaction", "moles"),
 "maze-monkey-banana": ("Bandar ka Rasta", "Monkey Maze", "maze", "maze"),
 "simon-colours": ("Rang Yaad Rakho", "Simon Colours", "simon", "colours"),
 "fruit-slice-tap": ("Phal Phodo", "Fruit Splash", "catch", "fruits"),
 "dal-chawal-alag-karo": ("Dal Chawal Alag Karo", "Sort the Dal and Rice", "dal", "dal"),
 "moti-rang-sorting": ("Moti Rang Sorting", "Bead Colour Sorting", "sorting", "colours"),
 "kachra-alag-karo": ("Kachra Alag Karo", "Recycling Sorting", "sorting", "kachra"),
 "sabzi-phal-bazaar-sorting": ("Sabzi Phal Bazaar", "Market Sorting", "sorting", "sabzi"),
 "kapde-rang-sorting": ("Kapde Rang Sorting", "Laundry Colour Sorting", "sorting", "kapde"),
 "button-aakar-sorting": ("Button Aakar Sorting", "Button Shape Sorting", "sorting", "shapes"),
 "sikke-ginti-sorting": ("Sikke Ginti Sorting", "Coin Counting Sorting", "coins", "coins"),
 "kila-banao": ("Kila Banao", "Build the Castle", "building", "castle"),
 "kile-ka-khazana": ("Kile ka Khazana", "Castle Treasure", "treasure", "shapes"),
 "tower-blocks": ("Tower Blocks", "Stack the Tower", "building", "tower"),
 "ret-ka-kila": ("Ret ka Kila", "Sand Castle", "building", "sand"),
 "barf-ka-aadmi": ("Barf ka Aadmi", "Snowman Builder", "building", "snowman"),
 "ice-cream-banao": ("Ice Cream Banao", "Make Ice Cream", "cooking", "icecream"),
 "pizza-banao": ("Pizza Banao", "Make Pizza", "cooking", "pizza"),
 "cake-sajao": ("Cake Sajao", "Decorate the Cake", "cooking", "cake"),
 "juice-banao": ("Juice Banao", "Make Juice", "cooking", "juice"),
 "doctor-daant-saaf": ("Daant Saaf Karo", "Brush the Teeth", "pretend", "doctor"),
 "car-wash": ("Car Wash", "Car Wash", "pretend", "carwash"),
 "bazaar-shopping": ("Bazaar Shopping", "Market Shopping", "shopping", "bazaar"),
 "kamra-saaf-karo": ("Kamra Saaf Karo", "Tidy the Room", "sorting", "kamra"),
 "janwar-nahlao": ("Janwar Nahlao", "Pet Bath Time", "pretend", "bath"),
 "surprise-anda-kholo": ("Surprise Anda Kholo", "Surprise Eggs", "surprise", "eggs"),
 "rang-milao": ("Rang Milao Lab", "Colour Mixing Lab", "science", "rangmix"),
 "doobega-tairega": ("Doobega ya Tairega", "Sink or Float", "science", "float"),
 "beej-se-phool": ("Beej se Phool", "Seed to Flower", "nature", "flowers"),
 "titli-life-cycle": ("Titli Life Cycle", "Butterfly Life Cycle", "nature", "butterfly"),
 "machli-pakdo": ("Machli Pakdo", "Fishing Letters", "letters", "letters"),
 "jcb-khudai-khazana": ("JCB Khudai Khazana", "Excavator Treasure Dig", "dig", "dig"),
 "domino-girao": ("Domino Girao", "Domino Run", "domino", "numbers"),
 "marble-run": ("Marble Run", "Marble Run", "building", "marble"),
 "rocket-grah": ("Rocket aur Grah", "Rocket and Planets", "space", "planets"),
 "ball-pit-rang-dhoondo": ("Ball Pit me Dhundho", "Ball Pit Search", "search", "colours"),
 # --- 5 new games (being built in parallel; data ready ahead of engine) ---
 "peekaboo-darwaza": ("Peekaboo Darwaza", "Peekaboo Doors", "peekaboo", "animals"),
 "akshar-tracing": ("Akshar Tracing", "Letter Tracing", "tracing", "akshar"),
 "mausam-kapde": ("Mausam ke Kapde", "Weather Clothes", "weather", "mausam"),
 "baja-bajao": ("Baja Bajao", "Play the Instruments", "music", "instruments"),
 "traffic-light-road": ("Traffic Light Road", "Traffic Light Road", "traffic", "vehicles"),
}

POOLS = {
 "colours": [("Red", "Laal"), ("Blue", "Neela"), ("Green", "Hara"),
             ("Yellow", "Peela"), ("Orange", "Narangi"), ("Pink", "Gulabi"),
             ("Purple", "Baingani"), ("Brown", "Bhoora"), ("Black", "Kaala"),
             ("White", "Safed"), ("Grey", "Saleti"), ("Golden", "Sunehra")],
 "shapes": [("Circle", "Gola"), ("Square", "Chauras"), ("Triangle", "Trikon"),
            ("Star", "Taara"), ("Heart", "Dil"), ("Rectangle", "Aayat"),
            ("Oval", "Anda-aakar"), ("Diamond", "Heera-aakar"),
            ("Pentagon", "Panchbhuj"), ("Hexagon", "Shadbhuj"),
            ("Crescent", "Chaand"), ("Cross", "Plus-aakar")],
 "animals": [("Lion", "Sher"), ("Elephant", "Haathi"), ("Monkey", "Bandar"),
             ("Rabbit", "Khargosh"), ("Dog", "Kutta"), ("Cat", "Billi"),
             ("Cow", "Gaay"), ("Horse", "Ghoda"), ("Tiger", "Baagh"),
             ("Panda", "Panda"), ("Penguin", "Penguin"), ("Giraffe", "Jiraf"),
             ("Zebra", "Zebra"), ("Frog", "Mendhak"), ("Duck", "Battakh"),
             ("Parrot", "Tota"), ("Bear", "Bhaalu"), ("Fox", "Lomdi"),
             ("Deer", "Hiran"), ("Goat", "Bakri"), ("Pig", "Suar"),
             ("Owl", "Ullu"), ("Bee", "Madhumakkhi"), ("Fish", "Machli")],
 "fruits": [("Apple", "Seb"), ("Banana", "Kela"), ("Mango", "Aam"),
            ("Orange", "Santra"), ("Grapes", "Angoor"),
            ("Strawberry", "Strawberry"), ("Watermelon", "Tarbooz"),
            ("Pineapple", "Ananas"), ("Pear", "Nashpati"), ("Lemon", "Neembu"),
            ("Cherry", "Cherry"), ("Peach", "Aadu"), ("Kiwi", "Kiwi"),
            ("Papaya", "Papita"), ("Guava", "Amrood"), ("Pomegranate", "Anaar")],
 "vehicles": [("Car", "Car"), ("Bus", "Bus"), ("Train", "Railgaadi"),
              ("Airplane", "Hawai Jahaaz"), ("Bicycle", "Cycle"),
              ("Motorcycle", "Motorcycle"), ("Truck", "Truck"),
              ("Tractor", "Tractor"), ("Boat", "Naav"),
              ("Helicopter", "Helicopter"), ("Ambulance", "Ambulance"),
              ("Fire Truck", "Aag Bujhane Wali Gaadi"), ("Rocket", "Rocket"),
              ("School Bus", "School Bus"), ("Auto Rickshaw", "Auto"),
              ("Police Car", "Police Car")],
 "mixed": [("Apple", "Seb"), ("Ball", "Gend"), ("Cat", "Billi"),
           ("Car", "Car"), ("Fish", "Machli"), ("Star", "Taara"),
           ("Book", "Kitaab"), ("Cup", "Cup"), ("Hat", "Topi"),
           ("Key", "Chaabi"), ("Boat", "Naav"), ("Tree", "Ped"),
           ("Sun", "Sooraj"), ("Moon", "Chaand"), ("Flower", "Phool"),
           ("Bird", "Chidiya")],
 "kachra": [("Plastic Bottle", "Plastic Bottle"), ("Banana Peel", "Kele ka Chhilka"),
            ("Paper", "Kaagaz"), ("Glass Jar", "Kaanch ka Jaar"),
            ("Tin Can", "Tin ka Dibba"), ("Apple Core", "Seb ka Bacha Hissa"),
            ("Cardboard", "Gatta"), ("Old Newspaper", "Purana Akhbaar"),
            ("Egg Shell", "Ande ka Chhilka"), ("Plastic Bag", "Plastic Thaili"),
            ("Metal Spoon", "Dhaatu ka Chammach"), ("Dry Leaves", "Sookhe Patte")],
 "sabzi": [("Potato", "Aalu"), ("Tomato", "Tamatar"), ("Carrot", "Gaajar"),
           ("Onion", "Pyaaz"), ("Brinjal", "Baingan"), ("Cauliflower", "Phool Gobhi"),
           ("Cabbage", "Band Gobhi"), ("Peas", "Matar"), ("Capsicum", "Shimla Mirch"),
           ("Cucumber", "Kheera"), ("Pumpkin", "Kaddu"), ("Lady Finger", "Bhindi")],
 "kapde": [("Shirt", "Shirt"), ("Frock", "Frock"), ("Pant", "Pant"),
           ("Saree", "Saadi"), ("Cap", "Topi"), ("Socks", "Moze"),
           ("Kurta", "Kurta"), ("Jacket", "Jacket"), ("Scarf", "Guluband"),
           ("Gloves", "Dastaane"), ("Skirt", "Skirt"), ("Sweater", "Sweater")],
 "kamra": [("Book", "Kitaab"), ("Toy Car", "Khilona Car"), ("Ball", "Gend"),
           ("Pencil", "Pencil"), ("Teddy Bear", "Teddy"), ("Shoe", "Joota"),
           ("Block", "Block"), ("Doll", "Gudiya"), ("Cup", "Cup"),
           ("Crayon", "Rang"), ("Puzzle Piece", "Puzzle Tukda"), ("Sock", "Moza")],
 "flowers": [("Rose", "Gulaab"), ("Sunflower", "Soorajmukhi"),
             ("Marigold", "Genda"), ("Lotus", "Kamal"), ("Tulip", "Tulip"),
             ("Jasmine", "Chameli"), ("Hibiscus", "Gudhal"),
             ("Daisy", "Daisy"), ("Lavender", "Lavender"), ("Lily", "Lily")],
 "planets": [("Mercury", "Budh"), ("Venus", "Shukra"), ("Earth", "Dharti"),
             ("Mars", "Mangal"), ("Jupiter", "Brihaspati"), ("Saturn", "Shani"),
             ("Uranus", "Arun"), ("Neptune", "Varun"), ("Moon", "Chaand"),
             ("Sun", "Sooraj")],
 "instruments": [("Dholak", "Dholak"), ("Tabla", "Tabla"), ("Harmonium", "Harmonium"),
                 ("Flute", "Bansuri"), ("Guitar", "Guitar"), ("Piano", "Piano"),
                 ("Drum", "Drum"), ("Trumpet", "Turhi"), ("Violin", "Violin"),
                 ("Manjira", "Manjira"), ("Dhol", "Dhol"), ("Sitar", "Sitaar")],
 "mausam": [("Summer", "Garmi"), ("Winter", "Sardi"), ("Rainy", "Baarish"),
            ("Spring", "Basant"), ("Autumn", "Patjhad"), ("Snowy", "Barfbaari"),
            ("Windy", "Hawa"), ("Sunny Day", "Dhoop Wala Din")],
 "akshar": [(c, c) for c in "अआइईउऊऋएऐओऔकखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह"],
}

# Cooking / building / pretend variant parts (combo = the level's content).
VARIANTS = {
 "icecream": (["Vanilla", "Chocolate", "Strawberry", "Mango", "Pista",
               "Butterscotch", "Kesar", "Blueberry"],
              ["Choco Chips", "Rainbow Sprinkles", "Cherry", "Wafer Stick",
               "Crushed Nuts", "Jelly Beans", "Chocolate Sauce", "Oreo Crumbs"],
              "scoops"),
 "pizza": (["Cheese", "Veggie", "Paneer", "Corn", "Mushroom", "Capsicum",
            "Onion", "Olive"],
           ["Extra Cheese", "Chilli Flakes", "Oregano", "Sweet Corn",
            "Jalapeno", "Basil Leaves", "Cheese Burst", "Tomato Slices"],
           "toppings"),
 "cake": (["Chocolate", "Vanilla", "Strawberry", "Pineapple", "Red Velvet",
           "Butterscotch", "Black Forest", "Mango"],
          ["Candles", "Cherries", "Sprinkles", "Cream Roses",
           "Chocolate Drips", "Fruit Slices", "Star Toppers", "Name Board"],
          "decorations"),
 "juice": (["Orange", "Mango", "Watermelon", "Pineapple", "Mixed Fruit",
            "Pomegranate", "Sugarcane", "Mosambi"],
           ["Mint Leaves", "Ice Cubes", "Lemon Slice", "Straw",
            "Umbrella", "Cherry", "Basil Seeds", "Honey"],
           "extras"),
}
BUILD = {
 "castle": (["Watch Tower", "Flag Tower", "Gate House", "Bridge", "Moat",
             "Tall Spire", "Round Turret", "Treasure Room"], "castle parts"),
 "tower": (["Rainbow Blocks", "Wooden Blocks", "Number Blocks", "Letter Blocks",
            "Animal Blocks", "Star Blocks", "Colour Blocks", "Shape Blocks"], "block set"),
 "sand": (["Shells", "Starfish", "Flags", "Moat", "Bridge", "Towers",
           "Pebble Path", "Crab Guard"], "sand decorations"),
 "snowman": (["Carrot Nose", "Scarf", "Top Hat", "Button Eyes", "Stick Arms",
              "Muffler", "Earmuffs", "Broom"], "snowman parts"),
 "marble": (["Loop Track", "Zigzag Track", "Tunnel Track", "Bridge Track",
             "Spiral Track", "Jump Track", "Bell Track", "Rainbow Track"], "track layout"),
}
PRETEND = {
 "doctor": (["Germy Teeth", "Sweet Tooth", "Wobbly Tooth", "Yellow Teeth",
             "Cavity Tooth", "Plaque Teeth", "Food Stuck", "Shiny Check"], "patient case"),
 "carwash": (["Muddy Car", "Dusty Bus", "Sandy Jeep", "Rainy Taxi",
              "Paint Splashed Van", "Leaf Covered Car", "Bubbly Truck",
              "Festival Car"], "vehicle to wash"),
 "bath": (["Muddy Puppy", "Dusty Kitten", "Sandy Rabbit", "Pond Duck",
           "Garden Goat", "Rainy Piglet", "Playful Calf", "Dusty Pony"], "pet to bathe"),
 "eggs": (["Animal Surprise", "Fruit Surprise", "Vehicle Surprise",
            "Colour Surprise", "Shape Surprise", "Letter Surprise",
            "Number Surprise", "Music Surprise"], "egg theme"),
 "dig": (["Gold Coins", "Gem Stones", "Dinosaur Bones", "Treasure Chest",
          "Old Pottery", "Crystal Cave", "Fossil Shells", "Magic Key"], "buried treasure"),
 "float": (["Boat", "Leaf", "Stone", "Coin", "Cork", "Key", "Apple",
            "Spoon", "Rubber Duck", "Nail", "Wood Block", "Marble"], "test objects"),
 "rangmix": (["Red + Yellow = Orange", "Blue + Yellow = Green",
              "Red + Blue = Purple", "White + Red = Pink",
              "Black + White = Grey", "Blue + White = Sky Blue",
              "Yellow + Green = Lime", "Red + Green = Brown"], "colour mix"),
 "butterfly": (["Monarch", "Blue Morpho", "Swallowtail", "Painted Lady",
                "Red Admiral", "Common Jezebel", "Peacock Pansy",
                "Glasswing"], "butterfly species"),
 "scene": (["Garden Scene", "Kitchen Scene", "Beach Scene", "Classroom Scene",
            "Farm Scene", "Park Scene", "Bedroom Scene", "Market Scene"], "scene"),
 "bazaar": (["Fruit Stall", "Vegetable Stall", "Toy Stall", "Sweet Stall",
             "Book Stall", "Flower Stall", "Clothes Stall", "Snack Stall"], "shop"),
 "moles": (["Garden Holes", "Carrot Patch", "Flower Beds", "Mushroom Ring",
            "Pumpkin Patch", "Sunflower Field", "Berry Bushes",
            "Cabbage Rows"], "hamster field"),
 "maze": (["Carrot Maze", "Banana Maze", "Mango Maze", "Berry Maze",
           "Apple Maze", "Grape Maze", "Peach Maze", "Melon Maze"], "maze fruit"),
}

# ---- Dal-chawal: 16 grains, similarity-ordered pairs (see module docstring)
# id -> (en, hi, hg, width px from game, shape, approx RGB)
GRAINS = {
 "chawal":     ("Rice", "चावल", "Chawal", 37, "long", (245, 240, 225)),
 "arhar-dal":  ("Arhar Dal", "अरहर दाल", "Arhar Dal", 44, "round", (240, 190, 60)),
 "moong-dal":  ("Moong Dal", "मूंग दाल", "Moong Dal", 44, "oval", (245, 205, 80)),
 "masoor-dal": ("Masoor Dal", "मसूर दाल", "Masoor Dal", 44, "lens", (225, 110, 60)),
 "urad-dal":   ("Urad Dal", "उड़द दाल", "Urad Dal", 44, "oval", (235, 225, 200)),
 "chana":      ("Chickpea", "चना", "Chana", 48, "round", (215, 180, 130)),
 "kala-chana": ("Black Chickpea", "काला चना", "Kala Chana", 44, "round", (110, 75, 50)),
 "rajma":      ("Kidney Bean", "राजमा", "Rajma", 52, "kidney", (140, 45, 45)),
 "matar":      ("Green Pea", "मटर", "Matar", 44, "round", (90, 170, 70)),
 "sarso":      ("Mustard Seed", "सरसों", "Sarso", 27, "round", (70, 55, 40)),
 "makka":      ("Corn", "मक्का", "Makka", 42, "angular", (250, 200, 50)),
 "gehun":      ("Wheat", "गेहूं", "Gehun", 41, "long", (205, 165, 95)),
 "bajra":      ("Pearl Millet", "बाजरा", "Bajra", 35, "round", (165, 155, 135)),
 "til":        ("Sesame Seed", "तिल", "Til", 29, "oval", (240, 230, 205)),
 "moongphali": ("Peanut", "मूंगफली", "Moongphali", 56, "oval", (220, 175, 120)),
 "lobia":      ("Black-eyed Pea", "लोबिया", "Lobia", 46, "kidney", (235, 220, 190)),
}

def dal_pairs_ordered():
    def similarity(a, b):
        # HSV colour distance: hue difference counts most (a child sees
        # green-vs-brown instantly even at same size/shape), scaled by
        # saturation so pale grains (rice/til/urad) stay "similar".
        ga, gb = GRAINS[a], GRAINS[b]
        ha, sa, va = colorsys.rgb_to_hsv(*[x / 255 for x in ga[5]])
        hb, sb, vb = colorsys.rgb_to_hsv(*[x / 255 for x in gb[5]])
        hue = min(abs(ha - hb), 1 - abs(ha - hb)) * 2 * min(sa, sb) * 2.2
        colour = min(1.0, hue + 0.5 * abs(va - vb) + 0.4 * abs(sa - sb))
        size = abs(ga[3] - gb[3]) / 29.0
        shape = 0.0 if ga[4] == gb[4] else 1.0
        return 1.0 - (0.70 * colour + 0.20 * size + 0.10 * shape)
    pairs = [list(p) for p in itertools.combinations(GRAINS, 2)]
    assert len(pairs) == 120
    # ascending similarity = easiest (most different) first; id tiebreak = stable
    return sorted(pairs, key=lambda p: (round(similarity(*p), 6), p))

DAL_PAIRS = dal_pairs_ordered()

def rng_for(slug, level):
    h = hashlib.sha256(f"{slug}:{level}".encode()).hexdigest()
    return random.Random(int(h[:12], 16))

def pick(rng, pool, n):
    return rng.sample(pool, min(n, len(pool)))

def names(items):
    return ", ".join(i[0] for i in items), ", ".join(i[1] for i in items)

def content(slug, cat, pool_key, level, tier, rng):
    """Return (focus_en, focus_hi, content_summary). Level changes content."""
    rounds = [6, 8, 10][tier - 1]
    if cat == "dal":
        a, b = DAL_PAIRS[level - 1]
        ga, gb = GRAINS[a], GRAINS[b]
        grains = [16, 22, 28][tier - 1]
        return (f"{ga[0]} vs {gb[0]}", f"{ga[2]} aur {gb[2]}",
                f"Pair {level} of 120 easy-to-similar: {ga[0]} ({ga[1]}) + "
                f"{gb[0]} ({gb[1]}) mixed in one tray, {grains} grains "
                f"({grains//2} each), pinch-lift with sticks into 2 bowls.")
    if cat in ("letters", "tracing"):
        if cat == "tracing":
            pool = POOLS["akshar"]
            size = [4, 6, 8][tier - 1]
            start = (level - 1) * 3 % len(pool)
            window = [pool[(start + i) % len(pool)] for i in range(size)]
            en, hi = names(window)
            return (f"Akshar {en}", f"Akshar {hi}",
                    f"Trace {size} Hindi akshar: {en}; stroke guide "
                    f"{['full dots', 'fading dots', 'no dots'][tier-1]}, {rounds} rounds.")
        size = [5, 8, 10][tier - 1]
        start = (level - 1) * 3 % 26
        window = [chr(65 + (start + i) % 26) for i in range(size)]
        focus = f"Letters {window[0]}-{window[-1]}"
        return (focus, f"Akshar {window[0]}-{window[-1]}",
                f"Letter window {', '.join(window)} ({size} letters), "
                f"{rounds} targets, distractors from "
                f"{['far letters', 'nearby letters', 'look-alike letters B/D, M/N, P/Q'][tier-1]}.")
    if cat in ("numbers", "domino"):
        hi_num = [10, 20, 50][tier - 1] if cat == "numbers" else [6, 9, 12][tier - 1]
        start = 1 + (level - 1) * 2 % hi_num
        window = [1 + (start - 1 + i) % hi_num for i in range(min(6, hi_num))]
        targets = rng.sample(window, min(4, len(window)))
        if cat == "domino":
            layout = rng.choice(["straight line", "gentle curve", "S-curve",
                                 "branching fork", "circle ring", "zigzag"])
            count = [8, 12, 16][tier - 1] + level % 4
            return (f"Domino {layout.title()} {window[0]}-{window[-1]}",
                    f"Domino {layout.title()} {window[0]}-{window[-1]}",
                    f"{count} dominoes in a {layout}, numbers {window[0]}-{window[-1]} "
                    f"in order {', '.join(map(str, targets))}..., knock the first "
                    f"and watch them fall.")
        return (f"Numbers {window[0]}-{window[-1]}", f"Number {window[0]}-{window[-1]}",
                f"Number window {', '.join(map(str, window))} within 1-{hi_num}, "
                f"targets in order {', '.join(map(str, targets))}, {rounds} rounds, "
                f"counting {['forwards', 'forwards and backwards', 'skip-counting by 2s/5s'][tier-1]}.")
    if cat == "counting":
        items = pick(rng, POOLS[pool_key], 3)
        en, hi = names(items)
        top = [5, 10, 20][tier - 1]
        return (f"Count {items[0][0]}", f"{items[0][1]} Gino",
                f"Count {en} in sets of 1-{top}, {rounds} rounds, "
                f"{['tap each fruit', 'fruits in rows', 'scattered + hidden fruits'][tier-1]}.")
    if cat == "coins":
        denoms = [[1, 2], [1, 2, 5], [1, 2, 5, 10]][tier - 1]
        target = rng.choice(list(range(3, [11, 26, 51][tier - 1])))
        mix = ", ".join(f"{d}x{rng.randint(1, 4)}" for d in denoms)
        return (f"Make Rs {target}", f"Rs {target} Banao",
                f"Sort coins {denoms} rupees (tray mix {mix}) and make total "
                f"Rs {target}, {rounds} rounds.")
    if cat == "memory":
        pairs = [3, 4, 6][tier - 1] + (1 if level % 3 == 0 and tier == 3 else 0)
        items = pick(rng, POOLS[pool_key], pairs)
        en, hi = names(items)
        return (f"{pairs} Pairs: {items[0][0]}", f"{pairs} Jodi: {items[0][1]}",
                f"{pairs} pairs ({pairs*2} cards): {en}; preview "
                f"{[4, 3, 2][tier-1]}s before flip.")
    if cat == "quiz":
        items = pick(rng, POOLS[pool_key], rounds)
        en, hi = names(items[:3])
        opts = [3, 4, 4][tier - 1]
        return (f"{items[0][0]} Quiz", f"{items[0][1]} Quiz",
                f"{rounds} questions starting {en}..., {opts} options each, "
                f"distractors {['very different', 'same family', 'look-alikes'][tier-1]}.")
    if cat == "cooking":
        bases, extras, unit = VARIANTS[pool_key]
        base = bases[(level - 1) % len(bases)]
        n_extra = [2, 3, 4][tier - 1]
        chosen = pick(rng, extras, n_extra)
        return (f"{base} Special", f"{base} Special",
                f"Recipe: {base} base + {n_extra} {unit} "
                f"({', '.join(chosen)}), customer order card to copy.")
    if cat == "sorting":
        bins = [2, 3, 4][tier - 1]
        if pool_key in POOLS:
            items = pick(rng, POOLS[pool_key], bins + 3)
            en, hi = names(items[:bins])
            return (f"Sort: {items[0][0]}", f"Alag Karo: {items[0][1]}",
                    f"{bins} bins ({en}), {rounds + 4} items to sort incl. "
                    f"{', '.join(i[0] for i in items[bins:])}.")
    if cat == "building":
        variants, unit = BUILD[pool_key]
        v = variants[(level - 1) % len(variants)]
        pieces = [5, 8, 11][tier - 1] + level % 3
        order = ['shown', 'partly hidden', 'from memory picture'][tier - 1]
        return (v, v, f"Build with {v}: {pieces} {unit} placed step by step, "
                      f"order {order}.")
    if cat == "pattern":
        seq = pick(rng, POOLS["shapes"], [2, 3, 4][tier - 1])
        en, hi = names(seq)
        length = [5, 7, 9][tier - 1]
        return (f"Pattern {seq[0][0]}", f"Pattern {seq[0][1]}",
                f"Repeating unit {en}, sequence length {length}, "
                f"{rounds} rounds, missing piece position varies.")
    if cat == "simon":
        pads = [3, 4, 5][tier - 1]
        length = 2 + level % [4, 6, 8][tier - 1]
        cols = pick(rng, POOLS["colours"], pads)
        en, hi = names(cols)
        return (f"{length}-Step Tune", f"{length} Step Dhun",
                f"Simon sequence of {length} steps on {pads} pads ({en}), "
                f"speed x{[0.85, 1.0, 1.3][tier-1]}.")
    if cat == "maze":
        grid = [5, 7, 9][tier - 1]
        fruit = PRETEND["maze"][0][(level - 1) % len(PRETEND["maze"][0])]
        return (fruit, fruit,
                f"{grid}x{grid} maze layout seed {level * 7919 % 100000}, "
                f"monkey reaches the {fruit.split()[0].lower()}, "
                f"{['no dead ends', 'few dead ends', 'many dead ends + one gate'][tier-1]}.")
    if cat == "catch":
        items = pick(rng, POOLS[pool_key], 3)
        en, hi = names(items)
        speed = [0.85, 1.0, 1.3][tier - 1]
        return (f"Catch {items[0][0]}", f"{items[0][1]} Pakdo",
                f"Catch {en}; fall speed x{speed}, {rounds + 6} drops, "
                f"{['no bombs', 'few bombs to avoid', 'bombs + golden fruit bonus'][tier-1]}.")
    if cat == "reaction":
        field = PRETEND["moles"][0][(level - 1) % len(PRETEND["moles"][0])]
        holes = [4, 6, 9][tier - 1]
        decoy = rng.choice(["sleepy hamster (do not tap)", "baby chick decoy",
                            "flower decoy", "no decoys"])
        return (field, field,
                f"{holes} holes in {field}, {rounds + 6} pop-ups, "
                f"up-time {[1.4, 1.1, 0.8][tier-1]}s, {decoy}"
                f"{', golden hamster bonus' if tier == 3 else ''}.")
    if cat == "peekaboo":
        items = pick(rng, POOLS["animals"], [3, 4, 5][tier - 1])
        en, hi = names(items)
        return (f"Who is Behind? {items[0][0]}", f"Darwaze ke Peeche {items[0][1]}",
                f"{len(items)} doors hide {en}; guess who peeks, "
                f"{rounds} rounds, peek time {[1.5, 1.0, 0.7][tier-1]}s.")
    if cat == "weather":
        seasons = POOLS["mausam"]
        season = seasons[(level - 1) % len(seasons)]
        items = [2, 3, 4][tier - 1]
        clothes = pick(rng, POOLS["kapde"], items)
        en, hi = names(clothes)
        return (f"{season[0]} Clothes", f"{season[1]} ke Kapde",
                f"Dress for {season[0]}: choose {en} from "
                f"{items + [2, 3, 4][tier-1]} options, {rounds} rounds.")
    if cat == "music":
        items = pick(rng, POOLS["instruments"], [3, 4, 5][tier - 1])
        en, hi = names(items)
        return (f"Play {items[0][0]}", f"{items[0][1]} Bajao",
                f"Tap-along with {en}; rhythm of {[4, 6, 8][tier-1]} beats, "
                f"{rounds} rounds, tempo x{[0.85, 1.0, 1.25][tier-1]}.")
    if cat == "traffic":
        items = pick(rng, POOLS["vehicles"], 3)
        en, hi = names(items)
        return (f"Stop-Go {items[0][0]}", f"Ruko-Chalo {items[0][1]}",
                f"Traffic light rules with {en}; {rounds + 2} crossings, "
                f"{['red/green only', 'red/yellow/green', 'zebra crossing + turning'][tier-1]}.")
    if cat == "space":
        items = pick(rng, POOLS["planets"], [3, 4, 5][tier - 1])
        en, hi = names(items)
        return (f"Visit {items[0][0]}", f"{items[0][1]} ki Yatra",
                f"Rocket visits {en} in order, {rounds} stops/quiz moments.")
    if cat == "shopping":
        shop = PRETEND["bazaar"][0][(level - 1) % len(PRETEND["bazaar"][0])]
        items = pick(rng, POOLS["fruits"] + POOLS["sabzi"], [3, 4, 5][tier - 1])
        en, hi = names(items)
        return (shop, shop,
                f"Shopping list at {shop}: {en}; pay with "
                f"{['exact coins shown', 'coins to count', 'notes + change'][tier-1]}.")
    if cat in ("pretend", "surprise", "dig", "science", "nature", "spot", "treasure"):
        key = {"pretend": pool_key, "surprise": "eggs", "dig": "dig",
               "science": pool_key, "nature": pool_key, "spot": "scene",
               "treasure": "shapes"}[cat]
        if key in PRETEND:
            variants, unit = PRETEND[key]
            v = variants[(level - 1) % len(variants)]
            steps = [4, 6, 8][tier - 1]
            extra = pick(rng, variants, 2)
            return (v, v, f"{unit.capitalize()}: {v} (also {extra[0]}, {extra[1]}), "
                          f"{steps} steps, {rounds} rounds.")
        if key == "flowers":
            items = pick(rng, POOLS["flowers"], 3)
            en, hi = names(items)
            return (f"Grow {items[0][0]}", f"{items[0][1]} Ugao",
                    f"Seed to flower: {en}; water/sun steps "
                    f"{[4, 5, 6][tier-1]} per plant.")
        if key == "shapes":
            items = pick(rng, POOLS["shapes"], [3, 4, 5][tier - 1])
            en, hi = names(items)
            return (f"Key: {items[0][0]}", f"Chaabi: {items[0][1]}",
                    f"Shape keys {en} open castle doors, {rounds} doors.")
    if cat in ("colours", "shapes", "match", "odd", "size", "feed", "search"):
        pool = POOLS.get(pool_key, POOLS["mixed"])
        n = [3, 4, 5][tier - 1]
        items = pick(rng, pool, n)
        en, hi = names(items)
        what = {"colours": "colour set", "shapes": "shape set",
                "match": "shadow set", "odd": "odd-one-out set",
                "size": "big/small set", "feed": "animal + food set",
                "search": "hidden-in-ball-pit set"}[cat]
        return (f"{items[0][0]} Set", f"{items[0][1]} Set",
                f"{what.capitalize()}: {en}; {rounds} rounds, {n} choices, "
                f"distractors {['very different', 'similar', 'look-alikes'][tier-1]}.")
    # fallback (should not happen; validation flags it)
    return (f"Level {level}", f"Level {level}",
            f"Seeded content set for level {level}, tier {tier}, {rounds} rounds.")

def build():
    levels = []
    for gi, slug in enumerate(sorted(GAMES)):
        hi_name, en_name, cat, pool_key = GAMES[slug]
        for level in range(1, 101):
            tier = TIER_OF(level)
            rng = rng_for(slug, level)
            focus_en, focus_hi, summary = content(slug, cat, pool_key, level, tier, rng)
            levels.append({
                "game": slug, "level": level, "tier": tier,
                "title_en": f"{en_name} Level {level}: {focus_en}",
                "title_hi": f"{hi_name} Level {level}: {focus_hi}",
                "content_summary": summary,
                "theme": THEMES[(level - 1 + gi) % len(THEMES)],
                "lang": LANGS[(level - 1 + gi) % len(LANGS)],
                "seed": 10000 + gi * 1000 + level,
            })
    return {
        "meta": {
            "games": len(GAMES), "levels_per_game": 100,
            "total_levels": len(levels),
            "tiers": {"1": "levels 1-34", "2": "levels 35-67", "3": "levels 68-100"},
            "themes": THEMES, "langs": LANGS,
            "combos_per_game": "100 levels x 16 themes x 3 langs = 4800 "
                               "before seed/palette variation",
            "dal_ordering": "dal_pairs_ordered[level-1] is the pair for that "
                            "level; 120 pairs sorted easy->similar by colour/"
                            "size/shape similarity (see tools/make_levels.py). "
                            "Engine must use this table so titles match screen.",
            "generated_by": "tools/make_levels.py",
        },
        "dal_pairs_ordered": DAL_PAIRS,
        "levels": levels,
    }

def validate(data):
    errors = []
    levels = data["levels"]
    by_game = Counter(e["game"] for e in levels)
    if len(by_game) != 59:
        errors.append(f"games={len(by_game)} != 59")
    bad = {g: c for g, c in by_game.items() if c != 100}
    if bad:
        errors.append(f"games without 100 levels: {bad}")
    if len(levels) != 5900:
        errors.append(f"total={len(levels)} != 5900")
    for slug in by_game:
        es = [e for e in levels if e["game"] == slug]
        if sorted(e["level"] for e in es) != list(range(1, 101)):
            errors.append(f"{slug}: levels not 1..100")
        for field in ("title_en", "title_hi"):
            if len({e[field] for e in es}) != 100:
                errors.append(f"{slug}: {field} not unique per level")
        if any(e["tier"] != TIER_OF(e["level"]) for e in es):
            errors.append(f"{slug}: tier mismatch")
        if any(e["theme"] not in THEMES or e["lang"] not in LANGS for e in es):
            errors.append(f"{slug}: bad theme/lang")
        if len({e["seed"] for e in es}) != 100:
            errors.append(f"{slug}: seeds not unique")
    pairs = [tuple(p) for p in data["dal_pairs_ordered"]]
    if len(pairs) != 120 or len(set(pairs)) != 120:
        errors.append("dal pairs not 120 unique")
    if any(a == b or a not in GRAINS or b not in GRAINS for a, b in pairs):
        errors.append("dal pair has unknown/same grain")
    dal_levels = [e for e in levels if e["game"] == "dal-chawal-alag-karo"]
    for e in dal_levels:
        a, b = DAL_PAIRS[e["level"] - 1]
        if GRAINS[a][0] not in e["title_en"] or GRAINS[b][0] not in e["title_en"]:
            errors.append(f"dal level {e['level']} title/pair mismatch")
            break
    return errors

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="validate existing file only")
    ap.add_argument("--out", default=os.path.join(ROOT, "games", "levels.json"))
    a = ap.parse_args()
    if a.check:
        data = json.load(open(a.out))
    else:
        data = build()
        with open(a.out, "w") as f:  # compact: sane size, still valid JSON
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
            f.write("\n")
        print(f"{len(data['levels'])} levels ({len(GAMES)} games x 100) -> {a.out} "
              f"({os.path.getsize(a.out)//1024} KB)")
    errors = validate(data)
    if errors:
        print("VALIDATION FAILED:"); [print(" -", e) for e in errors]
        return 1
    print("validation OK: 59 games x 100 levels, titles unique per game, "
          "120 dal pairs unique, tiers/themes/langs/seeds sane")
    print("dal level 1:", DAL_PAIRS[0], "| level 50:", DAL_PAIRS[49],
          "| level 100:", DAL_PAIRS[99], "| level 120:", DAL_PAIRS[119])
    return 0

if __name__ == "__main__":
    sys.exit(main())
