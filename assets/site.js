/* pickle_lab shared script: favorites (this browser only), home screen install, copy source line, offline cache */
(function(){
var ko=document.documentElement.lang!=='en';
var KEY='pl_fav';
function get(){try{return JSON.parse(localStorage.getItem(KEY))||[]}catch(e){return []}}
function put(a){try{localStorage.setItem(KEY,JSON.stringify(a))}catch(e){}}

/* favorite buttons on court pages: <button data-fav="id" data-on="..." data-off="..."> */
document.querySelectorAll('[data-fav]').forEach(function(b){
  var id=b.dataset.fav;
  function show(){var on=get().indexOf(id)>=0;b.setAttribute('aria-pressed',on);b.textContent=on?b.dataset.on:b.dataset.off}
  b.hidden=false;show();
  b.addEventListener('click',function(){var a=get(),i=a.indexOf(id);if(i<0)a.push(id);else a.splice(i,1);put(a);show()});
});

/* court pages: mark today (Korea time) in the opening days row, and copy the address */
var wk=document.querySelector('.cp .week');
if(wk){var wi=(new Date(Date.now()+9*36e5).getUTCDay()+6)%7;if(wk.children[wi])wk.children[wi].classList.add('td')}
document.querySelectorAll('[data-copy]').forEach(function(b){var t=b.textContent;
  b.addEventListener('click',function(){if(!navigator.clipboard)return;navigator.clipboard.writeText(b.dataset.copy).then(function(){b.textContent=b.dataset.done;setTimeout(function(){b.textContent=t},1600)},function(){})})});

/* home screen: Android/desktop Chrome shows the install prompt, iPhone gets a short how-to */
var box=document.getElementById('install');
if(box){
  var btn=box.querySelector('button'),hint=box.querySelector('.ios'),ev=null;
  var standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone;
  if(!standalone){
    addEventListener('beforeinstallprompt',function(e){e.preventDefault();ev=e;box.hidden=false;btn.hidden=false});
    if(/iphone|ipad|ipod/i.test(navigator.userAgent)){box.hidden=false;hint.hidden=false}
    btn.addEventListener('click',function(){if(!ev)return;ev.prompt();ev.userChoice.then(function(){ev=null;box.hidden=true})});
    addEventListener('appinstalled',function(){box.hidden=true});
  }
}

/* schedule items whose last day has passed (Korea date) */
var today=new Date(Date.now()+9*36e5).toISOString().slice(0,10);
document.querySelectorAll('[data-end]').forEach(function(li){if(li.dataset.end<today)li.hidden=true});

/* registration badge on the tournament page: before, open or closed (Korea time) */
document.querySelectorAll('.evst[data-rs]').forEach(function(b){
  var n=Date.now(),a=Date.parse(b.dataset.rs+':00+09:00'),z=Date.parse(b.dataset.re+':00+09:00');
  var k=n<a?'':n<=z?'open':'closed';
  b.className='evst'+(k?' '+k:'');
  b.textContent=ko?(k==='open'?'접수 중':k==='closed'?'접수 마감':'접수 전'):(k==='open'?'Open':k==='closed'?'Closed':'Not open yet');
});

/* schedule month calendar: one month at a time, today marked, chips open the event details */
var cal=document.querySelector('.cal');
if(cal){
  cal.classList.add('js');
  var ms=[].slice.call(cal.querySelectorAll('.cal-m')),cur=cal.querySelector('.cal-cur'),pv=cal.querySelector('.cal-prev'),nx=cal.querySelector('.cal-next'),mi=0,m0=0;
  ms.forEach(function(m,k){if(m.dataset.m===today.slice(0,7))m0=k});
  cal.querySelectorAll('.cal-d').forEach(function(d){if(d.dataset.d===today)d.classList.add('today');else if(d.dataset.d<today)d.classList.add('past')});
  var show=function(n){mi=Math.max(0,Math.min(ms.length-1,n));ms.forEach(function(m,k){m.hidden=k!==mi});cur.textContent=ms[mi].querySelector('.cal-t').textContent;pv.disabled=mi===0;nx.disabled=mi===ms.length-1};
  show(m0);
  /* phones: swipe sideways to change month (the page still scrolls up and down) */
  var sx=null;
  cal.addEventListener('touchstart',function(e){var t=e.touches[0];sx=e.touches.length===1&&!e.target.closest('.cal-bar')?[t.clientX,t.clientY]:null},{passive:true});
  cal.addEventListener('touchend',function(e){if(!sx)return;var t=e.changedTouches[0],dx=t.clientX-sx[0],dy=t.clientY-sx[1];sx=null;
    if(Math.abs(dx)<50||Math.abs(dx)<Math.abs(dy)*1.5)return;var o=mi;show(mi+(dx<0?1:-1));
    if(mi!==o){var m=ms[mi];m.classList.remove('sl','sr');void m.offsetWidth;m.classList.add(dx<0?'sl':'sr')}},{passive:true});
  pv.onclick=function(){show(mi-1)};nx.onclick=function(){show(mi+1)};cal.querySelector('.cal-today').onclick=function(){show(m0)};
  var dlg=document.querySelector('.cal-dlg');
  if(dlg&&dlg.showModal){
    cal.addEventListener('click',function(e){
      var a=e.target.closest('.cal-ev'),li=a&&document.getElementById(a.dataset.ev);if(!li)return;
      e.preventDefault();dlg.lastChild.innerHTML=li.innerHTML;dlg.showModal();
    });
    dlg.querySelector('.cal-x').onclick=function(){dlg.close()};
    dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.close()});
  }
}

/* long copies carry the page address, so the source travels with the text */
document.addEventListener('copy',function(e){
  var a=document.activeElement;if(a&&/^(INPUT|TEXTAREA)$/.test(a.tagName))return;
  var s=String(getSelection());if(s.length<80||!e.clipboardData)return;
  e.clipboardData.setData('text/plain',s+'\n\n'+(ko?'출처: pickle_lab ':'Source: pickle_lab ')+location.href);
  e.preventDefault();
});

if('serviceWorker' in navigator&&location.protocol==='https:'){
  var me=document.currentScript&&document.currentScript.src;
  if(me)addEventListener('load',function(){navigator.serviceWorker.register(new URL('../sw.js',me).href).catch(function(){})});
}
})();
