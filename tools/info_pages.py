#!/usr/bin/env python3
"""Build the Island Info pages: one plain page per practical topic for residents and visitors.

For every topic in TOPICS this writes:
  info/<slug>/index.html   a one-line description, official source links, and the site's stories
                           on that topic (STORIES in index.html + data/archive.json), newest first
  info/index.html          a plain list of every topic
and adds the pages to sitemap.xml (after share_pages.py has rewritten it).

The side column on the front page (islandinfo.js) links to these pages; keep its topic list and
this one in the same order with the same slugs.

share_pages.py calls this at the end of every run, so the pages stay current with the stories.
Run from anywhere: python3 tools/info_pages.py. Standard library only. No AI.

Owner rules kept here: plain literal names; never the word "free"; no support-group, recovery or
self-help items; no stories about hurt animals; story lists newest first; Jamestown, RI only;
never cite the Jamestown Press; US units.
"""
import json, os, re
from datetime import datetime, timedelta
from datetime import datetime

import place_pages as pp

SITE, ROOT, NAME, TZ = pp.SITE, pp.ROOT, pp.NAME, pp.TZ
esc = pp.esc

TOWN = 'https://www.jamestownri.gov'

# slug, title, one-line description, story regex (title, dek, search fields), official links [(label, url)]
TOPICS = [
    ('things-to-do-today', 'Things To Do Today', "What's on in Jamestown today and this week: events, music, library programs and outings.", 'things to do|this weekend|\\bconcerts?\\b|\\bfestival\\b|holiday stroll|tree lighting|open house|\\bstorytime\\b|live music', [('Jamestown Island News: Island calendar', '/?go=cal'), ('Jamestown Chamber of Commerce: Events', 'https://www.jamestownrichamber.com/events/'), ('Town of Jamestown: Calendar', 'https://www.jamestownri.gov/calendar')]),
    ('weather-forecast', 'Weather Forecast', 'The five-day forecast for Jamestown with wind, plus the Narragansett Bay marine forecast.', '\\bforecast\\b|\\bweather\\b|wind (advisory|warning)|small craft|\\bgale\\b|heat advisory|\\bfreez\\w+|\\bsnow\\b|\\bfrost\\b', [('National Weather Service: Jamestown forecast', 'https://forecast.weather.gov/MapClick.php?lat=41.4968&lon=-71.3672'), ('National Weather Service: Narragansett Bay marine forecast', 'https://forecast.weather.gov/shmrn.php?mz=anz236'), ('National Weather Service: Boston/Norton office', 'https://www.weather.gov/box/')]),
    ('emergency-contacts', 'Emergency Contacts', 'In an emergency, call 911. Everyday contacts for police, fire, the harbor, animal control and power outages.', 'emergency (contacts?|numbers?|management|alerts?|notices?)|\\b911\\b|harbormaster|animal control', [('Town of Jamestown: Police Department', 'https://www.jamestownri.gov/police'), ('Jamestown Fire Department', 'https://www.jamestownfd.com/'), ('Town of Jamestown: Harbor Office', 'https://www.jamestownri.gov/harbor'), ('Town of Jamestown: Animal Control', 'https://www.jamestownri.gov/town-departments/police/animal-control'), ('Rhode Island Energy: Outage Central', 'https://www.rienergy.com/ri-home/outage-central/'), ('Town of Jamestown: Staff Directory', 'https://www.jamestownri.gov/staffdirectory')]),
    ('ferry-and-bridge-status', 'Ferry and Bridge Status', 'The Jamestown Newport Ferry season and schedule, and notices for the Newport Pell and Jamestown Verrazzano bridges.', '(?<!east )(?<!west )\\bferr(y|ies)\\b|newport pell|pell bridge|verrazzano|bridge (closures?|lanes?|tolls?|work)|\\bRITBA\\b', [('Jamestown Newport Ferry', 'https://cruiseri.com/jamestown-newport-ferry/hop-on-hop-off/'), ('RI Turnpike and Bridge Authority', 'https://www.ritba.org/'), ('RIDOT: Travel Advisories', 'https://www.dot.ri.gov/travel/traveladvisories.php'), ('RIDOT: Traffic Cameras, Newport County', 'https://www.dot.ri.gov/travel/cameras_ncounty.php')]),
    ('town-council-and-town-hall', 'Town Council and Town Hall',
     'Town Council meetings, votes and notices from Jamestown Town Hall, 93 Narragansett Avenue.',
     r'\btown council\b|\btown hall\b|town administrator|town clerk|town meeting|financial town meeting|planning commission|zoning board',
     [('Town of Jamestown: Town Council', 'https://www.jamestownri.gov/towncouncil'), ("Town of Jamestown: Town Clerk's Office", 'https://www.jamestownri.gov/clerk'), ('Town of Jamestown: Meeting Calendar', 'https://www.jamestownri.gov/calendar')]),
    ('meetings-this-week', 'Meetings This Week', 'Jamestown town board and commission meetings, with agendas and how to watch.', '(town|council|committee|commission|board|zoning|planning)\\b[^.]{0,40}\\bmeets?\\b|(town|council|committee|commission|board|financial town) meetings?|\\bagendas?\\b|public hearing|work session', [('Town of Jamestown: Meeting Calendar', 'https://www.jamestownri.gov/calendar'), ('Town of Jamestown: Watch Live Streamed Town Meetings', 'https://www.jamestownri.gov/how-do-i/watch-live-streamed-town-meetings'), ('Town of Jamestown: Town Council', 'https://www.jamestownri.gov/towncouncil')]),
    ('town-services-a-to-z', 'Town Services A to Z', 'Jamestown town services in one place: permits, transfer station sticker, beach pass, dog license, taxes and more.', '\\bpermits?\\b|transfer station sticker|\\bstickers?\\b|town clerk|dog licen[sc]es?|voter registration|\\bassessor\\b|building (permit|official)', [('Town of Jamestown: Permits', 'https://www.jamestownri.gov/permits'), ("Town of Jamestown: Town Clerk's Office", 'https://www.jamestownri.gov/clerk'), ('Town of Jamestown: Trash and Recycling (transfer station)', 'https://www.jamestownri.gov/trashandrecycling'), ('Town of Jamestown: Mackerel Cove Beach and Resident Pass', 'https://www.jamestownri.gov/mackerelcove'), ('Town of Jamestown: Dog License', 'https://www.jamestownri.gov/doglicense'), ('Town of Jamestown: Tax Collector', 'https://www.jamestownri.gov/taxcollector'), ('Town of Jamestown: Building and Code Enforcement', 'https://www.jamestownri.gov/buuildingzoning'), ('Town of Jamestown: Planning and Zoning', 'https://www.jamestownri.gov/planning'), ('Town of Jamestown: Staff Directory', 'https://www.jamestownri.gov/staffdirectory')]),
    ('library', 'Library',
     'Programs and news from the Jamestown Philomenian Library, 26 North Road.',
     r'\blibrary\b|philomenian', [('Jamestown Philomenian Library', 'https://jplri.org/'), ('Jamestown Philomenian Library: Hours', 'https://jplri.org/hours')]),
    ('churches-and-sunday-services', 'Churches and Sunday Services',
     "Service times and news from Jamestown's churches.",
     r'\bchurch(es)?\b|\bchapel\b|episcopal|baptist|catholic|\bmass\b|sunday services?|quaker|(saint|st\.?) (matthew|mark)', [('St. Mark Church: Mass times', 'https://www.stmarkjtn.org')]),
    ('recreation-and-senior-centers', 'Recreation and Senior Centers',
     'Programs at the Jamestown Recreation Center and the Jamestown Senior Center.',
     r'recreation (center|department)|\brec center\b|senior (center|services)|teen center|parks and recreation', [('Town of Jamestown: Parks and Recreation', 'https://www.jamestownri.gov/parksandrec'), ('Town of Jamestown: Recreation Center', 'https://www.jamestownri.gov/parksandfacilities'), ('Town of Jamestown: Senior Services', 'https://www.jamestownri.gov/seniorservices')]),
    ('yacht-club-and-golf-course', 'Yacht Club and Golf Course',
     'News from Conanicut Yacht Club and the Jamestown Golf Course.',
     r'yacht club|\bgolf\b', [('Town of Jamestown: Jamestown Clubhouse at the golf course', 'https://www.jamestownri.gov/jamestownclubhouse'), ('Visit Rhode Island: Jamestown Golf Course', 'https://www.visitrhodeisland.com/listing/jamestown-golf-course/8805/')]),
    ('fort-getty-and-east-ferry', 'Fort Getty and East Ferry',
     'Fort Getty park and East Ferry: events, docks and notices.',
     r'fort getty|east ferry', [('Town of Jamestown: Fort Getty RV Camping', 'https://www.jamestownri.gov/rvcamping'), ('Town of Jamestown: Fort Getty Tent Sites', 'https://www.jamestownri.gov/tentsitereservations'), ('Town of Jamestown: East Ferry Facilities', 'https://jamestownri.gov/town-departments/harbor/east-ferry-facilities')]),
    ('trash-and-recycling', 'Trash and Recycling',
     'Transfer station hours, curbside pickup and recycling notices in Jamestown.',
     r'\btrash\b|recycl\w*|transfer station|garbage|curbside|bulky waste|leaf (pickup|collection)|\bcompost', [('Town of Jamestown: Trash and Recycling', 'https://www.jamestownri.gov/trashandrecycling')]),
    ('roads-and-bridges', 'Roads and Bridges',
     'Road work, closures and notices for the Newport Pell and Jamestown Verrazzano bridges.',
     r'road ?work|road closures?|\bdetours?\b|\bpaving\b|\bbridges?\b|verrazzano|\bRIDOT\b|\btolls?\b', [('Town of Jamestown: Public Works', 'https://www.jamestownri.gov/publicworks'), ('RIDOT: Travel Advisories', 'https://www.dot.ri.gov/travel/traveladvisories.php'), ('RI Turnpike and Bridge Authority', 'https://www.ritba.org/')]),
    ('storms-and-power-outages', 'Storms and Power Outages',
     'Storm warnings, power outages and emergency notices for Jamestown.',
     r"\bstorms?\b|nor'?easter|(?<!Rhode Island )\bhurricanes?\b|blizzard|power outages?|\boutages?\b|\bflood(ing)?\b|\bsnow ?storm|emergency management", [('Rhode Island Energy: Outage Central', 'https://www.rienergy.com/ri-home/outage-central/'), ('RIEMA: Power Outage Maps', 'https://riema.ri.gov/resources/power-outage-maps'), ('National Weather Service: Jamestown forecast', 'https://forecast.weather.gov/MapClick.php?lat=41.4968&lon=-71.3672'), ('National Weather Service: Boston/Norton office', 'https://www.weather.gov/box/')]),
    ('water-notices', 'Water Notices',
     'Jamestown water and sewer notices, including water use limits.',
     r'water (notice|ban|restrictions?|main|department|quality|treatment|use|supply)|boil[- ]water|reservoir|\bsewer\b', [('Town of Jamestown: Water and Sewer Division', 'https://jamestownri.gov/town-departments/public-works/water-sewer-division'), ('Town of Jamestown: Board of Water and Sewer Commissioners', 'https://www.jamestownri.gov/boardofwatersewer')]),
    ('schools', 'Schools',
     'News from the Jamestown schools.',
     r'(?<!after-)\bschools?\b|school committee|superintendent|\bPTO\b', [('Jamestown School Department', 'https://jamestownschools.org/')]),
    ('dining-guide', 'Dining Guide', "Jamestown's restaurants, cafes and bakeries, with current hours, openings and closings.", '\\brestaurants?\\b|\\bcaf[eé]s?\\b|\\bbakery\\b|\\bbakeries\\b|\\bdiner\\b|\\bpizza\\w*\\b|\\bbrunch\\b|takeout|winter hours|holiday hours|reopen\\w*|closed for the season|grand opening|now open', [('Jamestown Chamber of Commerce: Dining', 'https://www.jamestownrichamber.com/welcome/dining')]),
    ('shop-local', 'Shop Local', 'Island stores and their hours, and shopping events on the island.', '\\bshops?\\b|\\bshopping\\b|\\bstores?\\b|\\bboutiques?\\b|small business saturday|shop local|holiday stroll', [('Jamestown Chamber of Commerce: Shopping', 'https://www.jamestownrichamber.com/welcome/shopping')]),
    ('markets-and-farm-stands', 'Markets and Farm Stands',
     'Farmers markets and farm stands in Jamestown.',
     r"farmers'? market|farm ?stands?|\bmarket\b|\bfarms?\b", [('Town of Jamestown: Recreation Center (Monday farmers market)', 'https://www.jamestownri.gov/parksandfacilities'), ('RI DEM: 2026 approved farmers markets (PDF)', 'https://dem.ri.gov/sites/g/files/xkgbur861/files/2026-05/sfmnp-farmers-markets.pdf')]),
    ('harbor-and-moorings', 'Harbor and Moorings',
     'Harbor, mooring and boat ramp news in Jamestown.',
     r'\bharbou?r\b|moorings?|\bmarina\b|boat ramps?|dinghy|harbormaster', [('Town of Jamestown: Harbor Office', 'https://www.jamestownri.gov/harbor'), ('Town of Jamestown: Harbor Management Commission', 'https://www.jamestownri.gov/harborcommission'), ('National Weather Service: Narragansett Bay marine forecast', 'https://forecast.weather.gov/shmrn.php?mz=anz236')]),
    ('beach-and-park-passes', 'Beach and Park Passes',
     'Beach and park passes and stickers, Mackerel Cove and the parks on the island.',
     r'\bbeach(es)?\b|park pass|\bstickers?\b|mackerel cove|state park', [('Town of Jamestown: Mackerel Cove Beach and Resident Pass', 'https://www.jamestownri.gov/mackerelcove'), ('Town of Jamestown: Resident Recreation Pass', 'https://www.jamestownri.gov/recpass'), ('RI State Parks: Beavertail State Park', 'https://riparks.ri.gov/parks/beavertail-state-park'), ('RI State Parks: State Beach Parking', 'https://riparks.ri.gov/beaches/beach-parking-faqs')]),
    ('fire-department', 'Fire Department',
     'News from the Jamestown Fire Department.',
     r'fire department|fire station|firefighters?|fire chief|burn permit|\bfire\b', [('Jamestown Fire Department', 'https://www.jamestownfd.com/')]),
    ('tides-and-sunset-times', 'Tides and Sunset Times',
     "Today's high and low tides and sunrise and sunset times for Jamestown.",
     r'\btides?\b|sunset|sunrise', [('NOAA: Tide Predictions, West Jamestown', 'https://tidesandcurrents.noaa.gov/noaatidepredictions.html?id=8453742'), ('NOAA: Tide Predictions, Newport', 'https://tidesandcurrents.noaa.gov/noaatidepredictions.html?id=8452660')]),
    ('parking', 'Parking',
     'Parking rules, lots and notices in Jamestown.',
     r'\bparking\b', [('Town of Jamestown: Permits (beach and overnight parking)', 'https://www.jamestownri.gov/permits'), ('Town of Jamestown: Parking Tickets', 'https://jamestownri.gov/town-departments/police/parking-tickets')]),
    ('pharmacy-and-urgent-care-hours', 'Pharmacy and Urgent Care Hours',
     'Pharmacy and urgent care hours for Jamestown.',
     r'\bpharmac(y|ies)\b|urgent care|walk-in clinic|drug ?store|flu shots?', [('Brown University Health: Urgent Care, Middletown', 'https://www.brownhealth.org/centers-services/urgent-care/middletown-ri-location')]),
    ('gas-prices', 'Gas Prices',
     'Where to check current gas prices near Jamestown.',
     r'gas prices?|gasoline|gas stations?|heating oil|\bfuel prices?', [('AAA: Rhode Island Gas Prices', 'https://gasprices.aaa.com/?state=RI')]),
    ('pets-and-dog-licenses', 'Pets and Dog Licenses',
     'Dog licenses and pet rules in Jamestown.',
     r'\bdogs?\b|\bpets?\b|\bleash\b|animal control|dog licen[sc]es?', [('Town of Jamestown: Dog License', 'https://www.jamestownri.gov/doglicense')]),
    ('library-museum-passes', 'Library Museum Passes',
     'Museum passes you can borrow from the Jamestown Philomenian Library.',
     r'museum pass(es)?', [('Jamestown Philomenian Library: Museum Passes', 'https://jplri.org/museum-passes')]),
    ('property-tax-and-town-deadlines', 'Property Tax and Town Deadlines',
     'Property tax due dates and other Jamestown town deadlines.',
     r'property tax|tax bills?|tax rate|\bassessor|revaluation|tax collector|\bdeadlines?\b|due date', [('Town of Jamestown: Tax Collector and due dates', 'https://www.jamestownri.gov/taxcollector'), ('Town of Jamestown: Tax Assessor', 'https://www.jamestownri.gov/taxassessor')]),
    ('fishing', 'Fishing',
     'Fishing around Jamestown, with Rhode Island saltwater license rules.',
     r'\bfishing\b|fisherm[ae]n|\bstripers?\b|striped bass|shellfish\w*|quahog|clamming|\blobsters?\b', [('RI DEM: Saltwater Fishing Licenses', 'https://dem.ri.gov/programs/managementservices/licenses/saltwater-fishing-licenses.php')]),
    ('public-restrooms', 'Public Restrooms',
     'Public restrooms in Jamestown.',
     r'restrooms?|\btoilets?\b|bathrooms?|comfort station', [('RI State Parks: Fort Wetherill State Park (restrooms May 1 to Oct. 31)', 'https://riparks.ri.gov/parks/fort-wetherill-state-park')]),
    ('wi-fi-and-cell-coverage', 'Wi-Fi and Cell Coverage',
     'Public Wi-Fi spots and cell coverage on the island.',
     r'wi-?fi|cell (service|coverage|towers?)|broadband|\binternet\b|hot ?spots?', [('FCC: How to use the National Broadband Map', 'https://help.bdc.fcc.gov/hc/en-us/articles/10467446103579-How-to-Use-the-FCC-s-National-Broadband-Map')]),
    ('kids-and-families', 'Kids and Families', 'Programs and events in Jamestown for children, teens and families.', '\\bkids?\\b|\\bchildren\\b|\\bchild\\b|(?<!single-)(?<!single )\\bfamil(y|ies)\\b|storytime|\\bteens?\\b|\\btweens?\\b|\\btoddlers?\\b|\\bbaby\\b|\\bsanta\\b|\\byouth\\b', [('Town of Jamestown: Parks and Recreation', 'https://www.jamestownri.gov/parksandrec'), ('Jamestown Philomenian Library', 'https://jplri.org/'), ('Jamestown Philomenian Library: Teens', 'https://jplri.org/teenspace'), ('Jamestown School Department', 'https://jamestownschools.org/')]),
    ('arts-and-music', 'Arts and Music', 'Gallery shows, live music and performances in Jamestown.', '\\bgallery\\b|\\bgalleries\\b|\\bartists?\\b|\\bexhibit\\w*|\\bmusic\\b|\\bconcerts?\\b|\\bband\\b|\\btheat(er|re)\\b|\\bkirtan\\b|\\bsongwriters?\\b|\\bperformances?\\b', [('Jamestown Island News: Island calendar', '/?go=cal'), ('Jamestown Chamber of Commerce: Events', 'https://www.jamestownrichamber.com/events/')]),
    ('outdoors', 'Outdoors', 'Trails, parks, beaches and birding on the island.', '\\btrails?\\b|\\bhik(e|es|ing)\\b|\\bbirding\\b|\\bbirds?\\b|nature preserve|beavertail|fort wetherill|\\bpreserve\\b|land trust|conservation commission|\\bsanctuary\\b', [('RI State Parks: Beavertail State Park', 'https://riparks.ri.gov/parks/beavertail-state-park'), ('RI State Parks: Fort Wetherill State Park', 'https://riparks.ri.gov/parks/fort-wetherill-state-park'), ('Visit Rhode Island: Conanicut Island Sanctuary', 'https://www.visitrhodeisland.com/listing/conanicut-island-sanctuary/8312/'), ('Town of Jamestown: Parks and Recreation', 'https://www.jamestownri.gov/parksandrec')]),
    ('getting-here', 'Getting Here', 'Getting to and around Jamestown: the bridges, the ferry, RIPTA buses, parking and bikes.', '\\bRIPTA\\b|bus (routes?|service|stops?|schedules?)|bike (rentals?|share)|\\bbicycl\\w*|\\bbikes?\\b|getting (here|there|around)', [('RIPTA: Jamestown', 'https://www.ripta.com/Jamestown'), ('RIPTA: Route 64', 'https://www.ripta.com/routes/64'), ('Jamestown Newport Ferry', 'https://cruiseri.com/jamestown-newport-ferry/hop-on-hop-off/'), ('RI Turnpike and Bridge Authority', 'https://www.ritba.org/'), ('Town of Jamestown: Permits (beach and overnight parking)', 'https://www.jamestownri.gov/permits')]),
    ('live-webcams', 'Live Webcams', 'Official live cameras near Jamestown, including the bridges and roads.', 'webcams?|live cam(era)?s?|traffic cameras?', [('RIDOT: Traffic Cameras, Newport County', 'https://www.dot.ri.gov/travel/cameras_ncounty.php'), ('RIDOT: Traffic Cameras, South County', 'https://www.dot.ri.gov/travel/cameras_scounty.php')]),
    ('community-board', 'Community Board', 'Notices from island groups: yard sales, club meetings, sales and swaps.', 'yard sales?|tag sales?|garden club|rotary|lions club|historical society|book sale|bake sale|\\bswap\\b|potluck|community supper|\\bcircle\\b', [('Jamestown Chamber of Commerce: Chamber and Community Events', 'https://www.jamestownrichamber.com/chamber-community-events'), ('Town of Jamestown: Calendar', 'https://www.jamestownri.gov/calendar'), ('Jamestown Philomenian Library', 'https://jplri.org/')]),
    ('volunteer-opportunities', 'Volunteer Opportunities', 'Ways to volunteer in Jamestown: the fire department, town boards, the library and island groups.', 'volunteer\\w*|food drive|coat drive|toy drive|\\bfriends of\\b', [('Jamestown Fire Department', 'https://www.jamestownfd.com/'), ("Town of Jamestown: Town Clerk's Office (boards and commissions)", 'https://www.jamestownri.gov/clerk'), ('Jamestown Philomenian Library', 'https://jplri.org/')]),
    ('obituaries-and-memorials', 'Obituaries and Memorials', 'Service times and memorials for Jamestown residents, from notices published by funeral homes and families.', '\\bobituar\\w*|memorial service|celebration of life|\\bfuneral\\b|calling hours|in memoriam', []),
]

