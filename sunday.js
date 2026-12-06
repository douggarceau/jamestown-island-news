/* Sunday on the Island: a small box at the top of the front page, shown only on Sundays (Jamestown time),
   listing the day's church services and Masses from data/sunday.json. Adds a box; moves or removes no stories.
   Preview on any day with ?sunday=1 (or a set date with ?sunday=2026-12-06). */
(function(){
 const TZ='America/New_York';
 const X=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
 const q=new URLSearchParams(location.search).get('sunday');
 const ymd=d=>d.toLocaleDateString('en-CA',{timeZone:TZ});
 function day(){
  if(q&&/^\d{4}-\d{2}-\d{2}$/.test(q))return q;
  const t=ymd(new Date());
  if(!q)return t;
  /* preview: the coming Sunday (today, if today is Sunday) */
  const d=new Date(t+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+((7-d.getUTCDay())%7));return d.toISOString().slice(0,10);
 }
 const isSun=k=>new Date(k+'T12:00:00Z').getUTCDay()===0;
 const long=k=>new Date(k+'T12:00:00Z').toLocaleDateString('en-US',{timeZone:'UTC',weekday:'long',month:'long',day:'numeric',year:'numeric'});
 let D=null,asked=false;
 function load(){if(asked)return;asked=true;fetch('data/sunday.json?'+Math.floor(Date.now()/6e5),{cache:'no-store'}).then(r=>r.ok?r.json():null).then(j=>{if(j&&j.churches){D=j;paint()}}).catch(()=>{})}
 function times(c,k){const o=(c.dates||{})[k];return o?o:(c.sunday||[])}
 function html(k){
  const rows=D.churches.map(c=>{const t=times(c,k);if(!t.length&&!c.ask)return '';
   const when=t.length?t.map(X).join('<br>'):'Call for this week&rsquo;s time';
   const nm=c.url?'<a href="'+X(c.url)+'" target="_blank" rel="noopener">'+X(c.name)+'</a>':X(c.name);
   return '<li><span class="s27t">'+when+'</span><span class="s27n">'+nm+'</span><span class="s27a">'+X(c.addr)+(c.note?' &middot; '+X(c.note):'')+'</span></li>'}).join('');
  return '<h2>Sunday on the Island</h2><p class="s27d">'+X(long(k))+'</p><p class="s27k">Services and Masses Today</p><ul>'+rows+'</ul>'+(D.foot?'<p class="s27f">'+X(D.foot)+'</p>':'');
 }
 const ID='#sun27';const P=ID.repeat(10);
 const CSS=P+'{display:block!important;margin:0 0 16px!important;padding:16px 18px 12px!important;background:#FFFFFF!important;border:2px solid #1B2F57!important;border-radius:10px!important;color:#1B2F57!important;box-shadow:none!important}'+
  P+' h2{margin:0!important;font-size:22px!important;line-height:1.15!important;color:#1B2F57!important;font-weight:800!important}'+
  P+' .s27d{margin:2px 0 0!important;font-size:15px!important;font-weight:700!important;color:#1B2F57!important}'+
  P+' .s27k{margin:10px 0 4px!important;font-size:11px!important;letter-spacing:.12em!important;text-transform:uppercase!important;font-weight:800!important;color:#E8000B!important}'+
  P+' ul{list-style:none!important;margin:0!important;padding:0!important}'+
  P+' li{display:grid!important;grid-template-columns:minmax(150px,190px) 1fr!important;column-gap:14px!important;padding:8px 0!important;border-top:1px solid rgba(27,47,87,.18)!important;background:none!important}'+
  P+' li:first-child{border-top:0!important}'+
  P+' .s27t{grid-row:1 / span 2!important;font-weight:800!important;font-size:14px!important;color:#1B2F57!important;white-space:normal!important;line-height:1.35!important;overflow-wrap:anywhere!important}'+
  P+' .s27n,'+P+' .s27n a{font-weight:700!important;font-size:15px!important;color:#1B2F57!important;text-decoration:none!important;background:none!important}'+
  P+' .s27n a:hover{text-decoration:underline!important}'+
  P+' .s27a{font-size:13px!important;color:#4A5875!important}'+
  P+' .s27f{margin:8px 0 0!important;font-size:12px!important;color:#4A5875!important}'+
  '@media(max-width:560px){'+P+' li{grid-template-columns:1fr!important}'+P+' .s27t{grid-row:auto!important;white-space:normal!important}}';
 function paint(){
  let v='';try{v=STATE.view}catch(_){}
  const k=day(),old=document.getElementById('sun27');
  if(v!=='front'||!isSun(k)||!D){if(old)old.remove();return}
  const host=document.getElementById('main27')||(document.getElementById('view')||{}).parentNode;if(!host)return;
  if(!document.getElementById('sun27css')){const s=document.createElement('style');s.id='sun27css';s.textContent=CSS;document.head.appendChild(s)}
  let b=old;if(!b){b=document.createElement('section');b.id='sun27';b.setAttribute('aria-label','Sunday on the Island: services and Masses today')}
  if(b.dataset.k!==k){b.dataset.k=k;b.innerHTML=html(k)}
  if(b.parentNode!==host||host.firstElementChild!==b)host.insertBefore(b,host.firstElementChild);
 }
 function tick(){if(!isSun(day()))return;load();paint()}
 let pend=0;new MutationObserver(()=>{if(pend)return;pend=requestAnimationFrame(()=>{pend=0;tick()})}).observe(document.documentElement,{childList:true,subtree:true});
 document.addEventListener('DOMContentLoaded',tick);tick();
})();
