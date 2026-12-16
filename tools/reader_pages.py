#!/usr/bin/env python3
"""Reader pages for Jamestown Island News (Dec. 1, 2026).

Writes:
  this-week/index.html      everything on the island calendar for the next 7 days, by day
                            (the page re-reads data/cal.json in the browser, so it stays current between builds)
  visitor-guide/index.html  where to eat, park and swim, restrooms and getting here, with a "right now" line by season
  corrections/index.html    how corrections work, and the corrections log from data/corrections.json
  data/pages.json           index of the site's own pages for the search box (places, Island Info pages, these pages)
and adds the three pages to sitemap.xml. Called at the end of tools/share_pages.py. Standard library only.

Facts on the visitor guide come only from official pages, read Dec. 1, 2026 (town, state, RIPTA, RITBA, the
ferry operator) and from data/visit.json entries that link their own official sites. No "arts center" wording.
"""
import glob, html, json, os, re
from datetime import datetime, timedelta, date
import place_pages as PP

SITE, ROOT, NAME, TZ = PP.SITE, PP.ROOT, PP.NAME, PP.TZ
esc = PP.esc
DAYS = 7

CSS_EXTRA = '''
.dayh{font:800 13px/1.2 "Libre Franklin",system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#C9A54C;margin:30px 0 4px;padding-bottom:8px;border-bottom:2px solid #B5123A}
ul.rows li .t{display:inline-block;min-width:78px;font:700 12px/1.4 "Libre Franklin",system-ui,sans-serif;color:#D4ECF5;letter-spacing:.03em}
.now{background:#0F1F36;border-left:4px solid #B5123A;padding:12px 14px;margin:14px 0 4px;color:#E6EDF4}
.now b{color:#fff}
p.src{font:500 12px/1.4 "Libre Franklin",system-ui,sans-serif;color:#93A6BC;margin:8px 0 0}
p.src a,.lead a,ul.rows .d a{color:#D4ECF5}
.lead{color:#C9D6E3;margin:0 0 6px}'''
CSS = PP.CSS + CSS_EXTRA


def shell(title, desc, canon, ld, body, script=''):
    page = PP.shell(title, desc, canon, ld, body).replace(f'<style>{PP.CSS}</style>', f'<style>{CSS}</style>')
    return page.replace('</body>', (f'<script>{script}</script>\n' if script else '') + '</body>')


def crumbs(name):
    return f'<p class="crumbs"><a href="/">{NAME}</a> &rsaquo; {esc(name)}</p>'


# ---------------- This Week ----------------
WEEK_JS = r'''(function(){const TZ='America/New_York',X=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const SG=/^(support|recovery|worship|drag)$/i,ST=/\b(support group|recovery|anonymous|al-anon|12[- ]step|grief|bereavement|self[- ]help|food pantr\w*|pride|lgbt\w*|queer|gay|lesbian|trans(gender)?|drag|crime|police blotter|free)\b|arts?[\s-]+cent(er|re)/i;
const ymd=d=>d.toLocaleDateString('en-CA',{timeZone:TZ}),td=ymd(new Date()),box=document.getElementById('wk');if(!box||box.dataset.from===td)return;
const add=(k,n)=>{const d=new Date(k+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+n);return d.toISOString().slice(0,10)},end=add(td,6);
const mins=t=>{const m=String(t||'').match(/(\d{1,2})(?::(\d{2}))?\s*([ap])\.?m/i);return m?(m[1]%12+(m[3].toLowerCase()=='p'?12:0))*60+ +(m[2]||0):9999};
const day=k=>new Date(k+'T12:00:00Z').toLocaleDateString('en-US',{timeZone:'UTC',weekday:'long',month:'long',day:'numeric'});
fetch('/data/cal.json',{cache:'no-cache'}).then(r=>r.json()).then(j=>{const E=(j.events||j).filter(e=>e&&e.artists&&e.date>=td&&e.date<=end&&!SG.test(e.genre||'')&&!ST.test(e.artists)&&(e.hood||'Jamestown')==='Jamestown');
const seen=new Set(),G={};E.sort((a,b)=>a.date.localeCompare(b.date)||mins(a.time)-mins(b.time)||a.artists.localeCompare(b.artists)).forEach(e=>{const k=e.date+'|'+e.time+'|'+e.artists.toLowerCase();if(seen.has(k))return;seen.add(k);(G[e.date]=G[e.date]||[]).push(e)});
let h='';for(let i=0;i<7;i++){const k=add(td,i),L=G[k]||[];h+='<h2 class="dayh">'+X(day(k))+'</h2>'+(L.length?'<ul class="rows">'+L.map(e=>{const t=/^https?:/.test(e.url||'')?'<a href="'+X(e.url)+'" rel="noopener">'+X(e.artists)+'</a>':X(e.artists);return '<li><span class="t">'+X(e.time||'All day')+'</span> <b>'+t+'</b><small>'+X(e.venue||'')+'</small></li>'}).join('')+'</ul>':'<p class="none">Nothing listed yet.</p>')}
box.innerHTML=h;box.dataset.from=td}).catch(()=>{})})();'''