# stories that are not about Jamestown, Rhode Island, or that owner rules keep off these pages
OTHER_JAMESTOWN = re.compile(r'Jamestown,? (N\.?Y\.?|New York|N\.?D\.?|North Dakota|N\.?C\.?|North Carolina|Va\.?|Virginia|Tenn\.?|Tennessee|Calif\.?|California|Ky\.?|Kentucky|Ohio|Pa\.?|Pennsylvania|Kan\.?|Kansas|Ind\.?|Indiana|Colo\.?|Colorado|Mich\.?|Michigan|Mo\.?|Missouri)\b')
ROUNDUP = re.compile(r'(Today|Tonight|This Week(end)?) on the Island\b', re.I)
JPRESS = re.compile(r'jamestown press|jamestownpress', re.I)
BANNED = re.compile(r'\barts? cent(er|re)\b', re.I)  # owner rule: never this phrase on the site
ANIMAL = re.compile(r'\b(dog|cat|seal|bird|deer|whale|turtle|animal|pet|fox|coyote|swan|goose|osprey|horse|puppy|kitten|dolphin)s?\b', re.I)
HURT = re.compile(r'\b(injur\w*|dead|death|killed|died|stranded|euthaniz\w*|carcass|hit by|struck by|wounded|rescued?)\b', re.I)


