/* Kids Library shared game engine. Original code, offline, no dependencies.
   Deterministic: seeded RNG + game-time step(ms) for video rendering. */
(function(){
'use strict';
const q=new URLSearchParams(location.search);
const THEMES={
 jungle:{bg:'bg-jungle.png',accent:'#16a34a',title:'#14532d',border:'#84cc16',decor:'leaves'},
 underwater:{bg:'bg-underwater.png',accent:'#0284c7',title:'#075985',border:'#22d3ee',decor:'bubbles'},
 'space-stars':{bg:'bg-stars-night.png',accent:'#8b5cf6',title:'#312e81',border:'#facc15',decor:'stars'},
 farm:{bg:'bg-farm.png',accent:'#ea580c',title:'#9a3412',border:'#fbbf24',decor:'sun'},
 beach:{bg:'bg-beach.png',accent:'#0891b2',title:'#155e75',border:'#fde047',decor:'waves'},
 snow:{bg:'bg-snow.png',accent:'#38bdf8',title:'#1e40af',border:'#e0f2fe',decor:'snow'},
 candy:{bg:'bg-confetti.png',accent:'#ec4899',title:'#9d174d',border:'#f9a8d4',decor:'candy'},
 rainbow:{bg:'bg-rainbow.png',accent:'#f97316',title:'#7c2d12',border:'#facc15',decor:'rainbow'},
 classroom:{bg:'bg-classroom-board.png',accent:'#0f766e',title:'#134e4a',border:'#fde68a',decor:'chalk'},
 'city-road':{bg:'bg-road-city.png',accent:'#2563eb',title:'#1e3a8a',border:'#facc15',decor:'road'},
 sunset:{bg:'bg-sunset.png',accent:'#f97316',title:'#7c2d12',border:'#fdba74',decor:'sun'},
 night:{bg:'bg-stars-night.png',accent:'#6366f1',title:'#111827',border:'#c7d2fe',decor:'moon'},
 park:{bg:'bg-grass-park.png',accent:'#22c55e',title:'#166534',border:'#bef264',decor:'grass'},
 desert:{bg:'bg-beach.png',accent:'#d97706',title:'#92400e',border:'#fcd34d',decor:'dunes',filter:'sepia(.45) saturate(1.3) hue-rotate(-12deg)'},
 mountain:{bg:'bg-snow.png',accent:'#64748b',title:'#334155',border:'#bae6fd',decor:'peaks',filter:'saturate(.75) brightness(1.05)'},
 festival:{bg:'bg-balloons.png',accent:'#db2777',title:'#831843',border:'#fbbf24',decor:'balloons'}};
const PALETTES={rainbow:['#f97316','#7c3aed'],ocean:['#0284c7','#075985'],
 candy:['#ec4899','#9d174d'],forest:['#16a34a','#14532d'],
 royal:['#8b5cf6','#312e81'],sunny:['#f59e0b','#b45309']};
const params={autoplay:q.get('autoplay')==='1',render:q.get('render')==='1',
  seed:parseInt(q.get('seed')||'123',10)||123,speed:parseFloat(q.get('speed')||'1')||1,
  theme:(q.get('theme')||q.get('bg')||'').toLowerCase(),
  palette:(q.get('palette')||'').toLowerCase(),
  lang:(q.get('lang')||'hinglish').toLowerCase(),
  levelRaw:Math.min(100,Math.max(1,parseInt(q.get('level')||'1',10)||1))};
/* 100 levels: raw level 1..100, difficulty tier 1..3 purani game logic ke liye.
   1-34 -> tier 1, 35-67 -> tier 2, 68-100 -> tier 3. */
params.level=params.levelRaw<=34?1:(params.levelRaw<=67?2:3);
if(!THEMES[params.theme])params.theme='';
if(!PALETTES[params.palette])params.palette='';
if(['en','hi','hinglish'].indexOf(params.lang)<0)params.lang='hinglish';
/* levelRaw RNG me mix: har level par content/order deterministic alag,
   same seed+level = same content. */
let s=((params.seed>>>0)^Math.imul(params.levelRaw,0x9E3779B9))>>>0||1;
let fs=((params.seed>>>0)^0x85EBCA6B^Math.imul(params.levelRaw,0x27D4EB2F))>>>0||7;
function fxRng(){fs|=0;fs=fs+0x6D2B79F5|0;let t=Math.imul(fs^fs>>>15,1|fs);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}
function rng(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}
const SFX={pop:'../../sfx/01-pop-click/sfx-pop-002_pluck-2_kenney_cc0.mp3',
 click:'../../sfx/01-pop-click/sfx-pop-001_click-1_kenney_cc0.mp3',
 ding:'../../sfx/03-ding-correct-celebration/sfx-ding-001_confirmation-1_kenney_cc0.mp3',
 cheer:'../../sfx/03-ding-correct-celebration/sfx-ding-005_power-up-1_kenney_cc0.mp3',
 boing:'../../sfx/04-boing-funny-cartoon/sfx-boing-011_low-down_kenney_cc0.mp3',
 wrong:'../../sfx/04-boing-funny-cartoon/sfx-boing-001_error-1_kenney_cc0.mp3',
 whoosh:'../../sfx/02-whoosh-transition/sfx-whoosh-001_maximize-sweep-1_kenney_cc0.mp3',
 magic:'../../sfx/08-magic-sparkle/sfx-magic-001_power-up-9-magic_kenney_cc0.mp3'};
let stage,play,promptEl,scoreEl,cursor,finishEl,mascotEl,ambientEl,comboEl;
const state={score:0,total:0,done:false,time:0,ready:false,finishedAt:0,streak:0,level:params.levelRaw};
let tickers=[],timers=[],particles=[],flyers=[],ambient=[],botQueue=[],botBusy=false,cursorPos={x:640,y:430},cursorAnim=null,trailAt=0;
function el(tag,cls,html,parent){const e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;(parent||play).appendChild(e);return e;}

/* 3D-render / sprite resolver: emoji-icon ki jagah asli 3D type visual.
   Jo naam 3d-renders me hai wahi milega, phir sprite, phir purana SVG icon. */
const RENDERS={"animals": ["ant", "bear", "bee", "butterfly", "camel", "cat", "chick", "cow", "deer", "dog", "donkey", "duck", "eagle", "elephant", "fish", "fox", "frog", "giraffe", "goat", "horse", "kangaroo", "lion", "monkey", "mouse", "octopus", "owl", "panda", "parrot", "penguin", "pig", "pigeon", "rabbit", "sheep", "snake", "tiger", "turtle", "whale", "zebra"], "fruits-food": ["apple", "avocado", "banana", "bell-pepper", "birthday-cake", "bread", "broccoli", "carrot", "cheese", "cherries", "chilli", "coconut", "cookie", "corn", "cucumber", "donut", "egg", "eggplant", "garlic", "ginger", "grapes", "ice-cream", "kiwi", "lemon", "mango", "onion", "orange", "papaya", "peach", "pear", "pineapple", "potato", "pumpkin", "radish", "strawberry", "tomato", "watermelon"], "nature": ["bush", "cactus", "campfire", "grass", "lily-pad", "log", "mushroom", "oak-tree", "palm-tree", "pine-tree", "purple-flower", "red-flower", "rock", "sunflower", "tree", "yellow-flower"], "objects-tools": ["axe", "barrel", "bathtub", "bed", "bookcase", "books", "bottle", "bucket", "chair", "computer", "drum", "fridge", "hammer", "hoe", "kite", "lamp", "laptop", "potted-plant", "radio", "shovel", "soccer-ball", "sofa", "table", "tent", "treasure-chest", "tv", "violin"], "vehicles": ["airplane", "ambulance", "bicycle", "bullet-train", "bus", "car", "fire-truck", "helicopter", "motorcycle", "police-car", "race-car", "rocket", "sailboat", "school-bus", "ship", "spaceship", "taxi", "tractor", "train-engine", "truck", "van"]};
const SPRITES={"animals": ["bear", "buffalo", "chick", "chicken", "cow", "crocodile", "dog", "duck", "elephant", "frog", "giraffe", "goat", "gorilla", "hippo", "horse", "monkey", "moose", "narwhal", "owl", "panda", "parrot", "penguin", "pig", "rabbit", "rhino", "sloth", "snake", "walrus", "whale", "zebra", "fish-blue", "fish-brown", "fish-green", "fish-grey", "fish-grey-long-a", "fish-grey-long-b", "fish-orange", "fish-pink", "fish-red"], "vehicles": ["car-black-1", "car-black-2", "car-black-3", "car-black-small", "motorcycle-black", "car-blue-1", "car-blue-2", "car-blue-3", "car-blue-small", "motorcycle-blue", "car-green-1", "car-green-2", "car-green-3", "car-green-small", "motorcycle-green", "car-red-1", "car-red-2", "car-red-3", "car-red-small", "motorcycle-red", "car-yellow-1", "car-yellow-2", "car-yellow-3", "car-yellow-small", "motorcycle-yellow"], "nature": ["bush-1", "bush-2", "bush-3", "bush-4", "bush-orange-1", "bush-orange-2", "cactus-1", "cactus-2", "cactus-3", "cloud-1", "cloud-2", "cloud-3", "cloud-4", "cloud-5", "fence", "fence-iron", "house-1", "house-2", "house-small-1", "house-small-2", "moon", "moon-full", "sun", "tree", "tree-dead", "tree-frozen", "tree-long", "tree-long-orange", "tree-orange", "tree-palm", "tree-pine", "tree-pine-snow", "tree-small-green-1", "tree-small-green-2", "tree-small-orange-1", "tree-snow", "castle-small", "pyramid", "tower", "tower-small", "seaweed-green-a", "seaweed-orange-a", "seaweed-pink-a", "bubble-a", "rock-a"], "objects-tools": ["drill", "paintbrush", "tape-measure", "utility-knife", "hand-saw", "axe", "shovel", "hammer", "pencil", "pen", "paint-palette", "open-book", "orange-book", "red-book", "folder", "document", "video-camera", "camera", "camera-lens", "laptop", "computer-monitor", "keyboard", "computer-mouse", "mobile-phone", "smartphone", "music-player", "tablet", "handheld-game", "usb-drive", "calculator", "retro-game-controller", "game-controller", "microphone", "headphones", "pill", "syringe", "thermometer", "toothbrush", "bandage", "bone", "first-aid-kit", "science-flask", "stethoscope", "microscope", "cooking-pot", "frying-pan", "drinking-glass", "mug", "coffee-pot", "teapot", "bowl", "fork", "knife", "spatula", "blender", "toaster", "rolling-pin", "briefcase", "suitcase", "handbag", "steering-wheel", "keys", "wallet", "money-notes", "coin", "compass", "barrel-blue", "barrel-red", "barrier-red", "barrier-white", "cone-straight", "lights", "tent-blue", "tent-red", "tires-red", "tires-white"], "characters-shapes": ["blue-circle-character", "blue-square-character", "blue-rhombus-character", "blue-squircle-character", "green-circle-character", "green-square-character", "green-rhombus-character", "green-squircle-character", "pink-circle-character", "pink-square-character", "pink-rhombus-character", "pink-squircle-character", "purple-circle-character", "purple-square-character", "purple-rhombus-character", "purple-squircle-character", "red-circle-character", "red-square-character", "red-rhombus-character", "red-squircle-character", "yellow-circle-character", "yellow-square-character", "yellow-rhombus-character", "yellow-squircle-character", "face-a", "face-b", "face-c", "face-d", "face-e", "face-f", "face-g", "face-h", "face-i", "face-j", "face-k", "face-l", "boy-man-idle", "boy-man-cheer", "boy-man-jump", "boy-man-run", "boy-man-walk", "boy-man-talk", "boy-man-think", "boy-man-climb", "boy-man-side", "boy-man-wide", "girl-woman-idle", "girl-woman-cheer", "girl-woman-jump", "girl-woman-run", "girl-woman-walk", "girl-woman-talk", "girl-woman-think", "girl-woman-climb", "girl-woman-side", "girl-woman-wide", "robot-blue-body", "robot-blue-jump", "robot-blue-drive", "robot-green-body", "robot-green-jump", "robot-green-drive", "robot-red-body", "robot-red-jump", "robot-red-drive", "robot-yellow-body", "robot-yellow-jump", "robot-yellow-drive"], "fruits-food": ["apple", "banana", "mango", "grapes", "green-grapes", "orange", "strawberry", "watermelon-slice", "carrot", "potato", "tomato", "pineapple", "lemon", "cherries", "pear", "peach", "coconut", "broccoli", "corn", "mushroom", "bread", "cheese", "pizza-slice", "ice-cream-cone", "birthday-cake", "fried-egg", "milk-bottle", "honey-jar", "pumpkin", "eggplant", "cucumber", "kiwi", "onion", "avocado"]};
const ALIAS={'vehicles/train':'vehicles/train-engine','vehicles/locomotive':'vehicles/train-engine',
 'vehicles/aeroplane':'vehicles/airplane','vehicles/fire-engine':'vehicles/fire-truck',
 'vehicles/rocket':'vehicles/spaceship','school-objects-tools/basket':'objects-tools/bucket',
 'school-objects-tools/books':'objects-tools/books','school-objects-tools/hammer':'objects-tools/hammer',
 'school-objects-tools/laptop':'objects-tools/laptop','school-objects-tools/television':'objects-tools/tv',
 'nature-weather/tree':'nature/tree','nature-weather/palm-tree':'nature/palm-tree',
 'nature-weather/cloud':'nature/cloud-1',
 'nature-weather/tulip':'nature/red-flower','nature-weather/seedling':'nature/grass',
 'school-objects-tools/open-book':'objects-tools/open-book',
 'school-objects-tools/pencil':'objects-tools/pencil',
 'school-objects-tools/coin':'objects-tools/coin',
 'school-objects-tools/key':'objects-tools/keys',
 'school-objects-tools/old-key':'objects-tools/keys',
 'school-objects-tools/palette':'objects-tools/paint-palette',
 'school-objects-tools/notebook':'objects-tools/orange-book',
 'school-objects-tools/envelope':'objects-tools/document',
 'fruits-food/cup-with-straw':'objects-tools/drinking-glass',
 'animals/egg':'fruits-food/egg',
 'nature-weather/sun':'nature/sun','nature-weather/sunflower':'nature/sunflower',
 'nature-weather/hibiscus':'nature/red-flower','nature-weather/moon':'nature/moon',
 'nature-weather/snowflake':'nature/tree-pine-snow','nature-weather/rain-cloud':'nature/cloud-1',
 'nature-weather/snowman':'nature/tree-pine-snow','nature-weather/wave':'nature/bubble-a',
 'animals/bird':'animals/pigeon','animals/hamster':'animals/mouse',
 'school-objects-tools/soccer-ball':'objects-tools/soccer-ball',
 'school-objects-tools/gift':'objects-tools/treasure-chest',
 'fruits-food/honey':'fruits-food/honey-jar',
 'fruits-food/peanuts':'fruits-food/corn',
 'nature-weather/maple-leaf':'nature/lily-pad',
 'shapes-symbols/bell':'objects-tools/drum',
 'fruits-food/mango':'fruits-food/mango'};
function renderSrc(cat,name){
  const key=cat+'/'+name;
  if(ALIAS[key]===null)return null;
  const t=ALIAS[key]||key, tc=t.split('/')[0], tn=t.split('/').slice(1).join('/');
  if(RENDERS[tc]&&RENDERS[tc].indexOf(tn)>=0)
    return '../../assets/3d-renders/'+tc+'/3d-render-'+tc+'-'+tn+'.webp';
  if(SPRITES[tc]&&SPRITES[tc].indexOf(tn)>=0)
    return '../../assets/sprites/'+tc+'/sprite-'+tc+'-'+tn+'.png';
  if(SPRITES[cat]&&SPRITES[cat].indexOf(name)>=0)
    return '../../assets/sprites/'+cat+'/sprite-'+cat+'-'+name+'.png';
  return null;
}
function stripEmoji(t){return String(t==null?'':t)
  .replace(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\uFE0F]/gu,'')
  .replace(/\s+/g,' ').trim();}

function iconSrc(cat,name){return renderSrc(cat,name)||'../../assets/icons/'+cat+'/icon-'+cat+'-'+name+'.svg';}
function icon(cat,name,cls,parent){const i=el('img','kg-icon '+(cls||''),null,parent);i.src=iconSrc(cat,name);i.alt=name;return i;}
function sfx(name){if(params.render)return;try{const a=new Audio(SFX[name]||SFX.click);a.volume=.55;a.play().catch(()=>{});}catch(e){}}
function fit(){if(!stage)return;const k=Math.min(innerWidth/1280,innerHeight/720);stage.style.transform='scale('+k+')';}
const HUDS=['wood','cloud','chalk','ribbon','ticket','speech','road','candy','kitchen','minimal'];
const FINISHES={stars:['animals','monkey'],trophy:['objects-tools','treasure-chest'],
 fireworks:['vehicles','spaceship'],jar:['fruits-food','birthday-cake'],
 parade:['animals','elephant'],medal:['animals','lion'],cake:['fruits-food','ice-cream'],
 rocket:['vehicles','spaceship'],garden:['nature','red-flower'],ocean:['animals','fish']};
const MASCOTS=['cat','parrot','rabbit','panda','penguin','fox','elephant','giraffe','tiger','zebra','cow','duck','bee','chick','deer','pig'];
function hashStr(t){let h=0;for(let i=0;i<t.length;i++)h=(h*31+t.charCodeAt(i))>>>0;return h;}
let gameCfg={};
function init(cfg){
  cfg=cfg||{};gameCfg=cfg;state.total=cfg.total||0;
  const h=hashStr(stripEmoji(cfg.title)||'game');
  cfg.hud=HUDS.indexOf(cfg.hud)>=0?cfg.hud:HUDS[h%HUDS.length];
  cfg.scene=(cfg.scene||'generic').toLowerCase().replace(/[^a-z0-9-]/g,'');
  cfg.finishStyle=FINISHES[cfg.finishStyle]?cfg.finishStyle:Object.keys(FINISHES)[h%Object.keys(FINISHES).length];
  document.title=stripEmoji(cfg.title)||'Kids Game';
  const fav=document.createElement('link');fav.rel='icon';fav.href='data:,';document.head.appendChild(fav);
  const wrap=el('div',null,null,document.body);wrap.id='kg-wrap';
  stage=el('div',null,null,wrap);stage.id='kg-stage';
  const th=THEMES[params.theme];
  stage.dataset.theme=params.theme||'default';
  stage.dataset.hud=cfg.hud;stage.dataset.scene=cfg.scene;stage.dataset.finish=cfg.finishStyle;
  stage.dataset.decor=th?th.decor:'dots';
  stage.style.backgroundImage="url('../../assets/backgrounds/"+(th?th.bg:(cfg.bg||'bg-sky-clouds.png'))+"')";
  if(th&&th.filter)stage.style.filter=th.filter;
  const pal=PALETTES[params.palette];
  stage.style.setProperty('--kg-accent',pal?pal[0]:(th?th.accent:'#7c3aed'));
  stage.style.setProperty('--kg-title-bg',pal?pal[1]:(th?th.title:'#7c3aed'));
  stage.style.setProperty('--kg-border',th?th.border:'#facc15');
  const ground=el('div',null,null,stage);ground.id='kg-scene-ground';
  ambientEl=el('div',null,null,stage);ambientEl.id='kg-ambient';
  const hud=el('div',null,null,stage);hud.id='kg-hud';
  const decor=el('div',null,null,stage);decor.id='kg-decor';
  const mascot=el('img',null,null,stage);mascot.id='kg-mascot';mascot.alt='mascot';mascotEl=mascot;
  if(cfg.mascot==='none'||cfg.hud==='minimal'||cfg.hud==='kitchen'){mascot.style.display='none';}
  else{
    let mc='animals',mn=MASCOTS[h%MASCOTS.length];
    if(cfg.mascot){const parts=String(cfg.mascot).split('/');if(parts.length>1){mc=parts[0];mn=parts.slice(1).join('/');}else mn=parts[0];}
    const src=renderSrc(mc,mn);if(src)mascot.src=src;else mascot.style.display='none';
  }
  const t=el('div',null,stripEmoji(cfg.title)||'Kids Game',hud);t.id='kg-title';
  promptEl=el('div',null,stripEmoji(cfg.prompt)||'Let us play!',hud);promptEl.dataset.lang=params.lang;promptEl.id='kg-prompt';
  scoreEl=el('div',null,'★ 0',hud);scoreEl.id='kg-score';
  const lvl=el('div',null,'Level '+params.levelRaw,hud);lvl.id='kg-level';
  const prog=el('div',null,'<div id="kg-progress-fill"></div><div id="kg-progress-knob">★</div>'
    +'<div id="kg-progress-label"></div><div id="kg-progress-end">★</div>',stage);prog.id='kg-progress';
  if(!state.total)prog.style.display='none';
  play=el('div',null,null,stage);play.id='kg-play';play.className='scene-'+cfg.scene;
  const propsLayer=el('div',null,null,play);propsLayer.id='kg-props';
  cursor=el('div',null,'<div class="ring"></div><div class="dot"></div>',stage);cursor.id='kg-cursor';
  if(params.autoplay)cursor.style.display='block';
  placeCursor();
  const fin=FINISHES[cfg.finishStyle];
  finishEl=el('div',null,'<div class="kg-rays"></div><div class="panel finish-'+cfg.finishStyle+'"><img class="finish-mascot" src="'+renderSrc(fin[0],fin[1])+'"><div class="stars"><span>★</span><span>★</span><span>★</span></div><h1>'+({en:'Great Job!',hi:'शाबाश!',hinglish:'Great Job!'}[params.lang])+'</h1><p>'+({en:'Well done!',hi:'बहुत बढ़िया!',hinglish:'Bahut Badhiya!'}[params.lang])+'</p></div>',stage);
  finishEl.id='kg-finish';
  addEventListener('resize',fit);fit();
  buildAmbient(th?th.decor:'dots');
  buildHook(cfg,fin);
  setScore(0);
  state.ready=true;
  if(!params.render){let last=performance.now();const loop=now=>{step(Math.min(50,now-last));last=now;requestAnimationFrame(loop);};requestAnimationFrame(loop);}
  return play;
}
/* Idle life: theme ke hisaab se floating particles, game-time driven. */
function buildAmbient(decor){
  const mode={bubbles:'rise',waves:'rise',candy:'rise',balloons:'rise',snow:'fall',
    leaves:'fall',grass:'fall',stars:'twinkle',moon:'twinkle',chalk:'drift'}[decor]||'rise';
  const cols=['#ffffff','#fde047','#f9a8d4','#93c5fd','#86efac'];
  for(let i=0;i<16;i++){
    const p=el('div','kg-amb kg-amb-'+mode,null,ambientEl);
    const sz=mode==='twinkle'?14+fxRng()*16:10+fxRng()*22;
    p.style.width=p.style.height=sz+'px';
    if(decor==='leaves'||decor==='grass'){p.style.background='rgba(34,197,94,.55)';p.style.borderRadius='80% 4px 80% 4px';}
    else if(mode==='twinkle'||decor==='dots'){p.style.background=cols[i%cols.length];}
    else if(mode==='rise'&&(decor==='bubbles'||decor==='waves')){p.style.border='3px solid rgba(255,255,255,.85)';p.style.background='rgba(255,255,255,.18)';}
    else p.style.background=cols[i%cols.length];
    ambient.push({e:p,mode,x:fxRng()*1280,y:fxRng()*720,sz,
      vy:mode==='fall'?26+fxRng()*30:-(18+fxRng()*30),
      ph:fxRng()*6.28,sw:14+fxRng()*26,rot:fxRng()*360,vr:(fxRng()-.5)*40});
  }
}
function stepAmbient(dt){
  for(const a of ambient){
    if(a.mode==='twinkle'){a.x+=Math.sin(state.time/2400+a.ph)*6*dt/1000;a.y+=Math.cos(state.time/3000+a.ph)*5*dt/1000;}
    else{a.y+=a.vy*dt/1000;a.x+=Math.sin(state.time/900+a.ph)*a.sw*dt/1000;}
    a.rot+=a.vr*dt/1000;
    if(a.y<-50){a.y=750;a.x=fxRng()*1280;}
    if(a.y>770){a.y=-40;a.x=fxRng()*1280;}
    if(a.x<-50)a.x=1330;if(a.x>1330)a.x=-40;
    const tw=a.mode==='twinkle'?(.55+.45*Math.sin(state.time/420+a.ph)):1;
    a.e.style.transform='translate('+a.x+'px,'+a.y+'px) rotate('+a.rot+'deg) scale('+tw+')';
    a.e.style.opacity=a.mode==='twinkle'?(.35+.6*Math.abs(Math.sin(state.time/420+a.ph))):.75;
  }
}
/* Opening hook ~1.5s: title squash-bounce, mascot jump-in, sparkle sweep.
   Pointer-events none, gameplay neeche dikhta rehta hai. */
function buildHook(cfg,fin){
  const title=stripEmoji(cfg.title)||'Kids Game';
  const hook=el('div',null,null,stage);hook.id='kg-hook';
  const msrc=(mascotEl&&mascotEl.src)?mascotEl.src:renderSrc('animals','monkey');
  const img=el('img','kg-hook-mascot',null,hook);img.src=msrc;img.alt='';
  const t=el('div','kg-hook-title',title,hook);
  t.style.fontSize=(title.length>26?54:title.length>18?66:80)+'px';
  el('div','kg-hook-sub',({en:"Let's Play!",hi:'चलो खेलें!',hinglish:'Chalo Khelein!'}[params.lang]),hook);
  sfx('whoosh');
  after(140,()=>{burst(640,300,30);ring(640,300,'#facc15');});
  after(620,()=>{sparkleBurst(430,240,7);sparkleBurst(850,240,7);});
  after(1580,()=>hook.remove());
}
function placeCursor(){if(cursor){cursor.style.left=(cursorPos.x-27)+'px';cursor.style.top=(cursorPos.y-27)+'px';}}
function prompt(t){if(promptEl)promptEl.textContent=stripEmoji(t);}
function setScore(n){state.score=n;
  if(scoreEl)scoreEl.textContent='★ '+n+(state.total?' / '+state.total:'');
  if(!state.total)return;
  const pct=Math.max(0,Math.min(100,n/state.total*100));
  const pf=document.getElementById('kg-progress-fill');
  const knob=document.getElementById('kg-progress-knob');
  const lab=document.getElementById('kg-progress-label');
  const end=document.getElementById('kg-progress-end');
  if(pf)pf.style.width=pct+'%';
  if(knob)knob.style.left='calc('+pct+'% - 17px)';
  if(lab)lab.textContent=n+' / '+state.total+'  ·  '+Math.round(pct)+'%';
  if(end)end.classList.toggle('lit',pct>=100);}
function addScore(n){setScore(state.score+(n==null?1:n));}
function after(ms,fn){timers.push({at:state.time+ms,fn});}
function onTick(fn){tickers.push(fn);}
const FXCOLS=['#ef4444','#f59e0b','#22c55e','#3b82f6','#ec4899','#a855f7','#facc15'];
function spawnP(x,y,o){
  const p=el('div','kg-particle '+(o.cls||''),null,stage);
  p.style.width=(o.w||12)+'px';p.style.height=(o.h||o.w||12)+'px';
  p.style.background=o.col||FXCOLS[Math.floor(fxRng()*FXCOLS.length)];
  p.style.left=x+'px';p.style.top=y+'px';
  particles.push({e:p,x,y,vx:o.vx||0,vy:o.vy||0,life:0,max:o.max||1000,
    rot:fxRng()*360,vr:(fxRng()-.5)*(o.spin||540),grav:o.grav==null?900:o.grav,
    flutter:o.flutter||0,ph:fxRng()*6.28});
}
function burst(x,y,n){for(let i=0;i<(n||26);i++){
  const star=fxRng()<.3,sz=star?16+fxRng()*16:8+fxRng()*14;
  spawnP(x,y,{cls:star?'kg-p-star':'',w:sz,h:sz,col:FXCOLS[i%FXCOLS.length],
    vx:(fxRng()-.5)*680,vy:-200-fxRng()*460,max:900+fxRng()*700});}}
function sparkleBurst(x,y,n){for(let i=0;i<(n||6);i++)
  spawnP(x+(fxRng()-.5)*90,y+(fxRng()-.5)*70,{cls:'kg-p-star',w:14+fxRng()*14,
    col:fxRng()<.5?'#fde047':'#ffffff',vx:(fxRng()-.5)*90,vy:-40-fxRng()*70,
    max:650+fxRng()*450,grav:-60,spin:220});}
function sparkle(x,y){spawnP(x,y,{cls:'kg-p-star',w:15+fxRng()*10,
  col:fxRng()<.5?'#fde047':'#ffffff',vx:(fxRng()-.5)*60,vy:-30-fxRng()*50,
  max:520,grav:-40,spin:200});}
function ring(x,y,col){const r=el('div','kg-ring',null,stage);
  r.style.left=(x-55)+'px';r.style.top=(y-55)+'px';
  if(col)r.style.borderColor=col;
  after(620,()=>r.remove());}
function floatText(x,y,txt,col){const f=el('div','kg-float',txt,stage);
  f.style.left=x+'px';f.style.top=y+'px';if(col)f.style.color=col;
  after(950,()=>f.remove());}
function starFly(x,y){
  if(!scoreEl)return;const c=centerOf(scoreEl);
  const e=el('div','kg-flystar','★',stage);
  flyers.push({e,x,y,t:0,dur:680,tx:c.x,ty:c.y,
    cx:(x+c.x)/2,cy:Math.min(y,c.y)-170});
}
function mascotReact(kind){
  if(!mascotEl||mascotEl.style.display==='none'||!mascotEl.animate)return;
  const kf=kind==='cheer'
    ?[{translate:'0 0',scale:'1 1'},{translate:'0 -52px',scale:'.92 1.1',offset:.38},
      {translate:'0 0',scale:'1.14 .84',offset:.72},{translate:'0 0',scale:'1 1'}]
    :[{rotate:'0deg',translate:'0 0'},{rotate:'-15deg',translate:'0 -16px',offset:.4},
      {rotate:'7deg',offset:.72},{rotate:'0deg',translate:'0 0'}];
  try{mascotEl.animate(kf,{duration:kind==='cheer'?620:560,easing:'ease-out'});}catch(e){}
}
function comboPop(){
  if(comboEl)comboEl.remove();
  const word={en:'Combo',hi:'कॉम्बो',hinglish:'Combo'}[params.lang];
  comboEl=el('div',null,word+' x'+state.streak+'!',stage);comboEl.id='kg-combo';
  comboEl.style.background='linear-gradient(180deg,'+FXCOLS[state.streak%FXCOLS.length]+',#7c3aed)';
  const elx=comboEl;after(980,()=>{elx.remove();if(comboEl===elx)comboEl=null;});
}
function centerOf(e){const r=e.getBoundingClientRect(),sr=stage.getBoundingClientRect(),k=1280/sr.width;
  return{x:(r.left+r.width/2-sr.left)*k,y:(r.top+r.height/2-sr.top)*k};}
function botClick(elm,delay){botQueue.push({type:'click',elm,delay:delay||0});pumpBot();}
/* REAL GAMEPLAY bot: cursor item ko pakad ke arc path par target tak le jata hai,
   item cursor ke saath chalta hai, phir drop callback. Manual drag jaisa hi dikhta hai. */
function botDrag(elm,target,delay,onDrop){botQueue.push({type:'drag',elm,target,delay:delay||0,onDrop});pumpBot();}
/* Bot scrub: cursor element ke upar zig-zag ragadta hai, pointermove events bhejta hai. */
function botScrub(elm,delay,passes){botQueue.push({type:'scrub',elm,delay:delay||0,passes:passes||3});pumpBot();}
/* Bot path: cursor diye gaye points par chalta hai (steer/swipe/reel), onMove(x,y,k) callback. */
function botPath(points,delay,dur,onMove,onDone){botQueue.push({type:'path',points,delay:delay||0,dur:dur||1400,onMove,onDone});pumpBot();}
function pumpBot(){if(botBusy||!botQueue.length||state.done)return;
  if(state.time<900){botBusy=true;after(900-state.time,()=>{botBusy=false;pumpBot();});return;}
  botBusy=true;
  const job=botQueue.shift();
  const finishJob=(wait)=>after(wait||180,()=>{cursor.classList.remove('click','grab');
    botBusy=false;pumpBot();});
  const moveTo=(to,dur,onUpdate,done)=>{
    const from={x:cursorPos.x,y:cursorPos.y},t0=state.time;
    cursorAnim={t0,dur,from,to,onUpdate,done};};
  const start=()=>{
    if(job.type==='path'){
      const pts=job.points;if(!pts||!pts.length){finishJob(0);return;}
      moveTo(pts[0],420,null,()=>{
        cursor.classList.add('grab');
        const t0=state.time;
        cursorAnim={t0,dur:job.dur,from:pts[0],to:pts[pts.length-1],
          onUpdate:(k)=>{const seg=Math.min(pts.length-2,Math.floor(k*(pts.length-1)));
            const lk=k*(pts.length-1)-seg,a=pts[seg],b=pts[seg+1];
            cursorPos.x=a.x+(b.x-a.x)*lk;cursorPos.y=a.y+(b.y-a.y)*lk;placeCursor();
            if(job.onMove)job.onMove(cursorPos.x,cursorPos.y,k);},
          done:()=>{if(job.onDone)job.onDone();finishJob(200);}};});
      return;}
    if(!document.body.contains(job.elm)){finishJob(0);return;}
    const c=centerOf(job.elm);
    job.elm.classList.add('kg-hint');
    moveTo(c,480,null,()=>{
      job.elm.classList.remove('kg-hint');ring(c.x,c.y,'#ec4899');
      if(job.type==='click'){
        cursor.classList.add('click');
        job.elm.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));
        job.elm.click();finishJob(180);return;}
      if(job.type==='scrub'){
        cursor.classList.add('grab');
        const r=job.elm.getBoundingClientRect(),sr=stage.getBoundingClientRect(),k2=1280/sr.width;
        const x0=(r.left-sr.left)*k2+30,x1=(r.right-sr.left)*k2-30;
        const y0=(r.top-sr.top)*k2+r.height*k2*0.3,y1=(r.top-sr.top)*k2+r.height*k2*0.72;
        const pts=[];for(let i=0;i<job.passes;i++){pts.push({x:i%2?x0:x1,y:y0+(y1-y0)*i/Math.max(1,job.passes-1)});}
        const t0=state.time;
        cursorAnim={t0,dur:job.passes*520,from:cursorPos,to:pts[pts.length-1],
          onUpdate:(kk)=>{const seg=Math.min(pts.length-2,Math.floor(kk*(pts.length-1)));
            const lk=kk*(pts.length-1)-seg,a=pts[seg],b=pts[seg+1];
            cursorPos.x=a.x+(b.x-a.x)*lk;cursorPos.y=a.y+(b.y-a.y)*lk;placeCursor();
            job.elm.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,
              clientX:sr.left+cursorPos.x/k2,clientY:sr.top+cursorPos.y/k2}));},
          done:()=>{job.elm.dispatchEvent(new PointerEvent('pointerup',{bubbles:true}));finishJob(200);}};
        return;}
      /* drag */
      cursor.classList.add('grab');sfx('click');
      const t=centerOf(job.target);
      const base=job.elm.style.transform||'';
      job.elm.classList.add('kg-dragging');
      const t0=state.time;
      cursorAnim={t0,dur:1150,from:{x:c.x,y:c.y},to:t,
        onUpdate:(kk,e)=>{const arc=Math.sin(kk*Math.PI)*90;
          cursorPos.x=c.x+(t.x-c.x)*e;cursorPos.y=c.y+(t.y-c.y)*e-arc;placeCursor();
          job.elm.style.transform=base+' translate('+((t.x-c.x)*e)+'px,'+((t.y-c.y)*e-arc)+'px) scale(1.06) rotate('+((kk-.5)*7)+'deg)';},
        done:()=>{job.elm.classList.remove('kg-dragging');
          ring(t.x,t.y,'#22c55e');
          if(job.onDrop)job.onDrop();
          after(120,()=>{job.elm.style.transform=base;});
          finishJob(260);}};
    });};
  if(job.delay)after(job.delay,start);else start();}