def week_page(now):
    today = now.date()
    E = [e for e in PP.events() if today.isoformat() <= e['date'] <= (today + timedelta(days=DAYS - 1)).isoformat()]
    E.sort(key=lambda e: (e['date'], PP.minutes(e.get('time')) if PP.minutes(e.get('time')) is not None else 9999, e['artists']))
    seen, groups = set(), {}
    for e in E:
        k = (e['date'], e.get('time'), e['artists'].strip().lower())
        if k in seen:
            continue
        seen.add(k); groups.setdefault(e['date'], []).append(e)
    out = []
    for i in range(DAYS):
        d = today + timedelta(days=i)
        name = d.strftime('%A, %B ') + str(d.day)
        L = groups.get(d.isoformat(), [])
        rows = ''.join(
            f'<li><span class="t">{esc(e.get("time") or "All day")}</span> <b>'
            + (f'<a href="{esc(e["url"])}" rel="noopener">{esc(e["artists"])}</a>' if str(e.get('url') or '').startswith('http') else esc(e['artists']))
            + f'</b><small>{esc(e.get("venue"))}</small></li>' for e in L)
        out.append(f'<h2 class="dayh">{esc(name)}</h2>' + (f'<ul class="rows">{rows}</ul>' if L else '<p class="none">Nothing listed yet.</p>'))
    canon = f'{SITE}/this-week/'
    title = f'This Week in Jamestown, RI: events by day | {NAME}'
    desc = 'Everything on the Jamestown, Rhode Island calendar for the next seven days, sorted by day and time, with a link to each listing.'
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'url': canon, 'name': title, 'description': desc,
          'isPartOf': {'@type': 'WebSite', 'name': NAME, 'url': SITE + '/'}}
    body = (crumbs('This Week') + '<h1>This Week in Jamestown</h1>'
            '<p class="lead">Everything on the island calendar for the next seven days, by day and time. Each listing links to the place that posted it; check there before you go.</p>'
            f'<div id="wk" data-from="{today.isoformat()}">' + ''.join(out) + '</div>'
            '<p class="more"><a href="/?section=calendar">Full calendar &rarr;</a></p>')
    return shell(title, desc, canon, ld, body, WEEK_JS)


# ---------------- Visitor Guide ----------------
TOWN_PARK = 'https://jamestownri.gov/town-departments/police/parking-tickets'
MACKEREL = 'https://www.jamestownri.gov/mackerelcove'
FORT_GETTY = 'https://www.jamestownri.gov/rvcamping'
EAST_FERRY = 'https://jamestownri.gov/town-departments/harbor/east-ferry-facilities'
FERRY = 'https://cruiseri.com/jamestown-newport-ferry/hop-on-hop-off/'


def season_line(d):
    m, md = d.month, d.strftime('%m-%d')
    if '06-18' <= md <= '09-07':
        return ('Summer: Mackerel Cove beach is open 9 a.m. to 5 p.m. through Sept. 7. Non-residents pay $20 a day to park there. '
                'Check the Jamestown Newport Ferry schedule before you go.')
    if m in (12, 1, 2, 3):
        return ('Winter: the town beach season runs June 18 to Sept. 7, so Mackerel Cove has no beach hours now. '
                'The Jamestown Newport Ferry is off until spring (its 2026 season ended Oct. 12), and Fort Getty is closed for camping. '
                'Beavertail State Park is open sunrise to sunset.')
    if m in (4, 5) or (m == 6 and md < '06-18'):
        return ('Spring: the town beach season starts June 18. The Jamestown Newport Ferry runs from mid-May; check its schedule. '
                'Beavertail State Park is open sunrise to sunset.')
    return ('Fall: the town beach season ended Sept. 7. The Jamestown Newport Ferry runs into mid-October; check its schedule. '
            'Beavertail State Park is open sunrise to sunset.')