def search_text(x):
    parts = [x.get('title'), x.get('dek'), x.get('seo_title'), x.get('seo_desc')] + list(x.get('keywords') or [])
    return ' '.join(str(p or '') for p in parts)


def story_ok(x):
    if not pp.story_ok(x):
        return False
    full = pp.story_text(x) + ' ' + search_text(x)
    if OTHER_JAMESTOWN.search(full) or JPRESS.search(full) or BANNED.search(full):
        return False
    srcs = ' '.join(str(s.get('url') or '') + ' ' + str(s.get('outlet') or '') for s in (x.get('sources') or []) if isinstance(s, dict))
    if JPRESS.search(srcs):
        return False
    if ANIMAL.search(full) and HURT.search(full):
        return False
    return True


TIDES_BOX = '''<h2>Today in Jamestown</h2>
<div id="tides"><p class="none">Loading today's tides from NOAA...</p></div>
<script>
(function(){
const LAT=41.4968,LON=-71.3673,TZ='America/New_York',STATION='%(station)s';
const box=document.getElementById('tides');
const ymd=d=>d.toLocaleDateString('en-CA',{timeZone:TZ});
const hm=d=>d.toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit',timeZone:TZ});
/* sunrise and sunset from the NOAA solar position equations */
function sun(dateStr,rise){const d=new Date(dateStr+'T12:00:00Z');const J=d/864e5+2440587.5;const n=Math.round(J-2451545.0009+LON/360);
 const Js=2451545.0009-LON/360+n;const M=(357.5291+0.98560028*(Js-2451545))%%360,r=Math.PI/180;
 const C=1.9148*Math.sin(M*r)+0.02*Math.sin(2*M*r)+0.0003*Math.sin(3*M*r);const L=(M+C+180+102.9372)%%360;
 const Jt=Js+0.0053*Math.sin(M*r)-0.0069*Math.sin(2*L*r);const dec=Math.asin(Math.sin(L*r)*Math.sin(23.44*r));
 const w=Math.acos((Math.sin(-0.833*r)-Math.sin(LAT*r)*Math.sin(dec))/(Math.cos(LAT*r)*Math.cos(dec)))/r;
 return new Date(((rise?Jt-w/360:Jt+w/360)-2440587.5)*864e5)}
const today=ymd(new Date());
const sunRow='<li><b>Sunrise</b> '+hm(sun(today,true))+'</li><li><b>Sunset</b> '+hm(sun(today,false))+'</li>';
const show=t=>{box.innerHTML='<ul class="rows">'+t+sunRow+'</ul><p class="about" style="font-size:14px">Tides are NOAA predictions for the West Jamestown station. Sunrise and sunset are worked out for Jamestown with the NOAA solar equations. Times are Eastern.</p>'};
const d=today.replace(/-/g,'');
fetch('https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=predictions&application=jamestownislandnews&begin_date='+d+'&end_date='+d+'&datum=MLLW&station='+STATION+'&time_zone=lst_ldt&units=english&interval=hilo&format=json')
 .then(r=>r.json()).then(j=>{const p=(j&&j.predictions)||[];if(!p.length)throw 0;
  show(p.map(x=>{const t=new Date(x.t.replace(' ','T')+':00');return '<li><b>'+(x.type==='H'?'High tide':'Low tide')+'</b> '+t.toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit'})+' <small>'+(+x.v).toFixed(1)+' feet</small></li>'}).join(''))})
 .catch(()=>show('<li>Today\\'s tides could not be loaded here. Use the NOAA tide link below.</li>'));
})();
</script>'''


