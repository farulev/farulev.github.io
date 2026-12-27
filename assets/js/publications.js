(function(){
  var filters=document.querySelectorAll('[data-pub-filter]');
  var cards=document.querySelectorAll('[data-pub-topic]');
  if(filters.length&&cards.length){
    filters.forEach(function(btn){
      btn.addEventListener('click',function(){
        var topic=btn.getAttribute('data-pub-filter');
        filters.forEach(function(b){
          var on=b===btn;
          b.classList.toggle('on',on);
          b.setAttribute('aria-selected',on?'true':'false');
        });
        cards.forEach(function(card){
          var show=topic==='all'||card.getAttribute('data-pub-topic')===topic;
          card.hidden=!show;
        });
      });
    });
  }
  var toc=document.querySelector('.pub-toc');
  if(!toc) return;
  var links=[].slice.call(toc.querySelectorAll('a[href^="#"]'));
  var heads=links.map(function(a){return document.getElementById(a.getAttribute('href').slice(1))}).filter(Boolean);
  function mark(){
    var y=window.scrollY+120, current=heads[0];
    heads.forEach(function(h){if(h.offsetTop<=y) current=h});
    links.forEach(function(a){a.classList.toggle('on',current&&a.getAttribute('href')==='#'+current.id)});
  }
  window.addEventListener('scroll',mark,{passive:true});
  mark();
})();
