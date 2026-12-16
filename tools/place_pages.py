#!/usr/bin/env python3
"""Build one plain page per Jamestown place so people searching a venue's name find the site.

For every place in PLACES this writes:
  places/<slug>/index.html   the place's upcoming events (data/cal.json) and the stories that
                             mention it (STORIES in index.html + data/archive.json), newest first
  places/index.html          a plain list of every place page
  data/places.json           {story slug: [[place slug, place name], ...]} for the small
                             "Places in this story" line under each story
and adds the place pages to sitemap.xml (after share_pages.py has rewritten it).

share_pages.py calls this at the end of every run, so the pages stay current with the data.
Run from anywhere: python3 tools/place_pages.py. Standard library only. No AI.

Owner rules kept here: plain literal names; never the word "free"; no support-group, recovery or
self-help items; no crime stories; no LGBT content; story lists newest first; no arts-center names.
"""
import html, json, os, re
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

SITE = 'https://jamestownislandnews.com'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = 'Jamestown Island News'
TZ = ZoneInfo('America/New_York')
DAYS_AHEAD = 30      # upcoming events shown on a place page
MAX_EVENTS = 40

# slug, name, about (facts taken from the site's own stories and calendar listings),
# address (for search engines; '' when the listings give none), event venue regex, story text regex
PLACES = [
    ('jamestown-philomenian-library', 'Jamestown Philomenian Library',
     'The Jamestown Philomenian Library is at 26 North Road in Jamestown, Rhode Island.',
     '26 North Road', r'^Jamestown Philomenian Library', r'Philomenian|Friends of the Library'),
    ('narragansett-cafe-jamestown-ri', 'Narragansett Café',
     'The Narragansett Café is at 25 Narragansett Avenue in Jamestown, Rhode Island.',
     '25 Narragansett Avenue', r'^Narragansett Caf', r'Narragansett Caf[eé]|\bthe Ganny\b'),
    ('out-of-the-box-studio-gallery-jamestown-ri', 'Out of the Box Studio & Gallery',
     'Out of the Box Studio & Gallery is at 11 Clinton Avenue in Jamestown, Rhode Island.',
     '11 Clinton Avenue', r'^Out of the Box', r'Out of the Box'),
    ('fuller-art-frame-gallery-jamestown-ri', 'Fuller Art & Frame Gallery',
     'Fuller Art & Frame Gallery is at 42 Narragansett Avenue in Jamestown, Rhode Island.',
     '42 Narragansett Avenue', r'^Fuller Art', r'Fuller Art|Fuller Gallery'),
    ('island-heron-yoga-jamestown-ri', 'Island Heron Yoga',
     'Island Heron Yoga is at 34 Narragansett Avenue in Jamestown, Rhode Island.',
     '34 Narragansett Avenue', r'^Island Heron', r'Island Heron'),
    ('jamestown-recreation-center', 'Jamestown Recreation Center',
     'The Jamestown Recreation Center is at 41 Conanicus Avenue in Jamestown, Rhode Island. '
     'It is home base for the Community Theatre, Community Band and Community Chorus, and the Teen Center is next door.',
     '41 Conanicus Avenue', r'Recreation Center', r'Recreation Center|Teen Center'),
    ('jamestown-historical-society', 'Jamestown Historical Society',
     'The Jamestown Historical Society keeps a research vault inside Jamestown Town Hall at 93 Narragansett Avenue.',
     '93 Narragansett Avenue', r'JHS|Historical Society', r'Jamestown Historical Society|\bJHS\b'),
    ('jamestown-town-hall', 'Jamestown Town Hall',
     'Jamestown Town Hall is at 93 Narragansett Avenue in Jamestown, Rhode Island.',
     '93 Narragansett Avenue', r'^Jamestown Town Hall$', r'Town Hall'),
    ('beavertail-lighthouse-jamestown-ri', 'Beavertail Lighthouse Museum',
     'The Beavertail Lighthouse Museum sits inside Beavertail State Park at the southern tip of Jamestown, Rhode Island.',
     'Beavertail Road', r'Beavertail', r'Beavertail'),
    ('east-ferry-wharf-jamestown-ri', 'East Ferry Wharf',
     'East Ferry Wharf is at 1 East Ferry Wharf in Jamestown, Rhode Island.',
     '1 East Ferry Wharf', r'East Ferry|Ferry Wharf', r'East Ferry|Ferry Wharf'),
    ('saint-matthews-episcopal-church-jamestown-ri', "Saint Matthew's Episcopal Church",
     "Saint Matthew's Episcopal Church is at 87 Narragansett Avenue in Jamestown, Rhode Island.",
     '87 Narragansett Avenue', r"^(Saint|St\.?) Matthew", r"(Saint|St\.?) Matthew"),
    ('saint-mark-church-jamestown-ri', 'Saint Mark Church',
     'Saint Mark Church is at 60 Narragansett Avenue in Jamestown, Rhode Island.',
     '60 Narragansett Avenue', r'^(Saint|St\.?) Mark\b', r'(Saint|St\.?) Mark\b'),
    ('church-at-four-corners-jamestown-ri', 'Church at Four Corners',
     'The Church at Four Corners is at 99 Narragansett Avenue in Jamestown, Rhode Island.',
     '99 Narragansett Avenue', r'^Church at Four Corners', r'Church at Four Corners'),
    ('central-baptist-church-jamestown-ri', 'Central Baptist Church',
     'Central Baptist Church is at 99 Narragansett Avenue in Jamestown, Rhode Island.',
     '99 Narragansett Avenue', r'^Central Baptist', r'Central Baptist'),
    ('jamestown-golf-course', 'Jamestown Golf Course',
     'The Jamestown Golf Course clubhouse is at 245 Conanicus Avenue in Jamestown, Rhode Island.',
     '245 Conanicus Avenue', r'Golf Course', r'Jamestown Golf|golf course'),
    ('conanicut-yacht-club-jamestown-ri', 'Conanicut Yacht Club',
     'Conanicut Yacht Club is at 40 Bay View Drive in Jamestown, Rhode Island.',
     '40 Bay View Drive', r'Yacht Club', r'Yacht Club'),
    ('jamestown-senior-center', 'Jamestown Senior Center',
     'The Jamestown Senior Center is on West Street in Jamestown, Rhode Island.',
     'West Street', r'^Jamestown Senior Center', r'[Ss]enior [Cc]enter'),
    ('conanicut-grange-jamestown-ri', 'Conanicut Grange',
     'Conanicut Grange is at 6 West Street in Jamestown, Rhode Island.',
     '6 West Street', r'Conanicut Grange', r'Conanicut Grange'),
    ('lawn-avenue-gymnasium-jamestown-ri', 'Lawn Avenue Gymnasium',
     'The Lawn Avenue Gymnasium is at 55 Lawn Avenue in Jamestown, Rhode Island.',
     '55 Lawn Avenue', r'^Lawn Avenue Gymnasium', r'Lawn Avenue Gymnasium'),
    ('fort-getty-jamestown-ri', 'Fort Getty',
     "Fort Getty is a town park in Jamestown, Rhode Island, with one of the island's boat ramps.",
     '', r'Fort Getty', r'Fort Getty'),
]