FORECAST_BOX = '''<h2>Forecast</h2>
<div id="fc"><p class="none">Loading the forecast from the National Weather Service...</p></div>
<script>
(function(){
const box=document.getElementById('fc'),E=x=>String(x==null?'':x).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
fetch('https://api.weather.gov/points/41.4968,-71.3673').then(r=>r.json()).then(j=>fetch(j.properties.forecast)).then(r=>r.json()).then(j=>{
 const p=((j&&j.properties&&j.properties.periods)||[]).slice(0,10);if(!p.length)throw 0;
 box.innerHTML='<ul class="rows">'+p.map(x=>'<li><b>'+E(x.name)+'</b> '+E(x.temperature)+'&deg;'+E(x.temperatureUnit)+' <small>'+E(x.shortForecast)+' · Wind '+E(x.windDirection)+' '+E(x.windSpeed)+'</small></li>').join('')+'</ul><p class="about" style="font-size:14px">From the National Weather Service forecast for Jamestown.</p>'})
 .catch(()=>{box.innerHTML='<p class="none">The forecast could not be loaded here. Use the National Weather Service links below.</p>'});
})();
</script>'''


def topic_page(t, sts):
    slug, title, desc, _, links = t
    canon = f'{SITE}/info/{slug}/'
    ptitle = f'{title} in Jamestown, RI | {NAME}'
    pdesc = f'{desc} {NAME} stories newest first, with official links.'
    ld = {'@context': 'https://schema.org', '@type': 'WebPage', '@id': canon, 'url': canon, 'name': ptitle, 'description': pdesc,
          'isPartOf': {'@type': 'WebSite', 'name': NAME, 'url': SITE + '/'}}
    extra = TIDES_BOX % {'station': '8453742'} if slug == 'tides-and-sunset-times' else FORECAST_BOX if slug == 'weather-forecast' else ''
    lrows = ''.join(f'<li><a href="{esc(u)}" rel="noopener">{esc(lab)}</a></li>' for lab, u in links)
    l_html = f'<h2>Official links</h2><ul class="rows">{lrows}</ul>' if lrows else ''
    srows = [f'<li><a href="{pp.story_url(x["slug"])}"><b>{esc(x["title"])}</b></a><small>{pp.long_day(x["date"])}</small>'
             + (f'<span class="d">{esc(x["dek"])}</span>' if x.get('dek') else '') + '</li>' for x in sts]
    st_html = f'<ul class="rows">{"".join(srows)}</ul>' if srows else '<p class="none">No stories yet.</p>'
    body = (f'<p class="crumbs"><a href="/">Jamestown Island News</a> · <a href="/info/">Island Info</a></p>'
            f'<h1>{esc(title)}</h1><p class="about">{esc(desc)}</p>{extra}{l_html}'
            f'<h2>Stories, newest first</h2>{st_html}'
            f'<p class="more"><a href="/info/">All Island Info</a> · <a href="/?go=cal">All Jamestown events</a></p>')
    return pp.shell(ptitle, pdesc, canon, ld, body)


