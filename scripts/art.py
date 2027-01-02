"""Shared SVG styling and static illustrations. Run python scripts/art.py at repo root."""
from pathlib import Path
from xml.etree import ElementTree as ET
from html import escape
import textwrap
import re
import json
from identity import DISPLAY_NAME, portrait, wordmark

STYLE = """
svg{--ink:#20241f;--gold:#745829;--line:#b3b29f;--peak:#55391a;--mid:#505641}
@media(prefers-color-scheme:dark){
 svg{--ink:#f6f3e9;--gold:#c2a878;--line:#464c41;--peak:#fff0c8;--mid:#c4c7af}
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
    result = f"""<svg id="still" xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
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
    image = svg(title, height, content, width)
    Path(name + '.svg').write_text(image, encoding='utf8')
    # Some image renderers ignore motion preferences inside external SVGs.
    # The picture source for reduced motion has no keyframes or time delays.
    if name == 'portrait':
        hood = Path(__file__).with_name('hood.svg').read_text(encoding='utf8')
        paths = hood.split('>',1)[1].split('</svg>')[0]
        content = (f'<g transform="translate(7 0)" stroke-linejoin="bevel">{paths}</g>'
                   + wordmark(DISPLAY_NAME) + label(205,157,'Aissam Ougunir',24,'','start',550))
    still = svg(title,height,content,width)
    still = re.sub(r'@keyframes.*?</style>', '</style>', still, flags=re.S)
    still = re.sub(r' style="--t:[^"]*"', '', still)
    Path('still').mkdir(exist_ok=True)
    Path('still',name+'.svg').write_text(still, encoding='utf8')


def opening():
    scene = portrait() + wordmark(DISPLAY_NAME)
    scene += cue(2.64, label(205,157,'Aissam Ougunir',24,'','start',550))
    save('portrait',DISPLAY_NAME+' · Aissam Ougunir',204,scene)


INTRO = ("I build software across mobile development, web applications, Big Data and "
         "artificial intelligence. My interests include distributed systems, data "
         "engineering, machine learning and automation.")

# Only publish display copy. A blank link keeps a private entry non-interactive.
PROJECTS = [
    ("research", "Paper Mind", "Team MVP", "Python · Spark · FastAPI · React",
     "Search research papers by meaning and explore topic trends.", ""),
    ("payments", "Payment plans", "Core implemented", "TypeScript · React · Supabase",
     "Allocate payments across installments and track remaining balances.", ""),
    ("survey", "TopoCAD", "Plugin implemented", "C# · .NET · AutoCAD",
     "Validate survey points from CSV or Excel and place them in a drawing.", ""),
    ("sentiment", "SentimentCommerce", "Team demo", "React · JavaScript · REST",
     "I built the storefront and API request flow. The report uses sample data.",
     "https://github.com/AissamOu20/projet-ecommerce-bigdata"),
    ("assessment", "AutoEva", "Prototype", "JavaScript · Firebase",
     "Create quizzes, score answers and compare results across groups.", ""),
]

DOMAINS = [
    ("Mobile", "Development", "M-9 -15h18v30h-18zM-3 11h6"),
    ("Web", "Applications", "M-16 -12h32v24h-32zM-16 -5h32M-12 -9h3m3 0h3M-5 0l-4 4 4 4M5 0l4 4-4 4"),
    ("Data", "Engineering", "M-13 -9l13 -6 13 6-13 6zM-13 -2l13 6 13-6M-13 5l13 6 13-6"),
    ("AI & Machine", "Learning", "M-11 -9L0 0-11 9M0 0L11 -9M0 0L11 9M0 -14V14"),
]


