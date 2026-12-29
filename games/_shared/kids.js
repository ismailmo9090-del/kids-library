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
  level:Math.min(3,Math.max(1,parseInt(q.get('level')||'1',10)||1))};
if(!THEMES[params.theme])params.theme='';
if(!PALETTES[params.palette])params.palette='';
if(['en','hi','hinglish'].indexOf(params.lang)<0)params.lang='hinglish';
let s=params.seed>>>0||1;
function rng(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;}
const SFX={pop:'../../sfx/01-pop-click/sfx-pop-002_pluck-2_kenney_cc0.mp3',
 click:'../../sfx/01-pop-click/sfx-pop-001_click-1_kenney_cc0.mp3',
 ding:'../../sfx/03-ding-correct-celebration/sfx-ding-001_confirmation-1_kenney_cc0.mp3',
 cheer:'../../sfx/03-ding-correct-celebration/sfx-ding-005_power-up-1_kenney_cc0.mp3',
 boing:'../../sfx/04-boing-funny-cartoon/sfx-boing-011_low-down_kenney_cc0.mp3',
 wrong:'../../sfx/04-boing-funny-cartoon/sfx-boing-001_error-1_kenney_cc0.mp3',
 whoosh:'../../sfx/02-whoosh-transition/sfx-whoosh-001_maximize-sweep-1_kenney_cc0.mp3',
 magic:'../../sfx/08-magic-sparkle/sfx-magic-001_power-up-9-magic_kenney_cc0.mp3'};
let stage,play,promptEl,scoreEl,cursor,finishEl;
const state={score:0,total:0,done:false,time:0,ready:false,finishedAt:0};
let tickers=[],timers=[],particles=[],botQueue=[],botBusy=false,cursorPos={x:640,y:430},cursorAnim=null;
function el(tag,cls,html,parent){const e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;(parent||play).appendChild(e);return e;}

/* 3D-render / sprite resolver: emoji-icon ki jagah asli 3D type visual.
   Jo naam 3d-renders me hai wahi milega, phir sprite, phir purana SVG icon. */