def hub_page(items):
    canon = f'{SITE}/info/'
    title = f'Island Info: practical information for Jamestown, RI | {NAME}'
    desc = 'Weather, ferry and bridge status, town services, meetings, tides, passes, dining, schools, harbor and more for Jamestown, Rhode Island, each with official links and our stories.'
    rows = ''.join(f'<li><a href="/info/{t[0]}/"><b>{esc(t[1])}</b></a><small>{esc(t[2])} · {n} {"story" if n == 1 else "stories"}</small></li>'
                   for t, n in items)
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': title, 'url': canon, 'description': desc,
          'hasPart': [{'@type': 'WebPage', 'url': f'{SITE}/info/{t[0]}/', 'name': t[1]} for t, _ in items]}
    body = (f'<p class="crumbs"><a href="/">Jamestown Island News</a></p><h1>Island Info</h1>'
            f'<p class="about">{esc(desc)}</p><h2>All topics</h2><ul class="rows">{rows}</ul>'
            f'<p class="more"><a href="/?go=cal">All Jamestown events</a> · <a href="/places/">Places in Jamestown</a></p>')
    return pp.shell(title, desc, canon, ld, body)


def add_to_sitemap(changed, today):
    p = os.path.join(ROOT, 'sitemap.xml')
    if not os.path.exists(p):
        return
    s = open(p, encoding='utf-8').read()
    old = dict(re.findall(r'<url><loc>(' + re.escape(SITE) + r'/info/[^<]*)</loc><lastmod>([^<]+)</lastmod>', s))
    s = re.sub(r'<url><loc>' + re.escape(SITE) + r'/info/[^<]*</loc>.*?</url>\n?', '', s)
    rows = []
    for url in changed:
        lm = today if changed[url] or url not in old else old[url]
        rows.append(f'<url><loc>{url}</loc><lastmod>{lm}</lastmod><changefreq>daily</changefreq><priority>{"0.8" if url.endswith("/info/") else "0.6"}</priority></url>')
    s = s.replace('</urlset>', '\n'.join(rows) + '\n</urlset>') if '</urlset>' in s else s
    open(p, 'w', encoding='utf-8').write(s)


