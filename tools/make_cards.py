#!/usr/bin/env python3
"""Kids learning-card generator — ABC, numbers, Hindi varnamala/matra/ginti,
rang, aakar, janwar, phal, sabzi, gaadi aur bahut kuch, kai styles me.

Examples:
  python3 tools/make_cards.py --list
  python3 tools/make_cards.py --set hindi-vyanjan --style rainbow-bold --out work/cards
  python3 tools/make_cards.py --set abc --style chalkboard --size 1080x1920 --out work/shorts
  python3 tools/make_cards.py --all --out assets/cards   # poora pre-rendered pack

Needs: Pillow (pip install pillow). Pictures ke liye CairoSVG
(pip install cairosvg) — bina uske card bina picture ke banega, text phir bhi sahi.
Fonts repo ke andar hain: Baloo 2 + Fredoka (English), Hind Bold (Devanagari).
Sab cards original code-generated hain (CC0). Hero picture priority:
repo ke 3D renders (CC0) pehle, phir sprites (CC0), Twemoji SVG icon
(CC BY 4.0) sirf last resort jab render/sprite dono na milein.
Tracing cards par purana chhota SVG icon hi rehta hai (unchanged).
Hero resolution ka hisaab: --hero-report report.json
"""
import argparse, hashlib, io, json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.environ.get("KIDS_LIBRARY_ROOT") or \
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    import cairosvg
except Exception:
    cairosvg = None

PALETTE = [(255,87,87),(255,159,67),(255,205,56),(46,204,113),(52,152,219),
           (155,89,182),(255,107,178),(26,188,156),(241,196,15),(231,76,60)]
DARK = (43,45,66)

# ---------------------------------------------------------------- data ----
# item: slug, big, sub, word, icon-stem-or-None, extra-tags, count(optional)
def I(slug,big,sub,word,icon=None,tags=(),count=0,swatch=None,shape=None):
    return dict(slug=slug,big=big,sub=sub,word=word,icon=icon,tags=list(tags),
                count=count,swatch=swatch,shape=shape)

ABC_WORDS = [
 ("A","Apple","seb","apple"),("B","Ball","gend","soccer-ball"),("C","Cat","billi","cat"),
 ("D","Dog","kutta","dog"),("E","Elephant","haathi","elephant"),("F","Fish","machli","fish"),
 ("G","Grapes","angoor","grapes"),("H","Hat","topi","top-hat"),("I","Ice Cream","ice cream","ice-cream"),
 ("J","Juice","ras","juice-box"),("K","Kite","patang","kite"),("L","Lion","sher","lion"),
 ("M","Monkey","bandar","monkey"),("N","Nest","ghonsla",None),("O","Orange","santra","orange"),
 ("P","Parrot","tota","parrot"),("Q","Queen","rani","crown"),("R","Rabbit","khargosh","rabbit"),
 ("S","Sun","suraj","sun"),("T","Tiger","bagh","tiger"),("U","Umbrella","chhata",None),
 ("V","Violin","violin","violin"),("W","Whale","whale","whale"),("X","Xylophone","xylophone",None),
 ("Y","Yo-Yo","yo-yo","yo-yo"),("Z","Zebra","zebra","zebra")]
NUM_WORDS = ["Zero","One","Two","Three","Four","Five","Six","Seven","Eight","Nine","Ten",
 "Eleven","Twelve","Thirteen","Fourteen","Fifteen","Sixteen","Seventeen","Eighteen","Nineteen","Twenty"]
HINDI_NUM = ["शून्य","एक","दो","तीन","चार","पाँच","छह","सात","आठ","नौ","दस","ग्यारह","बारह",
 "तेरह","चौदह","पंद्रह","सोलह","सत्रह","अठारह","उन्नीस","बीस"]
DEVA_DIGITS = "०१२३४५६७८९"
def deva_num(n): return "".join(DEVA_DIGITS[int(d)] for d in str(n))

SWAR = [("a","अ","अनार","anar",None),("aa","आ","आम","aam","mango"),("i","इ","इमली","imli",None),
 ("ee","ई","ईख","eekh",None),("u","उ","उल्लू","ullu","owl"),("oo","ऊ","ऊन","oon","sheep"),
 ("ri","ऋ","ऋषि","rishi",None),("e","ए","एड़ी","edi","foot"),("ai","ऐ","ऐनक","ainak","glasses"),
 ("o","ओ","ओखली","okhli",None),("au","औ","औरत","aurat","woman"),("am","अं","अंगूर","angoor","grapes"),
 ("ah","अः","दुःख","dukh",None)]
VYANJAN = [("ka","क","कबूतर","kabootar","dove"),("kha","ख","खरगोश","khargosh","rabbit"),
 ("ga","ग","गाय","gaay","cow"),("gha","घ","घड़ी","ghadi","alarm-clock"),("nga","ङ","कङ्गन","kangan",None),
 ("cha","च","चम्मच","chammach",None),("chha","छ","छतरी","chhatri",None),("ja","ज","जहाज","jahaz","ship"),
 ("jha","झ","झंडा","jhanda",None),("nya","ञ","चञ्चल","chanchal",None),("tta","ट","टमाटर","tamatar","tomato"),
 ("ttha","ठ","ठेला","thela",None),("dda","ड","डमरू","damru",None),("ddha","ढ","ढोल","dhol","drum"),
 ("nna","ण","बाण","baan","bow-and-arrow"),("ta","त","तरबूज","tarbooz","watermelon"),
 ("tha","थ","थरमस","tharmas",None),("da","द","दवात","davaat",None),("dha","ध","धनुष","dhanush","bow-and-arrow"),
 ("na","न","नल","nal",None),("pa","प","पतंग","patang","kite"),("pha","फ","फल","phal","apple"),
 ("ba","ब","बकरी","bakri","goat"),("bha","भ","भालू","bhalu","bear"),("ma","म","मछली","machli","fish"),
 ("ya","य","यज्ञ","yagya",None),("ra","र","रथ","rath",None),("la","ल","लट्टू","lattu",None),
 ("va","व","वन","van","tree"),("sha","श","शलगम","shalgam",None),("shha","ष","षट्कोण","shatkon",None),
 ("sa","स","सेब","seb","apple"),("ha","ह","हवाई जहाज","hawai-jahaz","aeroplane"),
 ("ksha","क्ष","क्षत्रिय","kshatriya",None),("tra","त्र","त्रिशूल","trishool",None),
 ("gya","ज्ञ","ज्ञानी","gyani",None)]