const RENDERS={"animals": ["cat", "dog", "bee", "chick", "cow", "deer", "donkey", "duck", "elephant", "fish", "fox", "giraffe", "goat", "lion", "monkey", "panda", "parrot", "penguin", "pig", "rabbit", "tiger", "zebra"], "fruits-food": ["apple", "pineapple", "avocado", "banana", "birthday-cake", "bread", "broccoli", "carrot", "cheese", "cookie", "corn", "donut", "egg", "grapes", "ice-cream", "lemon", "onion", "orange", "pear", "pumpkin", "strawberry", "tomato", "watermelon"], "nature": ["bush", "cactus", "campfire", "grass", "lily-pad", "log", "mushroom", "oak-tree", "palm-tree", "pine-tree", "purple-flower", "red-flower", "rock", "tree", "yellow-flower"], "objects-tools": ["axe", "barrel", "bathtub", "bed", "bookcase", "books", "bottle", "bucket", "chair", "computer", "fridge", "hammer", "hoe", "lamp", "laptop", "potted-plant", "radio", "shovel", "sofa", "table", "tent", "treasure-chest", "tv"], "vehicles": ["bus", "school-bus", "airplane", "ambulance", "bicycle", "bullet-train", "car", "fire-truck", "motorcycle", "police-car", "race-car", "sailboat", "ship", "spaceship", "taxi", "tractor", "train-engine", "truck", "van"]};
const SPRITES={"animals": ["bear", "buffalo", "chick", "chicken", "cow", "crocodile", "dog", "duck", "elephant", "frog", "giraffe", "goat", "gorilla", "hippo", "horse", "monkey", "moose", "narwhal", "owl", "panda", "parrot", "penguin", "pig", "rabbit", "rhino", "sloth", "snake", "walrus", "whale", "zebra", "fish-blue", "fish-brown", "fish-green", "fish-grey", "fish-grey-long-a", "fish-grey-long-b", "fish-orange", "fish-pink", "fish-red"], "vehicles": ["car-black-1", "car-black-2", "car-black-3", "car-black-small", "motorcycle-black", "car-blue-1", "car-blue-2", "car-blue-3", "car-blue-small", "motorcycle-blue", "car-green-1", "car-green-2", "car-green-3", "car-green-small", "motorcycle-green", "car-red-1", "car-red-2", "car-red-3", "car-red-small", "motorcycle-red", "car-yellow-1", "car-yellow-2", "car-yellow-3", "car-yellow-small", "motorcycle-yellow"], "nature": ["bush-1", "bush-2", "bush-3", "bush-4", "bush-orange-1", "bush-orange-2", "cactus-1", "cactus-2", "cactus-3", "cloud-1", "cloud-2", "cloud-3", "cloud-4", "cloud-5", "fence", "fence-iron", "house-1", "house-2", "house-small-1", "house-small-2", "moon", "moon-full", "sun", "tree", "tree-dead", "tree-frozen", "tree-long", "tree-long-orange", "tree-orange", "tree-palm", "tree-pine", "tree-pine-snow", "tree-small-green-1", "tree-small-green-2", "tree-small-orange-1", "tree-snow", "castle-small", "pyramid", "tower", "tower-small", "seaweed-green-a", "seaweed-orange-a", "seaweed-pink-a", "bubble-a", "rock-a"], "objects-tools": ["drill", "paintbrush", "tape-measure", "utility-knife", "hand-saw", "axe", "shovel", "hammer", "pencil", "pen", "paint-palette", "open-book", "orange-book", "red-book", "folder", "document", "video-camera", "camera", "camera-lens", "laptop", "computer-monitor", "keyboard", "computer-mouse", "mobile-phone", "smartphone", "music-player", "tablet", "handheld-game", "usb-drive", "calculator", "retro-game-controller", "game-controller", "microphone", "headphones", "pill", "syringe", "thermometer", "toothbrush", "bandage", "bone", "first-aid-kit", "science-flask", "stethoscope", "microscope", "cooking-pot", "frying-pan", "drinking-glass", "mug", "coffee-pot", "teapot", "bowl", "fork", "knife", "spatula", "blender", "toaster", "rolling-pin", "briefcase", "suitcase", "handbag", "steering-wheel", "keys", "wallet", "money-notes", "coin", "compass", "barrel-blue", "barrel-red", "barrier-red", "barrier-white", "cone-straight", "lights", "tent-blue", "tent-red", "tires-red", "tires-white"], "characters-shapes": ["blue-circle-character", "blue-square-character", "blue-rhombus-character", "blue-squircle-character", "green-circle-character", "green-square-character", "green-rhombus-character", "green-squircle-character", "pink-circle-character", "pink-square-character", "pink-rhombus-character", "pink-squircle-character", "purple-circle-character", "purple-square-character", "purple-rhombus-character", "purple-squircle-character", "red-circle-character", "red-square-character", "red-rhombus-character", "red-squircle-character", "yellow-circle-character", "yellow-square-character", "yellow-rhombus-character", "yellow-squircle-character", "face-a", "face-b", "face-c", "face-d", "face-e", "face-f", "face-g", "face-h", "face-i", "face-j", "face-k", "face-l", "boy-man-idle", "boy-man-cheer", "boy-man-jump", "boy-man-run", "boy-man-walk", "boy-man-talk", "boy-man-think", "boy-man-climb", "boy-man-side", "boy-man-wide", "girl-woman-idle", "girl-woman-cheer", "girl-woman-jump", "girl-woman-run", "girl-woman-walk", "girl-woman-talk", "girl-woman-think", "girl-woman-climb", "girl-woman-side", "girl-woman-wide", "robot-blue-body", "robot-blue-jump", "robot-blue-drive", "robot-green-body", "robot-green-jump", "robot-green-drive", "robot-red-body", "robot-red-jump", "robot-red-drive", "robot-yellow-body", "robot-yellow-jump", "robot-yellow-drive"], "fruits-food": ["apple", "banana", "mango", "grapes", "green-grapes", "orange", "strawberry", "watermelon-slice", "carrot", "potato", "tomato", "pineapple", "lemon", "cherries", "pear", "peach", "coconut", "broccoli", "corn", "mushroom", "bread", "cheese", "pizza-slice", "ice-cream-cone", "birthday-cake", "fried-egg", "milk-bottle", "honey-jar", "pumpkin", "eggplant", "cucumber", "kiwi", "onion", "avocado"]};
const ALIAS={'vehicles/train':'vehicles/train-engine','vehicles/locomotive':'vehicles/train-engine',
 'vehicles/aeroplane':'vehicles/airplane','vehicles/fire-engine':'vehicles/fire-truck',
 'vehicles/rocket':'vehicles/spaceship','school-objects-tools/basket':'objects-tools/bucket',
 'school-objects-tools/books':'objects-tools/books','school-objects-tools/hammer':'objects-tools/hammer',
 'school-objects-tools/laptop':'objects-tools/laptop','school-objects-tools/television':'objects-tools/tv',
 'nature-weather/tree':'nature/tree','nature-weather/palm-tree':'nature/palm-tree',
 'fruits-food/mango':null};