/* Manual drag: pointer se item uthao, bade snap-zone par chhodo.
   targets=[{el,id}], onDrop(id,elm) sahi/galat game decide karega (return false = wapas).
   Tap fallback: bina move kiye tap = select, phir target tap bhi chalta hai (game side). */
function makeDraggable(elm,opts){
  opts=opts||{};elm.classList.add('kg-draggable');elm.style.touchAction='none';
  let sx=0,sy=0,dx=0,dy=0,dragging=false,base='';
  elm.addEventListener('pointerdown',e=>{
    if(opts.enabled&&!opts.enabled())return;
    dragging=true;sx=e.clientX;sy=e.clientY;dx=0;dy=0;base=elm.style.transform||'';
    elm.classList.add('kg-dragging');try{elm.setPointerCapture&&e.pointerId!=null&&elm.setPointerCapture(e.pointerId);}catch(err){}
    sfx('click');e.preventDefault();});
  elm.addEventListener('pointermove',e=>{
    if(!dragging)return;
    const sr=stage.getBoundingClientRect(),k=1280/sr.width;
    dx=(e.clientX-sx)*k;dy=(e.clientY-sy)*k;
    elm.style.transform=base+' translate('+dx+'px,'+dy+'px) scale(1.06) rotate('+(dx*0.012)+'deg)';
    (opts.targets||[]).forEach(t=>{const c=centerOf(t.el),o=centerOf(elm);
      t.el.classList.toggle('kg-drop-hot',Math.hypot(c.x-o.x,c.y-o.y)<(opts.snap||190));});});
  const up=e=>{
    if(!dragging)return;dragging=false;
    const dropCenter=centerOf(elm);
    elm.classList.remove('kg-dragging');
    (opts.targets||[]).forEach(t=>t.el.classList.remove('kg-drop-hot'));
    const moved=Math.hypot(dx,dy);
    if(moved<14){elm.style.transform=base;if(opts.onTap)opts.onTap(elm);return;}
    let best=null,bd=1e9;const o=dropCenter;
    (opts.targets||[]).forEach(t=>{const c=centerOf(t.el),d=Math.hypot(c.x-o.x,c.y-o.y);
      if(d<bd){bd=d;best=t;}});
    if(best&&bd<(opts.snap||210)){
      const ok=opts.onDrop?opts.onDrop(best.id,elm,best.el):true;
      if(ok===false){elm.style.transition='transform .45s cubic-bezier(.34,1.56,.64,1)';
        elm.style.transform=base;after(470,()=>{elm.style.transition='';});}
    }else{
      elm.style.transition='transform .45s cubic-bezier(.34,1.56,.64,1)';
      elm.style.transform=base;after(470,()=>{elm.style.transition='';});
      if(opts.onMiss)opts.onMiss(elm);}
  };
  elm.addEventListener('pointerup',up);elm.addEventListener('pointercancel',up);
  return elm;}