# items never shown (owner rules); the first matches the site calendar's own filter
SKIP_GENRE = re.compile(r'^(support|recovery|worship|drag)$', re.I)
SKIP_TEXT = re.compile(r'\b(support group|recovery|anonymous|al-anon|12[- ]step|grief|bereavement|self[- ]help|food pantr\w*|'
                       r'pride|lgbt\w*|queer|gay|lesbian|trans(gender)?|drag|crime|police blotter|free)\b|arts?[\s-]+cent(er|re)', re.I)


def esc(v):
    return html.escape(str(v or ''), quote=True)


def published_archive():
    """Include only local stories with a public, non-retired share page."""
    with open(os.path.join(ROOT, 'data', 'archive.json'), encoding='utf-8') as f:
        archive = json.load(f)
    for x in archive:
        slug = x.get('slug') if isinstance(x, dict) else None
        if not isinstance(slug, str) or not re.fullmatch(r'[a-z0-9-]+', slug) or re.match(r'(tech|nat)-', slug):
            continue
        path = os.path.join(ROOT, 's', slug, 'index.html')
        if not os.path.isfile(path):
            continue
        with open(path, encoding='utf-8') as f:
            if 'noindex' not in f.read().lower():
                yield x


def stories():
    s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    i = s.index('const STORIES=') + len('const STORIES=')
    L, _ = json.JSONDecoder().raw_decode(s[i:])
    A = list(published_archive())
    seen, out = set(), []
    for x in L + A:
        if not isinstance(x, dict) or not re.fullmatch(r'[a-z0-9-]+', str(x.get('slug') or '')) or not x.get('title'):
            continue
        if x['slug'] in seen or x.get('topic') == 'crime' or re.match(r'(tech|nat)-', x['slug']) or x['slug'] == 'get-the-app':
            continue
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(x.get('date') or '')):
            continue
        seen.add(x['slug']); out.append(x)
    return out


