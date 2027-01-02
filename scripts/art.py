"""Shared SVG styling and static illustrations. Run python scripts/art.py at repo root."""
from pathlib import Path
from xml.etree import ElementTree as ET
from html import escape
import re

STYLE = """
svg{--paper:#f6f3e9;--ink:#20241f;--gold:#745829;--line:#cdcbbb;--peak:#55391a;--mid:#505641}
@media(prefers-color-scheme:dark){
 svg{--paper:#20241f;--ink:#f6f3e9;--gold:#c2a878;--line:#41483a;--peak:#fff0c8;--mid:#c4c7af}
}
text{font-family:system-ui,sans-serif;fill:var(--ink);font-variant-numeric:tabular-nums}
.mono{font-family:Consolas,monospace;fill:var(--gold)}
.mid{fill:var(--mid)}
svg:target *{animation:none!important}
@keyframes arrive{from{opacity:0;transform:translate(-10px,5px)}}
@keyframes pulse{0%,100%{opacity:0}40%,60%{opacity:1}}
@keyframes grow{from{transform:scaleX(0)}}
.flash{opacity:0}
@media(prefers-reduced-motion:no-preference){
 .in,.bar,.flash{transform-box:fill-box;transform-origin:center;animation:arrive .52s ease-out var(--t) both}
 .bar{transform-origin:left center;animation-name:grow}
 .flash{animation-name:pulse}
}
"""


def svg(title, height, content, width=640):
    result = f"""<svg id="still" xmlns="http://www.w3.org/2000/svg" width="960" height="{round(height*960/width)}" viewBox="0 0 {width} {height}" role="img">
<title>{escape(title)}</title><style>{STYLE}</style>
<rect width="{width}" height="{height}" rx="12" fill="var(--paper)"/>
{content}
</svg>
"""
    ET.fromstring(result)
    return result


def label(x, y, value, size=20, cls='', anchor='start', weight=450):
    return (f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}" '
            f'font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>')


def cue(t, content, cls='in'):
    return f'<g class="{cls}" style="--t:{round(t*1000)}ms">{content}</g>'


def path(d, color='line', w=2):
    return f'<path d="{d}" stroke="var(--{color})" stroke-width="{w}" fill="none" stroke-linejoin="round"/>'


def save(name, title, height, content):
    Path(name + '.svg').write_text(svg(title, height, content), encoding='utf8')