/* Scrub helper: element par ragadne se progress badhta hai (foam/gandagi saaf).
   onProgress(0..1), onDone(). Bot pointermove bhi yahi chalata hai. */
function makeScrubbable(elm,opts){
  opts=opts||{};let prog=0,last=null,down=params.autoplay;
  elm.style.touchAction='none';
  elm.addEventListener('pointerdown',e=>{down=true;last={x:e.clientX,y:e.clientY};});
  elm.addEventListener('pointermove',e=>{
    if(!down&&!params.autoplay)return;
    if(last)prog+=Math.hypot(e.clientX-last.x,e.clientY-last.y)/(opts.distance||1400);
    last={x:e.clientX,y:e.clientY};
    if(opts.onProgress)opts.onProgress(Math.min(1,prog));
    if(prog>=1&&!elm.dataset.scrubDone){elm.dataset.scrubDone='1';if(opts.onDone)opts.onDone();}});
  elm.addEventListener('pointerup',()=>{down=false;last=null;});
  return {get progress(){return Math.min(1,prog);}};}
function wiggle(e){e.classList.remove('kg-wiggle');void e.offsetWidth;e.classList.add('kg-wiggle');}
function correctFx(e){
  state.streak++;
  if(e){e.classList.add('kg-correct');const c=centerOf(e);
    burst(c.x,c.y,36);ring(c.x,c.y,'#22c55e');sparkleBurst(c.x,c.y-30,6);
    floatText(c.x-24,c.y-96,'+1','#16a34a');starFly(c.x,c.y);
    if(e.animate)try{e.animate([{scale:'1'},{scale:'1.13',offset:.4},{scale:'1'}],
      {duration:460,easing:'ease-out'});}catch(err){}}
  mascotReact('cheer');sfx('ding');
  if(state.streak>=3){comboPop();sfx('magic');}
}
function wrongFx(e){
  state.streak=0;
  if(e){e.classList.add('kg-wrong');wiggle(e);const c=centerOf(e);
    for(let i=0;i<7;i++)spawnP(c.x+(fxRng()-.5)*80,c.y-20,
      {w:16+fxRng()*18,col:'rgba(148,163,184,.75)',vx:(fxRng()-.5)*130,
       vy:-50-fxRng()*70,max:620,grav:-120,spin:120});
    after(650,()=>e.classList.remove('kg-wrong'));}
  mascotReact('oops');sfx('wrong');
}
function finish(msg){if(state.done)return;state.done=true;state.finishedAt=state.time;
  if(msg)finishEl.querySelector('p').textContent=stripEmoji(msg);
  finishEl.style.display='flex';sfx('cheer');mascotReact('cheer');
  for(let i=0;i<6;i++)after(i*240,()=>burst(200+fxRng()*880,160+fxRng()*280,38));
  /* confetti rain */
  for(let b=0;b<5;b++)after(b*300,()=>{
    for(let i=0;i<26;i++)spawnP(fxRng()*1280,-30-fxRng()*120,
      {w:9+fxRng()*7,h:14+fxRng()*10,col:FXCOLS[i%FXCOLS.length],
       vx:(fxRng()-.5)*90,vy:60+fxRng()*130,max:2600+fxRng()*900,
       grav:210,flutter:70+fxRng()*70,spin:720});});
  after(500,()=>ring(640,360,'#facc15'));}
