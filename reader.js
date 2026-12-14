/* Reader tools for Jamestown Island News (Dec. 1, 2026):
   1. Breaking alerts: red bar at the very top, from data/alerts.json (expires on its own) plus current
      National Weather Service warnings for Jamestown. Hidden when there is nothing current.
   2. Today on the Island: weather (NWS), tides (NOAA West Jamestown station), sunrise and sunset
      (worked out in the browser), the ferry, and what's open today (data/today.json). Front page only,
      under the Sunday box on Sundays.
   3. Date stamps: dates on the front page headline list; full date with year on stories, plus "Updated"
      when a story has an updated field.
   4. Search: the existing search box also finds site pages (data/pages.json) and archived stories.
   5. Section menu: This Week and Visitor Guide links under More.
   6. Footer: corrections line and link.
   7. Push alerts: switched off until data/push.json has a OneSignal app id and enabled true.
   Nothing here moves or removes stories. Plain text, list rows, nautical colors. */
(function(){
 const TZ='America/New_York',LAT=41.4968,LON=-71.3673;
 const X=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const U=u=>{const t=String(u==null?'':u);return /^(https?:\/\/|\/|\?)/i.test(t)?X(t):'#'};
 const ymd=d=>d.toLocaleDateString('en-CA',{timeZone:TZ});
 const hm=d=>d.toLocaleTimeString('en-US',{timeZone:TZ,hour:'numeric',minute:'2-digit'});
 const J=(u,ttl)=>{const k='r27:'+u;try{const c=JSON.parse(sessionStorage.getItem(k)||'null');if(c&&Date.now()-c.t<(ttl||6e5))return Promise.resolve(c.d)}catch(_){}
  return fetch(u,{cache:'no-cache'}).then(r=>r.ok?r.json():null).then(d=>{if(d){try{sessionStorage.setItem(k,JSON.stringify({t:Date.now(),d}))}catch(_){}}return d}).catch(()=>null)};
 const view=()=>{try{return STATE.view}catch(_){return ''}};
 const css=`
#alert27{background:#E8000B;color:#fff;font:600 14px/1.35 var(--body,system-ui,sans-serif);border-bottom:2px solid #fff}
#alert27 p{margin:0 auto;max-width:1100px;padding:8px 14px;display:flex;gap:10px;align-items:baseline;flex-wrap:wrap}
#alert27 p+p{border-top:1px solid rgba(255,255,255,.35)}
#alert27 b{font:800 11px/1 var(--mono,monospace);letter-spacing:.12em;text-transform:uppercase;flex:none}
#alert27 a{color:#fff;text-decoration:underline;font-weight:700}
#alert27 span.s{opacity:.85;font-weight:500;font-size:12px}
#today27#today27{display:block;margin:0 0 16px;padding:12px 16px 10px;background:#0F1F36;border:1px solid rgba(212,236,245,.28);border-radius:10px;color:#FFFFFF;font:15px/1.4 var(--body,system-ui,sans-serif)}
#today27 h2{margin:0;font-size:18px;line-height:1.2;color:#fff;font-weight:800}
#today27 .d{margin:2px 0 6px;font:700 11px/1.2 var(--mono,monospace);letter-spacing:.1em;text-transform:uppercase;color:#D9D9D9}
#today27 ul{list-style:none;margin:0;padding:0}
#today27 li{display:grid;grid-template-columns:110px 1fr;gap:10px;padding:6px 0;border-top:1px solid rgba(212,236,245,.14)}
#today27 li>b{font:700 11px/1.6 var(--mono,monospace);letter-spacing:.08em;text-transform:uppercase;color:#FFFFFF}
#today27 a{color:#FFFFFF;text-decoration:underline;text-decoration-color:rgba(238,233,229,.4)}
#today27 .x{color:#D9D9D9}
#today27 .f{margin:6px 0 0;font-size:11px;color:#D9D9D9}
@media(max-width:520px){#today27 li{grid-template-columns:1fr;gap:1px}}
.d27.d27{display:block;margin-top:3px;font:700 10px/1.2 var(--mono,monospace);letter-spacing:.08em;text-transform:uppercase;color:#D9D9D9}
.upd27{display:block;margin-top:4px;font:600 12px/1.3 var(--body,system-ui);color:#D9D9D9}
#srPop a.pg27 span{color:#FFFFFF}
:root #nav .nb27.lk27{order:45;text-decoration:none}
:root[data-t27] #nav:not(.open27) .nb27.lk27{display:none!important}
.cor27{margin:6px auto 0;max-width:1100px;padding:0 14px;text-align:center;font:12px/1.4 var(--body,system-ui);color:#D9D9D9}
.cor27 a{color:#FFFFFF}
#push27{all:unset;cursor:pointer;font:700 11px/1 var(--mono,monospace);letter-spacing:.06em;text-transform:uppercase;color:#FFFFFF;text-decoration:underline}`;
 function style(){if(document.getElementById('r27css'))return;const s=document.createElement('style');s.id='r27css';s.textContent=css;document.head.appendChild(s)}

 /* ---------- 1. breaking alerts ---------- */
 let AL=null;
 function alerts(){
  const now=new Date(),nowS=ymd(now)+'T'+now.toLocaleTimeString('en-GB',{timeZone:TZ,hour:'2-digit',minute:'2-digit'});
  Promise.all([J('data/alerts.json?'+Math.floor(Date.now()/3e5),3e5),
   J('https://api.weather.gov/alerts/active?point='+LAT+','+LON,3e5)]).then(([a,n])=>{
   const L=[];
   ((a&&a.alerts)||[]).forEach(x=>{if(x&&x.text&&(!x.expires||x.expires>nowS))L.push({k:'Alert',t:x.text,s:x.source,u:x.url})});
   ((n&&n.features)||[]).map(f=>f.properties||{}).filter(p=>p.status==='Actual'&&p.messageType!=='Cancel'&&(/Warning$/.test(p.event||'')||/^(Severe|Extreme)$/.test(p.severity||''))&&(!p.ends&&!p.expires||new Date(p.ends||p.expires)>now))
    .forEach(p=>L.push({k:'Weather',t:p.event+(p.ends||p.expires?' until '+new Date(p.ends||p.expires).toLocaleString('en-US',{timeZone:TZ,weekday:'short',hour:'numeric',minute:'2-digit'}):''),s:'National Weather Service',u:'https://forecast.weather.gov/MapClick.php?lat='+LAT+'&lon='+LON}));
   AL=L;paintAlerts()})}
 function paintAlerts(){let b=document.getElementById('alert27');
  if(!AL||!AL.length){if(b)b.remove();return}
  if(!b){b=document.createElement('div');b.id='alert27';b.setAttribute('role','alert');document.body.insertBefore(b,document.body.firstChild)}
  b.innerHTML=AL.map(x=>'<p><b>'+X(x.k)+'</b><span>'+X(x.t)+'</span>'+(x.s?'<span class="s">'+X(x.s)+'</span>':'')+(x.u?'<a href="'+U(x.u)+'" target="_blank" rel="noopener">Details</a>':'')+'</p>').join('')}

 /* ---------- 2. today on the island ---------- */
 function sun(dateStr){/* NOAA solar equations; returns [sunrise,sunset] Date */
  const rad=Math.PI/180,d=new Date(dateStr+'T12:00:00Z'),jd=d.getTime()/864e5+2440587.5,n=Math.round(jd-2451545+0.0008);
  const Js=n-LON/360,M=(357.5291+0.98560028*Js)%360,C=1.9148*Math.sin(M*rad)+0.02*Math.sin(2*M*rad)+0.0003*Math.sin(3*M*rad);
  const lam=(M+C+180+102.9372)%360,Jt=2451545+Js+0.0053*Math.sin(M*rad)-0.0069*Math.sin(2*lam*rad);
  const dec=Math.asin(Math.sin(lam*rad)*Math.sin(23.4397*rad)),w=Math.acos((Math.sin(-0.833*rad)-Math.sin(LAT*rad)*Math.sin(dec))/(Math.cos(LAT*rad)*Math.cos(dec)))/rad;
  const t=j=>new Date((j-2440587.5)*864e5);return [t(Jt-w/360),t(Jt+w/360)]}
 let TD=null,WX=null,TIDE=null,asked=0;
 function loadToday(){if(asked)return;asked=1;const k=ymd(new Date()).replace(/-/g,'');
  J('data/today.json?'+k,36e5).then(d=>{TD=d;paintToday()});
  J('https://api.weather.gov/gridpoints/BOX/68,60/forecast',18e5).then(d=>{WX=(d&&d.properties&&d.properties.periods)||[];paintToday()});
  J('https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=predictions&application=JamestownIslandNews&datum=MLLW&station=8453742&time_zone=lst_ldt&units=english&interval=hilo&format=json&begin_date='+k+'&range=24',36e5).then(d=>{TIDE=(d&&d.predictions)||[];paintToday()})}
 function openNow(o,now){const dow=new Date(ymd(now)+'T12:00:00Z').getUTCDay(),h=(o.hours||{})[dow];
  if(!h)return '<span class="x">closed today</span>';const t=now.toLocaleTimeString('en-GB',{timeZone:TZ,hour:'2-digit',minute:'2-digit'});
  const f=s=>{const[a,b]=s.split(':').map(Number);return (a%12||12)+(b?':'+String(b).padStart(2,'0'):'')+(a<12?' AM':' PM')};
  return (t<h[0]?'opens '+f(h[0]):t<h[1]?'open to '+f(h[1]):'<span class="x">closed for the day</span>')}
 function rows(){const now=new Date(),k=ymd(now),R=[];
  if(WX&&WX.length){const p=WX.slice(0,2).map(p=>X(p.name)+': '+X(p.shortForecast)+', '+(p.isDaytime?'high ':'low ')+X(p.temperature)+'°'+X(p.temperatureUnit||'F'));
   R.push(['Weather','<a href="https://forecast.weather.gov/MapClick.php?lat='+LAT+'&lon='+LON+'" target="_blank" rel="noopener">'+p.join(' · ')+'</a>'])}
  if(TIDE&&TIDE.length){const t=TIDE.map(x=>{const d=new Date(x.t.replace(' ','T')+':00');return (x.type==='H'?'High ':'Low ')+d.toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit'})}).slice(0,4);
   R.push(['Tides','<a href="https://tidesandcurrents.noaa.gov/noaatidepredictions.html?id=8453742" target="_blank" rel="noopener">'+t.join(' · ')+'</a>'])}
  const s=sun(k);R.push(['Sun','Sunrise '+hm(s[0])+' · Sunset '+hm(s[1])]);
  if(TD){const f=(TD.ferry||[]).find(x=>k>=x.from&&k<=x.to)||TD.ferry_default;if(f)R.push(['Ferry','<a href="'+U(f.url)+'" target="_blank" rel="noopener">'+X(f.text)+'</a>']);
   if(TD.open&&TD.open.length)R.push(['Open today',TD.open.map(o=>'<a href="'+U(o.url)+'" target="_blank" rel="noopener">'+X(o.name)+'</a> '+openNow(o,now)).join(' · ')])}
  return R}
 function paintToday(){
  const old=document.getElementById('today27');
  if(view()!=='front'||/[?&]story=/.test(location.search)){if(old)old.remove();return}
  const host=document.getElementById('main27');if(!host)return;loadToday();
  let b=old;if(!b){b=document.createElement('section');b.id='today27';b.setAttribute('aria-label','Today on the Island')}
  const k=ymd(new Date()),day=new Date(k+'T12:00:00Z').toLocaleDateString('en-US',{timeZone:'UTC',weekday:'long',month:'long',day:'numeric'});
  const h='<h2>Today on the Island</h2><p class="d">'+X(day)+'</p><ul>'+rows().map(r=>'<li><b>'+r[0]+'</b><span>'+r[1]+'</span></li>').join('')+'</ul><p class="f">Weather and tides from NOAA. Hours from each office&rsquo;s own site; holidays may differ.</p>';
  if(b.dataset.h!==h){b.dataset.h=h;b.innerHTML=h}
  const sunB=document.getElementById('sun27'),ref=sunB&&sunB.parentNode===host?sunB.nextSibling:host.firstElementChild;
  if(b.parentNode!==host||(sunB&&sunB.parentNode===host?b.previousElementSibling!==sunB:host.firstElementChild!==b))host.insertBefore(b,ref)}

 /* ---------- 3. date stamps ---------- */
 const all=()=>{let L=[];try{L=(window.ALL_STORIES||STORIES||[]).slice()}catch(_){}return L.concat(ARC||[])};
 const bySlug=s=>all().find(x=>x&&x.slug===s);
 const short=s=>new Date(s+'T12:00:00Z').toLocaleDateString('en-US',{timeZone:'UTC',month:'short',day:'numeric'});
 const full=s=>new Date(s+'T12:00:00Z').toLocaleDateString('en-US',{timeZone:'UTC',weekday:'long',month:'long',day:'numeric',year:'numeric'});
 function stamps(){
  document.querySelectorAll('.cvside a[href^="?story="]:not([data-d27])').forEach(a=>{a.dataset.d27='1';const m=(a.getAttribute('href')||'').match(/story=([^&]+)/),s=m&&bySlug(decodeURIComponent(m[1]));
   if(s&&s.date&&!a.querySelector('time')){const t=document.createElement('time');t.className='d27';t.dateTime=s.date;t.textContent=short(s.date);(a.querySelector('b')||a).appendChild(t)}});
  const m=location.search.match(/[?&]story=([^&]+)/);if(!m)return;const s=bySlug(decodeURIComponent(m[1]));if(!s||!s.date)return;
  const art=document.querySelector('#main27 article');if(!art)return;const t=art.querySelector('.kick time, time');
  if(t&&!t.dataset.d27){t.dataset.d27='1';t.dateTime=s.date;t.textContent=full(s.date)}
  if(s.updated&&!art.querySelector('.upd27')){const u=document.createElement('span');u.className='upd27';const d=new Date(s.updated);
   u.textContent='Updated '+(isNaN(d)?s.updated:d.toLocaleString('en-US',{timeZone:TZ,month:'short',day:'numeric',year:'numeric',hour:'numeric',minute:'2-digit'}));
   const h=art.querySelector('h1');if(h)h.insertAdjacentElement('beforebegin',u)}}

 /* ---------- 4. search: pages and archived stories ---------- */
 let PG=null,ARC=null,refreshReader=()=>{};
 function loadSearch(){if(PG)return;PG=[];J('data/pages.json',36e5).then(d=>{PG=(d&&d.pages)||[];refreshReader()});J('data/archive.json',36e5).then(d=>{ARC=Array.isArray(d)?d.filter(x=>x&&x.slug&&!/^(tech|nat)-/.test(x.slug)):[];refreshReader()})}
 function search(){const q=document.getElementById('nbQ'),p=document.getElementById('srPop');if(!q||!p||q.dataset.r27)return;q.dataset.r27='1';
  ['focus','pointerdown','input'].forEach(e=>q.addEventListener(e,loadSearch));
  const run=()=>{p.querySelectorAll('.r27').forEach(e=>e.remove());const t=q.value.trim().toLowerCase();if(t.length<2||p.hidden)return;const w=t.split(/\s+/);
   const sc=(h,b)=>{let n=0;for(const x of w){if(h.includes(x))n+=3;else if(b.includes(x))n+=1;else return 0}return n};
   const live=new Set((()=>{try{return STORIES.map(s=>s.slug)}catch(_){return[]}})());
   const pg=(PG||[]).map(x=>({x,n:sc((x.title+' '+(x.words||'')).toLowerCase(),(x.desc||'').toLowerCase())})).filter(o=>o.n).sort((a,b)=>b.n-a.n).slice(0,6)
    .map(o=>'<a class="pg27 r27" href="'+U(o.x.url)+'">'+X(o.x.title)+'<span>'+X(o.x.kind||'Page')+'</span></a>');
   const ar=(ARC||[]).filter(s=>!live.has(s.slug)).map(s=>({s,n:sc((s.title+' '+(s.dek||'')).toLowerCase(),(s.body||[]).join(' ').toLowerCase())})).filter(o=>o.n).sort((a,b)=>b.n-a.n||String(b.s.date).localeCompare(a.s.date)).slice(0,5)
    .map(o=>'<a class="r27" href="/s/'+encodeURIComponent(o.s.slug)+'/">'+X(o.s.title)+'<span>Earlier story · '+X(o.s.date||'')+'</span></a>');
   if(!pg.length&&!ar.length)return;const none=p.querySelector('.none');if(none)none.remove();
   p.insertAdjacentHTML('afterbegin',pg.join(''));p.insertAdjacentHTML('beforeend',ar.join(''));p.hidden=false};
  refreshReader=()=>{if(document.activeElement===q&&!p.hidden&&!p.querySelector('a.on'))run()};q.addEventListener('resultsupdated',run);q.addEventListener('input',()=>setTimeout(refreshReader,0))}

 /* ---------- 5. section menu links ---------- */
 function menu(){const n=document.getElementById('nav');if(!n||!n.querySelector('.nb27')||n.querySelector('.lk27'))return;
  [['This Week','/this-week/'],['Visitor Guide','/visitor-guide/']].forEach(([t,u],i)=>{const a=document.createElement('a');a.className='nb27 lk27';a.href=u;a.textContent=t;a.style.order=45+i;n.appendChild(a)})}

 /* ---------- 6. corrections ---------- */
 function foot(){const f=document.querySelector('.ft27');if(!f||document.querySelector('.cor27'))return;
  const p=document.createElement('div');p.className='cor27';p.innerHTML='We fix mistakes in the open. <a href="/corrections/">Corrections</a> &middot; Spotted an error? <a href="mailto:publisher@islandnewsmedia.com">publisher@islandnewsmedia.com</a>'+(PUSH?' &middot; <button type="button" id="push27">Urgent alerts on this device</button>':'');
  f.insertAdjacentElement('afterend',p);const b=document.getElementById('push27');if(b)b.onclick=pushAsk}

 /* ---------- 7. push alerts (off until switched on) ---------- */
 let PUSH=null;
 J('data/push.json',36e5).then(d=>{if(d&&d.enabled&&/^[0-9a-f-]{36}$/i.test(d.appId||'')&&'serviceWorker' in navigator&&'PushManager' in window){PUSH=d;const old=document.querySelector('.cor27');if(old)old.remove();foot()}});
 function pushAsk(){if(!PUSH)return;window.OneSignalDeferred=window.OneSignalDeferred||[];
  if(!document.getElementById('os27')){const s=document.createElement('script');s.id='os27';s.src='https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js';s.defer=true;document.head.appendChild(s);
   OneSignalDeferred.push(async O=>{await O.init({appId:PUSH.appId,serviceWorkerPath:'push/OneSignalSDKWorker.js',serviceWorkerParam:{scope:'/push/'},notifyButton:{enable:false}})})}
  OneSignalDeferred.push(async O=>{await O.Notifications.requestPermission()})}

 let pend=0;function tick(){style();menu();search();foot();paintToday();paintAlerts();stamps()}
 new MutationObserver(()=>{if(pend)return;pend=requestAnimationFrame(()=>{pend=0;tick()})}).observe(document.documentElement,{childList:true,subtree:true});
 const start=()=>{tick();alerts();loadSearch();setInterval(()=>{alerts();paintToday()},6e5)};
 document.readyState==='loading'?document.addEventListener('DOMContentLoaded',start):start();
})();
