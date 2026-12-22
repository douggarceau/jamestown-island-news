/* Jamestown front page (owner directive, Dec 22, 2026): entertainment first, one town headline, no crime.
   Order under the masthead: entertainment lead (theme27.js, T27.leadEnt), Entertainment panel with live music ahead,
   the single biggest town headline (everything else is in the Town Politics section), then News.
   Town headline: the story marked "front": true in data/politics.json, else the newest council story, else the newest
   other story. Never a "top" (scandal or arrest) story. */
(function(){
var MAX=12,FOODMAX=8,cal=null,pol=null,sig='';
function E(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function today(){return new Intl.DateTimeFormat('sv-SE',{timeZone:'America/New_York'}).format(new Date())}
function fd(d,wk){try{return new Date(d+'T12:00:00Z').toLocaleDateString('en-US',{timeZone:'UTC',weekday:wk?'short':undefined,month:'short',day:'numeric'})}catch(e){return d||''}}
function get(u){return fetch(u+'?'+Math.floor(Date.now()/6e5),{cache:'no-store'}).then(function(r){return r.ok?r.json():null}).catch(function(){return null})}
/* newest first, taking turns between topics so the panel is not all restaurants */
function picks(lead){if(!window.ent27is)return [];var td=today(),by={},order=['Music','Shows and Theater','Film','Arts and Culture','Family and Holidays','Nightlife','Food and Drink'],seen={},out=[],food=0,L=[];
  try{L=STORIES.slice()}catch(e){return []}
  L.filter(function(s){if(!ent27is(s)||s.slug===lead||seen[s.slug]||(s.date&&s.date>td)||(s.until&&s.until<td)||(window.FPX&&FPX(s)))return false;seen[s.slug]=1;return true})
   .sort(function(a,b){return String(b.date||'').localeCompare(String(a.date||''))}).forEach(function(s){var g=ent27grp(s);(by[g]=by[g]||[]).push(s)});
  for(var more=true;more&&out.length<MAX;){more=false;order.forEach(function(g){if(out.length>=MAX||!by[g]||!by[g].length)return;if(g==='Food and Drink'&&food++>=FOODMAX)return;out.push(by[g].shift());more=true})}
  /* full rows only on the three-column grid */
  return out.length>3?out.slice(0,out.length-out.length%3):out}
function shows(){if(!cal)return [];var td=today();return cal.filter(function(e){return e.date>=td&&/^(live|classical|music|jazz|folk|comedy|theater|theatre|stage|film)$/i.test(e.genre||'')&&e.artists}).sort(function(a,b){return a.date.localeCompare(b.date)}).slice(0,6)}
function town(){if(!pol)return null;var td=today(),L=pol.filter(function(s){return s.date<=td&&!s.top&&s.kind!=='Officer charged'}).sort(function(a,b){return b.date.localeCompare(a.date)});
  return L.filter(function(s){return s.front})[0]||L.filter(function(s){return s.council&&!s.official})[0]||L.filter(function(s){return !s.official})[0]||L[0]||null}
function html(lead){var P=picks(lead),S=shows(),t=town(),h='';
  if(P.length||S.length)h+='<section class="fr27" aria-label="Entertainment"><div class="fr27-h"><h2>Entertainment</h2><button type="button" data-fr27="ent">All entertainment →</button></div>'+
    '<div class="fr27-g">'+P.map(function(s){return '<a href="?story='+encodeURIComponent(s.slug)+'" data-story="'+E(s.slug)+'"><small>'+E(ent27grp(s))+'</small><b>'+E(s.title)+'</b></a>'}).join('')+'</div>'+
    (S.length?'<h3 class="fr27-s">Live Music and Shows Ahead</h3><div class="fr27-e">'+S.map(function(e){return '<a href="'+E(e.url||'#')+'" target="_blank" rel="noopener"><time datetime="'+E(e.date)+'">'+E(fd(e.date,1))+'</time><span><b>'+E(e.artists)+'</b><small>'+E([e.time,e.venue].filter(Boolean).join(' · '))+'</small></span></a>'}).join('')+'</div>':'')+'</section>';
  if(t)h+='<section class="fr27 fr27-t" aria-label="Town Politics"><div class="fr27-h"><h2>Town Politics</h2><button type="button" data-fr27="politics">All town politics →</button></div>'+
    '<button type="button" class="fr27-one" data-pol27-go="pol27-'+E(t.id)+'" data-pol27-view="politics"><b>'+E(t.headline)+'</b><small>'+E(fd(t.date))+'</small></button></section>';
  return h}
function draw(){var v='';try{v=STATE.view}catch(e){}var box=document.getElementById('front27');
  if(v!=='front'||/[?&]story=/.test(location.search)){if(box)box.remove();return}
  var m=document.getElementById('main27'),cs=document.getElementById('coverSlot');if(!m||!cs||cs.parentNode!==m)return;
  var hero=document.getElementById('hero27'),h=html(hero?hero.dataset.story:'');if(!h)return;
  if(!box){box=document.createElement('div');box.id='front27';sig=''}
  if(sig!==h){box.innerHTML=h;sig=h}
  if(box.nextElementSibling!==cs)m.insertBefore(box,cs)
  /* the News heading matches the panels above it */
  var n=cs.querySelector('.cvside>.sea-h>b');if(n&&n.style.fontSize!=='24px')n.style.setProperty('font-size','24px','important')}
document.addEventListener('click',function(e){var x=e.target.closest&&e.target.closest('#front27 [data-story]');if(x&&!(e.metaKey||e.ctrlKey||e.shiftKey||e.button))e.preventDefault();
  var a=e.target.closest&&e.target.closest('[data-fr27]');if(!a)return;e.preventDefault();e.stopPropagation();
  if(a.dataset.fr27==='ent'&&window.ent27go)ent27go();else{try{go(a.dataset.fr27)}catch(err){}}scrollTo(0,0)},true);
get('data/cal.json').then(function(j){cal=(j&&j.events)||[];draw()});
get('data/politics.json').then(function(j){pol=(j&&j.stories)||[];draw()});
setInterval(draw,300);document.addEventListener('DOMContentLoaded',draw);
var S=':root:not(#_):not(#t1):not(#t2):not(#t3):not(#t4):not(#t5):not(#t6):not(#t7) #front27 ';
var r=function(sel,css){return sel.split(',').map(function(x){return S+x}).join(',')+'{'+css.replace(/;/g,'!important;')+'}'};
var css=r('.fr27','display:block;box-sizing:border-box;padding:17px;margin:0 0 22px;border:1px solid #fff3;border-radius:16px;background:#162843;')+
 r('.fr27-h','display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 0 12px;padding:0 0 8px;border-bottom:1px solid #fff3;')+
 r('.fr27-h h2','font:700 24px/1.2 var(--nd-face,Georgia,serif);color:#f3e9d2;margin:0;padding:0;border:0;letter-spacing:normal;text-transform:none;')+
 r('.fr27-h button','font:600 13px/1.3 var(--nd-label,system-ui);color:#fff;background:none;border:0;padding:8px 0;margin:0;text-decoration:underline;cursor:pointer;white-space:nowrap;letter-spacing:normal;text-transform:none;')+
 r('.fr27-g','display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;')+
 r('.fr27-g a','display:flex;flex-direction:column;justify-content:flex-start;gap:7px;box-sizing:border-box;min-width:0;min-height:96px;padding:12px 13px;margin:0;border:1px solid #fff2;border-radius:12px;background:#ffffff0f;color:#fff;text-decoration:none;')+
 r('.fr27-g small','display:block;font:700 11px/1.2 var(--nd-label,system-ui);letter-spacing:.06em;text-transform:uppercase;color:#ffb347;')+
 r('.fr27-g b,.fr27-one b','display:block;font:700 17px/1.28 var(--nd-copy,Georgia,serif);color:#fff;letter-spacing:normal;overflow-wrap:anywhere;')+
 r('.fr27-g a:hover b,.fr27-one:hover b,.fr27-e a:hover b','text-decoration:underline;')+
 r('.fr27-s','font:700 17px/1.3 var(--nd-face,Georgia,serif);color:#f3e9d2;margin:18px 0 6px;padding:0;border:0;letter-spacing:normal;text-transform:none;')+
 r('.fr27-e','display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 22px;')+
 r('.fr27-e a','display:grid;grid-template-columns:88px minmax(0,1fr);gap:10px;align-items:baseline;padding:9px 0;border:0;border-top:1px solid #fff2;color:#fff;text-decoration:none;')+
 r('.fr27-e time','font:700 13px/1.3 var(--nd-label,system-ui);color:#ffb347;')+
 r('.fr27-e b','display:block;font:700 16px/1.3 var(--nd-copy,Georgia,serif);color:#fff;')+
 r('.fr27-e small,.fr27-one small','display:block;font:400 13px/1.35 var(--nd-label,system-ui);color:#d5dcea;margin-top:3px;letter-spacing:normal;text-transform:none;')+
 r('.fr27-one','display:block;width:100%;text-align:left;background:none;border:0;padding:2px 0;margin:0;color:#fff;cursor:pointer;')+
 r('.fr27-one b','font-size:21px;')+
 '@media(max-width:1100px){'+r('.fr27-g','grid-template-columns:repeat(2,minmax(0,1fr));')+r('.fr27-g a:last-child:nth-child(odd)','grid-column:1/-1;')+'}'+
 '@media(max-width:600px){'+r('.fr27','padding:14px;margin:0 0 16px;')+r('.fr27-g,.fr27-e','grid-template-columns:minmax(0,1fr);')+r('.fr27-g','gap:0;')+r('.fr27-g a','min-height:0;gap:4px;padding:10px 0;border:0;border-top:1px solid #fff2;border-radius:0;background:none;')+r('.fr27-g a:first-child','border-top:0;padding-top:0;')+r('.fr27-one b','font-size:19px;')+'}';
var st=document.createElement('style');st.id='front27css';st.textContent=css;(document.head||document.documentElement).appendChild(st);
})();