def story_text(x):
    parts = [x.get('title'), x.get('dek')] + [p for p in (x.get('body') or []) if isinstance(p, str)]
    parts += [s.get('outlet') for s in (x.get('sources') or []) if isinstance(s, dict)]
    return ' '.join(str(p or '') for p in parts)


def story_ok(x):
    return not SKIP_TEXT.search(' '.join(str(x.get(k) or '') for k in ('slug', 'title', 'dek')))


def events():
    try:
        E = json.load(open(os.path.join(ROOT, 'data', 'cal.json'), encoding='utf-8'))
    except Exception:
        return []
    E = E.get('events', []) if isinstance(E, dict) else E
    return [e for e in E if isinstance(e, dict) and e.get('artists') and re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(e.get('date') or ''))
            and not SKIP_GENRE.search(e.get('genre') or '') and not SKIP_TEXT.search(e.get('artists') or '')
            and (e.get('hood') or 'Jamestown') == 'Jamestown']


def minutes(t):
    m = re.match(r'\s*(\d{1,2})(?::(\d{2}))?\s*([ap])\.?m', str(t or ''), re.I)
    if not m:
        return None
    h, mi = int(m.group(1)) % 12, int(m.group(2) or 0)
    return (h + (12 if m.group(3).lower() == 'p' else 0)) * 60 + mi


def long_day(d):
    dt = date.fromisoformat(d)
    mon = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][dt.month - 1]
    return f"{['Mon.', 'Tue.', 'Wed.', 'Thu.', 'Fri.', 'Sat.', 'Sun.'][dt.weekday()]}, {mon} {dt.day}, {dt.year}"


def story_url(slug):
    return f'/s/{slug}/' if os.path.exists(os.path.join(ROOT, 's', slug, 'index.html')) else f'/?story={slug}'