function renderSrc(cat,name){
  const key=cat+'/'+name;
  if(ALIAS[key]===null)return null;
  const t=ALIAS[key]||key, tc=t.split('/')[0], tn=t.split('/').slice(1).join('/');
  if(RENDERS[tc]&&RENDERS[tc].indexOf(tn)>=0)
    return '../../assets/3d-renders/'+tc+'/3d-render-'+tc+'-'+tn+'.webp';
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
  const hud=el('div',null,null,stage);hud.id='kg-hud';
  const decor=el('div',null,null,stage);decor.id='kg-decor';
  const mascot=el('img',null,null,stage);mascot.id='kg-mascot';mascot.alt='mascot';
  if(cfg.mascot==='none'||cfg.hud==='minimal'||cfg.hud==='kitchen'){mascot.style.display='none';}
  else{
    let mc='animals',mn=MASCOTS[h%MASCOTS.length];
    if(cfg.mascot){const parts=String(cfg.mascot).split('/');if(parts.length>1){mc=parts[0];mn=parts.slice(1).join('/');}else mn=parts[0];}
    const src=renderSrc(mc,mn);if(src)mascot.src=src;else mascot.style.display='none';
  }
  const t=el('div',null,stripEmoji(cfg.title)||'Kids Game',hud);t.id='kg-title';
  promptEl=el('div',null,stripEmoji(cfg.prompt)||'Let us play!',hud);promptEl.dataset.lang=params.lang;promptEl.id='kg-prompt';
  scoreEl=el('div',null,'★ 0',hud);scoreEl.id='kg-score';
  const prog=el('div',null,'<div id="kg-progress-fill"></div>',stage);prog.id='kg-progress';
  play=el('div',null,null,stage);play.id='kg-play';play.className='scene-'+cfg.scene;
  const propsLayer=el('div',null,null,play);propsLayer.id='kg-props';
  cursor=el('div',null,'<div class="ring"></div><div class="dot"></div>',stage);cursor.id='kg-cursor';
  if(params.autoplay)cursor.style.display='block';
  placeCursor();
  const fin=FINISHES[cfg.finishStyle];
  finishEl=el('div',null,'<div class="panel finish-'+cfg.finishStyle+'"><img class="finish-mascot" src="'+renderSrc(fin[0],fin[1])+'"><div class="stars">★★★</div><h1>'+({en:'Great Job!',hi:'शाबाश!',hinglish:'Great Job!'}[params.lang])+'</h1><p>'+({en:'Well done!',hi:'बहुत बढ़िया!',hinglish:'Bahut Badhiya!'}[params.lang])+'</p></div>',stage);
  finishEl.id='kg-finish';
  addEventListener('resize',fit);fit();
  state.ready=true;
  if(!params.render){let last=performance.now();const loop=now=>{step(Math.min(50,now-last));last=now;requestAnimationFrame(loop);};requestAnimationFrame(loop);}
  return play;
}
function placeCursor(){if(cursor){cursor.style.left=(cursorPos.x-27)+'px';cursor.style.top=(cursorPos.y-27)+'px';}}
function prompt(t){if(promptEl)promptEl.textContent=stripEmoji(t);}
function setScore(n){state.score=n;if(scoreEl)scoreEl.textContent='★ '+n+(state.total?' / '+state.total:'');const pf=document.getElementById('kg-progress-fill');if(pf&&state.total)pf.style.width=Math.min(100,n/state.total*100)+'%';}
function addScore(n){setScore(state.score+(n==null?1:n));}
function after(ms,fn){timers.push({at:state.time+ms,fn});}
function onTick(fn){tickers.push(fn);}
function burst(x,y,n){const cols=['#ef4444','#f59e0b','#22c55e','#3b82f6','#ec4899','#a855f7'];
  for(let i=0;i<(n||26);i++){const p=el('div','kg-particle',null,stage);const sz=8+rng()*14;
    p.style.width=p.style.height=sz+'px';p.style.background=cols[i%cols.length];
    p.style.left=x+'px';p.style.top=y+'px';
    particles.push({e:p,x,y,vx:(rng()-.5)*620,vy:-180-rng()*420,life:0,max:900+rng()*700});}}