def opening():
    # Keep V3 as the source of both the hood and the exact pixel lettering.
    root = ET.parse('aislord-v3.svg').getroot()
    hood = ''.join('<path ' + ' '.join(f'{k}="{v}"' for k,v in p.attrib.items()) + '/>'
                   for p in root.find('{*}g'))
    pixels = re.findall('M[^M]+', root.find('{*}path').get('d'))
    scene = """<defs>
<radialGradient id="sky" cx="20%" cy="47%" r="75%">
<stop stop-color="#626448"/><stop offset=".35" stop-color="#31382b"/><stop offset="1" stop-color="#141914"/>
</radialGradient>
<linearGradient id="sun" x2="0" y2="1"><stop stop-color="#e9d1a1"/><stop offset="1" stop-color="#856a42"/></linearGradient>
<pattern id="dust" width="17" height="17" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".8" fill="#c2a878" opacity=".23"/></pattern>
<mask id="tiles" maskUnits="userSpaceOnUse" x="0" y="0" width="200" height="200">"""
    for i in range(12):
        d = ''.join(f'M{x*10} {y*10}h10.5v10.5h-10.5z' for y in range(20)
                    for x in range(20) if (x//3+(x*17+y*13)%6)==i)
        scene += cue(.075*i, f'<path fill="white" d="{d}"/>')
    scene += """</mask></defs>
<rect width="640" height="222" fill="url(#sky)" rx="12"/>
<rect width="640" height="222" fill="url(#dust)"/>
<circle cx="120" cy="108" r="75" fill="url(#sun)"/>"""
    for i in range(15):
        scene += f'<ellipse cx="{120-i*2}" cy="108" rx="{81+i*6}" ry="{81+i*4}" fill="none" stroke="#c2a878" stroke-width=".7" opacity="{.55-i*.035:.2f}"/>'
    scene += f'<g transform="translate(19 13) scale(1.1)" mask="url(#tiles)" stroke-linejoin="bevel">{hood}</g>'
    scene += '<g transform="translate(36 20) scale(.75)" fill="#c2a878">'
    for i in range(14):
        d = ''.join(p for j,p in enumerate(pixels)
                    if (int(p[1:].split()[0])-250)//78 + j%8 == i)
        scene += cue(.55+.085*i, f'<path d="{d}"/>')
    scene += '</g><g style="--ink:#f6f3e9;--gold:#d9c092">'
    scene += cue(1.65,label(222,158,'The Systems Architect',26,'','start',550))
    scene += cue(1.95,label(223,191,'Aissam Ougunir',18,'mono'))+'</g>'
    save('aislord-v4','AISLORD — The Systems Architect · Aissam Ougunir',222,scene)


def flow():
    # One review fans out to three workers and rejoins at the model.
    s = ''
    for dy in [-46,0,46]:
        s += path(f'M84 90H126l46 {dy}H290l46 {-dy}H556')
    for i in range(24):
        x = 92+i*19
        spread = max(0,min(46,x-126,336-x))
        for y in {87-spread,87,87+spread}:
            s += cue(.45+i*.135,f'<rect x="{x}" y="{y}" width="7" height="7" fill="var(--gold)"/>','flash')
    for x,y,t in [(76,90,0),(228,44,.85),(228,90,1),(228,136,1.15),(394,90,2),(556,90,3)]:
        block = '<g fill="var(--paper)" stroke="var(--gold)" stroke-width="1.6" stroke-linejoin="round">'
        for z in [0,-7,-14] if x==394 else [0]:
            block += f'<path transform="translate(0 {z})" d="M-34 -4L0 -21 34 -4V6L0 23 -34 6ZM-34 -4L0 13 34 -4M0 13V23"/>'
        block += '</g>'
        if x==76:
            block += path('M-16 -5l12 -6m-6 9 12 -6m-6 9 12 -6','gold')
        elif x==556:
            block += path('M-12 -4l7 4 16 -8','gold',3)
        else:
            block += f'<path fill="var(--gold)" transform="translate(0 {-14 if x==394 else 0})" d="M-13 -4L0 -11 13 -4 0 3Z"/>'
        s += f'<g transform="translate({x} {y})">'+cue(t,block)+'</g>'
    for x,name in zip([76,228,394,556],['Reviews','Workers','AI model','Report']):
        s += label(x,195,name,21,'','middle',600)
    save('architecture','Review processing concept with parallel workers and sentiment inference',219,s)


def stack():
    s = ''
    for i,(title,items) in enumerate([
            ('Mobile','Flutter · Dart · Flame'),('Web','React · JavaScript'),
            ('Analysis','Python · SQL · Pandas'),('Pipelines','Kafka · Spark · MinIO · Docker')]):
        y=36+49*i
        s += label(53,y,title,21,'mono')+cue(.35+i*.55,label(190,y,items,22))
        s += cue(i*.55,f'<path fill="var(--gold)" d="M24 {y-15}h13v13H24z"/>')
        if i<3:
            s += path(f'M30 {y+3}v25')
    save('technologies','Mobile, web, analysis and pipeline tools',208,s)


def projects():
    s = path('M40 38V203')
    rows = [('Dec 2023','pix_game','Flame movement'),
            ('Jun 2026','bi_pr','SQL windows'),
            ('Jul 2026','SentimentCommerce','React storefront'),
            ('Jul 2026','Couchbase','N1QL dashboard')]
    for i,(date,name,topic) in enumerate(rows):
        y=44+54*i
        s += cue(.4+i*.5,f'<path fill="var(--gold)" d="M40 {y-17}l10 10-10 10-10-10z"/>'
                 +label(65,y,date,20,'mono')+label(188,y,name,21,'','start',650)
                 +label(610,y,topic,20,'mid','end'))
    save('timeline','First public commits by project',237,s)
    cards = [
        ('sentiment','SentimentCommerce','I built the React storefront and API request',
         'flow for our team’s demo. It uses sample data.',
         'M0 6h54v39H0zM0 16h54M10 34l10-8 10 6 13-10'),
        ('couchbase','Couchbase dashboard','I co-developed a Streamlit dashboard for',
         'exploring four N1QL queries with Pandas.',
         'M0 10a26 9 0 1 0 52 0a26 9 0 1 0-52 0v32a26 9 0 0 0 52 0V10M0 26a26 9 0 0 0 52 0'),
        ('sql','SQL window functions','I used order data to explain rankings and',
         'moving averages with annotated queries.',
         'M0 4h52v44H0zM0 18h52M0 33h52M17 4v44M34 4v44')]
    for slug,name,a,b,icon in cards:
        body = f'<g transform="translate(23 38)">'+path(icon,'gold',2.4)+'</g>'
        body += label(100,39,name,25,'','start',650)+label(100,74,a,21,'mid')+label(100,102,b,21,'mid')
        save(slug,name+' — '+a+' '+b,128,body+path('M586 43l20-20m-19 0h19v19','gold',2.5))


if __name__ == '__main__':
    opening()
    flow()
    stack()
    projects()
    close = label(26,43,'~/aislord $',22,'mono')+cue(.5,label(197,43,'exit',22,'mono'))
    for i in range(3):
        close += cue(1+i*.72,'<rect x="262" y="24" width="11" height="23" fill="var(--gold)"/>','flash')
    save('terminal','End of session',68,close+cue(2.8,label(610,43,'Session closed',21,'mid','end')))
