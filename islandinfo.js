/* Island Info: a plain list of links in the left side column (computer) and a dropdown in the
   section menu (phones). Each link opens /info/<slug>/, built by tools/info_pages.py.
   The right side column lists upcoming events as plain text links (no boxes).
   theme27.js calls window.T27.rails(left, right, pool, esc) in place of drawing event boxes. */
(function(){
window.II_TOPICS=[
 ['town-council-and-town-hall','Town Council and Town Hall'],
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
 ['shops-and-restaurants-hours','Shops and Restaurants Hours'],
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
 ['wi-fi-and-cell-coverage','Wi-Fi and Cell Coverage']];
const T=window.II_TOPICS;
const E=x=>String(x==null?'':x).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const mins=t=>{const m=String(t||'').match(/(\d{1,2})(?::(\d{2}))?\s*([ap])\.?m/i);return m?(+m[1]%12+(m[3].toLowerCase()==='p'?12:0))*60+(+(m[2]||0)):9999};
/* "new" marker: a topic that got a story today or yesterday (data/info-latest.json, written by
   tools/info_pages.py on every build). It clears on its own after two days. */
let NEW={};
const ymd=d=>new Intl.DateTimeFormat('en-CA',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit'}).format(d);
function isNew(slug){const d=NEW[slug];if(!d)return false;if(/[?&]iinew=1/.test(location.search))return true;const y=ymd(new Date(Date.now()-864e5));return d>=y}
function marks(){document.querySelectorAll('#rails27 .ii27 a[data-ii]').forEach(a=>{const on=isNew(a.dataset.ii),b=a.querySelector('.ii27n');if(on&&!b)a.insertAdjacentHTML('beforeend',' <span class="ii27n">new</span>');else if(!on&&b)b.remove()});
 document.querySelectorAll('#nav select.ii27sel option[data-ii]').forEach(o=>{o.textContent=o.dataset.t+(isNew(o.dataset.ii)?' (new)':'')})}
fetch('data/info-latest.json').then(r=>r.ok?r.json():{}).then(j=>{NEW=j||{};marks()}).catch(()=>{});
window.T27=window.T27||{};
window.T27.rails=function(l,r,P){
 l.innerHTML='<nav class="ii27" aria-label="Island Info"><h2>Island Info</h2><ul>'+T.map(t=>'<li><a href="/info/'+t[0]+'/" data-ii="'+t[0]+'">'+E(t[1])+'</a></li>').join('')+'<li><a href="/info/">All Island Info</a></li></ul></nav>';marks();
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
 s.innerHTML='<option value="">Island Info</option>'+T.map(t=>'<option value="/info/'+t[0]+'/" data-ii="'+t[0]+'" data-t="'+E(t[1])+'">'+E(t[1])+'</option>').join('')+'<option value="/info/">All Island Info</option>';
 s.addEventListener('change',()=>{if(s.value)location.href=s.value});n.appendChild(s);marks();return true}
const iv=setInterval(()=>{if(sel())clearInterval(iv)},250);setTimeout(()=>clearInterval(iv),30000);
const st=document.createElement('style');st.textContent=
'#rails27.ii27 .c::before,#rails27.ii27 .c>*:first-child::before{content:none!important;display:none!important}'+
'#rails27.ii27 .c{gap:0!important}'+
'#rails27 .ii27 h2{all:unset;display:block;font:700 11px/1 var(--f-tx,system-ui)!important;letter-spacing:.14em!important;text-transform:uppercase!important;color:#C9A54C!important;padding:0 2px 8px!important;border-bottom:2px solid #B5123A!important}'+
'#rails27 .ii27 ul{list-style:none!important;margin:0!important;padding:0!important}'+
'#rails27 .ii27 li{padding:7px 2px!important;border-bottom:1px solid rgba(212,236,245,.14)!important;margin:0!important}'+
'#rails27 .ii27 a{color:#D4ECF5!important;-webkit-text-fill-color:#D4ECF5!important;text-decoration:none!important;font:500 14px/1.3 var(--f-tx,system-ui)!important}'+
'#rails27 .ii27 a:hover,#rails27 .ii27 a:focus-visible{color:#fff!important;-webkit-text-fill-color:#fff!important;text-decoration:underline!important}'+
'#rails27 .ii27 small{display:block;font:500 11.5px/1.35 var(--f-tx,system-ui)!important;color:#93A6BC!important;margin-top:2px}'+
'#rails27 .ii27 a .ii27n{display:inline-block;font:800 9px/1 var(--f-tx,system-ui)!important;letter-spacing:.08em!important;text-transform:uppercase!important;color:#fff!important;-webkit-text-fill-color:#fff!important;background:#B5123A!important;border-radius:2px;padding:2px 4px 2px!important;vertical-align:1px;margin-left:5px;text-decoration:none!important;animation:ii27b 1s steps(1,end) infinite}'+
'@keyframes ii27b{50%{opacity:0}}@media (prefers-reduced-motion:reduce){#rails27 .ii27 a .ii27n{animation:none}}'+
'#nav .ii27sel{display:none!important}'+
'@media (max-width:760px){:root #nav select.ii27sel{display:inline-block!important;appearance:auto!important;-webkit-appearance:menulist!important;background:transparent!important;color:#fff!important;border:1px solid rgba(212,236,245,.35)!important;border-radius:8px!important;padding:7px 8px!important;font:600 13.5px/1 var(--f-tx,system-ui)!important;flex:0 0 auto!important;width:auto!important;max-width:140px!important;min-width:0!important;box-shadow:none!important;text-transform:none!important;letter-spacing:.01em!important}'+
':root #nav select.ii27sel option{color:#0A1428;background:#fff}}';
(document.head||document.documentElement).appendChild(st);
})();
