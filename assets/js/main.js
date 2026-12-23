(function(){
  var top=document.querySelector('.top'),nav=document.getElementById('nav'),bg=document.querySelector('.burger');
  function s(){top.classList.toggle('solid',window.scrollY>40||nav.classList.contains('open'))}
  window.addEventListener('scroll',s,{passive:true});s();
  bg.addEventListener('click',function(){var o=nav.classList.toggle('open');bg.setAttribute('aria-expanded',o);s()});
  nav.addEventListener('click',function(e){if(e.target.tagName==='A'){nav.classList.remove('open');bg.setAttribute('aria-expanded',false);s()}});
  // YouTube facade (privacy-enhanced, loads only on click)
  document.querySelectorAll('.yt').forEach(function(b){
    b.addEventListener('click',function(){
      var f=document.createElement('iframe');
      f.src=b.dataset.rt?'https://rutube.ru/play/embed/'+b.dataset.rt+'?autoplay=1':'https://www.youtube-nocookie.com/embed/'+b.dataset.id+'?autoplay=1&rel=0';
      f.title=b.getAttribute('aria-label')||'YouTube video';
      f.allow='accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen';
      f.allowFullscreen=true;b.innerHTML='';b.appendChild(f);b.style.cursor='default';
    },{once:true});
  });
  // Self-hosted videos: only one plays at a time
  document.querySelectorAll('.sv').forEach(function(w){
    var v=w.querySelector('video'),b=w.querySelector('.svp');
    if(!v) return;
    v.controls=false;
    v.playsInline=true;
    v.setAttribute('playsinline','');
    v.setAttribute('webkit-playsinline','');
    function start(){w.classList.add('on');v.controls=true;v.play()}
    if(b) b.addEventListener('click',start);
    v.addEventListener('play',function(){w.classList.add('on');v.controls=true});
    v.addEventListener('ended',function(){w.classList.remove('on');v.controls=false;v.currentTime=0});
  });
  var vs=document.querySelectorAll('.sv video');vs.forEach(function(v){v.addEventListener('play',function(){vs.forEach(function(o){if(o!==v)o.pause()})})});
  // Video tabs
  document.querySelectorAll('.tab').forEach(function(b){b.addEventListener('click',function(){
    document.querySelectorAll('.tab').forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-selected',x===b)});
    document.querySelectorAll('.panel').forEach(function(p){p.classList.toggle('on',p.dataset.panel===b.dataset.tab);if(p.dataset.panel!==b.dataset.tab)p.querySelectorAll('video').forEach(function(v){v.pause()})});
  })});
  // Gallery: show more
  var mp=document.querySelector('.more-ph'),gl=document.querySelector('.gal');
  if(mp&&gl){mp.addEventListener('click',function(){
    var on=gl.classList.toggle('all');
    mp.setAttribute('aria-expanded',on);
    mp.textContent=on?(mp.dataset.less||mp.textContent):(mp.dataset.more||mp.textContent);
  })}
  // Pause audio when a video starts
  document.querySelectorAll('.sv video').forEach(function(v){v.addEventListener('play',function(){var a=window.__farulevAudio;if(a)a.pause()})});
  // Listen player
  (function(){
    var box=document.querySelector('.player');
    if(!box)return;
    var audio=new Audio();
    window.__farulevAudio=audio;
    audio.preload='metadata';
    var playBtn=box.querySelector('.pplay'), titleEl=box.querySelector('.ptitle'), bar=box.querySelector('.pbar'), cur=box.querySelector('.pcur'), dur=box.querySelector('.pdur');
    var tracks=[].slice.call(document.querySelectorAll('.track'));
    function fmt(t){t=isFinite(t)?t:0;var m=Math.floor(t/60),s=Math.floor(t%60);return m+':'+(s<10?'0':'')+s}
    function load(li,auto){
      tracks.forEach(function(x){x.classList.toggle('on',x===li)});
      audio.src=li.dataset.src;
      if(titleEl) titleEl.textContent=li.dataset.title||'';
      if(auto){document.querySelectorAll('.sv video').forEach(function(v){v.pause()});audio.play()}
    }
    if(playBtn) playBtn.addEventListener('click',function(){if(audio.paused){document.querySelectorAll('.sv video').forEach(function(v){v.pause()});audio.play()}else audio.pause()});
    audio.addEventListener('play',function(){box.classList.add('on');if(playBtn)playBtn.classList.add('on')});
    audio.addEventListener('pause',function(){box.classList.remove('on');if(playBtn)playBtn.classList.remove('on')});
    audio.addEventListener('timeupdate',function(){if(bar&&!bar.matches(':active'))bar.value=audio.duration?Math.round(audio.currentTime/audio.duration*1000):0;if(cur)cur.textContent=fmt(audio.currentTime)});
    audio.addEventListener('loadedmetadata',function(){if(dur)dur.textContent=fmt(audio.duration)});
    audio.addEventListener('ended',function(){var i=tracks.findIndex(function(x){return x.classList.contains('on')});if(i>=0&&i<tracks.length-1)load(tracks[i+1],true)});
    if(bar) bar.addEventListener('input',function(){if(audio.duration)audio.currentTime=bar.value/1000*audio.duration});
    tracks.forEach(function(li){li.addEventListener('click',function(e){if(e.target.closest('.tvid'))return;load(li,true)})});
    if(tracks[0]) load(tracks[0],false);
  })();
  // Lightbox

  var links=[].slice.call(document.querySelectorAll('.gal a')),lb=document.querySelector('.lb');
  if(!lb||!links.length)return;
  var img=lb.querySelector('img'),i=0;
  function vis(){return links.filter(function(a){return a.offsetParent!==null})}
  function show(n){var v=vis();i=(n+v.length)%v.length;img.src=v[i].href;img.alt=v[i].querySelector('img').alt;lb.classList.add('on')}
  links.forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();show(vis().indexOf(a))})});
  lb.querySelector('.x').onclick=function(){lb.classList.remove('on')};
  lb.querySelector('.pv').onclick=function(e){e.stopPropagation();show(i-1)};
  lb.querySelector('.nx').onclick=function(e){e.stopPropagation();show(i+1)};
  lb.addEventListener('click',function(e){if(e.target===lb)lb.classList.remove('on')});
  document.addEventListener('keydown',function(e){if(!lb.classList.contains('on'))return;if(e.key==='Escape')lb.classList.remove('on');if(e.key==='ArrowLeft')show(i-1);if(e.key==='ArrowRight')show(i+1)});
})();

