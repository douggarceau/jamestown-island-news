/* Island Info: a plain list of links in the left side column (computer) and a dropdown in the
   section menu (phones). Each link opens /info/<slug>/, built by tools/info_pages.py.
   The right side column lists upcoming events as plain text links (no boxes).
   theme27.js calls window.T27.rails(left, right, pool, esc) in place of drawing event boxes. */
(function(){
window.II_TOPICS=[
 ['things-to-do-today','Things To Do Today'],
 ['weather-forecast','Weather Forecast'],
 ['emergency-contacts','Emergency Contacts'],
 ['ferry-and-bridge-status','Ferry and Bridge Status'],
 ['town-council-and-town-hall','Town Council and Town Hall'],
 ['meetings-this-week','Meetings This Week'],
 ['town-services-a-to-z','Town Services A to Z'],
 ['library','Library'],
 ['churches-and-sunday-services','Churches and Sunday Services'],
 ['recreation-and-senior-centers','Recreation and Senior Centers'],
 ['yacht-club-and-golf-course','Yacht Club and Golf Course'],
 ['fort-getty-and-east-ferry','Fort Getty and East Ferry'],
 ['trash-and-recycling','Trash and Recycling'],
 ['roads-and-bridges','Roads and Bridges'],
 ['storms-and-power-outages','Storms and Power Outages'],
 ['water-notices','Water Notices'],
 ['schools','Schools'],
 ['dining-guide','Dining Guide'],
 ['shop-local','Shop Local'],
 ['markets-and-farm-stands','Markets and Farm Stands'],
 ['harbor-and-moorings','Harbor and Moorings'],
 ['beach-and-park-passes','Beach and Park Passes'],
 ['fire-department','Fire Department'],
 ['tides-and-sunset-times','Tides and Sunset Times'],
 ['parking','Parking'],
 ['pharmacy-and-urgent-care-hours','Pharmacy and Urgent Care Hours'],
 ['gas-prices','Gas Prices'],
 ['pets-and-dog-licenses','Pets and Dog Licenses'],
 ['library-museum-passes','Library Museum Passes'],
 ['property-tax-and-town-deadlines','Property Tax and Town Deadlines'],
 ['fishing','Fishing'],
 ['public-restrooms','Public Restrooms'],
 ['wi-fi-and-cell-coverage','Wi-Fi and Cell Coverage'],
 ['kids-and-families','Kids and Families'],
 ['arts-and-music','Arts and Music'],
 ['outdoors','Outdoors'],
 ['getting-here','Getting Here'],
 ['live-webcams','Live Webcams'],
 ['community-board','Community Board'],
 ['volunteer-opportunities','Volunteer Opportunities'],
 ['obituaries-and-memorials','Obituaries and Memorials']];
const T=window.II_TOPICS;
/* color meaning: each topic's row color says what kind of topic it is (key at the top of the list) */
const CAT={'emergency-contacts':0,'town-council-and-town-hall':0,'meetings-this-week':0,'town-services-a-to-z':0,'fire-department':0,'water-notices':0,'trash-and-recycling':0,'schools':0,'library':0,'library-museum-passes':0,'property-tax-and-town-deadlines':0,'pets-and-dog-licenses':0,'pharmacy-and-urgent-care-hours':0,'public-restrooms':0,'wi-fi-and-cell-coverage':0,'community-board':0,'volunteer-opportunities':0,'obituaries-and-memorials':0,'weather-forecast':1,'ferry-and-bridge-status':1,'storms-and-power-outages':1,'roads-and-bridges':1,'tides-and-sunset-times':1,'harbor-and-moorings':1,'getting-here':1,'parking':1,'gas-prices':1,'live-webcams':1,'things-to-do-today':2,'dining-guide':2,'shop-local':2,'markets-and-farm-stands':2,'beach-and-park-passes':2,'recreation-and-senior-centers':2,'yacht-club-and-golf-course':2,'fort-getty-and-east-ferry':2,'fishing':2,'outdoors':2,'kids-and-families':2,'arts-and-music':2,'churches-and-sunday-services':2};
const GRP=[['Blue','Town Hall, safety and services'],['Yellow','Weather, water and getting around'],['White','Things to do, food and shopping']];
const TG=[0,1,2].map(g=>T.filter(t=>CAT[t[0]]===g));
const KEY='<div class="ii27key" aria-label="Color key">'+GRP.map((g,i)=>'<span><i class="ii27k'+i+'"></i>'+g[1]+'</span>').join('')+'<span><i class="ii27kn"></i>Flashing red NEW: a headline today (the left edge keeps its color). Updated: yesterday</span></div>';
const E=x=>String(x==null?'':x).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const mins=t=>{const m=String(t||'').match(/(\d{1,2})(?::(\d{2}))?\s*([ap])\.?m/i);return m?(+m[1]%12+(m[3].toLowerCase()==='p'?12:0))*60+(+(m[2]||0)):9999};
/* "new" marker: a topic that got a story today or yesterday (data/info-latest.json, written by
   tools/info_pages.py on every build). It clears on its own after two days. */
let NEW={};const PRE=/[?&]iinew=1/.test(location.search);
/* row colors: the signal-flag colors in the strip under the masthead (blue, yellow, white); red is kept for NEW */
const ROW=[['#0033CC','#FFFFFF'],['#FFD400','#0A1F3D'],['#FFFFFF','#0A1F3D']];
const ymd=d=>new Intl.DateTimeFormat('en-CA',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit'}).format(d);
/* tiers: 2 = red NEW (a headline match today, capped by the build); 1 = small "Updated" tag (yesterday, or a topic past the cap); 0 = none */
function lvl(slug){const d=NEW[slug];if(!d)return 0;if(PRE)return 2;const now=new Date();if(d>=ymd(now))return 2;if(d>=ymd(new Date(now-864e5)))return 1;return 0}
function marks(){document.querySelectorAll('#rails27 .ii27 a[data-ii]').forEach(a=>{const v=lvl(a.dataset.ii),li=a.parentNode;let b=a.querySelector('.ii27n');li.classList.toggle('ii27new',v===2);li.classList.toggle('ii27upd',v===1);
  if(v&&!b){a.insertAdjacentHTML('beforeend','<span class="ii27n"></span>');b=a.querySelector('.ii27n')}
  if(b){if(v){b.textContent=v===2?'New':'Updated'}else b.remove()}});
 document.querySelectorAll('#nav select.ii27sel option[data-ii]').forEach(o=>{const on=lvl(o.dataset.ii)===2,c=ROW[+o.dataset.n%3];o.textContent=(on?'NEW: ':'')+o.dataset.t;o.style.background=on?'#E8000B':c[0];o.style.color=on?'#FFFFFF':c[1]})}
fetch('/data/info-latest.json',{cache:'no-cache'}).then(r=>r.ok?r.json():{}).then(j=>{NEW=j||{};marks()}).catch(()=>{});
window.T27=window.T27||{};
window.T27.rails=function(l,r,P){
 l.innerHTML='<nav class="ii27" aria-label="Island Info"><h2>Island Info</h2>'+KEY+'<ul>'+TG.map((G,g)=>G.map(t=>'<li class="ii27c'+g+'"><a href="/info/'+t[0]+'/" data-ii="'+t[0]+'">'+E(t[1])+'</a></li>').join('')).join('')+'<li><a href="/info/">All Island Info</a></li></ul></nav>';marks();
 const ev=(P||[]).filter(e=>e&&e.ev&&e.ev.date).slice().sort((a,b)=>(a.ev.date+String(mins(a.ev.time)).padStart(4,'0')).localeCompare(b.ev.date+String(mins(b.ev.time)).padStart(4,'0'))).slice(0,12);
 r.innerHTML='<nav class="ii27" aria-label="Upcoming Events"><h2>Upcoming Events</h2><ul>'+ev.map(e=>{const x=e.ev;const d=new Date(x.date+'T12:00:00');
  const w=[d.toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'}),x.time||''].filter(Boolean).join(' · ');
  return '<li><a href="'+E(e.href||'#')+'"'+(e.ext?' target="_blank" rel="noopener"':'')+'>'+E(e.bigText)+'</a><small>'+E(w)+(e.name?' · '+E(e.name):'')+'</small></li>'}).join('')+
  '<li><a href="/?go=cal">Full calendar</a></li></ul></nav>'};
/* phones: a dropdown in the section menu */
function sel(){const n=document.getElementById('nav');if(n&&n.querySelector('.ii27sel'))return true;
 /* wait until theme27.js has built the menu buttons: it skips building them if any .nb27 is already there */
 if(!n||!n.querySelector('button.nb27'))return false;
 const s=document.createElement('select');s.className='nb27 ii27sel';s.setAttribute('aria-label','Island Info');s.style.order=49;
 s.innerHTML='<option value="">Island Info</option><option value="" disabled>Red NEW = a headline today; Updated = yesterday</option>'+TG.map((G,g)=>'<optgroup label="'+GRP[g][0]+': '+GRP[g][1]+'">'+G.map(t=>'<option value="/info/'+t[0]+'/" data-ii="'+t[0]+'" data-n="'+g+'" data-t="'+E(t[1])+'">'+E(t[1])+'</option>').join('')+'</optgroup>').join('')+'<option value="/info/">All Island Info</option>';
 s.addEventListener('change',()=>{if(s.value)location.href=s.value});n.appendChild(s);marks();return true}
const iv=setInterval(()=>{if(sel())clearInterval(iv)},250);setTimeout(()=>clearInterval(iv),30000);
const st=document.createElement('style');st.textContent=
'#rails27.ii27 .c::before,#rails27.ii27 .c>*:first-child::before{content:none!important;display:none!important}'+
'#rails27.ii27 .c{gap:0!important}'+
'#rails27 .ii27 h2{all:unset;display:block;font:700 11px/1 var(--f-tx,system-ui)!important;letter-spacing:.14em!important;text-transform:uppercase!important;color:#FFD400!important;padding:0 2px 8px!important;border-bottom:2px solid #E8000B!important}'+
'#rails27 .ii27 ul{list-style:none!important;margin:0!important;padding:0!important}'+
'#rails27 .ii27 li{padding:7px 2px!important;border-bottom:1px solid rgba(212,236,245,.14)!important;margin:0!important}'+
'#rails27 .ii27 a{color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;text-decoration:none!important;font:500 14px/1.3 var(--f-tx,system-ui)!important}'+
'#rails27 .ii27 a:hover,#rails27 .ii27 a:focus-visible{color:#fff!important;-webkit-text-fill-color:#fff!important;text-decoration:underline!important}'+
'#rails27 .ii27 small{display:block;font:500 11.5px/1.35 var(--f-tx,system-ui)!important;color:#D9D9D9!important;margin-top:2px}'+
'#rails27 .ii27[aria-label="Island Info"] li{border:0!important;margin:0 0 3px!important;padding:6px 9px!important;border-radius:3px;display:flex;align-items:center}'+
'#rails27 .ii27 li.ii27c0{background:#0033CC!important}#rails27 .ii27 li.ii27c0 a{color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important}'+
'#rails27 .ii27 li.ii27c1{background:#FFD400!important}#rails27 .ii27 li.ii27c1 a{color:#0A1F3D!important;-webkit-text-fill-color:#0A1F3D!important}'+
'#rails27 .ii27 li.ii27c2{background:#FFFFFF!important}#rails27 .ii27 li.ii27c2 a{color:#0A1F3D!important;-webkit-text-fill-color:#0A1F3D!important}'+
'#rails27 .ii27 li.ii27c0{border-left:7px solid #0033CC!important}#rails27 .ii27 li.ii27c1{border-left:7px solid #FFD400!important}#rails27 .ii27 li.ii27c2{border-left:7px solid #FFFFFF!important}'+
'#rails27 .ii27 li.ii27new{background:#E8000B!important;animation:ii27b 1s steps(1,end) infinite}#rails27 .ii27 li.ii27new a{color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;font-weight:700!important}'+
'#rails27 .ii27 li a{flex:1}#rails27 .ii27 a .ii27n{float:right;font:800 9.5px/1.5 var(--f-tx,system-ui)!important;letter-spacing:.12em!important;text-transform:uppercase!important;color:#fff!important;-webkit-text-fill-color:#fff!important;margin-left:6px}'+
'#rails27 .ii27 .ii27key{display:grid;gap:4px;margin:8px 0 10px!important;padding:0 2px!important}'+
'#rails27 .ii27 .ii27key span{display:flex;align-items:center;gap:7px;font:500 11.5px/1.3 var(--f-tx,system-ui)!important;color:#FFFFFF!important}'+
'#rails27 .ii27 .ii27key i{flex:0 0 14px;height:10px;border-radius:2px;border:1px solid rgba(212,236,245,.35)}'+
'#rails27 .ii27 .ii27k0{background:#0033CC}#rails27 .ii27 .ii27k1{background:#FFD400}#rails27 .ii27 .ii27k2{background:#FFFFFF}#rails27 .ii27 .ii27kn{background:#E8000B;animation:ii27b 1s steps(1,end) infinite}'+
'#rails27 .ii27 li.ii27upd a .ii27n{background:transparent!important;border:1px solid rgba(212,236,245,.6);color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;padding:0 4px;border-radius:3px}@keyframes ii27b{50%{background:#0A1F3D}}@media (prefers-reduced-motion:reduce){#rails27 .ii27 li.ii27new,#rails27 .ii27 .ii27kn{animation:none}}'+
'#nav .ii27sel{display:none!important}'+
'@media (max-width:760px){:root #nav select.ii27sel{display:inline-block!important;appearance:auto!important;-webkit-appearance:menulist!important;background:transparent!important;color:#fff!important;border:1px solid rgba(212,236,245,.35)!important;border-radius:8px!important;padding:7px 8px!important;font:600 13.5px/1 var(--f-tx,system-ui)!important;flex:0 0 auto!important;width:auto!important;max-width:140px!important;min-width:0!important;box-shadow:none!important;text-transform:none!important;letter-spacing:.01em!important}'+
':root #nav select.ii27sel option{color:#0A1428;background:#fff}}';
(document.head||document.documentElement).appendChild(st);
})();
