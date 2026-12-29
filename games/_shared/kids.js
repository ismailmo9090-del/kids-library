/* Kids Library shared game engine. Original code, offline, no dependencies.
   Deterministic: seeded RNG + game-time step(ms) for video rendering. */
(function(){
'use strict';
const q=new URLSearchParams(location.search);
const params={autoplay:q.get('autoplay')==='1',render:q.get('render')==='1',
  seed:parseInt(q.get('seed')||'123',10)||123,speed:parseFloat(q.get('speed')||'1')||1};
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
function iconSrc(cat,name){return '../../assets/icons/'+cat+'/icon-'+cat+'-'+name+'.svg';}
function icon(cat,name,cls,parent){const i=el('img','kg-icon '+(cls||''),null,parent);i.src=iconSrc(cat,name);i.alt=name;return i;}
function sfx(name){if(params.render)return;try{const a=new Audio(SFX[name]||SFX.click);a.volume=.55;a.play().catch(()=>{});}catch(e){}}
function fit(){if(!stage)return;const k=Math.min(innerWidth/1280,innerHeight/720);stage.style.transform='scale('+k+')';}
function init(cfg){
  cfg=cfg||{};state.total=cfg.total||0;
  document.title=cfg.title||'Kids Game';
  const wrap=el('div',null,null,document.body);wrap.id='kg-wrap';
  stage=el('div',null,null,wrap);stage.id='kg-stage';
  stage.style.backgroundImage="url('../../assets/backgrounds/"+(cfg.bg||'bg-sky-clouds.png')+"')";
  const hud=el('div',null,null,stage);hud.id='kg-hud';
  const t=el('div',null,cfg.title||'Kids Game',hud);t.id='kg-title';
  promptEl=el('div',null,cfg.prompt||'Let us play!',hud);promptEl.id='kg-prompt';
  scoreEl=el('div',null,'⭐ 0',hud);scoreEl.id='kg-score';
  play=el('div',null,null,stage);play.id='kg-play';
  cursor=el('div',null,'<div class="ring"></div><div class="dot"></div>',stage);cursor.id='kg-cursor';
  if(params.autoplay)cursor.style.display='block';
  placeCursor();
  finishEl=el('div',null,'<div class="panel"><div class="stars">★★★</div><h1>Great Job!</h1><p>Bahut Badhiya! 🎉</p></div>',stage);
  finishEl.id='kg-finish';
  addEventListener('resize',fit);fit();
  state.ready=true;
  if(!params.render){let last=performance.now();const loop=now=>{step(Math.min(50,now-last));last=now;requestAnimationFrame(loop);};requestAnimationFrame(loop);}
  return play;
}
function placeCursor(){if(cursor){cursor.style.left=(cursorPos.x-27)+'px';cursor.style.top=(cursorPos.y-27)+'px';}}
function prompt(t){if(promptEl)promptEl.textContent=t;}
function setScore(n){state.score=n;if(scoreEl)scoreEl.textContent='⭐ '+n+(state.total?' / '+state.total:'');}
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
  if(msg)finishEl.querySelector('p').textContent=msg;
  finishEl.style.display='flex';sfx('cheer');
  for(let i=0;i<5;i++)after(i*260,()=>burst(240+rng()*800,180+rng()*260,34));}
function step(ms){const dt=ms*params.speed;state.time+=dt;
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
window.KG={params,state,init,el,icon,iconSrc,sfx,prompt,setScore,addScore,after,onTick,
 botClick,wiggle,correctFx,wrongFx,finish,burst,centerOf,
 get play(){return play;},get stage(){return stage;},
 rng,rand:(a,b)=>a+rng()*(b-a),int:(a,b)=>Math.floor(a+rng()*(b-a+1)),
 pick:a=>a[Math.floor(rng()*a.length)],
 shuffle:a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a;},
 sample:(a,n)=>KG.shuffle(a).slice(0,n)};
window.__kidsGame={get ready(){return state.ready;},state,step,version:1};
})();