CSS = '''body{margin:0;background:radial-gradient(120% 60% at 50% 0,#12305C 0,#0A1428 55%) fixed,#0A1428;color:#F6EFDF;font:17px/1.55 "PT Serif",Georgia,serif}
header.mast{background:linear-gradient(180deg,#123166 0,#0C2247 100%);border-bottom:4px solid #B5123A;padding:26px 16px 22px;text-align:center;box-shadow:0 14px 34px rgba(0,0,0,.45)}
.wm27{display:inline-flex;flex-direction:column;align-items:center;gap:10px;text-decoration:none;max-width:100%}
.wm27 .n{order:1;font:900 clamp(40px,9vw,110px)/.92 "Playfair Display",Georgia,serif;color:#F4E9CF;text-transform:uppercase;text-shadow:0 3px 0 rgba(0,0,0,.35),0 10px 28px rgba(0,0,0,.45)}
.wm27 .k{order:2;font:700 clamp(13px,1.6vw,20px)/1 "Playfair Display",Georgia,serif;letter-spacing:.5em;color:#C9A54C;text-transform:uppercase;display:flex;align-items:center;gap:16px}
.wm27 .k::before,.wm27 .k::after{content:"";width:clamp(30px,8vw,120px);height:2px;background:#C9A54C}
.wm27 .r{order:3;width:min(460px,78%);height:22px;margin-top:8px;background:linear-gradient(90deg,#C8102E 0 7.5%,transparent 7.5% 10%,#F2C230 10% 17.5%,transparent 17.5% 20%,#F4EFE6 20% 27.5%,transparent 27.5% 30%,#1F4FA8 30% 37.5%,transparent 37.5% 40%,#C8102E 40% 47.5%,transparent 47.5% 50%,#F4EFE6 50% 57.5%,transparent 57.5% 60%,#F2C230 60% 67.5%,transparent 67.5% 70%,#1F4FA8 70% 77.5%,transparent 77.5% 80%,#C8102E 80% 87.5%,transparent 87.5% 90%,#F4EFE6 90% 97.5%,transparent 97.5%)}
main{max-width:760px;margin:0 auto;padding:22px 16px 56px}
.crumbs{font:700 12px/1.4 "Libre Franklin",system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;margin:0 0 18px}
.crumbs a{color:#D4ECF5;text-decoration:none}.crumbs a:hover{color:#C9A54C}
h1{font:700 clamp(30px,5vw,44px)/1.12 "Playfair Display",Georgia,serif;color:#fff;margin:0 0 12px}
.about{color:#C9D6E3;margin:0 0 6px}
h2{font:800 13px/1.2 "Libre Franklin",system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#C9A54C;margin:34px 0 6px;padding-bottom:8px;border-bottom:2px solid #B5123A}
ul.rows{list-style:none;margin:0;padding:0}
ul.rows li{padding:11px 0;border-bottom:1px solid rgba(212,236,245,.16)}
ul.rows a{color:#fff;text-decoration:none}ul.rows a:hover{color:#C9A54C}
ul.rows b{font-weight:700}
ul.rows small{display:block;font:500 12px/1.4 "Libre Franklin",system-ui,sans-serif;letter-spacing:.02em;color:#93A6BC;margin-top:3px}
ul.rows .d{display:block;color:#C9D6E3;font-size:15px;margin-top:3px}
.none{color:#93A6BC}
.more{font:700 12px/1.4 "Libre Franklin",system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;margin:22px 0 0}
.more a{color:#D4ECF5;text-decoration:none}.more a:hover{color:#C9A54C}'''


def shell(title, desc, canon, jsonld, body):
    ld = json.dumps(jsonld, ensure_ascii=False).replace('</', '<\\/')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}/img/og-share-dec26.jpg?v=mast1">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}/img/og-share-dec26.jpg?v=mast1">