def visit_items(section):
    try:
        V = json.load(open(os.path.join(ROOT, 'data', 'visit.json'), encoding='utf-8'))
    except Exception:
        return []
    for s in V.get('sections', []):
        if s.get('title') == section:
            return [i for i in s.get('items', []) if i.get('name') and not PP.SKIP_TEXT.search(i['name'])]
    return []


def row(name, url, detail, src=None):
    n = f'<a href="{esc(url)}" rel="noopener">{esc(name)}</a>' if url else esc(name)
    s = f' <a href="{esc(src)}" rel="noopener">Source</a>' if src else ''
    return f'<li><b>{n}</b>' + (f'<span class="d">{detail}{s}</span>' if detail or s else '') + '</li>'


def guide_page(now):
    eat = []
    for i in visit_items('Restaurants & Places to Eat'):
        bits = [x for x in (i.get('address', '').replace(', Jamestown, RI 02835', ''), i.get('hours')) if x]
        if not PP.SKIP_TEXT.search(' '.join(bits)):
            eat.append(row(i['name'], i.get('url'), esc(' · '.join(bits)) or 'Check the restaurant&rsquo;s site for hours.'))
    park = [
        row('Village streets', TOWN_PARK, 'Parking in town has posted time limits, resident-only spaces and permit-only spaces, so read the signs. '
            'Don&rsquo;t park at fire hydrants, yellow curbs or too close to corners. Tickets are paid by mail or at the police station.'),
        row('Mackerel Cove beach (June 18 to Sept. 7)', MACKEREL, 'Without a Jamestown resident sticker, day parking is $20 per vehicle per day, '
            'first come, first served, paid by card with T2 Mobile Pay. Pay only once you are in a space; resident-only spaces are ticketed even with a day pass.'),
        row('Fort Getty', FORT_GETTY, 'In the summer months the town charges non-residents for parking and boat launching.'),
        row('East Ferry boat ramp', EAST_FERRY, 'The town ramp on Conanicus Avenue has no launch fee. Trailer parking is limited where the signs say.'),
    ]
    swim = [row('Mackerel Cove Beach', MACKEREL, 'The town beach, on Beavertail Road. Beach season is June 18 to Sept. 7, 9 a.m. to 5 p.m.')]
    loos = ['<li><span class="d">The town&rsquo;s website does not list public restroom locations or hours. Town Hall can tell you what is open: (401) 423-7200, '
            'Monday to Friday, 8 a.m. to 4:30 p.m. State park restrooms are on <a href="/info/public-restrooms/">Island Info: Public Restrooms</a>.</span></li>']
    get = [row('Jamestown Newport Ferry', FERRY, 'Seasonal passenger ferry from East Ferry Wharf to Rose Island and Newport. The 2026 season ran May 16 to Oct. 12.')]
    for i in visit_items('Getting Here'):
        if 'Mackerel' in i['name']:
            continue
        get.append(row(i['name'], i.get('url'), ''))
    canon = f'{SITE}/visitor-guide/'
    title = f'Jamestown, RI Visitor Guide: eat, park, swim | {NAME}'
    desc = 'Where to eat, park and swim in Jamestown, Rhode Island, plus restrooms and how to get here, from official town, state and operator pages.'
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'url': canon, 'name': title, 'description': desc, 'dateModified': now.date().isoformat(),
          'isPartOf': {'@type': 'WebSite', 'name': NAME, 'url': SITE + '/'}}
    sec = lambda h, L: f'<h2>{h}</h2><ul class="rows">{"".join(L)}</ul>'
    body = (crumbs('Visitor Guide') + '<h1>Jamestown Visitor Guide</h1>'
            f'<p class="now"><b>Right now.</b> {esc(season_line(now.date()))}</p>'
            + sec('Where to Eat', eat) + sec('Where to Park', park) + sec('Where to Swim', swim)
            + sec('Restrooms', loos) + sec('Getting Here', get)
            + '<p class="src">From the Town of Jamestown, Rhode Island State Parks, RIPTA, RITBA, the ferry operator and each business&rsquo;s own site. '
              'Hours change by season; check the linked page before you go. <a href="/this-week/">What&rsquo;s on this week</a> &middot; <a href="/places/">Places in Jamestown</a></p>')
    return shell(title, desc, canon, ld, body)


