#!/usr/bin/env python3
"""Render Kushagra Bharti's animated PB&J profile in two colorways.
GitHub activity is only used to select a mood, never to score the person.
No third-party services, scripts, or remote assets in the SVG.
"""
import argparse, datetime as dt, html, json, math, os, random, re, statistics, sys
from pathlib import Path
from urllib.request import Request, urlopen
from pbj import defs as pet_defs, draw as pet_draw

HERE=Path(__file__).parent
WIDTH,HEIGHT=1000,320
PALETTES={
  'dark':dict(bg='#121719',ink='#f2ebe1',sub='#d1d6ce',soft='#9cb3b0',deep='#111a1c',rose='#a85c4e',coral='#d88973',mint='#7ab7ac',teal='#164e53',fog='#bcc6c3',line='#d5dfd8',shadow='#080b0c',paper='#f3e9d7'),
  'light':dict(bg='#e5e2da',ink='#202625',sub='#3a4a48',soft='#54615d',deep='#e9e6dd',rose='#c9917c',coral='#b75c48',mint='#6f9d8a',teal='#397b78',fog='#7e9390',line='#fffff5',shadow='#394848',paper='#eee9db'),
}
MOODS={
  'resting':('Dreaming in the margins.','a little nap'),
  'curious':('What if?','curious'),
  'working':('One hello world at a time.','making things'),
  'celebrating':('A little more jam today.','celebrating'),
}
def get_days_api(user):
    """Use the repository token to query the contribution calendar from GitHub."""
    token=os.getenv('GITHUB_TOKEN')
    if not token: raise RuntimeError('A GitHub Actions token is required for live data')
    q='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    req=Request('https://api.github.com/graphql',data=json.dumps({'query':q,'variables':{'login':user}}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'pbj-profile'})
    with urlopen(req,timeout=30) as resp: v=json.load(resp)
    if v.get('errors'): raise RuntimeError('GitHub contribution query returned errors')
    days=v['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    return {d['date']: d['contributionCount'] for w in days for d in w['contributionDays']}

def get_days(user):
    try:
        return get_days_api(user)
    except Exception:
        # The public contribution graph is a fallback if the runner token lacks
        # GraphQL access. Do not expose headers or credentials.
        if not re.fullmatch(r"[A-Za-z0-9-]{1,39}",user):
            raise ValueError("Invalid GitHub login")
        req=Request("https://github.com/users/"+user+"/contributions",
                    headers={"User-Agent":"pbj-profile"})
        with urlopen(req,timeout=30) as resp: page=resp.read().decode()
        cells={i:d for d,i in re.findall(r'data-date="(\d{4}-\d\d-\d\d)" id="(contribution-day-component-[\d-]+)"',page)}
        days={}
        for key,label in re.findall(r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>',page):
            if key in cells:
                match=re.match(r"\s*(\d[\d,]*)",label)
                days[cells[key]]=int(match.group(1).replace(",","")) if match else 0
        return days

def mood_for(days, today=None):
    today=today or dt.datetime.now(dt.timezone.utc).date()
    parsed={dt.date.fromisoformat(k):v for k,v in days.items() if isinstance(v,int) and v>=0}
    if len(parsed)<300: raise ValueError('Incomplete contribution calendar')
    latest=max(d for d in parsed if d<=today)
    if (today-latest).days>1: raise ValueError('Stale contribution calendar')
    current=parsed[latest]
    active=sorted(v for d,v in parsed.items() if d<latest and v>0)
    recent=sum(parsed.get(latest-dt.timedelta(days=i),0) for i in range(7))
    if all(not parsed.get(latest-dt.timedelta(days=i),0) for i in range(3)): mood='resting'
    elif current>=max(5, active[math.ceil(.90*len(active))-1] if active else 5): mood='celebrating'
    elif current>=max(2,statistics.median(active) if active else 2): mood='working'
    else: mood='curious'
    return {'mood':mood,'today':current,'week':recent}

def g(name, stops, **kwargs):
    a=' '.join(f'{k}="{v}"' for k,v in kwargs.items())
    return f'<linearGradient id="{name}" {a}>'+''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{alpha}"/>' for o,c,alpha in stops)+'</linearGradient>'
def radial(name,color,opacity=1):
    return f'<radialGradient id="{name}"><stop stop-color="{color}" stop-opacity="{opacity}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'

def abstract(p,theme):
    rng=random.Random(229)
    # Original gestural drawing: smoky fields, cut-paper planes, fine graphite, and fluid white filaments.
    # The palette and organic/mechanical tension are inspired by Kush's profile banner.
    art=[]
    art.append(f'<ellipse cx="132" cy="39" rx="416" ry="233" fill="url(#roseGlow)" opacity=".85"/><ellipse cx="870" cy="294" rx="390" ry="231" fill="url(#tealGlow)"/><ellipse cx="872" cy="34" rx="333" ry="190" fill="url(#fogGlow)" opacity=".74"/>')
    art.append(f'<path d="M-25 92 C92 -20 242 91 329 37 C445 -36 497 45 567 104 S708 133 780 55 S947 -21 1035 85 L1035 -20 L-25 -20Z" fill="url(#topInk)" opacity=".8"/>')
    art.append(f'<path d="M513 320 C517 238 580 242 593 180 C611 119 554 89 643 42 C742 -10 870 43 1026 -17 L1040 340Z" fill="url(#rightInk)" opacity=".72"/>')
    # Jagged carved fragments on edges, not a repeating decoration.
    for path,fill,stroke in [
        ('M-16 157 L32 72 83 55 61 117 107 163 65 238 14 274 -12 226Z',p['shadow'],p['coral']),
        ('M0 239 L62 202 101 230 79 315 11 331Z',p['rose'],p['fog']),
        ('M902 40 L949 0 1007 0 1002 83 959 119 927 90Z',p['shadow'],p['fog']),
        ('M924 218 L970 177 1040 210 1000 330 944 330 959 274Z',p['teal'],p['mint']),
        ('M555 17 L581 -17 719 -14 697 52 639 73 592 42Z',p['shadow'],p['fog']),
        ('M563 245 L609 218 640 280 618 330 554 330Z',p['deep'],p['fog']),
        ('M852 246 L897 211 907 275 875 330 822 315Z',p['shadow'],p['mint'])]:
        art.append(f'<path d="{path}" fill="{fill}" stroke="{stroke}" stroke-width="1.1" opacity=".58"/>')
    # Rendered contours and nested folds around the illustration.
    for i in range(23):
        y=i*3.7
        art.append(f'<path d="M{546+i*.9:.1f} {20+y:.1f} C{678+i*2:.1f} {-34+y:.1f} {752-i*1.8:.1f} {98+y:.1f} 900 {66+y:.1f} S1040 {50+y:.1f} 1031 {9+y:.1f}" stroke="{p["fog"]}" opacity="{.15+i*.006:.3f}" stroke-width="{.7+(i%5)*.33:.2f}" fill="none" stroke-linecap="round"/>')
    for i in range(9):
        j=i*6.8
        art.append(f'<path d="M{525+j:.1f} 330 C{550+j:.1f} 256 {644+j:.1f} 292 {662+j:.1f} 233 S{604+j:.1f} 118 {676+j:.1f} 103 C{766+j:.1f} 89 {835+j:.1f} 159 {796+j:.1f} 193 S{741+j:.1f} 262 {860+j:.1f} 283" fill="none" stroke="{p["line"]}" stroke-opacity="{.22-i*.014:.3f}" stroke-width="{1.6 if i%3==0 else .65}"/>')
    # Sculptural tubes drawn with dark rims, a second core and a narrow specular streak.
    curves=[
      'M-5 101 C68 39 130 124 108 180 S17 207 18 272',
      'M526 281 C594 304 609 207 570 166 S525 84 617 57',
      'M615 89 C681 29 746 74 731 115 S687 195 768 237 S964 183 967 262',
      'M807 63 C898 108 954 131 946 167 S868 184 897 236',
      'M730 320 C818 268 785 213 837 188 S949 224 1021 257',
      'M974 -14 C910 27 859 0 834 39 S887 66 902 50',
    ]
    for n,d in enumerate(curves):
        w=[9,12,16,11,13,7][n]
        art.append(f'<path d="{d}" fill="none" stroke="{p["shadow"]}" stroke-width="{w+4}" stroke-linecap="round" opacity=".60"/><path d="{d}" fill="none" stroke="url(#tube)" stroke-width="{w}" stroke-linecap="round" opacity=".72"/><path d="{d}" fill="none" stroke="{p["line"]}" stroke-width="1.4" stroke-linecap="round" opacity=".45"/>')
    # Thin hand-drawn graph-like marks, every one deterministic.
    for i in range(88):
        x=rng.choice([rng.uniform(-12,130),rng.uniform(540,1015)])
        y=rng.uniform(-20,340); dx=rng.uniform(-40,54);dy=rng.uniform(-32,32)
        color=rng.choice([p['fog'],p['mint'],p['shadow'],p['coral'],p['line']])
        art.append(f'<path d="M{x:.1f} {y:.1f} Q{x+dx*.1:.1f} {y+dy*1.6:.1f} {x+dx:.1f} {y+dy:.1f}" fill="none" stroke="{color}" stroke-width="{rng.uniform(.36,1.3):.2f}" opacity="{rng.uniform(.12,.46):.2f}" stroke-linecap="round"/>')
    # Intermittent tiny pigment chips.
    for x,y in [(578,53),(938,86),(983,291),(867,278),(50,258),(610,292),(848,32),(13,103)]:
        for i in range(10):
            xx=x+rng.uniform(-12,12); yy=y+rng.uniform(-11,11)
            art.append(f'<path d="M{xx:.1f} {yy:.1f} l{rng.uniform(1,4):.1f} {-rng.uniform(2,7):.1f}" stroke="{rng.choice([p["coral"],p["mint"],p["line"],"#dccb72"])}" opacity=".8" stroke-width="{rng.uniform(.8,2):.1f}" stroke-linecap="round"/>')
    # Motion: just one slow gesture flowing through the painting, not a screensaver.
    art.append(f'<path class="trace" d="M534 108 C640 12 756 110 809 67 S944 30 1018 63" fill="none" stroke="{p["line"]}" opacity=".44" stroke-width="2" stroke-linecap="round" stroke-dasharray="28 800"/>')
    return ''.join(art)

def render(theme,data,use_reference=False):
    p=PALETTES[theme];mood=data['mood'];line,label=MOODS[mood]
    name=json.loads((HERE/'wordmark.json').read_text())
    description=html.escape(f"Kushagra Bharti. {label}. PB and J, a documentary-inspired companion. {data['today']} contributions today, {data['week']} in the last seven days.")
    # The center-left gets a calm field; the art remains visible and never compromises legibility.
    is_rest=mood=='resting'
    speed='3.2s' if mood=='celebrating' else '5.6s'
    drift='@keyframes drift{0%,100%{transform:translateY(0)}40%{transform:translateY(-12px)}60%{transform:translateY(-3px)}}' if mood=='celebrating' else '@keyframes drift{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}'
    if is_rest: drift='@keyframes drift{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.5px)}}'
    extra = '<g class="dream" fill="'+p['ink']+'"><text x="116" y="-90" font-size="18" opacity=".65">z</text><text x="134" y="-108" font-size="23" opacity=".8">z</text></g>' if is_rest else ('<g class="dream" fill="#d6a052"><path d="M-122 -85 l4 10 10 4 -10 4 -4 10 -4 -10 -10 -4 10 -4Z"/><path d="M128 -72 l3 7 7 3 -7 3 -3 7 -3 -7 -7 -3 7 -3Z"/></g>' if mood=='celebrating' else '')
    # Checkered deli paper ties the character to the documentary.
    wrapper='''<g transform="translate(1 34) rotate(-8)"><path d="M-105 23 L-89 77 33 94 111 57 108 14 34 37Z" fill="#f0e2d1" stroke="#ad8e78" stroke-width="1.5"/><path d="M-105 23 L-89 77 33 94 111 57 108 14 34 37Z" fill="url(#checkers)" opacity=".7"/><path d="M-89 77 L-16 65 33 94 M33 94 L34 37 108 14" fill="none" stroke="#93665c" stroke-width="1.4" opacity=".65"/></g>'''
    # Wrapper sits behind the sandwich, slightly offset and visible around the feet.
    grad_defs=(g('topInk',[(0,p['rose'],.1),(.47,p['shadow'],.95),(1,p['fog'],.24)],x1='0',y1='0',x2='1',y2='.6')+
       g('rightInk',[(0,p['deep'],0),(.5,p['shadow'],.65),(1,p['teal'],.3)],x1='0',x2='1',y1='0',y2='1')+
       g('tube',[(0,p['shadow'],1),(.45,p['fog'],.9),(.58,p['line'],.96),(1,p['teal'],.95)],x1='0',x2='.9',y1='0',y2='1')+
       g('veil',[(0,p['bg'],.27),(.14,p['bg'],.94),(.68,p['bg'],.94),(1,p['bg'],0)],x1='0',x2='1',y1='0',y2='0')+
       radial('roseGlow',p['rose'],.9)+radial('tealGlow',p['teal'],.98)+radial('fogGlow',p['fog'],.67)+radial('petHalo',p['coral'],.26))
    art=abstract(p,theme)
    if use_reference:
        ref=(HERE/'reference.b64').read_text().strip()
        opacity='.93' if theme=='dark' else '.75'
        art=f'<image href="data:image/jpeg;base64,{ref}" x="0" y="0" width="1000" height="320" opacity="{opacity}" preserveAspectRatio="xMidYMid slice"/><rect x="0" y="0" width="1000" height="320" fill="{p["bg"]}" opacity=".13"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="{description}">
<title>Kushagra Bharti — PB&amp;J</title>
<desc>{description}</desc>
<defs>
<clipPath id="frame"><rect width="{WIDTH}" height="{HEIGHT}" rx="16"/></clipPath>
{grad_defs}{pet_defs()}
<pattern id="checkers" width="22" height="22" patternUnits="userSpaceOnUse"><rect width="11" height="11" fill="#b45053"/><rect x="11" y="11" width="11" height="11" fill="#b45053"/></pattern>
<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".54" numOctaves="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter>
</defs>
<style>
:root{{font-family:system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}}
.caption{{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:11px;letter-spacing:2.4px}}
.trace{{animation:trace 13s linear infinite}}
.pet{{animation:drift {speed} ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
.blink{{animation:blink 8s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
.dream{{animation:dream 4.2s ease-in-out infinite}}
{drift}
@keyframes blink{{0%,44%,49%,100%{{transform:scaleY(1)}}46.5%{{transform:scaleY(.10)}}}}
@keyframes trace{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:-828}}}}
@keyframes dream{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}
@media(prefers-reduced-motion:reduce){{.trace,.pet,.blink,.dream{{animation:none!important}}}}
</style>
<g clip-path="url(#frame)">
<rect width="1000" height="320" fill="{p['bg']}"/>
{art}
<rect width="610" height="320" fill="url(#veil)"/>
<rect width="1000" height="320" filter="url(#grain)" opacity=".075" style="mix-blend-mode:multiply"/>
<ellipse cx="778" cy="161" rx="230" ry="158" fill="url(#petHalo)"/>
<path d="M50 39 h45" stroke="{p['coral']}" stroke-width="1.8"/><text x="106" y="43" class="caption" fill="{p['sub']}">ENGINEERING / RESEARCH / FILM</text>
<g fill="{p['ink']}"><path d="{name['first']['path']}" transform="translate(51 130)"/><path d="{name['last']['path']}" transform="translate(51 201)"/></g>
<text x="54" y="242" fill="{p['ink']}" font-size="16.5" font-weight="500">One “Hello World” at a time.</text>
<path d="M54 264 H430" stroke="{p['soft']}" stroke-opacity=".37" stroke-width=".8"/>
<text x="54" y="287" font-size="11.5" letter-spacing=".75" fill="{p['sub']}">AI agents  ·  RL environments  ·  quantitative systems</text>
<g transform="translate(775 151) scale(.82)">
  <ellipse cx="5" cy="123" rx="118" ry="14" fill="{p['shadow']}" opacity=".32"/>
  <g class="pet">{wrapper}{pet_draw(mood)}{extra}</g>
</g>
<g transform="translate(775 274)" text-anchor="middle">
<rect x="-122" y="-15" width="244" height="43" rx="7" fill="{p['bg']}" fill-opacity=".90" stroke="{p['soft']}" stroke-opacity=".35"/>
<text y="0" font-size="13.5" font-weight="600" fill="{p['ink']}">{html.escape(line)}</text>
<text y="17" fill="{p['sub']}" style="font-family:ui-monospace,monospace;font-size:10px;letter-spacing:1.6px">PB&amp;J / {html.escape(label.upper())}</text>
</g>
</g>
<rect x=".65" y=".65" width="998.7" height="318.7" rx="15.35" stroke="{p['soft']}" stroke-width="1.3" fill="none" opacity=".43"/>
</svg>'''

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--user',default='KushagraBharti')
    p.add_argument('--fixture',type=Path)
    p.add_argument('--mood',choices=MOODS)
    p.add_argument('--reference',action='store_true')
    p.add_argument('--out',type=Path,default=Path('.'))
    a=p.parse_args()
    data=mood_for(json.loads(a.fixture.read_text()) if a.fixture else get_days(a.user))
    if a.mood:data['mood']=a.mood
    a.out.mkdir(parents=True,exist_ok=True)
    for theme in PALETTES:
        path=a.out/f'pbj-{theme}.svg'
        out=render(theme,data,a.reference)
        path.write_text(out,encoding='utf8')
    print(f"PB&J: {data['mood']}, both themes rendered.")
if __name__=='__main__': main()