MATRA = [("aa-matra","ा","का","काम","kaam"),("i-matra","ि","कि","किताब","kitaab"),
 ("ee-matra","ी","की","कील","keel"),("u-matra","ु","कु","कुत्ता","kutta"),
 ("oo-matra","ू","कू","कूद","kood"),("ri-matra","ृ","कृ","कृपा","kripa"),
 ("e-matra","े","के","केला","kela"),("ai-matra","ै","कै","कैमरा","camera"),
 ("o-matra","ो","को","कोयल","koyal"),("au-matra","ौ","कौ","कौआ","kaua"),
 ("anusvaar","ं","कं","कंगन","kangan"),("visarga","ः","कः","दुःख","dukh")]

def topic(rows, tags):
    return [I(s,big,sub,word,icon,tags) for s,big,sub,word,icon in rows]

SETS = {}
SETS["abc"] = ("ABC Alphabet", [I(L.lower()+"-"+w.lower().replace(" ","-"),L,L.lower(),f"{L} for {w}",ic,
    ["abc","alphabet","akshar",w.lower(),h]) for L,w,h,ic in ABC_WORDS])
SETS["numbers"] = ("Numbers 1-20", [I(str(n),str(n),NUM_WORDS[n],f"{n} - {NUM_WORDS[n]}",None,
    ["numbers","ginti","counting",NUM_WORDS[n].lower()],count=n) for n in range(1,21)])
SETS["numbers-0-100"] = ("Numbers 0-100", [I(str(n),str(n),w,f"{n} - {w}",None,
    ["numbers","ginti","counting",w.lower()],count=min(n,20))
    for n,w in [(0,"Zero")]+[(i,NUM_WORDS[i]) for i in range(1,10)]+
    [(10,"Ten"),(20,"Twenty"),(30,"Thirty"),(40,"Forty"),(50,"Fifty"),
     (60,"Sixty"),(70,"Seventy"),(80,"Eighty"),(90,"Ninety"),(100,"Hundred")]])
SETS["hindi-swar"] = ("Hindi Swar", [I(s,b,f"{b} से {w}",f"{b} - {w}",ic,
    ["hindi","varnamala","swar",h]) for s,b,w,h,ic in SWAR])
SETS["hindi-vyanjan"] = ("Hindi Vyanjan", [I(s,b,f"{b} से {w}",f"{b} - {w}",ic,
    ["hindi","varnamala","vyanjan",h]) for s,b,w,h,ic in VYANJAN])
SETS["hindi-matra"] = ("Hindi Matra", [I(s,ex,f"क + {m} = {ex}",f"{ex} - {w}",None,
    ["hindi","matra",h]) for s,m,ex,w,h in MATRA])
SETS["hindi-ginti"] = ("Hindi Ginti 1-20", [I(str(n),deva_num(n),HINDI_NUM[n],
    f"{deva_num(n)} - {HINDI_NUM[n]}",None,["hindi","ginti","numbers"],count=n) for n in range(1,21)])

COLOURS = [("red","Red","लाल",(231,76,60)),("blue","Blue","नीला",(52,152,219)),
 ("green","Green","हरा",(46,204,113)),("yellow","Yellow","पीला",(241,196,15)),
 ("orange","Orange","नारंगी",(255,159,67)),("pink","Pink","गुलाबी",(255,107,178)),
 ("purple","Purple","बैंगनी",(155,89,182)),("brown","Brown","भूरा",(165,105,60)),
 ("black","Black","काला",(45,45,55)),("white","White","सफेद",(245,245,245)),
 ("grey","Grey","धूसर",(149,165,166)),("golden","Golden","सुनहरा",(212,175,55))]
SETS["colours"] = ("Colours / Rang", [I(s,big,sub,f"{big} - {sub}",None,
    ["colours","color","rang",s],swatch=c) for s,big,sub,c in COLOURS])
SHAPES = [("circle","Circle","गोला","circle"),("square","Square","वर्ग","square"),
 ("triangle","Triangle","त्रिभुज","triangle"),("rectangle","Rectangle","आयत","rectangle"),
 ("star","Star","तारा","star"),("heart","Heart","दिल","heart"),
 ("oval","Oval","अंडाकार","oval"),("diamond","Diamond","हीरा","diamond"),
 ("pentagon","Pentagon","पंचभुज","pentagon"),("hexagon","Hexagon","षट्भुज","hexagon")]
SETS["shapes"] = ("Shapes / Aakar", [I(s,big,sub,f"{big} - {sub}",None,
    ["shapes","aakar",s],shape=sh) for s,big,sub,sh in SHAPES])
SETS["animals"] = ("Animals / Janwar", topic([
 ("dog","Dog","कुत्ता","Dog - कुत्ता","dog"),("cat","Cat","बिल्ली","Cat - बिल्ली","cat"),
 ("cow","Cow","गाय","Cow - गाय","cow"),("elephant","Elephant","हाथी","Elephant - हाथी","elephant"),
 ("lion","Lion","शेर","Lion - शेर","lion"),("tiger","Tiger","बाघ","Tiger - बाघ","tiger"),
 ("monkey","Monkey","बंदर","Monkey - बंदर","monkey"),("rabbit","Rabbit","खरगोश","Rabbit - खरगोश","rabbit"),
 ("horse","Horse","घोड़ा","Horse - घोड़ा","horse"),("duck","Duck","बतख","Duck - बतख","duck"),
 ("fish","Fish","मछली","Fish - मछली","fish"),("parrot","Parrot","तोता","Parrot - तोता","parrot"),
 ("owl","Owl","उल्लू","Owl - उल्लू","owl"),("frog","Frog","मेंढक","Frog - मेंढक","frog"),
 ("bear","Bear","भालू","Bear - भालू","bear"),("zebra","Zebra","ज़ेबरा","Zebra - ज़ेबरा","zebra"),
 ("giraffe","Giraffe","जिराफ़","Giraffe - जिराफ़",None),("panda","Panda","पांडा","Panda - पांडा","panda"),
 ("penguin","Penguin","पेंगुइन","Penguin - पेंगुइन","penguin"),("snake","Snake","साँप","Snake - साँप","snake"),
 ("turtle","Turtle","कछुआ","Turtle - कछुआ","turtle"),("butterfly","Butterfly","तितली","Butterfly - तितली","butterfly"),
 ("goat","Goat","बकरी","Goat - बकरी","goat"),("pig","Pig","सुअर","Pig - सुअर","pig")],
 ["animals","janwar"]))
