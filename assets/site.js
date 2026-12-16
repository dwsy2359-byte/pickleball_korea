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
function ctBtns(c,en){var x=function(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')},o='';
  if(c.phone)o+='<a class="btn sm ghost" href="tel:'+x(c.phone.replace(/\D/g,''))+'">'+(en?'Call ':'전화 ')+x(c.phone)+'</a>';
  if(c.kakao&&/^https:\/\/(open|pf)\.kakao\.com\//.test(c.kakao))o+='<a class="btn sm ghost" href="'+x(c.kakao)+'" target="_blank" rel="noopener">'+(/open\.kakao/.test(c.kakao)?(en?'KakaoTalk open chat':'카카오톡 오픈채팅'):(en?'KakaoTalk channel':'카카오톡 채널'))+'</a>';
  if(c.instagram)o+='<a class="btn sm ghost" href="https://www.instagram.com/'+x(c.instagram)+'/" target="_blank" rel="noopener">'+(en?'Instagram':'인스타그램')+' @'+x(c.instagram)+'</a>';
  return o}
// 코트 연락처: 운영자가 관리 화면에서 고친 값(null이 아니면)으로 바꿔 그림, ''이면 숨김
function ctApply(b,row){var en=b.dataset.lang==='en',c={},m={phone:'contact_phone',kakao:'contact_kakao',instagram:'contact_insta'};
  Object.keys(m).forEach(function(k){var v=row&&row[m[k]];c[k]=(v===null||v===undefined)?(b.dataset['ct'+k.charAt(0).toUpperCase()+k.slice(1)]||''):v});
  var h=ctBtns(c,en);b.querySelector('.ct-b').innerHTML=h;b.hidden=!h}
document.querySelectorAll('.ct[data-op-url]').forEach(function(b){
  var k=b.dataset.opKey,h={apikey:k};if(/^eyJ/.test(k))h.Authorization='Bearer '+k;
  fetch(b.dataset.opUrl+'/rest/v1/op_courts?court_id=eq.'+encodeURIComponent(b.dataset.ct)+'&select=contact_phone,contact_kakao,contact_insta',{headers:h})
  .then(function(r){return r.ok?r.json():[]}).then(function(a){if(a&&a[0])ctApply(b,a[0])}).catch(function(){});
});
window.plCt=ctApply;
// 오픈플레이 달력 (guide/solo.html, en/guide/visitors.html): 모집판 코트의 오늘부터 15일치 칸, 주 단위, 화살표로 넘김
document.querySelectorAll('[data-opcal]').forEach(function(box){
  var en=box.dataset.lang==='en',courts=[];try{courts=JSON.parse(box.dataset.opcal)}catch(e){}
  var k=box.dataset.opKey,h={apikey:k};if(/^eyJ/.test(k))h.Authorization='Bearer '+k;
  var by={};courts.forEach(function(c){by[c.id]=c});
  var DAY=864e5,today=new Date(Date.now()+9*36e5).toISOString().slice(0,10),t0=new Date(today+'T00:00:00Z'),last=new Date(t0.getTime()+14*DAY),
      mon0=new Date(t0.getTime()-((t0.getUTCDay()+6)%7)*DAY),nW=Math.floor((last-mon0)/DAY/7)+1,wk=0,sel=today,S={},
      wd=en?['Mon','Tue','Wed','Thu','Fri','Sat','Sun']:['월','화','수','목','금','토','일'],
      LV={'초급':'Beginner','초중급':'Adv. beginner','중급':'Intermediate','중상급':'Upper int.','상급':'Advanced','올레벨':'All levels','전체':'All levels'},
      P=box.querySelector('.opcal-p'),N=box.querySelector('.opcal-n'),D=box.querySelector('.opcal-d'),L=box.querySelector('.opcal-l');
  var x=function(v){return String(v==null?'':v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')};
  var ds=function(d){return d.toISOString().slice(0,10)},end=ds(last),md=function(d){return (d.getUTCMonth()+1)+'/'+d.getUTCDate()};
  var lv=function(v){return en?String(v).replace(/초중급|중상급|올레벨|초급|중급|상급|전체/g,function(m){return LV[m]}):v};
  function week(){var m=new Date(mon0.getTime()+wk*7*DAY),a=[];for(var i=0;i<7;i++)a.push(new Date(m.getTime()+i*DAY));return a}
  function pick(){var a=week().map(ds).filter(function(s){return s>=today&&s<=end});sel=a.filter(function(s){return S[s]})[0]||a[0]||today}
  function draw(){
    var a=week();box.querySelector('.opcal-w').textContent=md(a[0])+' ~ '+md(a[6]);P.disabled=wk<=0;N.disabled=wk>=nW-1;
    D.innerHTML=a.map(function(d,i){var s=ds(d),n=(S[s]||[]).length,out=s<today||s>end;
      return '<button type="button" data-d="'+s+'" class="'+[s===sel?'on':'',s===today?'td':'',n?'has':''].join(' ')+'" aria-pressed="'+(s===sel)+'"'+(out?' disabled':'')+
        '><span>'+wd[i]+'</span><b>'+d.getUTCDate()+'</b><i>'+(n?n+(en?'':'개'):'')+'</i></button>'}).join('');
    var d=new Date(sel+'T00:00:00Z'),l=S[sel]||[],hd='<h3>'+md(d)+' ('+wd[(d.getUTCDay()+6)%7]+')</h3>';
    if(!l.length){L.innerHTML=hd+'<p class="small">'+(en?'No open play posted for this day yet.':'이 날은 아직 올라온 오픈플레이가 없어요.')+'</p>';return}
    L.innerHTML=hd+'<ul>'+l.map(function(s){var c=by[s.court_id]||{},go=new Date(s.play_date+'T'+s.start_time+'+09:00').getTime()<=Date.now(),
      left=s.capacity-s.confirmed,wf=s.confirmed+s.waiting>=s.capacity+s.wait_max,
      tag=go?(en?'Started':'시작함'):s.status!=='open'?(en?'Closed':'신청 마감'):wf?(en?'Full':'마감'):left<=0?(en?'Waitlist open':'대기 신청 가능'):(en?left+' spot'+(left>1?'s':'')+' left':left+'자리 남음');
      return '<li'+(go||wf||s.status!=='open'?' class="dim"':'')+'><a href="'+x(c.url)+'"><b>'+x(s.start_time.slice(0,5))+'-'+x(s.end_time.slice(0,5))+'</b> '+x(c.name||s.court_id)+'</a>'+
        '<span>'+x(lv(s.level))+(s.fee_won!=null?' | '+(en?s.fee_won.toLocaleString('en-US')+' won':s.fee_won.toLocaleString('ko-KR')+'원'):'')+'</span>'+
        '<em>'+s.confirmed+'/'+s.capacity+(en?'':'명')+', '+tag+'</em></li>'}).join('')+'</ul>';
  }
  P.onclick=function(){if(wk>0){wk--;pick();draw()}};N.onclick=function(){if(wk<nW-1){wk++;pick();draw()}};
  D.onclick=function(ev){var b=ev.target.closest('button[data-d]');if(b&&!b.disabled){sel=b.dataset.d;draw()}};
  fetch(box.dataset.opUrl+'/rest/v1/op_session_counts?court_id=in.('+courts.map(function(c){return encodeURIComponent(c.id)}).join(',')+')&play_date=gte.'+today+'&play_date=lte.'+end+'&status=neq.cancelled&order=play_date,start_time',{headers:h})
  .then(function(r){return r.ok?r.json():[]}).then(function(a){(a||[]).forEach(function(s){(S[s.play_date]=S[s.play_date]||[]).push(s)});pick();draw()})
  .catch(function(){pick();draw()});
});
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