def domains(small):
    width = 344 if small else 620
    s = ''
    if small:
        for j in range(2):
            s += cue(.32+1.12*j, path(f'M106 {21+94*j}h132'), 'bar')
        s += cue(.88,path('M172 21v94'),'light')
    else:
        for i in range(3):
            s += cue(.32+.56*i,path(f'M{100+i*155} 21h38l10 -8h15l10 8h38'), 'bar')
    for i,(a,b,d) in enumerate(DOMAINS):
        x,y = (86+172*(i%2),21+94*(i//2)) if small else (78+i*155,21)
        t = .08+i*.56
        shape = path(d,'gold',2)
        if i==3:
            for u,v in [(-11,-9),(-11,9),(0,-14),(0,14),(0,0),(11,-9),(11,9)]:
                shape += f'<circle cx="{u}" cy="{v}" r="3.2" fill="var(--gold)"/>'
        s += cue(t,f'<g transform="translate({x} {y})">{shape}</g>','logo')
        s += cue(t+.24,label(x,y+35,a,16,'','middle',600)+label(x,y+54,b,16,'mid','middle'))
    save('domains'+('-small' if small else ''),'What I Build',176 if small else 82,s,width)


def stack(small):
    logos = json.loads(Path(__file__).with_name('logos.json').read_text(encoding='utf8'))
    cols, step = (3,114) if small else (5,124)
    s = ''
    for i,(name,mark) in enumerate(logos.items()):
        row,col = divmod(i,cols)
        x,y = step//2+step*col, 4+row*66
        icon = mark.replace('<svg ', f'<svg x="{x-16}" y="{y}" width="32" height="32" ',1)
        t = .16*i
        s += cue(t,f'<g class="{name.lower()}">{icon}</g>','logo')
        s += cue(t+.24,label(x,y+50,name,15,'','middle',550))
    save('technologies'+('-small' if small else ''),', '.join(logos),66*(row+1)-5,s,cols*step)


def projects(small):
    width = 344 if small else 620
    for i,(key,name,status,stack,description,url) in enumerate(PROJECTS):
        t = .16 + i*.56
        state = ('Public ↗' if url else 'Private')+' · '+status
        s = cue(t, f'<path d="M1 9h8v8H1z" fill="#c2a878"/>','logo')
        s += cue(t+.12,label(18,20,name,18,'','start',650))
        s += cue(t+.24,label(18 if small else width-5,41 if small else 19,
                             state,14,'mono','start' if small else 'end'))
        lines = textwrap.wrap(description,40) if small else [description]
        y = 64 if small else 42
        for j,line in enumerate(lines):
            s += cue(t+.36+.12*j,label(18,y+20*j,line,16,'mid'))
        y += 20*len(lines)
        s += cue(t+.64,label(18,y,stack,14,'mono'))
        save(key+('-small' if small else ''),name+' · '+state,y+6,s,width)


def picture(name, alt, width=620, responsive=True):
    def source(suffix,media,fragment=''):
        return f'<source media="{media}" srcset="./{fragment}{name}{suffix}.svg">'
    reduced = '(prefers-reduced-motion: reduce)'
    phone = '(max-width: 600px)'
    sources = ''
    if responsive:
        sources = source('-small',phone+' and '+reduced,'still/')+source('-small',phone)
    sources += source('',reduced,'still/')
    return f'<picture>{sources}<img width="{width}" alt="{escape(alt)}" src="./{name}.svg"></picture>'


def readme():
    parts = [picture('portrait',DISPLAY_NAME+' · Aissam Ougunir',446,False), INTRO,
             '[Portfolio](https://aissamou20.github.io/main/) · [Email me](mailto:aissamougunir2@gmail.com)',
             '### What I Build', picture('domains',', '.join(a+' '+b for a,b,_ in DOMAINS)),
             '### Featured Projects']
    rows = []
    for key,name,status,stack,description,url in PROJECTS:
        visibility = 'Public ↗' if url else 'Private'
        item = picture(key,f'{name} · {visibility} · {status}. {description} {stack}')
        rows.append(f'<a href="{url}">{item}</a>' if url else item)
    parts += ['<br>\n'.join(rows), '### Tech Stack',
              picture('technologies',', '.join(json.loads(Path('scripts/logos.json').read_text(encoding='utf8')))),
              picture('terminal','Terminal closing the session',370,False)]
    Path('README.md').write_text('\n\n'.join(parts)+'\n',encoding='utf8')


def terminal():
    body = cue(.16,label(2,23,'~ $',16,'mono'))
    for i,c in enumerate('exit'):
        body += cue(.64+i*.16,label(45+10*i,23,c,16,'mono'),'light')
    for i in range(3):
        body += cue(1.24+i*.48,'<rect x="90" y="10" width="8" height="15" fill="var(--gold)"/>','flash')
    save('terminal','End of session',32,body+cue(2.72,label(125,23,'Session closed',15,'mid')),370)


if __name__ == '__main__':
    opening()
    for small in (False, True):
        domains(small)
        projects(small)
        stack(small)
    terminal()
    readme()