(function(){
  function boot(root){
    var slides=[].slice.call(root.querySelectorAll('picture'));
    if(slides.length<2) return;
    // Crossfade is driven by JS (below) so it also plays when the device reports reduced motion / animations off.
    var i=0, ms=parseInt(root.getAttribute('data-interval')||'6000',10);
    var timer=null;
    function load(el){
      if(!el) return;
      var imgs=el.querySelectorAll('img');
      for(var k=0;k<imgs.length;k++){
        imgs[k].loading='eager';
        if(imgs[k].decode) imgs[k].decode().catch(function(){});
      }
    }
    slides.forEach(load);
    var FADE=1600,fadeId=0;
    function fade(el,from,to,id,done){
      var t0=null;
      function step(ts){
        if(id!==fadeId) return;
        if(t0===null) t0=ts;
        var p=Math.min(1,(ts-t0)/FADE),e=p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;
        el.style.opacity=(from+(to-from)*e).toFixed(3);
        if(p<1) requestAnimationFrame(step); else if(done) done();
      }
      requestAnimationFrame(step);
    }
    function go(){
      var prev=slides[i],n=(i+1)%slides.length,next=slides[n];
      var id=++fadeId;
      load(next);
      next.style.zIndex='1';
      prev.style.zIndex='0';
      next.classList.add('on');
      fade(next,0,1,id);
      fade(prev,1,0,id,function(){
        if(id!==fadeId) return;
        prev.classList.remove('on');
        prev.style.opacity='';prev.style.zIndex='';next.style.opacity='';next.style.zIndex='';
      });
      i=n;
      load(slides[(i+1)%slides.length]);
    }
    function stop(){ if(timer){clearInterval(timer);timer=null} }
    function start(){ if(!timer) timer=setInterval(go, ms); }
    document.addEventListener('visibilitychange', function(){
      if(document.hidden) stop(); else start();
    });
    // Pause only when the block is off-screen; never wait on IO to start
    // (a late or false-negative observer would freeze the first slide).
    if('IntersectionObserver' in window){
      var io=new IntersectionObserver(function(entries){
        var on=entries[0].isIntersecting && !document.hidden;
        if(on) start(); else stop();
      }, {threshold:0.01});
      io.observe(root);
    }
    if(!document.hidden) start();
  }
  var roots=document.querySelectorAll('.hero-slides, .about-slides');
  for(var r=0;r<roots.length;r++) boot(roots[r]);
})();