def main():
    today = datetime.now(TZ).date().isoformat()
    S = [x for x in sorted(pp.stories(), key=lambda x: x['date'], reverse=True) if story_ok(x)]
    keep, items, latest = {}, [], {}
    head_dates = {}
    yesterday = (datetime.now(TZ).date() - timedelta(days=1)).isoformat()
    for t in TOPICS:
        rx = re.compile(t[3], re.I)
        # daily roundups ("Today on the Island: ...") list many places; they count only when the topic is in the headline
        sts = [x for x in S if rx.search(x['title'] if ROUNDUP.match(x['title']) else search_text(x))]
        keep[f'{SITE}/info/{t[0]}/'] = pp.write_if_changed(f'info/{t[0]}/index.html', topic_page(t, sts))
        items.append((t, len(sts)))
        # "new" uses headlines only: a topic's name has to be in a story's headline, not just its keywords
        head_dates[t[0]] = [x['date'] for x in S if rx.search(x['title'])]
    # "new" tiers for islandinfo.js: red = a headline match today (at most MAX_RED topics, the busiest ones);
    # "Updated" = a headline match yesterday, or a red-eligible topic beyond the cap. Anything older clears.
    MAX_RED = 5
    today = datetime.now(TZ).date().isoformat()
    cands = [k for k, h in head_dates.items() if today in h]
    reds = set(sorted(cands, key=lambda k: -head_dates[k].count(today))[:MAX_RED])
    for k, h in head_dates.items():
        if k in reds:
            latest[k] = today
        elif today in h or yesterday in h:
            latest[k] = yesterday
        else:
            latest[k] = ''
    pp.write_if_changed('data/info-latest.json', json.dumps(latest, indent=0, sort_keys=True) + '\n')
    # Shops and Restaurants Hours became Dining Guide and Shop Local: keep the old address working
    pp.write_if_changed('info/shops-and-restaurants-hours/index.html',
                        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Dining Guide | {esc(NAME)}</title>'
                        f'<link rel="canonical" href="{SITE}/info/dining-guide/"><meta name="robots" content="noindex">'
                        f'<meta http-equiv="refresh" content="0; url=/info/dining-guide/"></head><body>'
                        f'<p><a href="/info/dining-guide/">Dining Guide</a> · <a href="/info/shop-local/">Shop Local</a></p></body></html>\n')
    hub = f'{SITE}/info/'
    keep = {hub: pp.write_if_changed('info/index.html', hub_page(items)), **keep}
    add_to_sitemap(keep, today)
    print(f'{len(TOPICS)} Island Info pages, {sum(keep.values())} changed')


if __name__ == '__main__':
    main()