<meta name="theme-color" content="#0A1428">
<link rel="icon" type="image/png" href="/app/favicon-v2.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=PT+Serif:ital,wght@0,400;0,700;1,400&family=Libre+Franklin:wght@500;700;800&display=swap">
<script type="application/ld+json">{ld}</script>
<style>{CSS}</style>
</head><body>
<header class="mast"><a class="wm27" href="/" aria-label="Jamestown Island News home"><span class="n">Island News</span><span class="k">Jamestown</span><span class="r" aria-hidden="true"></span></a></header>
<main>{body}</main>
</body></html>
'''


def event_ld(e, p):
    m = minutes(e.get('time'))
    if m is None:
        start = e['date']
    else:
        d = date.fromisoformat(e['date'])
        start = datetime(d.year, d.month, d.day, m // 60, m % 60, tzinfo=TZ).isoformat()
    loc = {'@type': 'Place', 'name': p[1]}
    if p[3]:
        loc['address'] = {'@type': 'PostalAddress', 'streetAddress': p[3], 'addressLocality': 'Jamestown',
                          'addressRegion': 'RI', 'postalCode': '02835', 'addressCountry': 'US'}
    x = {'@type': 'Event', 'name': e['artists'], 'startDate': start, 'location': loc,
         'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode', 'eventStatus': 'https://schema.org/EventScheduled'}
    if str(e.get('url') or '').startswith('http'):
        x['url'] = e['url']
    return x


def place_page(p, evs, sts):
    slug, name, about, addr = p[0], p[1], p[2], p[3]
    canon = f'{SITE}/places/{slug}/'
    title = f'{name}, Jamestown RI: events and news | {NAME}'
    desc = f'{name} in Jamestown, Rhode Island: upcoming events and {NAME} stories about it, newest first.'
    place = {'@type': 'Place', 'name': name, 'description': about, 'url': canon}
    if addr:
        place['address'] = {'@type': 'PostalAddress', 'streetAddress': addr, 'addressLocality': 'Jamestown',
                            'addressRegion': 'RI', 'postalCode': '02835', 'addressCountry': 'US'}
    graph = [dict(place, **{'@id': canon + '#place'}),
             {'@type': 'WebPage', '@id': canon, 'url': canon, 'name': title, 'description': desc, 'about': {'@id': canon + '#place'},
              'isPartOf': {'@type': 'WebSite', 'name': NAME, 'url': SITE + '/'}}]
    graph += [event_ld(e, p) for e in evs[:10]]
    rows = []
    for e in evs:
        t = esc(e['artists'])
        t = f'<a href="{esc(e["url"])}" rel="noopener">{t}</a>' if str(e.get('url') or '').startswith('http') else t
        when = long_day(e['date']) + (f' · {esc(e["time"])}' if e.get('time') else '')
        where = esc(e.get('venue')) if e.get('venue') and e['venue'] != name else ''
        rows.append(f'<li><b>{t}</b><small>{when}{" · " + where if where else ""}</small></li>')
    ev_html = f'<ul class="rows">{"".join(rows)}</ul>' if rows else '<p class="none">No upcoming events are listed here right now.</p>'
    srows = [f'<li><a href="{story_url(x["slug"])}"><b>{esc(x["title"])}</b></a><small>{long_day(x["date"])}</small>'
             + (f'<span class="d">{esc(x["dek"])}</span>' if x.get('dek') else '') + '</li>' for x in sts]
    st_html = f'<ul class="rows">{"".join(srows)}</ul>' if srows else '<p class="none">No stories yet.</p>'
    body = (f'<p class="crumbs"><a href="/">Jamestown Island News</a> · <a href="/places/">Places in Jamestown</a></p>'
            f'<h1>{esc(name)}, Jamestown RI</h1><p class="about">{esc(about)}</p>'
            f'<h2>Upcoming events at {esc(name)}</h2>{ev_html}'
            f'<h2>Stories about {esc(name)}, newest first</h2>{st_html}'
            f'<p class="more"><a href="/?go=cal">All Jamestown events</a> · <a href="/places/">All places in Jamestown</a></p>')
    return shell(title, desc, canon, {'@context': 'https://schema.org', '@graph': graph}, body)


def hub_page(items):
    canon = f'{SITE}/places/'
    title = f'Places in Jamestown, RI: venues, galleries, churches and landmarks | {NAME}'
    desc = f'Every Jamestown, Rhode Island place {NAME} covers, each with its upcoming events and stories.'
    rows = ''.join(f'<li><a href="/places/{p[0]}/"><b>{esc(p[1])}</b></a><small>{esc(p[3] + ", Jamestown, RI" if p[3] else "Jamestown, RI")}'
                   f' · {n_e} upcoming {"event" if n_e == 1 else "events"} · {n_s} {"story" if n_s == 1 else "stories"}</small></li>'
                   for p, n_e, n_s in items)
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': title, 'url': canon, 'description': desc,
          'hasPart': [{'@type': 'WebPage', 'url': f'{SITE}/places/{p[0]}/', 'name': f'{p[1]}, Jamestown RI'} for p, _, _ in items]}
    body = (f'<p class="crumbs"><a href="/">Jamestown Island News</a></p><h1>Places in Jamestown, RI</h1>'
            f'<p class="about">Venues, galleries, churches and landmarks in Jamestown, Rhode Island, each with its upcoming events and our stories about it.</p>'
            f'<h2>All places</h2><ul class="rows">{rows}</ul><p class="more"><a href="/?go=cal">All Jamestown events</a></p>')
    return shell(title, desc, canon, ld, body)


def write_if_changed(rel, text):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p) and open(p, encoding='utf-8').read() == text:
        return False
    open(p, 'w', encoding='utf-8').write(text)
    return True


def add_to_sitemap(changed, today):
    p = os.path.join(ROOT, 'sitemap.xml')
    if not os.path.exists(p):
        return
    s = open(p, encoding='utf-8').read()
    old = dict(re.findall(r'<url><loc>(' + re.escape(SITE) + r'/places/[^<]*)</loc><lastmod>([^<]+)</lastmod>', s))
    s = re.sub(r'<url><loc>' + re.escape(SITE) + r'/places/[^<]*</loc>.*?</url>\n?', '', s)
    rows = []
    for url in changed:
        lm = today if changed[url] or url not in old else old[url]
        rows.append(f'<url><loc>{url}</loc><lastmod>{lm}</lastmod><changefreq>daily</changefreq><priority>{"0.8" if url.endswith("/places/") else "0.6"}</priority></url>')
    s = s.replace('</urlset>', '\n'.join(rows) + '\n</urlset>') if '</urlset>' in s else s
    open(p, 'w', encoding='utf-8').write(s)


def main():
    now = datetime.now(TZ)
    today, end = now.date().isoformat(), (now.date() + timedelta(days=DAYS_AHEAD)).isoformat()
    S = sorted(stories(), key=lambda x: x['date'], reverse=True)
    texts = {x['slug']: story_text(x) for x in S}
    E = sorted((e for e in events() if today <= e['date'] <= end),
               key=lambda e: (e['date'], minutes(e.get('time')) if minutes(e.get('time')) is not None else 9999, e['artists']))
    keep, story_places, items = {}, {}, []
    for p in PLACES:
        vre, tre = re.compile(p[4], re.I), re.compile(p[5])
        seen, evs = set(), []
        for e in E:
            k = (e['date'], e.get('time'), e['artists'].strip().lower())
            if vre.search(e.get('venue') or '') and k not in seen:
                seen.add(k); evs.append(e)
        evs = evs[:MAX_EVENTS]
        sts = [x for x in S if tre.search(texts[x['slug']]) and story_ok(x)]
        for x in sts:
            story_places.setdefault(x['slug'], []).append([p[0], p[1]])
        url = f'{SITE}/places/{p[0]}/'
        keep[url] = write_if_changed(f'places/{p[0]}/index.html', place_page(p, evs, sts))
        items.append((p, len(evs), len(sts)))
    hub = f'{SITE}/places/'
    keep = {hub: write_if_changed('places/index.html', hub_page(sorted(items, key=lambda i: i[0][1].lower()))), **keep}
    write_if_changed('data/places.json', json.dumps(story_places, ensure_ascii=False, separators=(',', ':')) + '\n')
    add_to_sitemap(keep, today)
    print(f'{len(PLACES)} place pages, {sum(keep.values())} changed')


if __name__ == '__main__':
    main()
