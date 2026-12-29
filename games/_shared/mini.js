/* Mini game templates for trending-format kids games.
   Templates: sort, build, reveal, tapTargets, choice, order.
   Sab autoplay bot + seed + theme/lang/level (kids.js) ke saath chalte hain.
   Item format: {name:'Apple', hi:'Seb', cat:'fruits-food', icon:'apple', color:'#ef4444', emoji-free}
   cat/icon optional — bina icon ke bada rang-biranga shape/letter dikhega. */
(function(){
'use strict';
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
/* SORT: beech me item, neeche bins. Sahi bin tap karo.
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
  var round=0,lock=false,cur=null,binEls={};
  var pile=KG.el('div','mini-pile',null,KG.play);
  var bins=KG.el('div','mini-bins'+(binsList.length>4?' mini-bins-many':''),null,KG.play);
  binsList.forEach(function(b){
    var el=KG.el('div','kg-card mini-bin',null,bins);
    el.style.borderColor=b.color||'#fff';
    if(binsList.length>4)el.style.width=Math.floor((1180-(binsList.length-1)*16)/binsList.length)+'px';
    if((b.cat&&b.icon)||b.glyph)img(el,b,'mini-bin-img');
    label(el,b);binEls[b.id]=el;
    el.addEventListener('click',function(){choose(b,el);});
  });
  function show(){
    lock=false;cur=rounds[round];pile.innerHTML='';
    var card=KG.el('div','kg-card mini-item kg-bob',null,pile);
    img(card,cur,'mini-item-img');label(card,cur);
    KG.prompt(cfg.prompt+' ('+(round+1)+' / '+rounds.length+')');
    if(KG.params.autoplay)KG.botClick(binEls[cur.bin],1650);
  }
  function choose(b,el){
    if(lock)return;
    if(b.id!==cur.bin){KG.wrongFx(el);KG.prompt('Try again! Dhyaan se dekho');return;}
    lock=true;KG.correctFx(el);KG.addScore();KG.sfx('pop');
    pile.firstChild.classList.add('mini-fly');
    round++;KG.after(1050,function(){
      if(round>=rounds.length)KG.finish(cfg.finish||'Sorting champion! Sab alag ho gaya!');
      else show();});
  }
  show();
}
/* BUILD: scene par pieces ek-ek karke lagao, sahi piece chuno.
   cfg: {title,prompt,bg,scene:'castle'|'generic',pieces:[item...],choices:3} */
function build(cfg){
  cfg.total=cfg.pieces.length;head(cfg);KG.play.classList.add('mini-build','mini-build-'+(cfg.scene||'generic'));
  var step=0,lock=false,correctEl=null;
  var scene=KG.el('div','mini-scene mini-scene-'+(cfg.scene||'generic'),null,KG.play);
  var opts=KG.el('div','mini-opts',null,KG.play);
  function show(){
    lock=false;opts.innerHTML='';
    KG.prompt(cfg.prompt+' ('+(step+1)+' / '+cfg.pieces.length+')');
    var want=cfg.pieces[step];
    var others=KG.sample(cfg.pieces.filter(function(p,i){return i!==step;}),2);
    KG.shuffle([want].concat(others)).forEach(function(p){
      var c=KG.el('div','kg-card mini-opt',null,opts);c.dataset.name=p.name||'';
      img(c,p,'mini-opt-img');label(c,p);
      if(p===want)correctEl=c;
      c.addEventListener('click',function(){choose(c,p);});
    });
    if(KG.params.autoplay)KG.botClick(correctEl,1900);
  }
  function choose(c,p){
    if(lock)return;
    if(p!==cfg.pieces[step]){KG.wrongFx(c);KG.prompt('Try again! Pehle ye wala nahi');return;}
    lock=true;KG.correctFx(c);KG.addScore();
    var placed=KG.el('div','mini-placed mini-placed-'+step,null,scene);placed.dataset.name=p.name||'';
    img(placed,p,'mini-placed-img');label(placed,p);
    step++;KG.after(1100,function(){
      if(step>=cfg.pieces.length){scene.classList.add('mini-done');KG.finish(cfg.finish||'Ban gaya! Bahut badhiya!');}
      else show();});
  }
  show();
}
/* REVEAL: band dabbe/ande/doors tap karo, andar se cheez niklegi.
   cfg: {title,prompt,bg,items:[item...],cover:{name,cat,icon,color}} */
function reveal(cfg){
  cfg.total=cfg.items.length;head(cfg);KG.play.classList.add('mini-reveal-t','mini-reveal-'+(cfg.scene||'generic'));
  var items=KG.shuffle(cfg.items),opened=0,els=[];
  var grid=KG.el('div','mini-grid',null,KG.play);
  items.forEach(function(it){
    var c=KG.el('div','kg-card mini-reveal',null,grid);
    img(c,cfg.cover,'mini-reveal-img');
    KG.el('div','mini-name',cfg.cover.name||'Tap karo!',c);
    els.push(c);
    c.addEventListener('click',function(){
      if(c.dataset.open)return;c.dataset.open='1';c.innerHTML='';
      img(c,it,'mini-reveal-img');label(c,it);
      KG.correctFx(c);KG.addScore();opened++;
      KG.prompt(it.name+'! '+(it.hi||''));
      if(opened>=items.length)KG.after(1200,function(){KG.finish(cfg.finish||'Sab khul gaya!');});
    });
  });
  if(KG.params.autoplay)els.forEach(function(e,i){KG.botClick(e,i===0?1200:0);});
}
/* TAP TARGETS: screen par cheezein, sirf sahi wali tap karo (germs/dirt/toys).
   cfg: {title,prompt,bg,targets:[item],decoys:[item],rounds} har round ek target-set */
function tapTargets(cfg){
  cfg.total=cfg.targets.length;head(cfg);KG.play.classList.add('mini-tap','mini-tap-'+(cfg.scene||'generic'));
  var field=KG.el('div','mini-field',null,KG.play);
  var spots=KG.shuffle([[90,60],[330,40],[570,70],[810,40],[1030,70],[150,300],[420,320],[690,300],[950,320],[260,180],[760,180],[520,190]]);
  var left=cfg.targets.length,els=[];
  cfg.targets.concat(cfg.decoys||[]).forEach(function(it,i){
    var c=KG.el('div','mini-target kg-bob',null,field);
    c.style.left=spots[i%spots.length][0]+'px';c.style.top=spots[i%spots.length][1]+'px';
    img(c,it,'mini-target-img');label(c,it);
    if(it.target){els.push(c);}
    c.addEventListener('click',function(){
      if(c.dataset.done)return;
      if(!it.target){KG.wrongFx(c);KG.prompt('Ye wala nahi! Dhyaan se');return;}
      c.dataset.done='1';KG.correctFx(c);KG.addScore();c.classList.add('mini-pop-out');
      left--;KG.prompt(cfg.prompt+' ('+(cfg.targets.length-left)+' / '+cfg.targets.length+')');
      if(left<=0)KG.after(1100,function(){KG.finish(cfg.finish||'Sab saaf! Shabash!');});
    });
  });
  KG.prompt(cfg.prompt);
  if(KG.params.autoplay)els.forEach(function(e,i){KG.botClick(e,i===0?1300:0);});
}
/* CHOICE: sawal + hero + options (science/quiz style).
   cfg: {title,prompt,bg,rounds:[{q,hero:item,options:[item],answer:index-of-name}]} */
function choice(cfg){
  cfg.total=cfg.rounds.length;head(cfg);KG.play.classList.add('mini-choice','mini-choice-'+(cfg.scene||'generic'));
  var rounds=KG.shuffle(cfg.rounds),round=0,lock=false,correctEl=null;
  var hero=KG.el('div','kg-card mini-hero',null,KG.play);
  var opts=KG.el('div','mini-opts',null,KG.play);
  function show(){
    lock=false;var r=rounds[round];hero.innerHTML='';opts.innerHTML='';
    if(r.hero)img(hero,r.hero,'mini-hero-img');
    KG.el('div','mini-hero-q',r.q,hero);
    KG.prompt(cfg.prompt+' ('+(round+1)+' / '+rounds.length+')');
    KG.shuffle(r.options).forEach(function(o){
      var c=KG.el('div','kg-card mini-opt',null,opts);
      if(o.cat||o.glyph)img(c,o,'mini-opt-img');
      label(c,o);
      if(o.name===r.answer)correctEl=c;
      c.addEventListener('click',function(){
        if(lock)return;
        if(o.name!==r.answer){KG.wrongFx(c);KG.prompt('Try again! Socho socho');return;}
        lock=true;KG.correctFx(c);KG.addScore();round++;
        KG.after(1150,function(){
          if(round>=rounds.length)KG.finish(cfg.finish||'Sab sahi! Superstar!');
          else show();});
      });
    });
    if(KG.params.autoplay)KG.botClick(correctEl,2000);
  }
  show();
}
/* ORDER: cheezon ko sahi kram me tap karo (life cycle, planets, domino).
   cfg: {title,prompt,bg,items:[item in correct order]} */
function order(cfg){
  cfg.total=cfg.items.length;head(cfg);KG.play.classList.add('mini-order','mini-order-'+(cfg.scene||'generic'));
  var next=0,els={};
  var row=KG.el('div','mini-order-row',null,KG.play);
  var tray=KG.el('div','mini-grid',null,KG.play);tray.style.top='196px';
  cfg.items.forEach(function(it,i){
    var slot=KG.el('div','mini-slot',(i+1)+'',row);slot.id='slot-'+i;
  });
  KG.shuffle(cfg.items).forEach(function(it){
    var c=KG.el('div','kg-card mini-reveal',null,tray);
    img(c,it,'mini-reveal-img');label(c,it);els[it.name]=c;
    c.addEventListener('click',function(){
      if(c.dataset.done)return;
      if(it!==cfg.items[next]){KG.wrongFx(c);KG.prompt('Pehle '+(cfg.items[next].name)+' aayega!');return;}
      c.dataset.done='1';KG.correctFx(c);KG.addScore();
      var slot=document.getElementById('slot-'+next);slot.innerHTML='';
      img(slot,it,'mini-slot-img');slot.classList.add('filled');
      c.classList.add('mini-pop-out');next++;
      if(next>=cfg.items.length)KG.after(1200,function(){KG.finish(cfg.finish||'Sahi kram! Bahut badhiya!');});
    });
  });
  KG.prompt(cfg.prompt);
  if(KG.params.autoplay)cfg.items.forEach(function(it,i){KG.botClick(els[it.name],i===0?1400:0);});
}
window.MINI={sort:sort,build:build,reveal:reveal,tapTargets:tapTargets,choice:choice,order:order,img:img};
})();
