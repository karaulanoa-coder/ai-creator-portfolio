// Окно с полной версией ролика: openVideo(id, название)
(function(){
  var A=document.currentScript.src.replace(/js\/site\.js.*$/,''),d,v;
  window.openVideo=function(id,title){
    if(!d){
      d=document.createElement('dialog'); d.className='vd'; d.setAttribute('aria-labelledby','vd-t');
      d.innerHTML='<div class="vd__h"><h3 id="vd-t"></h3><button type="button" aria-label="Закрыть"><svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><path d="M4 4l12 12M16 4L4 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div><video controls playsinline preload="none"></video>';
      document.body.appendChild(d); v=d.querySelector('video');
      d.querySelector('button').addEventListener('click',function(){d.close();});
      d.addEventListener('click',function(e){if(e.target===d)d.close();});
      d.addEventListener('close',function(){v.pause();v.removeAttribute('src');v.load();});
    }
    d.querySelector('h3').textContent=title; v.poster=A+'video/'+id+'.webp'; v.src=A+'video/'+id+'-full.mp4'; d.showModal();
    var p=v.play(); if(p) p.catch(function(){});
    if(typeof ym==='function') ym(114471578,'reachGoal','video_open');
  };
  document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-video]'); if(b) window.openVideo(b.dataset.video,b.dataset.title);});
})();
// Клавиши шапки и кнопки наклоняются к курсору
(function(){
  if(!window.matchMedia('(hover:hover) and (prefers-reduced-motion:no-preference)').matches) return;
  document.querySelectorAll('.nav a,.btn').forEach(function(k){
    k.addEventListener('pointermove',function(e){var r=k.getBoundingClientRect(),x=(e.clientX-r.left)/r.width,y=(e.clientY-r.top)/r.height,s=k.style;
      s.setProperty('--ry',((x-.5)*16).toFixed(1)+'deg');s.setProperty('--rx',((.5-y)*22).toFixed(1)+'deg');s.setProperty('--gx',(x*100).toFixed(0)+'%');s.setProperty('--gy',(y*100).toFixed(0)+'%');});
    k.addEventListener('pointerleave',function(){k.style.setProperty('--rx','0deg');k.style.setProperty('--ry','0deg');});
  });
})();
// Цели Яндекс Метрики: клики по контактам и соцсетям
(function(){
  var goals = [['t.me/olegwald','tg_order'],['t.me/wald_video','tg_channel'],['instagram.com','instagram'],['tiktok.com','tiktok']];
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a[href]'); if(!a || typeof ym !== 'function') return;
    for(var i=0;i<goals.length;i++){ if(a.href.indexOf(goals[i][0]) !== -1){ ym(114471578,'reachGoal',goals[i][1]); break; } }
  });
})();
// Закрывает мобильное меню после перехода по якорю
(function(){
  var t = document.getElementById('nav-toggle');
  if(!t) return;
  document.querySelectorAll('.nav a').forEach(function(a){ a.addEventListener('click', function(){ t.checked = false; }); });
})();
