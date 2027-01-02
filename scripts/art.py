"""Shared SVG styling and static illustrations. Run python scripts/art.py at repo root."""
from pathlib import Path
from xml.etree import ElementTree as ET
from html import escape
import json

STYLE = """
svg{--empty:#e6e7e1;--low:#96a478;--medium:#9a6d2d;--ink:#20241f;--gold:#745829;--line:#b3b29f;--peak:#55391a;--mid:#505641}
@media(prefers-color-scheme:dark){
 svg{--empty:#30362f;--low:#828d62;--medium:#c2a878;--ink:#f6f3e9;--gold:#c2a878;--line:#464c41;--peak:#fff0c8;--mid:#c4c7af}
}
text{font-family:system-ui,sans-serif;fill:var(--ink);font-variant-numeric:tabular-nums}
.mono{font-family:Consolas,monospace;fill:var(--gold)}
.mid{fill:var(--mid)}
.kafka path{fill:#231f20}
@media(prefers-color-scheme:dark){
 .kafka path{fill:#fff}
 .pandas path[fill="#130754"]{fill:#fff}
}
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
    # Keep the original V3 hood paths intact.
    root = ET.parse('aislord-v3.svg').getroot()
    hood = ''.join('<path ' + ' '.join(f'{k}="{v}"' for k,v in p.attrib.items()) + '/>'
                   for p in root.find('{*}g'))
    scene = """<defs>
<linearGradient id="sun" x2="0" y2="1"><stop stop-color="#e9d1a1"/><stop offset="1" stop-color="#856a42"/></linearGradient>
<mask id="tiles" maskUnits="userSpaceOnUse" x="0" y="0" width="200" height="200">"""
    for i in range(12):
        d = ''.join(f'M{x*10} {y*10}h11.5v11.5h-11.5z' for y in range(20)
                    for x in range(20) if (x//3+(x*17+y*13)%6)==i)
        scene += cue(.075*i, f'<path fill="white" d="{d}"/>')
    scene += """</mask></defs>
<circle cx="114" cy="110" r="78" fill="url(#sun)"/>"""
    for i in range(6):
        scene += f'<circle cx="114" cy="110" r="{84+5*i}" fill="none" stroke="#c2a878" opacity="{.75-i*.1:.2f}"/>'
    scene += f'<g transform="translate(8 9) scale(1.12)" mask="url(#tiles)" stroke-linejoin="bevel">{hood}</g>'
    # Seven rows per glyph, with five pixels encoded in each row.
    glyphs = {
        'A': [14,17,17,31,17,17,17], 'I': [31,4,4,4,4,4,31],
        'S': [15,16,16,14,1,1,30], 'M': [17,27,21,21,17,17,17],
        'O': [14,17,17,17,17,17,14], 'U': [17,17,17,17,17,17,14],
        'G': [15,16,16,23,17,17,15], 'N': [17,25,25,21,19,19,17],
        'R': [30,17,17,30,20,18,17],
    }
    for row,word in enumerate(['AISSAM','OUGUNIR']):
        groups = [''] * 13
        for n,char in enumerate(word):
            for y,bits in enumerate(glyphs[char]):
                for x in range(5):
                    if bits & (16 >> x):
                        phase = n + (x*3+y*5+n)%7
                        groups[phase] += f'M{60*n+10*x} {10*y}h8.6v8.6h-8.6z'
        color = 'var(--ink)' if row==0 else 'var(--gold)'
        scene += f'<g transform="translate(243 {26+76*row}) scale(.91)" fill="{color}">'
        for i,d in enumerate(groups):
            if d:
                scene += cue(.48+.43*row+.08*i, f'<path d="{d}"/>')
        scene += '</g>'
    scene += cue(1.95,label(242,207,'The Systems Architect',26,'mono'))
    save('aislord-v4','AISSAM OUGUNIR — The Systems Architect',228,scene)


def flow():
    # One review fans out to three workers and rejoins at the model.
    s = path("M110 90H126M336 90H360M428 90H522")
    for dy in [-46,0,46]:
        s += path(f'M126 90l46 {dy}H194M262 {90+dy}H290l46 {-dy}')
    for i in range(24):
        x = 92+i*19
        spread = max(0,min(46,x-126,336-x))
        for y in {87-spread,87,87+spread}:
            s += cue(.45+i*.135,f'<rect x="{x}" y="{y}" width="7" height="7" fill="var(--gold)"/>','flash')
    for x,y,t in [(76,90,0),(228,44,.85),(228,90,1),(228,136,1.15),(394,90,2),(556,90,3)]:
        block = '<g fill="none" stroke="var(--gold)" stroke-width="1.6" stroke-linejoin="round">'
        for z in [0,-7,-14] if x==394 else [0]:
            edge = 'M-34 -4L0 -21 34 -4V6L0 23 -34 6ZM-34 -4L0 13 34 -4M0 13V23'
            if x==394 and z != -14:
                edge = 'M-34 -1V6L0 23 34 6V-1M0 16V23'
            block += f'<path transform="translate(0 {z})" d="{edge}"/>' 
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
    # Source links and licenses are kept alongside the offline artwork.
    logos = json.loads(Path(__file__).with_name('logos.json').read_text(encoding='utf8'))
    s = ''
    for i,(name,mark) in enumerate(logos.items()):
        row,col = divmod(i,4)
        x,y = 80+160*col, 10+110*row
        icon = mark.replace('<svg ', f'<svg x="{x-27}" y="{y}" width="54" height="54" ', 1)
        item = f'<g class="{name.lower()}">{icon}</g>'+label(x,y+83,name,23,'','middle',550)
        s += cue(.16*i,item)
    save('technologies',', '.join(logos),330,s)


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