SETS["fruits"] = ("Fruits / Phal", topic([
 ("apple","Apple","सेब","Apple - सेब","apple"),("banana","Banana","केला","Banana - केला","banana"),
 ("mango","Mango","आम","Mango - आम","mango"),("orange","Orange","संतरा","Orange - संतरा","orange"),
 ("grapes","Grapes","अंगूर","Grapes - अंगूर","grapes"),("watermelon","Watermelon","तरबूज","Watermelon - तरबूज","watermelon"),
 ("pineapple","Pineapple","अनानास","Pineapple - अनानास","pineapple"),("strawberry","Strawberry","स्ट्रॉबेरी","Strawberry","strawberry"),
 ("pear","Pear","नाशपाती","Pear - नाशपाती","pear"),("peach","Peach","आड़ू","Peach - आड़ू","peach"),
 ("lemon","Lemon","नींबू","Lemon - नींबू","lemon"),("cherries","Cherries","चेरी","Cherries - चेरी","cherries"),
 ("kiwi","Kiwi","कीवी","Kiwi - कीवी","kiwi"),("coconut","Coconut","नारियल","Coconut - नारियल","coconut"),
 ("melon","Melon","खरबूजा","Melon - खरबूजा","melon"),("blueberries","Blueberries","ब्लूबेरी","Blueberries","blueberries"),
 ("avocado","Avocado","एवोकाडो","Avocado","avocado"),("papaya","Papaya","पपीता","Papaya - पपीता",None)],
 ["fruits","phal","fruit"]))
SETS["vegetables"] = ("Vegetables / Sabzi", topic([
 ("potato","Potato","आलू","Potato - आलू","potato"),("tomato","Tomato","टमाटर","Tomato - टमाटर","tomato"),
 ("carrot","Carrot","गाजर","Carrot - गाजर","carrot"),("onion","Onion","प्याज","Onion - प्याज","onion"),
 ("cucumber","Cucumber","खीरा","Cucumber - खीरा","cucumber"),("corn","Corn","मक्का","Corn - मक्का","corn"),
 ("broccoli","Broccoli","ब्रोकली","Broccoli","broccoli"),("eggplant","Brinjal","बैंगन","Brinjal - बैंगन","eggplant"),
 ("bell-pepper","Capsicum","शिमला मिर्च","Capsicum - शिमला मिर्च","bell-pepper"),
 ("garlic","Garlic","लहसुन","Garlic - लहसुन","garlic"),("mushroom","Mushroom","मशरूम","Mushroom","mushroom"),
 ("leafy-green","Spinach","पालक","Spinach - पालक","leafy-green"),("cauliflower","Cauliflower","फूलगोभी","Cauliflower - फूलगोभी",None),
 ("peas","Peas","मटर","Peas - मटर",None),("pumpkin","Pumpkin","कद्दू","Pumpkin - कद्दू",None),
 ("radish","Radish","मूली","Radish - मूली",None),("ginger","Ginger","अदरक","Ginger - अदरक",None),
 ("chilli","Chilli","मिर्च","Chilli - मिर्च",None)], ["vegetables","sabzi","veg"]))
SETS["vehicles"] = ("Vehicles / Gaadi", topic([
 ("car","Car","कार","Car - कार","car"),("bus","Bus","बस","Bus - बस","bus"),
 ("bicycle","Bicycle","साइकिल","Bicycle - साइकिल","bicycle"),("motorcycle","Motorcycle","मोटरसाइकिल","Motorcycle","motorcycle"),
 ("train","Train","रेलगाड़ी","Train - रेलगाड़ी","train"),("aeroplane","Aeroplane","हवाई जहाज","Aeroplane - हवाई जहाज","aeroplane"),
 ("ship","Ship","जहाज","Ship - जहाज","ship"),("boat","Boat","नाव","Boat - नाव","sailboat"),
 ("tractor","Tractor","ट्रैक्टर","Tractor - ट्रैक्टर","tractor"),("ambulance","Ambulance","एम्बुलेंस","Ambulance","ambulance"),
 ("fire-engine","Fire Engine","दमकल","Fire Engine - दमकल","fire-engine"),("police-car","Police Car","पुलिस कार","Police Car","police-car"),
 ("auto-rickshaw","Auto Rickshaw","ऑटो","Auto Rickshaw - ऑटो","auto-rickshaw"),
 ("helicopter","Helicopter","हेलीकॉप्टर","Helicopter","helicopter")], ["vehicles","gaadi","transport"]))
SETS["body-parts"] = ("Body Parts / Shareer", topic([
 ("eye","Eye","आँख","Eye - आँख","eye"),("ear","Ear","कान","Ear - कान","ear"),
 ("nose","Nose","नाक","Nose - नाक","nose"),("mouth","Mouth","मुँह","Mouth - मुँह","mouth"),
 ("tongue","Tongue","जीभ","Tongue - जीभ","tongue"),("tooth","Tooth","दाँत","Tooth - दाँत","tooth"),
 ("hand","Hand","हाथ","Hand - हाथ","waving-hand"),("foot","Foot","पैर","Foot - पैर","foot"),
 ("arm","Arm","बाँह","Arm - बाँह","flexed-arm"),("brain","Brain","दिमाग","Brain - दिमाग","brain"),
 ("heart","Heart","दिल","Heart - दिल","red-heart"),("head","Head","सिर","Head - सिर",None),
 ("hair","Hair","बाल","Hair - बाल",None),("neck","Neck","गर्दन","Neck - गर्दन",None),
 ("finger","Finger","उंगली","Finger - उंगली",None),("leg","Leg","टाँग","Leg - टाँग",None)],
 ["body","shareer","body-parts"]))
SETS["family"] = ("Family / Parivaar", topic([
 ("mother","Mother","माँ","Mother - माँ","woman"),("father","Father","पिता","Father - पिता","man"),
 ("baby","Baby","बच्चा","Baby - बच्चा","baby"),("boy","Boy","लड़का","Boy - लड़का","boy"),
 ("girl","Girl","लड़की","Girl - लड़की","girl"),("grandfather","Grandfather","दादा","Grandfather - दादा","old-man"),
 ("grandmother","Grandmother","दादी","Grandmother - दादी","old-woman"),("brother","Brother","भाई","Brother - भाई","boy"),
 ("sister","Sister","बहन","Sister - बहन","girl"),("family","Family","परिवार","Family - परिवार","family")],
 ["family","parivaar"]))