function centerOf(e){const r=e.getBoundingClientRect(),sr=stage.getBoundingClientRect(),k=1280/sr.width;
  return{x:(r.left+r.width/2-sr.left)*k,y:(r.top+r.height/2-sr.top)*k};}
function botClick(elm,delay){botQueue.push({elm,delay:delay||0});pumpBot();}
function pumpBot(){if(botBusy||!botQueue.length||state.done)return;botBusy=true;
  const job=botQueue.shift();
  const start=()=>{if(!document.body.contains(job.elm)){botBusy=false;pumpBot();return;}
    const c=centerOf(job.elm),from={x:cursorPos.x,y:cursorPos.y},t0=state.time,dur=520;
    cursorAnim={t0,dur,from,to:c,done:()=>{cursor.classList.add('click');
      job.elm.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));
      job.elm.click();
      after(180,()=>{cursor.classList.remove('click');botBusy=false;pumpBot();});}};};
  if(job.delay)after(job.delay,start);else start();}
function wiggle(e){e.classList.remove('kg-wiggle');void e.offsetWidth;e.classList.add('kg-wiggle');}
function correctFx(e){if(e){e.classList.add('kg-correct');const c=centerOf(e);burst(c.x,c.y,22);}sfx('ding');}
function wrongFx(e){if(e){e.classList.add('kg-wrong');wiggle(e);after(650,()=>e.classList.remove('kg-wrong'));}sfx('wrong');}
function finish(msg){if(state.done)return;state.done=true;state.finishedAt=state.time;
  if(msg)finishEl.querySelector('p').textContent=stripEmoji(msg);
  finishEl.style.display='flex';sfx('cheer');
  for(let i=0;i<5;i++)after(i*260,()=>burst(240+rng()*800,180+rng()*260,34));}
function step(ms){const dt=ms*params.speed*[0.85,1,1.3][params.level-1];state.time+=dt;
  // sync CSS animations to game time (deterministic renders)
  try{document.getAnimations().forEach(a=>{try{a.currentTime=state.time;}catch(e){}});}catch(e){}
  timers.sort((a,b)=>a.at-b.at);
  while(timers.length&&timers[0].at<=state.time){const t=timers.shift();t.fn();}
  if(cursorAnim){const k=Math.min(1,(state.time-cursorAnim.t0)/cursorAnim.dur);
    const e=1-Math.pow(1-k,3);
    cursorPos.x=cursorAnim.from.x+(cursorAnim.to.x-cursorAnim.from.x)*e;
    cursorPos.y=cursorAnim.from.y+(cursorAnim.to.y-cursorAnim.from.y)*e;placeCursor();
    if(k>=1){const d=cursorAnim.done;cursorAnim=null;d();}}
  particles=particles.filter(p=>{p.life+=dt;if(p.life>p.max){p.e.remove();return false;}
    p.vy+=900*dt/1000;p.x+=p.vx*dt/1000;p.y+=p.vy*dt/1000;
    p.e.style.left=p.x+'px';p.e.style.top=p.y+'px';p.e.style.opacity=1-p.life/p.max;return true;});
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
 botClick,wiggle,correctFx,wrongFx,finish,burst,centerOf,renderSrc,stripEmoji,
 get play(){return play;},get stage(){return stage;},
 rng,rand:(a,b)=>a+rng()*(b-a),int:(a,b)=>Math.floor(a+rng()*(b-a+1)),
 pick:a=>a[Math.floor(rng()*a.length)],
 shuffle:a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;},
 sample:(a,n)=>KG.shuffle(a).slice(0,n)};
window.__kidsGame={get ready(){return state.ready;},state,step,version:1};
})();
