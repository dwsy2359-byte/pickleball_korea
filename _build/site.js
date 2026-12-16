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

/* schedule calendar: all months at once (stacked on phones, two side by side on PC), today marked, chips open the event details */
var cal=document.querySelector('.cal');
if(cal){
  cal.classList.add('js');
  cal.querySelectorAll('.cal-d').forEach(function(d){if(d.dataset.d===today)d.classList.add('today');else if(d.dataset.d<today)d.classList.add('past')});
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

/* open play board box on court pages and the open play guide: next 3 sessions, counts only (no nicknames, no account) */
document.querySelectorAll('[data-op-box]').forEach(function(b){
  var en=b.dataset.lang==='en',k=b.dataset.opKey,h={apikey:k};if(/^eyJ/.test(k))h.Authorization='Bearer '+k;
  var t=new Date(Date.now()+9*3600000).toISOString().slice(0,10);
  fetch(b.dataset.opUrl+'/rest/v1/op_session_counts?court_id=eq.'+encodeURIComponent(b.dataset.opBox)+'&play_date=gte.'+t+'&status=neq.cancelled&order=play_date,start_time&limit=12',{headers:h})
  .then(function(r){return r.ok?r.json():[]}).then(function(a){
    var wd=en?['Mon','Tue','Wed','Thu','Fri','Sat','Sun']:['월','화','수','목','금','토','일'],now=Date.now();
    a=a.filter(function(s){return new Date(s.play_date+'T'+s.start_time+'+09:00').getTime()>now}).slice(0,3);
    if(!a.length)return;
    b.querySelector('ul').innerHTML=a.map(function(s){var d=new Date(s.play_date+'T00:00:00'),full=s.confirmed>=s.capacity;
      return '<li><b>'+wd[(d.getDay()+6)%7]+' '+(d.getMonth()+1)+'/'+d.getDate()+' '+s.start_time.slice(0,5)+'</b> '+String(s.level).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')+' <span>'+s.confirmed+'/'+s.capacity+(en?'':'명')+' ('+(en?'M ':'남 ')+s.male+(en?', F ':', 여 ')+s.female+')'+(full?(en?', waitlist':', 대기만'):'')+'</span></li>'}).join('');
    b.hidden=false}).catch(function(){});
});

if('serviceWorker' in navigator&&location.protocol==='https:'){
  var me=document.currentScript&&document.currentScript.src;
  if(me)addEventListener('load',function(){navigator.serviceWorker.register(new URL('../sw.js',me).href).catch(function(){})});
}
})();