const animStart=new WeakMap();
function step(ms){const dt=ms*params.speed*[0.85,1,1.3][params.level-1];state.time+=dt;
  // sync CSS/WAAPI animations to game time (deterministic renders).
  // Har animation ka first-seen game time yaad rakho taaki mid-game shuru
  // hone wali one-shot animation apni local timeline par chale.
  try{document.getAnimations().forEach(a=>{
    if(!animStart.has(a))animStart.set(a,state.time);
    try{a.currentTime=state.time-animStart.get(a);}catch(e){}});}catch(e){}
  timers.sort((a,b)=>a.at-b.at);
  while(timers.length&&timers[0].at<=state.time){const t=timers.shift();t.fn();}
  if(cursorAnim){const k=Math.min(1,(state.time-cursorAnim.t0)/cursorAnim.dur);
    const e=1-Math.pow(1-k,3);
    if(cursorAnim.onUpdate)cursorAnim.onUpdate(k,e);
    else{cursorPos.x=cursorAnim.from.x+(cursorAnim.to.x-cursorAnim.from.x)*e;
    cursorPos.y=cursorAnim.from.y+(cursorAnim.to.y-cursorAnim.from.y)*e;placeCursor();}
    if(k>=1){const d=cursorAnim.done;cursorAnim=null;d();}}
  particles=particles.filter(p=>{p.life+=dt;if(p.life>p.max||p.y>780){p.e.remove();return false;}
    p.vy+=p.grav*dt/1000;p.rot+=p.vr*dt/1000;
    p.x+=(p.vx+(p.flutter?Math.sin(state.time/260+p.ph)*p.flutter:0))*dt/1000;
    p.y+=p.vy*dt/1000;
    p.e.style.left=p.x+'px';p.e.style.top=p.y+'px';
    p.e.style.transform='rotate('+p.rot+'deg)';
    p.e.style.opacity=Math.min(1,2*(1-p.life/p.max));return true;});
  flyers=flyers.filter(f=>{f.t+=dt;const k=Math.min(1,f.t/f.dur),e=1-Math.pow(1-k,2);
    const x=(1-e)*(1-e)*f.x+2*(1-e)*e*f.cx+e*e*f.tx;
    const y=(1-e)*(1-e)*f.y+2*(1-e)*e*f.cy+e*e*f.ty;
    f.e.style.left=(x-26)+'px';f.e.style.top=(y-26)+'px';
    f.e.style.transform='rotate('+(e*540)+'deg) scale('+(1.25-.45*e)+')';
    if(k>=1){f.e.remove();
      if(scoreEl&&scoreEl.animate)try{scoreEl.animate(
        [{scale:'1'},{scale:'1.28',offset:.45},{scale:'1'}],
        {duration:420,easing:'ease-out'});}catch(err){}
      sparkleBurst(f.tx,f.ty,5);sfx('pop');return false;}
    return true;});
  stepAmbient(dt);
  if(cursorAnim&&state.time-trailAt>46){trailAt=state.time;sparkle(cursorPos.x,cursorPos.y+16);}
  tickers.forEach(f=>f(dt,state.time));
}
function props(list){
  const layer=document.getElementById('kg-props');if(!layer||!list)return;
  list.forEach(function(pr){
    const i=el('img','kg-prop '+(pr.cls||''),null,layer);
    i.src=iconSrc(pr.cat,pr.icon);i.alt='';
    i.style.left=(pr.x||0)+'px';i.style.top=(pr.y||0)+'px';
    i.style.width=(pr.w||160)+'px';i.style.height=(pr.w||160)+'px';
    if(pr.opacity!=null)i.style.opacity=pr.opacity;
    if(pr.flip)i.style.transform='scaleX(-1)';
    if(pr.rot)i.style.transform=(pr.flip?'scaleX(-1) ':'')+'rotate('+pr.rot+'deg)';
    if(pr.z!=null)i.style.zIndex=pr.z;
  });
}
window.KG={params,THEMES,PALETTES,state,init,el,icon,iconSrc,sfx,prompt,setScore,addScore,after,onTick,props,
 get cfg(){return gameCfg;},
 botClick,botDrag,botScrub,botPath,makeDraggable,makeScrubbable,wiggle,correctFx,wrongFx,finish,burst,ring,sparkle,sparkleBurst,centerOf,renderSrc,stripEmoji,
 get play(){return play;},get stage(){return stage;},
 rng,rand:(a,b)=>a+rng()*(b-a),int:(a,b)=>Math.floor(a+rng()*(b-a+1)),
 pick:a=>a[Math.floor(rng()*a.length)],
 shuffle:a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;},
 sample:(a,n)=>KG.shuffle(a).slice(0,n)};
window.__kidsGame={get ready(){return state.ready;},state,step,version:1};
})();