DAYS = [("monday","Monday","सोमवार"),("tuesday","Tuesday","मंगलवार"),("wednesday","Wednesday","बुधवार"),
 ("thursday","Thursday","गुरुवार"),("friday","Friday","शुक्रवार"),("saturday","Saturday","शनिवार"),
 ("sunday","Sunday","रविवार")]
MONTHS = [("january","January","जनवरी"),("february","February","फरवरी"),("march","March","मार्च"),
 ("april","April","अप्रैल"),("may","May","मई"),("june","June","जून"),("july","July","जुलाई"),
 ("august","August","अगस्त"),("september","September","सितंबर"),("october","October","अक्टूबर"),
 ("november","November","नवंबर"),("december","December","दिसंबर")]
SETS["days-months"] = ("Days & Months / Din-Mahine",
 [I(s,big,sub,f"{big} - {sub}","calendar" if False else None,["days","din","week"]) for s,big,sub in DAYS] +
 [I(s,big,sub,f"{big} - {sub}",None,["months","mahine","year"]) for s,big,sub in MONTHS])
OPPOSITES = [("big-small","Big / Small","बड़ा / छोटा"),("hot-cold","Hot / Cold","गरम / ठंडा"),
 ("day-night","Day / Night","दिन / रात"),("up-down","Up / Down","ऊपर / नीचे"),
 ("fast-slow","Fast / Slow","तेज / धीरे"),("happy-sad","Happy / Sad","खुश / उदास"),
 ("open-close","Open / Close","खुला / बंद"),("near-far","Near / Far","पास / दूर"),
 ("tall-short","Tall / Short","लंबा / छोटा"),("wet-dry","Wet / Dry","गीला / सूखा"),
 ("heavy-light","Heavy / Light","भारी / हल्का"),("inside-outside","Inside / Outside","अंदर / बाहर")]
SETS["opposites"] = ("Opposite Words / Ulte Shabd",
 [I(s,big,sub,f"{big} - {sub}",None,["opposites","ulta-shabd"]) for s,big,sub in OPPOSITES])
SETS["tracing-abc"] = ("Tracing ABC", SETS["abc"][1])
SETS["tracing-numbers"] = ("Tracing Numbers", SETS["numbers"][1])
SETS["tracing-hindi"] = ("Tracing Hindi Varnamala", SETS["hindi-swar"][1] + SETS["hindi-vyanjan"][1])

STYLES = ["rainbow-bold","pastel-soft","chalkboard","notebook-lines","candy-dots",
 "jungle","underwater","space-stars","farm","geometric-shapes","balloon-party",
 "photo-icon-big","tracing-outline"]
# pre-rendered pack plan: set -> styles
PACK = {
 "abc": STYLES[:8],
 "numbers": ["rainbow-bold","pastel-soft","chalkboard","candy-dots","space-stars","geometric-shapes"],
 "numbers-0-100": ["rainbow-bold","notebook-lines"],
 "hindi-swar": ["rainbow-bold","pastel-soft","chalkboard","jungle","farm","photo-icon-big"],
 "hindi-vyanjan": ["rainbow-bold","pastel-soft","chalkboard","jungle","farm","photo-icon-big"],
 "hindi-matra": ["rainbow-bold","chalkboard","notebook-lines"],
 "hindi-ginti": ["rainbow-bold","pastel-soft","candy-dots","geometric-shapes"],
 "colours": ["rainbow-bold","pastel-soft","photo-icon-big"],
 "shapes": ["rainbow-bold","geometric-shapes","photo-icon-big"],
 "animals": ["jungle","pastel-soft","photo-icon-big"],
 "fruits": ["farm","candy-dots","photo-icon-big"],
 "vegetables": ["farm","pastel-soft","photo-icon-big"],
 "vehicles": ["rainbow-bold","space-stars","photo-icon-big"],
 "body-parts": ["pastel-soft","notebook-lines","photo-icon-big"],
 "family": ["pastel-soft","balloon-party","photo-icon-big"],
 "days-months": ["rainbow-bold","notebook-lines","geometric-shapes"],
 "opposites": ["rainbow-bold","pastel-soft","geometric-shapes"],
 "tracing-abc": ["tracing-outline"], "tracing-numbers": ["tracing-outline"],
 "tracing-hindi": ["tracing-outline"],
}

# ---------------------------------------------------------------- fonts ---
_font_cache = {}
def font(size, hindi=False, bold=True):
    key = (size, hindi)
    if key not in _font_cache:
        names = (["assets/fonts/Hind-Bold.ttf","assets/fonts/Baloo2-Variable.ttf"] if hindi
                 else ["assets/fonts/Baloo2-Variable.ttf","assets/fonts/Fredoka-Variable.ttf"])
        for n in names:
            p = os.path.join(ROOT, n)
            if os.path.exists(p):
                f = ImageFont.truetype(p, size)
                try: f.set_variation_by_axes([800 if bold else 600])
                except Exception: pass
                _font_cache[key] = f; break
        else:
            _font_cache[key] = ImageFont.load_default()
    return _font_cache[key]

def is_hindi(s): return any('\u0900' <= ch <= '\u097f' for ch in str(s))

def fit_font(draw, text, max_w, start, hindi=None):
    hindi = is_hindi(text) if hindi is None else hindi
    if any('\u0966' <= ch <= '\u096f' for ch in str(text)): hindi=False  # Baloo: asli Devanagari ank
    size = start
    while size > 18:
        f = font(size, hindi)
        if draw.textlength(text, font=f) <= max_w: return f
        size -= 6
    return font(size, hindi)

def text_center(draw, cx, cy, text, f, fill, stroke=0, stroke_fill=None):
    draw.text((cx, cy), text, font=f, fill=fill, anchor="mm",
              stroke_width=stroke, stroke_fill=stroke_fill)

# ---------------------------------------------------------------- icons ---
_icon_index = None; _icon_cache = {}
def icon_path(stem):
    global _icon_index
    if not stem: return None
    if _icon_index is None:
        _icon_index = {}
        base = os.path.join(ROOT, "assets", "icons")
        for dp, _, files in os.walk(base):
            for fn in files:
                if fn.endswith(".svg"):
                    name = fn[5:-4]                      # icon-<cat>-<name>
                    _icon_index.setdefault(name.split("-",1)[-1] if False else name, os.path.join(dp,fn))
                    # also index by trailing name parts
                    parts = name.split("-")
                    for i in range(len(parts)):
                        _icon_index.setdefault("-".join(parts[i:]), os.path.join(dp,fn))
    return _icon_index.get(stem)

