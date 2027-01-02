"""Shared SVG styling and static illustrations. Run python scripts/art.py at repo root."""
from pathlib import Path
from xml.etree import ElementTree as ET
from html import escape
import textwrap
import json
from identity import DISPLAY_NAME, portrait, wordmark

STYLE = """
svg{--empty:#e6e7e1;--low:#96a478;--medium:#9a6d2d;--ink:#20241f;--gold:#745829;--line:#b3b29f;--peak:#55391a;--mid:#505641}
@media(prefers-color-scheme:dark){
 svg{--empty:#30362f;--low:#828d62;--medium:#c2a878;--ink:#f6f3e9;--gold:#c2a878;--line:#464c41;--peak:#fff0c8;--mid:#c4c7af}
}
text{font-family:system-ui,sans-serif;fill:var(--ink);font-variant-numeric:tabular-nums}
.mono{font-family:Consolas,"Liberation Mono",monospace;fill:var(--gold)}
.mid{fill:var(--mid)}
.kafka path{fill:#231f20}
@media(prefers-color-scheme:dark){
 .kafka path{fill:#fff}
 .pandas path[fill="#130754"]{fill:#fff}
}
.pieces,.flash{display:none}
.cell{fill:var(--gold)}
svg:target *{animation:none!important}
svg:target .pieces,svg:target .flash{display:none}
@keyframes settle{
 0%{opacity:.34;transform:translate(var(--x),var(--y)) scale(.75)}
 64%{opacity:1}
 100%{opacity:1;transform:translate(0,0)}
}
@keyframes assemble{
 0%{opacity:0;transform:translate(-12px,16px);fill:#c2a878}
 50%{opacity:1;fill:var(--peak)}
 100%{opacity:1;transform:translate(0,0);fill:var(--gold)}
}
@keyframes finish{from{opacity:0}to{opacity:1}}
@keyframes land{
 0%{opacity:0;transform:translateY(14px) scale(.45)}
 70%{opacity:1;transform:translateY(-2px) scale(1.04)}
 100%{opacity:1;transform:none}
}
@keyframes arrive{from{opacity:0;transform:translate(-10px,5px)}}
@keyframes pulse{0%,100%{opacity:0}40%,60%{opacity:1}}
@keyframes grow{from{transform:scaleX(0)}}

@media(prefers-reduced-motion:no-preference){
 .pieces,.flash{display:inline}
 .pieces{animation:finish .2s 2.04s reverse forwards}
 .resolved{animation:finish .2s 2s both}
 .tile{animation:settle .9s cubic-bezier(.33,0,.14,1) var(--t) both}
 .cell{animation:assemble .5s ease-out var(--t) both}
 .in,.bar,.flash,.logo,.light{transform-box:fill-box;transform-origin:center;animation:arrive .52s ease-out var(--t) both}
 .bar{transform-origin:left center;animation-name:grow}
 .flash{animation-name:pulse}
 .logo{animation-name:land;animation-duration:.68s}
 .light{animation-name:finish;animation-duration:.34s}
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


def save(name, title, height, content, width=640):
    Path(name + '.svg').write_text(svg(title, height, content, width), encoding='utf8')


def opening():
    scene = portrait() + wordmark(DISPLAY_NAME)
    scene += cue(2.64, label(205,157,'Aissam Ougunir',24,'','start',550))
    save('portrait',DISPLAY_NAME+' · Aissam Ougunir',204,scene)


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
        s += cue(.08+(x-76)/160,label(x,195,name,22,'','middle',600))
    save('architecture','Review processing concept with parallel workers and sentiment inference',219,s)


def stack(compact=False):
    # Source links and licenses are kept alongside the offline artwork.
    logos = json.loads(Path(__file__).with_name('logos.json').read_text(encoding='utf8'))
    s = ''
    for i,(name,mark) in enumerate(logos.items()):
        row,col = divmod(i,2 if compact else 4)
        if compact:
            x,y = 31+213*col, 5+69*row
        else:
            x,y = 80+160*col, 10+110*row
        icon = mark.replace('<svg ', f'<svg x="{x-27}" y="{y}" width="54" height="54" ', 1)
        t = .16 + i*.18
        item = f'<g class="{name.split()[0].lower()}">{icon}</g>'
        caption = (label(x+34,y+34,name,19,'','start',550) if compact else
                   label(x,y+83,name,22,'','middle',550))
        s += cue(t,item,'logo') + cue(t+.32,caption)
    if compact:
        save('technologies-small',', '.join(logos),554,s,426)
    else:
        save('technologies',', '.join(logos),440,s)


def projects():
    s = ''
    rows = [('Dec 2023','pix_game','Flame movement'),
            ('Jun 2026','bi_pr','SQL windows'),
            ('Jul 2026','SentimentCommerce','React storefront'),
            ('Jul 2026','Couchbase','N1QL dashboard')]
    for i,(date,name,topic) in enumerate(rows):
        y=44+54*i
        if i:
            s += cue(.64*i,path(f'M40 {y-61}v54'),'light')
        s += cue(.2+i*.64,f'<path fill="var(--gold)" d="M40 {y-17}l10 10-10 10-10-10z"/>'
                 +label(65,y,date,20,'mono')+label(188,y,name,21,'','start',650)
                 +label(610,y,topic,20,'mid','end'))
    save('timeline','First public commits by project',237,s)
    compact = ''
    for i,(date,name,topic) in enumerate(rows):
        y = 28 + 75*i
        compact += cue(.2+i*.64,label(4,y,date,17,'mono')
                       +label(111,y,name,21,'','start',650)
                       +label(111,y+27,topic,19,'mid'))
        if i:
            compact += cue(.64*i,path(f'M44 {y-55}v30','gold'),'light')
    save('timeline-small','First public commits by project',292,compact,360)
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
    for i,(slug,name,a,b,icon) in enumerate(cards):
        t = .24 + i*.8
        body = cue(t,f'<g transform="translate(23 38)">'+path(icon,'gold',2.4)+'</g>','logo')
        body += cue(t+.24,label(100,39,name,25,'','start',650))
        body += cue(t+.48,label(100,74,a,21,'mid')) + cue(t+.64,label(100,102,b,21,'mid'))
        body += cue(t+.88,path('M586 43l20-20m-19 0h19v19','gold',2.5))
        save(slug,name+' — '+a+' '+b,128,body)

        compact = cue(t,label(4,26,name,22,'','start',650))
        compact += cue(t+.16,path('M330 26l16-16m-15 0h15v15','gold'))
        lines = textwrap.wrap(a+' '+b,34)
        for j,line in enumerate(lines):
            compact += cue(t+.32+j*.16,label(4,56+j*25,line,18,'mid'))
        save(slug+'-small',name+' — '+a+' '+b,43+25*len(lines),compact,360)


def terminal():
    body = cue(.16,label(26,44,'~ $',24,'mono'))
    for i,c in enumerate('exit'):
        body += cue(.8+i*.2,label(96+15*i,44,c,24,'mono'),'light')
    for i in range(3):
        body += cue(1.6+i*.56,'<rect x="161" y="24" width="12" height="23" fill="var(--gold)"/>','flash')
    body += cue(3.12,label(610,44,'Session closed',22,'mono','end'))
    save('terminal','End of session',68,body)


if __name__ == '__main__':
    opening()
    flow()
    stack()
    stack(compact=True)
    projects()
    terminal()