(function(){
  var dataEl=document.getElementById('shop-data');
  if(!dataEl) return;
  var cfg;
  try{ cfg=JSON.parse(dataEl.textContent); }catch(e){ return; }
  var byId={};
  (cfg.products||[]).forEach(function(p){ byId[p.id]=p; });
  var chosen={};
  (cfg.products||[]).forEach(function(p){
    if(p.sizes&&p.sizes.length) chosen[p.id]=p.sizes.indexOf('M')>=0?'M':p.sizes[0];
  });

  function orderHref(p, sz){
    var txt=(cfg.order_prefix||'Order: ')+p.name+(sz?' ('+sz+')':'')+' - '+p.price_fmt;
    if(cfg.china){
      return 'mailto:'+cfg.email+'?subject='+encodeURIComponent(txt)+'&body='+encodeURIComponent(txt+'\n');
    }
    return cfg.tg_base+'?text='+encodeURIComponent(txt);
  }

  function syncCard(id){
    var p=byId[id];
    if(!p) return;
    var sz=chosen[id]||'';
    document.querySelectorAll('.product[data-pid="'+id+'"]').forEach(function(card){
      card.querySelectorAll('.sz').forEach(function(b){
        var on=b.dataset.size===sz;
        b.classList.toggle('on', on);
        b.setAttribute('aria-checked', on?'true':'false');
      });
      var tg=card.querySelector('.tg-order');
      if(tg) tg.href=orderHref(p, sz);
    });
  }

  document.addEventListener('click', function(e){
    var szBtn=e.target.closest('.sz');
    if(szBtn){
      var host=szBtn.closest('[data-pid]');
      if(host){
        var id=host.dataset.pid;
        chosen[id]=szBtn.dataset.size;
        syncCard(id);
        if(modal&&modal.classList.contains('on')&&modal.dataset.pid===id) renderModalSizes(id);
      }
      return;
    }
    var tab=e.target.closest('.stab');
    if(tab){
      var cat=tab.dataset.cat;
      document.querySelectorAll('.stab').forEach(function(x){
        var on=x===tab;
        x.classList.toggle('on', on);
        x.setAttribute('aria-selected', on?'true':'false');
      });
      document.querySelectorAll('.shop-grid .product').forEach(function(card){
        var show=(cat==='all'||card.dataset.cat===cat);
        card.hidden=!show;
      });
      return;
    }
    var openEl=e.target.closest('.p-open');
    if(openEl){
      var card=openEl.closest('.product');
      if(card) openModal(card.dataset.pid);
    }
  });

  // Product modal
  var modal=document.querySelector('.pmodal');
  if(!modal) return;
  var mImg=modal.querySelector('.pm-main img');
  var mThumbs=modal.querySelector('.pm-thumbs');
  var mKicker=modal.querySelector('.pm-k');
  var mTitle=modal.querySelector('.pm-title');
  var mPrice=modal.querySelector('.pm-price');
  var mColor=modal.querySelector('.pm-color');
  var mDesc=modal.querySelector('.pm-desc');
  var mSzWrap=modal.querySelector('.pm-sz-wrap');
  var mSzList=modal.querySelector('.pm-sizes');
  var mBuy=modal.querySelector('.pm-buy');
  var mTg=modal.querySelector('.pm-tg');
  var mNote=modal.querySelector('.pm-note');

  function renderModalSizes(id){
    var p=byId[id];
    if(!p) return;
    var sz=chosen[id]||'';
    if(!p.sizes||!p.sizes.length){
      mSzWrap.hidden=true;
      mSzList.innerHTML='';
    } else {
      mSzWrap.hidden=false;
      mSzList.innerHTML='';
      p.sizes.forEach(function(s){
        var b=document.createElement('button');
        b.type='button';
        b.className='sz'+(s===sz?' on':'');
        b.dataset.size=s;
        b.setAttribute('role','radio');
        b.setAttribute('aria-checked',s===sz?'true':'false');
        b.textContent=s;
        mSzList.appendChild(b);
      });
    }
    if(mTg&&!mTg.hidden) mTg.href=orderHref(p, sz);
  }

  function openModal(id){
    var p=byId[id];
    if(!p) return;
    modal.dataset.pid=id;
    var gal=(p.gallery&&p.gallery.length)?p.gallery:[p.img];
    mImg.src=gal[0];
    mImg.alt=p.alt||p.name;
    mThumbs.innerHTML='';
    if(gal.length>1){
      mThumbs.hidden=false;
      gal.forEach(function(src,idx){
        var tb=document.createElement('button');
        tb.type='button';
        tb.className='pm-th'+(idx===0?' on':'');
        tb.setAttribute('aria-label',(p.name||'')+' '+(idx+1));
        var im=document.createElement('img');
        im.src=src; im.alt='';
        tb.appendChild(im);
        tb.addEventListener('click',function(){
          mImg.src=src;
          mThumbs.querySelectorAll('.pm-th').forEach(function(x){x.classList.toggle('on',x===tb)});
        });
        mThumbs.appendChild(tb);
      });
    } else {
      mThumbs.hidden=true;
    }
    mKicker.textContent=p.badge||cfg.kicker||'FARULEV';
    mTitle.textContent=p.name;
    mPrice.textContent=p.price_fmt;
    mColor.textContent=p.color||'';
    mColor.hidden=!p.color;
    mDesc.textContent=p.desc;
    if(p.buy_url){
      mBuy.hidden=false;
      mBuy.href=p.buy_url;
      mBuy.textContent=cfg.buy_label;
      mTg.className='btn xs tg-btn tg-order pm-tg';
      mTg.textContent=cfg.tg_label;
    } else {
      mBuy.hidden=true;
      mTg.className='btn acc xs tg-order pm-tg';
      mTg.textContent=cfg.tg_label;
    }
    mNote.textContent=p.digital?(cfg.digital_note||''):(p.made_to_order?(cfg.mto_note||''):(cfg.delivery_note||''));
    renderModalSizes(id);
    modal.classList.add('on');
    document.body.style.overflow='hidden';
  }

  function closeModal(){
    modal.classList.remove('on');
    document.body.style.overflow='';
  }

  modal.querySelector('.pm-close').addEventListener('click', closeModal);
  modal.addEventListener('click', function(e){ if(e.target===modal) closeModal(); });
  document.addEventListener('keydown', function(e){ if(e.key==='Escape'&&modal.classList.contains('on')) closeModal(); });
})();