def icon_image(stem, px):
    if not stem or cairosvg is None: return None
    key = (stem, px)
    if key in _icon_cache: return _icon_cache[key]
    p = icon_path(stem); img = None
    if p:
        try:
            png = cairosvg.svg2png(url=p, output_width=px, output_height=px)
            img = Image.open(io.BytesIO(png)).convert("RGBA")
        except Exception:
            img = None
    _icon_cache[key] = img
    return img

# ------------------------------------------------------------- hero picture
# Realistic hero resolver: (1) 3D render, (2) sprite, (3) Twemoji SVG.
# Stem = file naam bina prefix/category ke, jaise
# assets/3d-renders/vehicles/3d-render-vehicles-airplane.webp -> 'airplane',
# assets/sprites/fruits-food/sprite-fruits-food-mango.png -> 'mango'.
# Candidate stems: item ka icon stem, uske aliases, phir item slug (+aliases).
# Slug fallback se icon=None wale giraffe/pumpkin ko bhi render mil jata hai;
# swatch/shape/counting items hero nahi lete (unka drawn/counting look hi hai).
HERO_ALIASES = {
    "aeroplane": ["airplane"], "fire-engine": ["fire-truck"],
    "train": ["train-engine", "bullet-train"], "boat": ["sailboat"],
    "watermelon": ["watermelon-slice"], "ice-cream": ["ice-cream-cone"],
    "fish": ["fish-orange"], "bus": ["school-bus"],
    "motorcycle": ["motorcycle-red"], "car": ["car-red-1"],
    "tree": ["oak-tree"], "dove": ["pigeon"], "ball": ["soccer-ball"],
}
# Jaan-boojh kar excluded assets (quality wajah, hero-report me bhi aati hai):
HERO_EXCLUDE = {
    ("sprite", "sun"): "sprite sirf halki peeli ring hai, suraj padha hi nahi jata",
    ("render", "avocado"): "render kaala blob hai, avocado padha nahi jata; sprite saaf hai",
    ("render", "mushroom"): "render ghar/chhat jaisa hai; sprite saaf mushroom hai",
}
_hero_index = None; _hero_cache = {}
def hero_index():
    global _hero_index
    if _hero_index is None:
        _hero_index = {}
        for kind, sub, prefix in [("render", "assets/3d-renders", "3d-render-"),
                                  ("sprite", "assets/sprites", "sprite-")]:
            base = os.path.join(ROOT, sub)
            for dp, _, files in os.walk(base):
                cat = os.path.basename(dp)
                for fn in sorted(files):
                    stem = os.path.splitext(fn)[0]
                    for p in (prefix + cat + "-", prefix):
                        if stem.startswith(p):
                            stem = stem[len(p):]; break
                    _hero_index.setdefault(stem, {}).setdefault(
                        kind, os.path.join(dp, fn))
    return _hero_index

def hero_candidates(item):
    stems = []
    for s in (item["icon"], item["slug"]):
        if s:
            for c in [s] + HERO_ALIASES.get(s, []):
                if c not in stems: stems.append(c)
    return stems

def resolve_hero(item):
    """-> (kind, stem, path); kind in render|sprite|svg|drawn|counting|none."""
    if item["swatch"] or item["shape"]: return ("drawn", None, None)
    if item["count"]: return ("counting", None, None)
    idx = hero_index()
    for kind in ("render", "sprite"):
        for stem in hero_candidates(item):
            path = idx.get(stem, {}).get(kind)
            if path and (kind, stem) not in HERO_EXCLUDE:
                return (kind, stem, path)
    if item["icon"] and icon_path(item["icon"]):
        return ("svg", item["icon"], icon_path(item["icon"]))
    return ("none", None, None)

def hero_image(item, px=900):
    """Resolved hero picture, alpha-trimmed RGBA, ya None."""
    kind, stem, path = resolve_hero(item)
    if kind in ("drawn", "counting", "none"): return None
    key = (kind, stem, px)
    if key in _hero_cache: return _hero_cache[key]
    img = None
    try:
        if kind == "svg":
            img = icon_image(stem, px)
        else:
            img = Image.open(path).convert("RGBA")
    except Exception:
        img = None
    if img is not None:
        bbox = img.getbbox()
        if bbox: img = img.crop(bbox)
    _hero_cache[key] = img
    return img