# ---------------- Corrections ----------------
def corrections_page():
    try:
        C = json.load(open(os.path.join(ROOT, 'data', 'corrections.json'), encoding='utf-8')).get('items', [])
    except Exception:
        C = []
    C = sorted((c for c in C if isinstance(c, dict) and c.get('what')), key=lambda c: str(c.get('date')), reverse=True)
    rows = ''.join(f'<li><b>{esc(PP.long_day(c["date"]) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(c.get("date"))) else c.get("date"))}</b>'
                   + (f' &middot; <a href="/s/{esc(c["story"])}/">the story</a>' if re.fullmatch(r'[a-z0-9-]+', str(c.get('story') or '')) else '')
                   + f'<span class="d">{esc(c["what"])}</span></li>' for c in C)
    canon = f'{SITE}/corrections/'
    title = f'Corrections | {NAME}'
    desc = f'How {NAME} fixes mistakes, and every correction we have made, newest first.'
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', 'url': canon, 'name': title, 'description': desc,
          'isPartOf': {'@type': 'WebSite', 'name': NAME, 'url': SITE + '/'}}
    body = (crumbs('Corrections') + '<h1>Corrections</h1>'
            '<p class="lead">When we get something wrong, we fix it in the story and say so here: the date, what was wrong and what the story says now. '
            'We don&rsquo;t quietly rewrite mistakes.</p>'
            '<p class="lead">Spotted an error? Email <a href="mailto:publisher@islandnewsmedia.com">publisher@islandnewsmedia.com</a> with the story and what needs fixing.</p>'
            '<h2>Corrections log</h2>' + (f'<ul class="rows">{rows}</ul>' if rows else '<p class="none">No corrections so far.</p>'))
    return shell(title, desc, canon, ld, body)


# ---------------- search index of site pages ----------------
def page_index():
    out = []
    skip = re.compile(r'^(s|img|app|preview|preview-light|art-review|cancer-src|mh-src|fonts|snd|vid|data|tools|push)/')
    for p in sorted(glob.glob(os.path.join(ROOT, '*', '**', 'index.html'), recursive=True)):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if skip.match(rel):
            continue
        s = open(p, encoding='utf-8', errors='ignore').read(20000)
        if 'noindex' in s[:4000]:
            continue
        t = re.search(r'<title>(.*?)</title>', s, re.S)
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
        d = re.search(r'<meta name="description" content="([^"]*)"', s)
        if not t:
            continue
        strip = lambda v: html.unescape(re.sub(r'<[^>]+>', '', v or '')).strip()
        title = strip(h1.group(1) if h1 else t.group(1).split(' | ')[0])
        url = '/' + rel[:-len('index.html')]
        kind = 'Place' if rel.startswith('places/') and rel != 'places/index.html' else 'Page'
        out.append({'title': title, 'url': url, 'desc': strip(d.group(1) if d else ''), 'kind': kind,
                    'words': strip(t.group(1).split(' | ')[0])})
    return out


def add_to_sitemap(urls, today):
    p = os.path.join(ROOT, 'sitemap.xml')
    if not os.path.exists(p):
        return
    s = open(p, encoding='utf-8').read()
    for u in urls:
        s = re.sub(r'<url><loc>' + re.escape(u) + r'</loc>.*?</url>\n?', '', s)
    rows = ''.join(f'<url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>0.7</priority></url>\n' for u in urls)
    if '</urlset>' in s:
        open(p, 'w', encoding='utf-8').write(s.replace('</urlset>', rows + '</urlset>'))


def main():
    now = datetime.now(TZ)
    n = 0
    n += PP.write_if_changed('this-week/index.html', week_page(now))
    n += PP.write_if_changed('visitor-guide/index.html', guide_page(now))
    n += PP.write_if_changed('corrections/index.html', corrections_page())
    PP.write_if_changed('data/pages.json', json.dumps({'pages': page_index(), 'archiveSlugs': sorted({x['slug'] for x in PP.published_archive()})}, ensure_ascii=False, separators=(',', ':')) + '\n')
    add_to_sitemap([f'{SITE}/this-week/', f'{SITE}/visitor-guide/', f'{SITE}/corrections/'], now.date().isoformat())
    print(f'reader pages: {n} changed')


if __name__ == '__main__':
    main()