(function(){
  var form=document.querySelector('.sub-form');
  if(!form) return;
  var email=form.querySelector('#sub-email');
  var honey=form.querySelector('[name="_honey"]');
  var btn=form.querySelector('button[type=submit]');
  var ok=form.querySelector('.sub-ok');
  var err=form.querySelector('.sub-err');
  var ajax=form.getAttribute('data-ajax')||'';
  function showOk(){
    form.classList.add('is-sent');
    if(err) err.hidden=true;
    if(ok) ok.hidden=false;
    if(email) email.blur();
  }
  function showErr(){
    if(ok) ok.hidden=true;
    if(err) err.hidden=false;
    if(btn) btn.disabled=false;
  }
  form.addEventListener('submit', function(e){
    e.preventDefault();
    if(form.classList.contains('is-sent')) return;
    if(!email || !email.value.trim() || !email.checkValidity()){
      if(email) email.reportValidity();
      return;
    }
    if(err) err.hidden=true;
    if(honey && honey.value){ showOk(); return; }
    if(!ajax){ showErr(); return; }
    if(btn) btn.disabled=true;
    var body={
      email:email.value.trim(),
      _subject:'New FARULEV subscriber',
      _captcha:'false',
      _template:'table'
    };
    var ctrl=typeof AbortController==='function'?new AbortController():null;
    var timer=setTimeout(function(){ if(ctrl) ctrl.abort(); }, 15000);
    fetch(ajax, {
      method:'POST',
      headers:{'Content-Type':'application/json','Accept':'application/json'},
      body:JSON.stringify(body),
      signal:ctrl?ctrl.signal:undefined
    }).then(function(r){
      return r.json().then(function(d){ return {ok:r.ok, d:d}; }).catch(function(){ return {ok:r.ok, d:{}}; });
    }).then(function(res){
      var okFlag=res.d && (res.d.success===true || res.d.success==='true');
      if(okFlag || res.ok) showOk();
      else showErr();
    }).catch(function(){ showErr(); }).then(function(){ clearTimeout(timer); });
  });
})();
// Terhon Zen Apple scroll-reveal
(function(){
  if(!document.body||!document.body.classList.contains('tz-body')) return;
  if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var groups=[
    {sel:'.tz-h2',step:0},
    {sel:'.tz-rail a',step:65,max:4},
    {sel:'.tz-poster-vis a',step:90,max:2},
    {sel:'.tz-poster-copy',step:120},
    {sel:'.tz-bento-grid a',step:55,max:4},
    {sel:'.tz-end h2, .tz-end-sub, .tz-end .tz-pills-cta',step:75,max:3}
  ];
  var targets=[];
  groups.forEach(function(g){
    var els=[].slice.call(document.querySelectorAll(g.sel));
    els.forEach(function(el,idx){
      el.classList.add('tz-r');
      var slot=g.max?(idx%g.max):idx;
      el.style.setProperty('--tz-d',(slot*g.step)+'ms');
      targets.push(el);
    });
  });
  if(!targets.length) return;
  document.documentElement.classList.add('tz-anim');
  function showEl(el){el.classList.add('in')}
  function sweep(){
    var h=window.innerHeight||800;
    for(var i=0;i<targets.length;i++){
      if(targets[i].classList.contains('in')) continue;
      var r=targets[i].getBoundingClientRect();
      if(r.top<h*0.97&&r.bottom>-40) showEl(targets[i]);
    }
  }
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if(en.isIntersecting){showEl(en.target);io.unobserve(en.target)}
      });
    },{threshold:0.06,rootMargin:'0px 0px -4% 0px'});
    targets.forEach(function(el){io.observe(el)});
  } else {
    targets.forEach(showEl);
  }
  sweep();
  window.addEventListener('load',sweep,{once:true});
  var hero=document.querySelector('.tz-hero-apple'),phones=document.querySelector('.tz-hero-phones'),bg=document.querySelector('.tz-hero-bg img'),ticking=false;
  function onScroll(){
    sweep();
    if(!hero||ticking) return;
    ticking=true;
    requestAnimationFrame(function(){
      ticking=false;
      var y=window.scrollY||0,hh=hero.offsetHeight||800;
      if(y<=hh*1.2){
        if(phones) phones.style.setProperty('--tz-py',(-Math.min(y,hh)*0.07).toFixed(1)+'px');
        if(bg) bg.style.setProperty('--tz-by',(Math.min(y,hh)*0.12).toFixed(1)+'px');
      }
    });
  }
  window.addEventListener('scroll',onScroll,{passive:true});
})();