def paste_hero(img, hero, centre, box, u=1.0):
    """Hero ko box me fit karke bada paste karo — soft drop shadow
    (silhouette blur) + neeche ground ellipse, taaki object card par
    chipka hua na lage, zameen par khada lage."""
    scale = min(box[0] / hero.width, box[1] / hero.height)
    p = hero.resize((max(1, round(hero.width * scale)),
                     max(1, round(hero.height * scale))), Image.LANCZOS)
    if scale > 1.3:  # chhote render/sprite bade hue — halki sharpening
        p = p.filter(ImageFilter.UnsharpMask(radius=2, percent=55, threshold=2))
    x = int(centre[0] - p.width / 2); y = int(centre[1] - p.height / 2)
    # shadow sirf hero ke aas-paas ke hisse me banao/blur karo (tez bhi hai)
    m = int(34 * u)
    rx0, ry0 = max(0, x - m), max(0, y - m)
    rx1 = min(img.width, x + p.width + m)
    ry1 = min(img.height, y + p.height + int(46 * u))
    shadow = Image.new("RGBA", (rx1 - rx0, ry1 - ry0), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    gw, gh = p.width * 0.74, max(18 * u, p.height * 0.10)
    gy = y + p.height - gh * 0.35 - ry0
    sd.ellipse([centre[0] - gw / 2 - rx0, gy, centre[0] + gw / 2 - rx0, gy + gh],
               fill=(20, 20, 40, 95))
    sil = Image.new("RGBA", p.size, (20, 20, 40, 0))
    sil.putalpha(p.getchannel("A").point(lambda a: int(a * 0.38)))
    shadow.alpha_composite(sil, (x - rx0, y + int(16 * u) - ry0))
    shadow = shadow.filter(ImageFilter.GaussianBlur(max(2, int(9 * u))))
    img.paste(shadow, (rx0, ry0), shadow)
    img.paste(p, (x, y), p)
    return p.size

def hero_report():
    """PACK ke hisaab se per-set hero resolution: pehle (sirf SVG/none)
    vs ab (render/sprite/svg/...). Cards = items x styles."""
    report = {}
    for set_name, styles in PACK.items():
        before, after, items = {}, {}, []
        for item in SETS[set_name][1]:
            if set_name.startswith("tracing-"):
                kind = "svg" if item["icon"] and icon_path(item["icon"]) else "none"
                b_kind = a_kind = kind; stem = item["icon"]
            else:
                if item["swatch"] or item["shape"]: b_kind = "drawn"
                elif item["count"]: b_kind = "counting"
                elif item["icon"] and icon_path(item["icon"]): b_kind = "svg"
                else: b_kind = "none"
                a_kind, stem, _ = resolve_hero(item)
            for d, k in ((before, b_kind), (after, a_kind)):
                d[k] = d.get(k, 0) + len(styles)
            items.append(dict(slug=item["slug"], icon=item["icon"],
                              before=b_kind, after=a_kind, stem=stem))
        report[set_name] = dict(styles=styles, cards=len(items) * len(styles),
                                before=before, after=after, items=items)
    return report

# ------------------------------------------------------------ backgrounds -
def gradient(w,h,top,bottom):
    img = Image.new("RGB",(1,h))
    for y in range(h):
        t = y/max(h-1,1)
        img.putpixel((0,y), tuple(int(top[i]+(bottom[i]-top[i])*t) for i in range(3)))
    return img.resize((w,h))

def bg(style,w,h,seed):
    rnd = random.Random(seed); d_img = None
    if style=="rainbow-bold":
        img = Image.new("RGB",(w,h),(255,253,245)); d=ImageDraw.Draw(img,"RGBA")
        bw = w//len(PALETTE)+2
        for i,c in enumerate(PALETTE):
            d.rectangle([i*bw,0,(i+1)*bw,h//14],fill=c)
            d.rectangle([i*bw,h-h//14,(i+1)*bw,h],fill=c)
        for _ in range(70):
            x,y,r=rnd.randrange(w),rnd.randrange(h//10,h-h//10),rnd.randrange(4,13)
            d.ellipse([x-r,y-r,x+r,y+r],fill=PALETTE[rnd.randrange(len(PALETTE))]+(70,))
        return img,(255,255,255),DARK
    if style=="pastel-soft":
        img=gradient(w,h,(255,240,246),(224,242,255)); d=ImageDraw.Draw(img,"RGBA")
        for _ in range(26):
            x,y,r=rnd.randrange(w),rnd.randrange(h),rnd.randrange(24,90)
            d.ellipse([x-r,y-r,x+r,y+r],fill=PALETTE[rnd.randrange(len(PALETTE))]+(38,))
        d.rounded_rectangle([w*.05,h*.07,w*.95,h*.93],radius=48,fill=(255,255,255,235))
        return img,(255,255,255),DARK
    if style=="chalkboard":
        img=gradient(w,h,(38,84,66),(28,64,50)); d=ImageDraw.Draw(img,"RGBA")
        for _ in range(500):
            x,y=rnd.randrange(w),rnd.randrange(h)
            d.point((x,y),fill=(255,255,255,26))
        for x in range(28,w-28,26):
            d.line([x,26,x+13,26],fill=(255,255,255,190),width=4)
            d.line([x,h-26,x+13,h-26],fill=(255,255,255,190),width=4)
        return img,None,(255,255,240)
    if style=="notebook-lines":
        img=Image.new("RGB",(w,h),(255,255,252)); d=ImageDraw.Draw(img)
        for y in range(h//9,h,h//11): d.line([0,y,w,y],fill=(168,204,240),width=3)
        d.line([w//11,0,w//11,h],fill=(255,150,150),width=4)
        return img,None,DARK
    if style=="candy-dots":
        img=gradient(w,h,(255,214,232),(255,240,214)); d=ImageDraw.Draw(img,"RGBA")
        for _ in range(90):
            x,y,r=rnd.randrange(w),rnd.randrange(h),rnd.randrange(8,30)
            d.ellipse([x-r,y-r,x+r,y+r],fill=PALETTE[rnd.randrange(len(PALETTE))]+(120,))
        return img,(255,255,255),DARK
    if style=="jungle":
        img=gradient(w,h,(190,242,190),(74,160,90)); d=ImageDraw.Draw(img,"RGBA")
        for i in range(46):
            x=rnd.randrange(-40,w); y=h-rnd.randrange(0,h//4); r=rnd.randrange(36,110)
            d.ellipse([x-r,y-r//2,x+r,y+r//2],fill=(34,120,60,150))
            d.ellipse([x-r,y-r//3,x+r//2,y+r//3],fill=(52,160,80,150))
        for _ in range(14):
            x,y=rnd.randrange(w),rnd.randrange(h//3)
            d.ellipse([x-16,y-9,x+16,y+9],fill=(255,240,150,190))
        return img,(255,255,255),DARK
    if style=="underwater":
        img=gradient(w,h,(120,210,250),(20,90,180)); d=ImageDraw.Draw(img,"RGBA")
        for _ in range(70):
            x,y,r=rnd.randrange(w),rnd.randrange(h),rnd.randrange(5,30)
            d.ellipse([x-r,y-r,x+r,y+r],outline=(255,255,255,170),width=3)
        for x in range(0,w,64):
            d.ellipse([x,h-46,x+90,h+30],fill=(255,224,150,255))
        return img,(255,255,255),(10,50,90)
    if style=="space-stars":
        img=gradient(w,h,(24,24,72),(58,30,110)); d=ImageDraw.Draw(img,"RGBA")
        for _ in range(170):
            x,y,r=rnd.randrange(w),rnd.randrange(h),rnd.randrange(1,5)
            d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,210,230))
        d.ellipse([w-230,50,w-70,210],fill=(255,170,90,255))
        d.ellipse([w-265,118,w-35,158],outline=(255,215,150,255),width=12)
        d.ellipse([60,h-190,190,h-60],fill=(240,240,235,255))
        return img,None,(255,255,255)
    if style=="farm":
        img=gradient(w,h,(170,225,255),(235,250,220)); d=ImageDraw.Draw(img,"RGBA")
        d.ellipse([w-210,40,w-70,180],fill=(255,214,64,255))
        for cx,cy in [(180,110),(430,80),(760,120)]:
            for dx,dy,r in [(0,0,56),(52,8,44),(-52,10,42)]:
                d.ellipse([cx+dx-r,cy+dy-r//2,cx+dx+r,cy+dy+r//2],fill=(255,255,255,240))
        d.rectangle([0,h*0.76,w,h],fill=(96,190,90,255))
        for x in range(30,w,120):
            d.rectangle([x,h*0.72,x+18,h*0.86],fill=(160,105,60,255))
        d.rectangle([0,h*0.76,w,h*0.79],fill=(180,120,70,255))
        return img,(255,255,255),DARK
    if style=="geometric-shapes":
        img=Image.new("RGB",(w,h),(252,252,255)); d=ImageDraw.Draw(img,"RGBA")
        for _ in range(34):
            x,y,s=rnd.randrange(w),rnd.randrange(h),rnd.randrange(22,74)
            c=PALETTE[rnd.randrange(len(PALETTE))]+(105,); k=rnd.randrange(3)
            if k==0: d.ellipse([x,y,x+s,y+s],fill=c)
            elif k==1: d.rectangle([x,y,x+s,y+s],fill=c)
            else: d.polygon([(x,y+s),(x+s//2,y),(x+s,y+s)],fill=c)
        return img,(255,255,255),DARK
    if style=="balloon-party":
        img=gradient(w,h,(255,243,214),(255,220,240)); d=ImageDraw.Draw(img,"RGBA")
        for _ in range(16):
            x,y=rnd.randrange(50,w-50),rnd.randrange(50,h//2); c=PALETTE[rnd.randrange(len(PALETTE))]
            d.ellipse([x-42,y-54,x+42,y+54],fill=c+(225,))
            d.line([x,y+54,x+rnd.randrange(-24,25),y+150],fill=(120,120,140,200),width=3)
        for _ in range(80):
            x,y=rnd.randrange(w),rnd.randrange(h)
            d.rectangle([x,y,x+12,y+5],fill=PALETTE[rnd.randrange(len(PALETTE))]+(190,))
        return img,(255,255,255),DARK
    if style=="photo-icon-big":
        img=Image.new("RGB",(w,h),(255,255,255))
        return img,None,DARK
    if style=="tracing-outline":
        img=Image.new("RGB",(w,h),(255,255,255)); d=ImageDraw.Draw(img)
        for y in (h*0.34,h*0.62,h*0.90):
            for x in range(60,w-60,34): d.line([x,y,x+18,y],fill=(190,200,220),width=3)
        return img,None,DARK
    img=Image.new("RGB",(w,h),(255,255,255)); return img,None,DARK

def draw_shape(d, shape, cx, cy, r, fill):
    if shape=="circle": d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=fill)
    elif shape=="oval": d.ellipse([cx-r*1.35,cy-r*.8,cx+r*1.35,cy+r*.8],fill=fill)
    elif shape=="square": d.rectangle([cx-r,cy-r,cx+r,cy+r],fill=fill)
    elif shape=="rectangle": d.rectangle([cx-r*1.4,cy-r*.75,cx+r*1.4,cy+r*.75],fill=fill)
    elif shape=="triangle": d.polygon([(cx,cy-r),(cx-r,cy+r),(cx+r,cy+r)],fill=fill)
    elif shape=="diamond": d.polygon([(cx,cy-r*1.2),(cx+r*.85,cy),(cx,cy+r*1.2),(cx-r*.85,cy)],fill=fill)
    elif shape in ("pentagon","hexagon"):
        n=5 if shape=="pentagon" else 6
        d.polygon([(cx+r*math.cos(-math.pi/2+i*2*math.pi/n),
                    cy+r*math.sin(-math.pi/2+i*2*math.pi/n)) for i in range(n)],fill=fill)
    elif shape=="star":
        pts=[]
        for i in range(10):
            rr=r if i%2==0 else r*.45; a=-math.pi/2+i*math.pi/5
            pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
        d.polygon(pts,fill=fill)
    elif shape=="heart":
        d.ellipse([cx-r,cy-r*.75,cx,cy+r*.25],fill=fill)
        d.ellipse([cx,cy-r*.75,cx+r,cy+r*.25],fill=fill)
        d.polygon([(cx-r*.92,cy),(cx+r*.92,cy),(cx,cy+r*1.15)],fill=fill)

def render(set_name, item, style, size=(1280,720)):
    w,h = size; portrait = h>w
    label = SETS[set_name][0]
    seed = int(hashlib.md5(f"{set_name}{item['slug']}{style}".encode()).hexdigest()[:8],16)
    accent = PALETTE[seed % len(PALETTE)]
    img, panel, ink = bg(style,w,h,seed)
    d = ImageDraw.Draw(img,"RGBA")
    u = min(w,h)/720.0
    # header pill
    hf = fit_font(d,label,w*0.62,int(44*u)+10)
    tw = d.textlength(label,font=hf)
    pill = accent if style not in ("chalkboard","space-stars") else (255,205,56)
    hcx = w*0.28 if style=="photo-icon-big" and not portrait else w/2
    d.rounded_rectangle([hcx-tw/2-34*u,26*u,hcx+tw/2+34*u,26*u+72*u],radius=int(36*u),fill=pill)
    text_center(d,hcx,26*u+37*u,label,hf,(255,255,255) if pill!= (255,205,56) else DARK)
    big, sub, word = item["big"], item["sub"], item["word"]
    if style=="tracing-outline":
        # tracing unchanged: purana chhota SVG icon hi, hero resolver nahi
        icon = icon_image(item["icon"], int(430*u)) if item["icon"] else None
        f = fit_font(d,big,w*0.5,int(300*u))
        text_center(d,w*0.30,h*0.33,big,f,accent)
        if icon:
            ic=icon.resize((int(250*u),int(250*u))); img.paste(ic,(int(w*0.76),int(h*0.05)),ic); d=ImageDraw.Draw(img,"RGBA")
        for row,yy in enumerate((0.52,0.80)):
            for i in range(4):
                text_center(d,w*(0.16+i*0.23),h*yy,big,fit_font(d,big,w*0.2,int(190*u)),
                            (255,255,255),stroke=max(2,int(3*u)),stroke_fill=(150,165,195))
        text_center(d,w/2,h*0.94,word,fit_font(d,word,w*0.8,int(52*u)),ink)
        return img
    hero = hero_image(item)
    if style=="photo-icon-big" and not portrait:
        d.rectangle([w*0.56,0,w,h],fill=accent)
        for _ in range(40):
            rnd=random.Random(seed+_); x,y=rnd.randrange(int(w*.58),w),rnd.randrange(h)
            d.ellipse([x-14,y-14,x+14,y+14],fill=(255,255,255,60))
        if item["swatch"]:
            d.ellipse([w*.63,h*.18,w*.93,h*.78],fill=item["swatch"],outline=(255,255,255),width=10)
        elif item["shape"]:
            draw_shape(d,item["shape"],w*.78,h*.48,int(190*u),(255,255,255))
        elif hero:
            # hero BIG: accent panel ka ~90% chauda, card height ka ~62%
            paste_hero(img,hero,(w*.78,h*.47),(w*.40,h*.62),u)
            d=ImageDraw.Draw(img,"RGBA")
        text_center(d,w*.28,h*.40,big,fit_font(d,big,w*.5,int(250*u)),accent)
        text_center(d,w*.28,h*.66,sub,fit_font(d,sub,w*.5,int(96*u)),ink)
        text_center(d,w*.28,h*.86,word,fit_font(d,word,w*.52,int(58*u)),ink)
        return img
    # generic layout: text bayein, hero dayein bada (40% chauda x 60% uncha)
    has_pic = bool(hero or item["swatch"] or item["shape"])
    cx = w*0.32 if has_pic and not portrait else w/2
    cy = h*0.42 if not portrait else h*0.34
    if panel:
        d.rounded_rectangle([w*.07,h*.17,w*.93,h*.93],radius=int(44*u),fill=panel+(238,))
    if hero and not portrait:
        paste_hero(img,hero,(w*0.755,h*0.45),(w*0.40,h*0.60),u)
        d=ImageDraw.Draw(img,"RGBA")
    elif hero and portrait:
        paste_hero(img,hero,(w/2,h*0.615),(w*0.76,h*0.32),u)
        d=ImageDraw.Draw(img,"RGBA")
    bf = fit_font(d,big,(w*0.46 if hero and not portrait else
                         w*0.52 if cx!=w/2 else w*0.84),int((300 if len(big)<=3 else 190)*u))
    outline = (255,255,255) if style in ("chalkboard","space-stars","underwater") else None
    text_center(d,cx,cy,big,bf,accent if style!="chalkboard" else (255,240,170),
                stroke=int(6*u) if outline else 0,stroke_fill=outline)
    if item["swatch"] or item["shape"]:
        sx,sy=(w*0.78,h*0.46) if not portrait else (w/2,h*0.62)
        d.ellipse([sx-150*u,sy+150*u,sx+150*u,sy+196*u],fill=(20,20,40,70))
    if item["swatch"]:
        sx,sy=(w*0.78,h*0.46) if not portrait else (w/2,h*0.62)
        r=int(175*u); d.ellipse([sx-r,sy-r,sx+r,sy+r],fill=item["swatch"],
                                 outline=(255,255,255),width=int(10*u))
    if item["shape"]:
        sx,sy=(w*0.78,h*0.46) if not portrait else (w/2,h*0.62)
        draw_shape(d,item["shape"],sx,sy,int(175*u),accent)
    if item["count"]:
        n=item["count"]; cols = 5 if n>5 else n; rows=math.ceil(n/cols)
        cell = 86 if rows<=2 else 60
        star = icon_image("star",int((cell-12)*u))
        x0,y0 = (w*0.60,h*0.60) if not portrait else (w*0.16,h*0.58)
        for i in range(n):
            x=x0+(i%cols)*int(cell*u); y=y0+(i//cols)*int(cell*u)
            if star: img.paste(star,(int(x),int(y)),star)
            else: d.ellipse([x,y,x+60*u,y+60*u],fill=accent)
        d=ImageDraw.Draw(img,"RGBA")
    sy = h*0.74 if not portrait else (h*0.82 if has_pic else h*0.66)
    text_center(d,cx if not portrait else w/2,sy,sub,
                fit_font(d,sub,w*0.46 if hero and not portrait else w*0.56,int(92*u)),ink)
    text_center(d,w/2,h*0.885,word,fit_font(d,word,w*0.86,int(60*u)),ink)
    return img

def card_filename(set_name,item,style):
    return f"card-{set_name}-{style}-{item['slug']}.webp"

def generate(set_name,style,out_dir,size=(1280,720),quality=82):
    os.makedirs(out_dir,exist_ok=True); made=[]
    for item in SETS[set_name][1]:
        img = render(set_name,item,style,size)
        fn = card_filename(set_name,item,style); path=os.path.join(out_dir,fn)
        img.save(path,"WEBP",quality=quality,method=4)
        made.append((path,item))
    return made

def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set",choices=sorted(SETS)); ap.add_argument("--style",choices=STYLES,default="rainbow-bold")
    ap.add_argument("--size",default="1280x720"); ap.add_argument("--out",default="work/cards")
    ap.add_argument("--all",action="store_true",help="poora pre-rendered pack (PACK plan)")
    ap.add_argument("--hero-report",metavar="PATH",
                    help="hero resolution before/after JSON yahan likho")
    ap.add_argument("--list",action="store_true")
    a=ap.parse_args()
    if a.list:
        print("Sets:"); [print(f"  {k}: {v[0]} ({len(v[1])} cards)") for k,v in SETS.items()]
        print("Styles:",", ".join(STYLES)); return 0
    w,h=(int(x) for x in a.size.lower().split("x"))
    total=0
    if a.all:
        for s,styles in PACK.items():
            for st in styles:
                made=generate(s,st,os.path.join(a.out,s,st),(w,h)); total+=len(made)
                print(s,st,len(made))
    elif a.set:
        made=generate(a.set,a.style,a.out,(w,h)); total=len(made)
        print(f"{total} cards -> {a.out}")
    else:
        ap.print_help(); return 2
    print("TOTAL",total)
    if a.hero_report:
        report = hero_report()
        with open(a.hero_report,"w",encoding="utf-8") as f:
            json.dump(report,f,ensure_ascii=False,indent=1)
        for s,r in report.items():
            print(f"HERO {s}: before={r['before']} after={r['after']}")
        print("hero report ->",a.hero_report)
    return 0

if __name__=="__main__":
    sys.exit(main())
