/* Mini game templates for trending-format kids games.
   Templates: sort, build, reveal, tapTargets, choice, order.
   PHYSICAL mechanics (zero tap-the-correct-card):
     sort       - item ko pakad ke sahi bin me DRAG karke dalo
     build      - sahi piece DRAG karke scene/base par rakho (drop bounce)
     choice     - hero ko answer par, ya answer ko hero par DRAG karo (splash)
     order      - item DRAG karke uske numbered slot me dalo
     reveal     - cover ko RAGDO (scrub) / 3-stage crack, phir khulta hai
     tapTargets - sponge se RAGAD ke gandagi/jhaag saaf karo
   Autoplay bot wahi physical action visibly karta hai (botDrag/botScrub).
   Manual mouse/touch drag primary hai; tap-select-then-tap-target sirf
   accessibility fallback hai, generous snap ke saath.
   Sab autoplay bot + seed + theme/lang/level (kids.js) ke saath chalte hain.
   Item format: {name:'Apple', hi:'Seb', cat:'fruits-food', icon:'apple', color:'#ef4444'}
   cat/icon optional — bina icon ke bada rang-biranga shape/letter dikhega. */
(function(){
'use strict';
/* Extra CSS yahi se inject hota hai (kids.css chhua nahi jata). */
(function injectStyle(){
  if(document.getElementById('mini-physical-css'))return;
  var s=document.createElement('style');s.id='mini-physical-css';
  s.textContent=[
   '#kg-play .kg-dragging{transition:none!important}',
   /* Draggable card par CSS animation BILKUL NAHI: pointerup par kg-dragging
      (animation:none!important) hat-te hi CSS animation restart hokar inline
      drag-translate ko override kar deta hai aur makeDraggable ka snap-center
      purani jagah milta hai (har manual drop miss). Entrance pop WAAPI se
      hota hai (popIn), bob andar ki tasveer par chalta hai. */
   '#kg-play .mini-item,#kg-play .mini-opt,#kg-play .mini-hero,',
   '#kg-play.mini-order .mini-reveal{animation:none!important}',
   '#kg-play .mini-item .mini-item-img{animation:kg-bob 1.7s ease-in-out infinite}',
   '#kg-play.mini-order .mini-reveal-img{animation:kg-bob 1.8s ease-in-out infinite}',
   '.mini-gone{animation:none!important;opacity:0!important;transition:opacity .38s ease!important;pointer-events:none!important}',
   '.mini-item,.mini-reveal{position:relative}',
   '.mini-hint-chip{position:absolute;left:50%;top:-20px;transform:translateX(-50%);z-index:35;',
   ' background:#ec4899;color:#fff;font-size:23px;font-weight:800;line-height:1;padding:9px 20px;',
   ' border:4px solid #fff;border-radius:999px;box-shadow:0 8px 18px rgba(15,23,42,.35);',
   ' pointer-events:none;white-space:nowrap;animation:mini-chip-bob 1s ease-in-out infinite}',
   '@keyframes mini-chip-bob{0%,100%{transform:translateX(-50%) translateY(0)}50%{transform:translateX(-50%) translateY(-7px)}}',
   '.mini-selected{outline:7px solid #ec4899!important;outline-offset:3px}',
   /* drag ke dauraan card ke andar ki cheez thodi sikudti hai (pakadne ka feel) */
   '.mini-item>*:not(.mini-hint-chip),.mini-hero>*,.mini-opt>*,.mini-reveal>*{transition:transform .22s ease}',
   '#kg-play .mini-item.kg-dragging>*:not(.mini-hint-chip){transform:scale(.72)}',
   '#kg-play .mini-hero.kg-dragging>*{transform:scale(.78)}',
   '#kg-play .mini-opt.kg-dragging>*{transform:scale(.85)}',
   '#kg-play .mini-reveal.kg-dragging>*{transform:scale(.8)}',
   /* hero card drag me sikudta hai taaki answer zones dikhte rahein */
   '.mini-hero{transition:width .25s ease,height .25s ease,left .25s ease,top .25s ease}',
   '#kg-play .mini-hero.kg-dragging{width:380px;height:238px;left:450px;top:34px}',
   /* sort bin fill badge */
   '.mini-bin{position:relative}',
   '.mini-bin-count{position:absolute;top:-18px;right:-14px;z-index:20;min-width:52px;height:52px;',
   ' display:none;align-items:center;justify-content:center;background:#22c55e;color:#fff;',
   ' font-size:30px;font-weight:800;border:5px solid #fff;border-radius:999px;',
   ' box-shadow:0 8px 16px rgba(15,23,42,.35);pointer-events:none}',
   '.mini-bin-count.show{display:flex}',
   '.mini-bin-count.pop{animation:mini-badge-pop .5s cubic-bezier(.34,1.8,.64,1)}',
   '@keyframes mini-badge-pop{0%{transform:scale(.3)}60%{transform:scale(1.45)}100%{transform:scale(1)}}',
   /* build: placed piece drop + wobble (stacking feel) */
   '#kg-play .mini-placed.mini-placed-drop{animation:mini-drop-in .62s cubic-bezier(.34,1.4,.64,1) backwards}',
   '@keyframes mini-drop-in{0%{transform:translateY(-110px) scale(.82) rotate(-4deg);opacity:0}',
   ' 55%{transform:translateY(0) scale(1.06,.9) rotate(2deg);opacity:1}',
   ' 75%{transform:translateY(-14px) scale(.97,1.04) rotate(-2deg)}',
   ' 100%{transform:translateY(0) scale(1) rotate(0)}}',
   '.mini-scene-chip{position:absolute;left:50%;top:6px;transform:translateX(-50%);z-index:15;',
   ' background:rgba(255,255,255,.92);color:#be185d;font-size:25px;font-weight:800;line-height:1;',
   ' padding:10px 22px;border:4px dashed #ec4899;border-radius:999px;pointer-events:none;white-space:nowrap}',
   /* reveal: cover + crack stages */
   '.mini-cover{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;',
   ' justify-content:center;gap:2px;z-index:5;touch-action:none;cursor:grab}',
   '.mini-cracks{position:absolute;inset:6% 10%;width:80%;height:88%;z-index:6;pointer-events:none}',
   '.mini-cracks path{fill:none;stroke:#44403c;stroke-width:5;stroke-linecap:round;stroke-linejoin:round;',
   ' opacity:0;transition:opacity .25s ease}',
   '.mini-reveal.crack-1 .mini-cracks .cr1{opacity:.85}',
   '.mini-reveal.crack-2 .mini-cracks .cr1,.mini-reveal.crack-2 .mini-cracks .cr2{opacity:.9}',
   '.mini-reveal.crack-3 .mini-cracks path{opacity:.95}',
   '.mini-reveal.crack-1 .mini-cover{transform:rotate(-2deg)}',
   '.mini-reveal.crack-2 .mini-cover{transform:rotate(2.5deg) translateY(-4px)}',
   '.mini-reveal.crack-3 .mini-cover{transform:rotate(-3.5deg) translateY(-8px)}',
   '.mini-cover.mini-cover-off{animation:mini-cover-fly .55s ease-in forwards}',
   '@keyframes mini-cover-fly{0%{transform:translateY(0) rotate(0);opacity:1}',
   ' 100%{transform:translateY(-190px) rotate(-16deg);opacity:0}}',
   '.mini-reveal .mini-hint-chip{top:-16px;font-size:21px;padding:7px 16px}',
   /* tapTargets: sponge jo pointer ke saath chalta hai */
   '.mini-field{touch-action:none}',
   '.mini-sponge{position:absolute;width:128px;height:88px;z-index:45;pointer-events:none;',
   ' border-radius:26px;border:5px solid #facc15;',
   ' background:radial-gradient(circle at 28% 34%,#fef08a 0 10px,transparent 11px),',
   ' radial-gradient(circle at 62% 58%,#fef08a 0 13px,transparent 14px),',
   ' radial-gradient(circle at 82% 26%,#fef08a 0 8px,transparent 9px),',
   ' radial-gradient(circle at 42% 78%,#fef08a 0 9px,transparent 10px),',
   ' linear-gradient(180deg,#fde047,#f59e0b);',
   ' box-shadow:0 16px 24px rgba(15,23,42,.35),inset 0 -12px 0 rgba(180,83,9,.35);',
   ' transform:translate(-50%,-50%) rotate(-6deg);transition:transform .16s ease}',
   '.mini-sponge.squeeze{transform:translate(-50%,-50%) rotate(5deg) scale(.9,.82)}',
   '.mini-sponge::after{content:"";position:absolute;left:14px;right:14px;top:-16px;height:26px;',
   ' border-radius:999px;background:radial-gradient(circle at 20% 60%,#fff 0 12px,transparent 13px),',
   ' radial-gradient(circle at 50% 35%,#fff 0 15px,transparent 16px),',
   ' radial-gradient(circle at 80% 60%,#fff 0 12px,transparent 13px)}',
   '.mini-target .mini-target-img{transition:transform .2s ease}',
   '.mini-ghost-note{}',
   '.mini-ghost{opacity:.34;filter:saturate(.45);pointer-events:none}',
   '.mini-ghost .mini-name,.mini-ghost .mini-hi{display:none!important}',
   '#kg-play .mini-item-img{width:206px;height:206px}',
   '#kg-play .mini-hero-img{width:212px;height:212px}',
   '#kg-play .mini-opt-img{width:134px;height:134px}',
   '#kg-play .mini-reveal-img{width:154px;height:154px}',
   '#kg-play .mini-bin-img{width:114px;height:114px}',
   '#kg-play .mini-slot-img{width:136px;height:136px}',
   '#kg-play .mini-item,#kg-play .mini-hero{box-shadow:0 26px 40px rgba(15,23,42,.30),inset 0 -14px 0 rgba(15,23,42,.08)}'
  ].join('\n');
  document.head.appendChild(s);
})();
function L(en,hi,hinglish){
  return {en:en,hi:hi,hinglish:hinglish}[KG.params.lang]||hinglish;
}
/* Entrance pop WAAPI se (CSS animation draggable par nahi chal sakta, upar dekho).
   Khatam hone par fill nahi rehta, isliye drag transform kabhi override nahi hota. */
function popIn(elm,delay){
  if(!elm.animate)return;
  /* pakadte hi entrance animation cancel, warna drag transform dab jayega */
  elm.addEventListener('pointerdown',function(){
    elm.getAnimations().forEach(function(a){try{a.cancel();}catch(e){}});
  },{once:true});
  try{elm.animate([
    {transform:'scale(.3) translateY(56px)',opacity:0},
    {transform:'scale(1) translateY(0)',opacity:1}
  ],{duration:480,delay:delay||0,easing:'cubic-bezier(.34,1.56,.64,1)',fill:'backwards'});}catch(e){}
}
function dragChip(parent){
  return KG.el('div','mini-hint-chip',L('Drag it!','खींचो!','Drag karo!'),parent);
}
function img(parent,item,cls){
  if(item.cat&&item.icon){var i=KG.icon(item.cat,item.icon,cls||'',parent);i.alt=item.name||'';return i;}
  var d=KG.el('div','mini-shape '+(cls||''),item.glyph||'★',parent);
  d.style.background=item.color||'#f59e0b';return d;
}
function label(parent,item){
  KG.el('div','mini-name',item.name||'',parent);
  if(item.hi)KG.el('div','mini-hi',item.hi,parent);
}
function head(cfg){
  KG.init({title:cfg.title,prompt:cfg.prompt,bg:cfg.bg,total:cfg.total,
    hud:cfg.hud,scene:cfg.scene,mascot:cfg.mascot,finishStyle:cfg.finishStyle});
  if(cfg.props)KG.props(cfg.props);
}
/* Drop ke baad card bin/scene/slot ke andar ghul jata hai (wapas nahi aata). */
function vanish(elm){elm.classList.add('mini-gone');}
/* Card apni jagah spring karke wapas (hero jaisi cheez jo rehni hai). */
function springHome(elm){
  elm.style.transition='transform .55s cubic-bezier(.34,1.56,.64,1)';
  elm.style.transform='';
  KG.after(600,function(){elm.style.transition='';});
}
function splash(elm,col){
  var c=KG.centerOf(elm);
  KG.ring(c.x,c.y,col||'#38bdf8');
  KG.burst(c.x,c.y,26);
  KG.sparkleBurst(c.x,c.y-24,6);
}
/* SORT: item DRAG karke sahi bin me dalo. Galat bin = spring back + hint.
   cfg: {title,prompt,bg,bins:[{id,name,hi,color,cat,icon}],items:[{...bin:'id'}],rounds} */
function sort(cfg){
  /* binPool: bins ki badi list me se level ke hisaab se subset (seed se badalta hai).
     alwaysBins wale hamesha rahenge. roundsByLevel se rounds bhi level-wise. */
  var binsList=cfg.bins,items=cfg.items;
  var totalRounds=(cfg.roundsByLevel&&cfg.roundsByLevel[KG.params.level-1])||cfg.rounds||8;
  if(cfg.binPool){
    var want=(cfg.binsPerLevel&&cfg.binsPerLevel[KG.params.level-1])||4;
    var always=cfg.bins.filter(function(b){return (cfg.alwaysBins||[]).indexOf(b.id)>=0;});
    var rest=KG.sample(cfg.bins.filter(function(b){return (cfg.alwaysBins||[]).indexOf(b.id)<0;}),Math.max(0,want-always.length));
    binsList=KG.shuffle(always.concat(rest));
    var ids={};binsList.forEach(function(b){ids[b.id]=1;});
    items=cfg.items.filter(function(it){return ids[it.bin];});
  }
  cfg.total=totalRounds;head(cfg);KG.play.classList.add('mini-sort','mini-sort-'+(cfg.scene||'generic'));
  var rounds;
  if(cfg.binPool){
    var first=binsList.map(function(b){return KG.pick(items.filter(function(it){return it.bin===b.id;}));});
    var extra=KG.sample(items,Math.max(0,totalRounds-first.length));
    rounds=KG.shuffle(first.concat(extra)).slice(0,totalRounds);
  }else rounds=KG.sample(items,totalRounds);
  var round=0,lock=false,cur=null,binEls={},binCounts={},card=null,selected=false;
  var pile=KG.el('div','mini-pile',null,KG.play);
  var bins=KG.el('div','mini-bins'+(binsList.length>4?' mini-bins-many':''),null,KG.play);
  binsList.forEach(function(b){
    var el=KG.el('div','kg-card mini-bin',null,bins);
    el.style.borderColor=b.color||'#fff';
    if(binsList.length>4)el.style.width=Math.floor((1180-(binsList.length-1)*16)/binsList.length)+'px';
    if((b.cat&&b.icon)||b.glyph)img(el,b,'mini-bin-img');
    label(el,b);binEls[b.id]=el;binCounts[b.id]=0;
    KG.el('div','mini-bin-count','',el);
    /* accessibility fallback: pehle item tap (select), phir bin tap */
    el.addEventListener('click',function(){if(selected&&card)drop(b.id,card,el);});
  });
  function show(){
    lock=false;selected=false;cur=rounds[round];pile.innerHTML='';
    card=KG.el('div','kg-card mini-item',null,pile);popIn(card);
    img(card,cur,'mini-item-img');label(card,cur);dragChip(card);
    KG.prompt(cfg.prompt+' ('+(round+1)+' / '+rounds.length+')');
    var targets=binsList.map(function(b){return {el:binEls[b.id],id:b.id};});
    KG.makeDraggable(card,{
      targets:targets,snap:240,
      enabled:function(){return !lock;},
      onDrop:function(id,elm,targetEl){return drop(id,elm,targetEl);},
      onTap:function(elm){selected=!selected;elm.classList.toggle('mini-selected',selected);},
      onMiss:function(){KG.prompt(L('Drag it into a box!','डब्बे में डालो!','Dabbe me drag karke dalo!'));}
    });
    if(KG.params.autoplay){
      var c=card,b=binEls[cur.bin];
      KG.botDrag(c,b,650,function(){drop(cur.bin,c,b);});
    }
  }
  function drop(id,elm,targetEl){
    if(lock)return false;
    if(id!==cur.bin){
      KG.wrongFx(targetEl);
      KG.prompt(L('Try again! Look carefully','फिर कोशिश करो! ध्यान से देखो','Try again! Dhyaan se dekho'));
      return false; /* spring back */
    }
    lock=true;selected=false;elm.classList.remove('mini-selected');
    vanish(elm);KG.correctFx(targetEl);KG.sfx('pop');KG.addScore();
    binCounts[id]++;
    var badge=targetEl.querySelector('.mini-bin-count');
    if(badge){badge.textContent=binCounts[id];badge.classList.add('show');
      badge.classList.remove('pop');void badge.offsetWidth;badge.classList.add('pop');}
    round++;KG.after(950,function(){
      if(round>=rounds.length)KG.finish(cfg.finish||'Sorting champion! Sab alag ho gaya!');
      else show();});
    return true;
  }
  show();
}
/* BUILD: sahi piece DRAG karke scene/base par rakho; placed piece bounce se
   girta hai (stacking feel). Galat piece spring back.
   cfg: {title,prompt,bg,scene:'castle'|'generic',pieces:[item...],choices:3} */
function build(cfg){
  cfg.total=cfg.pieces.length;head(cfg);KG.play.classList.add('mini-build','mini-build-'+(cfg.scene||'generic'));
  var step=0,lock=false,correctEl=null,selected=null;
  var scene=KG.el('div','mini-scene mini-scene-'+(cfg.scene||'generic'),null,KG.play);
  KG.el('div','mini-scene-chip',L('Drop it here!','यहाँ रखो!','Yahan rakho!'),scene);
  /* Ghost preview: poori bani hui cheez halki si pehle se dikhe taaki
     pehle frame me hi hero/scene samajh aaye (flagship games jaisa).
     cfg.ghost===false se band. Placed piece ghost ki jagah leta hai. */
  var ghosts=[];
  if(cfg.ghost!==false)cfg.pieces.forEach(function(p,i){
    var g=KG.el('div','mini-placed mini-ghost mini-placed-'+i,null,scene);
    g.dataset.name=p.name||'';img(g,p,'mini-placed-img');label(g,p);ghosts.push(g);
  });
  var opts=KG.el('div','mini-opts',null,KG.play);
  /* accessibility fallback: piece tap (select), phir scene tap */
  scene.addEventListener('click',function(){
    if(selected)drop(selected.el,selected.piece);
  });
  function show(){
    lock=false;selected=null;opts.innerHTML='';
    KG.prompt(cfg.prompt+' ('+(step+1)+' / '+cfg.pieces.length+')');
    var want=cfg.pieces[step];
    var others=KG.sample(cfg.pieces.filter(function(p,i){return i!==step;}),2);
    KG.shuffle([want].concat(others)).forEach(function(p,oi){
      var c=KG.el('div','kg-card mini-opt',null,opts);c.dataset.name=p.name||'';popIn(c,oi*90);
      img(c,p,'mini-opt-img');label(c,p);
      if(p===want)correctEl=c;
      KG.makeDraggable(c,{
        targets:[{el:scene,id:'scene'}],snap:300,
        enabled:function(){return !lock;},
        onDrop:function(id,elm){return drop(elm,p);},
        onTap:function(elm){
          opts.querySelectorAll('.mini-selected').forEach(function(e){e.classList.remove('mini-selected');});
          if(selected&&selected.el===elm){selected=null;return;}
          selected={el:elm,piece:p};elm.classList.add('mini-selected');
        },
        onMiss:function(){KG.prompt(L('Drag it onto the picture!','तस्वीर पर रखो!','Tasveer par drag karke rakho!'));}
      });
    });
    if(KG.params.autoplay){
      var c=correctEl,p=want;
      KG.botDrag(c,scene,650,function(){drop(c,p);});
    }
  }
  function drop(c,p){
    if(lock)return false;
    if(p!==cfg.pieces[step]){
      KG.wrongFx(c);
      KG.prompt(L('Try again! Not this one first','फिर कोशिश करो! पहले ये वाला नहीं','Try again! Pehle ye wala nahi'));
      return false; /* spring back */
    }
    lock=true;selected=null;
    vanish(c);splash(scene,'#f59e0b');KG.correctFx(scene);KG.sfx('pop');KG.addScore();
    var placed=KG.el('div','mini-placed mini-placed-drop mini-placed-'+step,null,scene);
    placed.dataset.name=p.name||'';
    img(placed,p,'mini-placed-img');label(placed,p);
    if(ghosts[step]){scene.insertBefore(placed,ghosts[step]);ghosts[step].remove();}
    var pc=KG.centerOf(placed);
    KG.ring(pc.x,pc.y+70,'#f59e0b');KG.sparkleBurst(pc.x,pc.y-40,7);
    step++;KG.after(1000,function(){
      if(step>=cfg.pieces.length){scene.classList.add('mini-done');KG.finish(cfg.finish||'Ban gaya! Bahut badhiya!');}
      else show();});
    return true;
  }
  show();
}
/* REVEAL: cover ko RAGDO (scrub) — crack lines 3 stage me badhti hain, phir
   cover ud ke khulta hai. Accessibility: 3 tap-crack bhi chalta hai, ek
   click se kabhi nahi khulta.
   cfg: {title,prompt,bg,items:[item...],cover:{name,cat,icon,color}} */
function reveal(cfg){
  cfg.total=cfg.items.length;head(cfg);KG.play.classList.add('mini-reveal-t','mini-reveal-'+(cfg.scene||'generic'));
  var items=KG.shuffle(cfg.items),opened=0,els=[],botJobs=[];
  var grid=KG.el('div','mini-grid',null,KG.play);
  var crackSVG='<svg class="mini-cracks" viewBox="0 0 200 220" aria-hidden="true">'
    +'<path class="cr1" d="M100 18 L88 62 L112 96 L94 132"/>'
    +'<path class="cr2" d="M88 62 L48 84 L30 122 M112 96 L152 78 L172 112"/>'
    +'<path class="cr3" d="M94 132 L70 172 L84 206 M94 132 L128 164 L118 204 M48 84 L22 58 M152 78 L180 52"/>'
    +'</svg>';
  items.forEach(function(it){
    var c=KG.el('div','kg-card mini-reveal',null,grid);
    var cover=KG.el('div','mini-cover',null,c);
    img(cover,cfg.cover,'mini-reveal-img');
    KG.el('div','mini-name',cfg.cover.name||'Tap karo!',cover);
    var cracks=KG.el('div',null,null,c);cracks.innerHTML=crackSVG;
    /* cracks wrapper ko cover ke upar rakho, layout na bigde */
    cracks.style.cssText='position:absolute;inset:0;pointer-events:none;z-index:6';
    KG.el('div','mini-hint-chip',L('Rub it!','रगड़ो!','Ragdo!'),c);
    els.push(c);
    var stage=0,lastMoveAt=0,scrubProg=0,botDist=0,botLast=null;
    /* Bot ke liye explicit zigzag path (botScrub ka rect hint-class hatne par
       pop-animation restart se sikud jata hai, isliye path khud dete hain).
       onMove ki movement se hi crack stages badhte hain — wahi physical scrub. */
    botJobs.push(function(delay){
      var cc=KG.centerOf(c);
      var pts=[{x:cc.x-88,y:cc.y-34},{x:cc.x+88,y:cc.y-12},
               {x:cc.x-88,y:cc.y+14},{x:cc.x+88,y:cc.y+40}];
      KG.botPath(pts,delay,1850,function(x,y){
        if(botLast)botDist+=Math.hypot(x-botLast.x,y-botLast.y);
        botLast={x:x,y:y};
        var p=botDist/500;
        if(p>0.08)setStage(1);
        if(p>0.42)setStage(2);
        if(p>0.75)setStage(3);
      },function(){setStage(3);});
    });
    function setStage(n){
      if(n<=stage||c.dataset.open)return;
      stage=n;c.classList.add('crack-'+n);
      KG.wiggle(c);KG.sfx('pop');
      var cc=KG.centerOf(c);KG.sparkleBurst(cc.x,cc.y-40,4);
      if(stage>=3)open();
    }
    function open(){
      if(c.dataset.open)return;c.dataset.open='1';
      cover.classList.add('mini-cover-off');
      KG.correctFx(c);KG.addScore();opened++;
      KG.prompt(it.name+'! '+(it.hi||''));
      KG.after(460,function(){
        c.innerHTML='';c.classList.remove('crack-1','crack-2','crack-3');
        img(c,it,'mini-reveal-img');label(c,it);
        splash(c,'#facc15');
      });
      if(opened>=items.length)KG.after(1300,function(){KG.finish(cfg.finish||'Sab khul gaya!');});
    }
    KG.makeScrubbable(c,{
      distance:430,
      onProgress:function(p){
        scrubProg=p;lastMoveAt=Date.now();
        if(p>0.08)setStage(1);
        if(p>0.42)setStage(2);
        if(p>0.75)setStage(3);
      },
      onDone:function(){setStage(3);}
    });
    /* tap-crack fallback: har tap ek crack stage (scrub ke turant baad wala
       click ginna nahi hai, warna ragadne par double count hoga) */
    c.addEventListener('click',function(){
      if(c.dataset.open)return;
      if(scrubProg>0.05&&Date.now()-lastMoveAt<350)return;
      setStage(stage+1);
    });
  });
  if(KG.params.autoplay)botJobs.forEach(function(job,i){job(i===0?650:220);});
}
/* TAP TARGETS -> SCRUB: sponge pointer ke peeche chalta hai; gandagi/jhaag/
   germs ragadne se ghiste-ghiste saaf hote hain. Decoy ragdo to wobble.
   Accessibility: target par 3 tap bhi utna hi saaf karte hain.
   cfg: {title,prompt,bg,targets:[item],decoys:[item],rounds} */
function tapTargets(cfg){
  cfg.total=cfg.targets.length;head(cfg);KG.play.classList.add('mini-tap','mini-tap-'+(cfg.scene||'generic'));
  var field=KG.el('div','mini-field',null,KG.play);
  var spots=KG.shuffle([[90,60],[330,40],[570,70],[810,40],[1030,70],[150,300],[420,320],[690,300],[950,320],[260,180],[760,180],[520,190]]);
  var left=cfg.targets.length,targetEls=[],decoyEls=[];
  cfg.targets.concat(cfg.decoys||[]).forEach(function(it,i){
    var c=KG.el('div','mini-target kg-bob',null,field);
    c.style.left=spots[i%spots.length][0]+'px';c.style.top=spots[i%spots.length][1]+'px';
    img(c,it,'mini-target-img');label(c,it);
    c._prog=0;c._done=false;c._wobbleAt=0;
    if(it.target)targetEls.push(c);else decoyEls.push(c);
    c.addEventListener('click',function(){
      if(c._done)return;
      if(!it.target){KG.wrongFx(c);KG.prompt(L('Not this one! Look carefully','ये वाला नहीं! ध्यान से','Ye wala nahi! Dhyaan se'));return;}
      addProgress(c,0.34); /* tap fallback: 3 tap = saaf */
    });
  });
  var sponge=KG.el('div','mini-sponge',null,field);
  sponge.style.left='640px';sponge.style.top='470px';
  function paint(c){
    var p=Math.min(1,c._prog);
    c.style.opacity=String(1-p*0.88);
    var im=c.querySelector('.mini-target-img');
    if(im)im.style.transform='scale('+(1-p*0.45)+') rotate('+(p*14)+'deg)';
  }
  function addProgress(c,amt){
    if(c._done)return;
    c._prog+=amt;paint(c);
    if(c._prog>=1){
      c._done=true;c.dataset.done='1';
      KG.correctFx(c);KG.sfx('pop');KG.addScore();
      c.classList.add('mini-gone');
      left--;KG.prompt(cfg.prompt+' ('+(cfg.targets.length-left)+' / '+cfg.targets.length+')');
      if(left<=0)KG.after(1100,function(){KG.finish(cfg.finish||'Sab saaf! Shabash!');});
    }
  }
  /* Field scrub: pointer dabaa ke ragdo (autoplay me bot ke pointermove hi
     kaafi hain). Sponge pointer ko follow karta hai, paas wala target ghista hai. */
  var scrubbing=false,lastPt=null,foamAt=0;
  function stagePt(e){
    var sr=KG.stage.getBoundingClientRect(),k=1280/sr.width;
    return {x:(e.clientX-sr.left)*k,y:(e.clientY-sr.top)*k};
  }
  /* Ek hi scrub logic manual pointer aur bot path dono ke liye:
     sponge pt par, paas wala target movement ke hisaab se ghista hai. */
  function scrubAt(pt,moved){
    sponge.style.left=pt.x+'px';
    sponge.style.top=(pt.y-112)+'px'; /* field play ke andar hai (top:112) */
    sponge.classList.add('squeeze');
    if(!(moved>0))return;
    targetEls.forEach(function(c){
      if(c._done)return;
      var cc=KG.centerOf(c);
      if(Math.hypot(cc.x-pt.x,cc.y-pt.y)<180)addProgress(c,moved/210);
    });
    decoyEls.forEach(function(c){
      var cc=KG.centerOf(c),now=Date.now();
      if(Math.hypot(cc.x-pt.x,cc.y-pt.y)<120&&now-c._wobbleAt>800){
        c._wobbleAt=now;KG.wiggle(c);
        KG.prompt(L('Not this one! Scrub the dirty spots','ये वाला नहीं! गंदगी रगड़ो','Ye wala nahi! Gandagi ragdo'));
      }
    });
    if(moved>26&&Date.now()-foamAt>240){
      foamAt=Date.now();KG.sparkle(pt.x,pt.y-10);
    }
  }
  field.addEventListener('pointerdown',function(e){
    scrubbing=true;lastPt=stagePt(e);sponge.classList.add('squeeze');
  });
  field.addEventListener('pointermove',function(e){
    var pt=stagePt(e);
    sponge.style.left=pt.x+'px';
    sponge.style.top=(pt.y-112)+'px';
    if(!scrubbing){lastPt=pt;return;}
    if(lastPt)scrubAt(pt,Math.hypot(pt.x-lastPt.x,pt.y-lastPt.y));
    lastPt=pt;
  });
  function endScrub(){scrubbing=false;lastPt=null;sponge.classList.remove('squeeze');}
  field.addEventListener('pointerup',endScrub);
  field.addEventListener('pointercancel',endScrub);
  field.addEventListener('pointerleave',endScrub);
  KG.prompt(cfg.prompt);
  /* Bot path thoda ruk ke banao: kuch games (ball-pit) template ke baad
     targets ko apni jagah par rakhte hain, purane center galat padte hain. */
  if(KG.params.autoplay)KG.after(80,function(){targetEls.forEach(function(e,i){
    /* Bot sponge ko target ke upar zigzag ragadta hai (explicit path,
       botScrub ka rect pop-animation restart se sikud jata hai). */
    var cc=KG.centerOf(e),botLast=null;
    var pts=[{x:cc.x-62,y:cc.y-34},{x:cc.x+62,y:cc.y-16},
             {x:cc.x-62,y:cc.y+2},{x:cc.x+62,y:cc.y+20},{x:cc.x-40,y:cc.y+38}];
    KG.botPath(pts,i===0?650:220,1700,function(x,y){
      var moved=botLast?Math.hypot(x-botLast.x,y-botLast.y):0;
      botLast={x:x,y:y};
      scrubAt({x:x,y:y},moved);
    },function(){sponge.classList.remove('squeeze');});
  });});
}
/* CHOICE: hero/object DRAG karke sahi answer zone par dalo (tank/market), ya
   answer DRAG karke hero par dalo (paint/pond) — splash/ring fx ke saath.
   cfg.dragMode:'hero'|'option' se override ho sakta hai.
   cfg: {title,prompt,bg,rounds:[{q,hero:item,options:[item],answer:name}]} */
function choice(cfg){
  cfg.total=cfg.rounds.length;head(cfg);KG.play.classList.add('mini-choice','mini-choice-'+(cfg.scene||'generic'));
  var mode=cfg.dragMode||((cfg.scene==='paint'||cfg.scene==='pond')?'option':'hero');
  var rounds=KG.shuffle(cfg.rounds),round=0,lock=false,correctEl=null,heroSelected=false,selectedOpt=null;
  var hero=KG.el('div','kg-card mini-hero',null,KG.play);
  var opts=KG.el('div','mini-opts',null,KG.play);
  var curOptEls=[],heroTargets=[];
  /* hero draggable ek hi baar register hota hai; targets har round badalte hain */
  if(mode==='hero'){
    KG.makeDraggable(hero,{
      targets:heroTargets,snap:260,
      enabled:function(){return !lock;},
      onDrop:function(id,elm,targetEl){
        var hit=curOptEls.filter(function(x){return x.el===targetEl;})[0];
        return hit?drop(hit.item,hero,targetEl):false;
      },
      onTap:function(elm){
        heroSelected=!heroSelected;elm.classList.toggle('mini-selected',heroSelected);
      },
      onMiss:function(){KG.prompt(L('Drag it onto an answer!','जवाब पर डालो!','Jawab par drag karke dalo!'));}
    });
  }
  function show(){
    lock=false;heroSelected=false;selectedOpt=null;
    var r=rounds[round];hero.innerHTML='';opts.innerHTML='';popIn(hero);
    hero.classList.remove('mini-selected');
    if(r.hero)img(hero,r.hero,'mini-hero-img');
    KG.el('div','mini-hero-q',r.q,hero);
    if(mode==='hero')dragChip(hero);
    KG.prompt(cfg.prompt+' ('+(round+1)+' / '+rounds.length+')');
    var optEls=[];curOptEls=optEls;heroTargets.length=0;
    KG.shuffle(r.options).forEach(function(o,oi){
      var c=KG.el('div','kg-card mini-opt',null,opts);popIn(c,oi*90);
      if(o.cat||o.glyph!==undefined)img(c,o,'mini-opt-img');
      label(c,o);
      if(o.name===r.answer)correctEl=c;
      optEls.push({el:c,item:o});
      heroTargets.push({el:c,id:o.name});
      if(mode==='option'){
        dragChip(c);
        KG.makeDraggable(c,{
          targets:[{el:hero,id:'hero'}],snap:300,
          enabled:function(){return !lock;},
          onDrop:function(id,elm){return drop(o,elm,hero);},
          onTap:function(elm){
            opts.querySelectorAll('.mini-selected').forEach(function(e){e.classList.remove('mini-selected');});
            if(selectedOpt&&selectedOpt.el===elm){selectedOpt=null;return;}
            selectedOpt={el:elm,item:o};elm.classList.add('mini-selected');
          },
          onMiss:function(){KG.prompt(L('Drag it onto the picture!','तस्वीर पर डालो!','Tasveer par drag karke dalo!'));}
        });
      }else{
        /* accessibility fallback: hero tap (select), phir answer tap */
        c.addEventListener('click',function(){if(heroSelected)drop(o,hero,c);});
      }
    });
    if(mode!=='hero'){
      hero.onclick=function(){
        if(selectedOpt)drop(selectedOpt.item,selectedOpt.el,hero);
      };
    }
    if(KG.params.autoplay){
      if(mode==='hero'){
        var t=correctEl;
        KG.botDrag(hero,t,650,function(){drop(r.options.filter(function(o){return o.name===r.answer;})[0],hero,t);});
      }else{
        var c2=correctEl,o2=r.options.filter(function(o){return o.name===r.answer;})[0];
        KG.botDrag(c2,hero,650,function(){drop(o2,c2,hero);});
      }
    }
  }
  function drop(o,dragEl,targetEl){
    if(lock)return false;
    var r=rounds[round];
    if(o.name!==r.answer){
      KG.wrongFx(mode==='hero'?targetEl:dragEl);
      KG.prompt(L('Try again! Think think','फिर कोशिश करो! सोचो सोचो','Try again! Socho socho'));
      return false; /* spring back */
    }
    lock=true;heroSelected=false;selectedOpt=null;
    hero.classList.remove('mini-selected');
    splash(targetEl,'#38bdf8');
    KG.correctFx(targetEl);KG.sfx('pop');KG.addScore();
    if(mode==='hero')springHome(hero); /* hero wapas apni jagah (sank/floated dikhe) */
    else vanish(dragEl);                /* rang/machli hero me ghul gayi */
    round++;KG.after(1150,function(){
      if(round>=rounds.length)KG.finish(cfg.finish||'Sab sahi! Superstar!');
      else show();});
    return true;
  }
  show();
}
/* ORDER: item DRAG karke uske numbered slot me dalo. Galat slot/item = spring.
   cfg: {title,prompt,bg,items:[item in correct order]} */
function order(cfg){
  cfg.total=cfg.items.length;head(cfg);KG.play.classList.add('mini-order','mini-order-'+(cfg.scene||'generic'));
  var next=0,els={},slotEls=[],selected=null;
  var row=KG.el('div','mini-order-row',null,KG.play);
  var tray=KG.el('div','mini-grid',null,KG.play);tray.style.top='196px';
  cfg.items.forEach(function(it,i){
    var slot=KG.el('div','mini-slot',(i+1)+'',row);slot.id='slot-'+i;
    slotEls.push(slot);
    /* accessibility fallback: card tap (select), phir slot tap */
    slot.addEventListener('click',function(){
      if(selected)drop(selected.item,selected.el,i,slot);
    });
  });
  KG.shuffle(cfg.items).forEach(function(it,oi){
    var c=KG.el('div','kg-card mini-reveal',null,tray);popIn(c,oi*80);
    img(c,it,'mini-reveal-img');label(c,it);dragChip(c);els[it.name]=c;
    KG.makeDraggable(c,{
      targets:slotEls.map(function(s,i){return {el:s,id:i};}),snap:210,
      enabled:function(){return !c.dataset.done;},
      onDrop:function(id,elm,targetEl){return drop(it,elm,id,targetEl);},
      onTap:function(elm){
        tray.querySelectorAll('.mini-selected').forEach(function(e){e.classList.remove('mini-selected');});
        if(selected&&selected.el===elm){selected=null;return;}
        selected={el:elm,item:it};elm.classList.add('mini-selected');
      },
      onMiss:function(){KG.prompt(L('Drag it into a numbered box!','नंबर वाले डब्बे में डालो!','Number wale dabbe me drag karke dalo!'));}
    });
  });
  function drop(it,elm,slotIdx,slotEl){
    if(elm.dataset.done)return false;
    if(it!==cfg.items[next]){
      KG.wrongFx(elm);
      KG.prompt(L('First ','पहले ','Pehle ')+(cfg.items[next].name)+L(' comes!',' आएगा!',' aayega!'));
      return false;
    }
    if(slotIdx!==next){
      KG.wrongFx(slotEl);
      KG.prompt(it.name+L(' goes in box ',' डब्बे में जाएगा ',' dabbe me jayega ')+(next+1)+'!');
      return false;
    }
    elm.dataset.done='1';selected=null;elm.classList.remove('mini-selected');
    vanish(elm);KG.correctFx(slotEl);KG.sfx('pop');KG.addScore();
    slotEl.innerHTML='';
    img(slotEl,it,'mini-slot-img');slotEl.classList.add('filled');
    splash(slotEl,'#22c55e');
    next++;
    if(next>=cfg.items.length)KG.after(1200,function(){KG.finish(cfg.finish||'Sahi kram! Bahut badhiya!');});
    return true;
  }
  KG.prompt(cfg.prompt);
  if(KG.params.autoplay)cfg.items.forEach(function(it,i){
    var c=els[it.name],s=slotEls[i];
    KG.botDrag(c,s,i===0?700:260,function(){drop(it,c,i,s);});
  });
}
window.MINI={sort:sort,build:build,reveal:reveal,tapTargets:tapTargets,choice:choice,order:order,img:img};
})();