// FARULEV: Apple/Terhon-style smooth reveal of content blocks on scroll (all devices, also with reduced motion)
(function(){
  if(!document.body||document.body.classList.contains('tz-body')) return;
  var main=document.getElementById('main');
  if(!main) return;
  var targets=[];
  var secs=[].slice.call(main.querySelectorAll(':scope > section'));
  secs.forEach(function(sec){
    if(sec.classList.contains('hero')) return;
    var wrap=sec.querySelector(':scope > .wrap')||sec;
    var kids=[].slice.call(wrap.children);
    if(!kids.length) kids=[sec];
    kids.forEach(function(el,idx){
      if(el.tagName==='SCRIPT') return;
      el.classList.add('fv-r');
      el.style.setProperty('--fv-d',(Math.min(idx,4)*70)+'ms');
      targets.push(el);
    });
  });
  if(!targets.length) return;
  document.documentElement.classList.add('fv-anim');
  function showEl(el){el.classList.add('in')}
  function sweep(){
    var h=window.innerHeight||800;
    for(var j=0;j<targets.length;j++){
      if(targets[j].classList.contains('in')) continue;
      var r=targets[j].getBoundingClientRect();
      if(r.top<h*0.96&&r.bottom>-40) showEl(targets[j]);
    }
  }
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(entries){
      entries.forEach(function(en){ if(en.isIntersecting){showEl(en.target);io.unobserve(en.target)} });
    },{threshold:0.05,rootMargin:'0px 0px -4% 0px'});
    targets.forEach(function(el){io.observe(el)});
  }
  sweep();
  window.addEventListener('load',sweep,{once:true});
  window.addEventListener('scroll',sweep,{passive:true});
  window.addEventListener('resize',sweep,{passive:true});
  // Safety: nothing stays hidden if something goes wrong
  setTimeout(function(){ sweep(); },4000);
  // Deep links (#book etc.)
  window.addEventListener('hashchange',function(){ setTimeout(sweep,50); setTimeout(sweep,700); });
})();

// Desktop hamburger: close on Escape
(function(){
  var nav=document.getElementById('nav'),bg=document.querySelector('.burger');
  if(!nav||!bg) return;
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape'&&nav.classList.contains('open')){nav.classList.remove('open');bg.setAttribute('aria-expanded','false');bg.focus();}
  });
})();
