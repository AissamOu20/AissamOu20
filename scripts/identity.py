"""Set DISPLAY_NAME and run python scripts/art.py. The account queried by
the activity workflow and the repository links are deliberately independent.
"""
from pathlib import Path
import random
import re

DISPLAY_NAME = "AissamOu20"

# 5 x 7 matrix, one hexadecimal column per byte, top pixel in bit zero.
FONT = dict(zip(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-",
    """7e1111117e 7f49494936 3e41414122 7f4141221c 7f49494941 7f09090901
    3e41495132 7f0808087f 00417f4100 2040413f01 7f08142241 7f40404040
    7f020c027f 7f0408107f 3e4141413e 7f09090906 3e4151215e 7f09192946
    4649494931 01017f0101 3f4040403f 1f2040201f 7f2018207f 6314081463
    0304780403 6151494543
    2054545478 7f48444438 3844444420 384444487f 3854545418 087e090102
    0c5252523e 7f08040478 00447d4000 2040443d00 7f10284400 00417f4000
    7c04180478 7c08040478 3844444438 7c14141408 081414187c 7c08040408
    4854545424 043f444020 3c4040207c 1c2040201c 3c4030403c 4428102844
    0c5050503c 4464544c44
    3e4141413e 00427f4000 4261514946 2141454b31 1814127f10 2745454539
    3c4a494930 0171090503 3649494936 064949291e 0808080808""".split(), strict=True))


def portrait():
    # Each scattered tile contains the actual portion of the original hood.
    hood = Path(__file__).with_name('hood.svg').read_text(encoding='utf8')
    paths = hood.split('>', 1)[1].split('</svg>')[0]
    defs = f'<g id="hood" stroke-linejoin="bevel">{paths}</g>'
    rng = random.Random(20)
    tiles = [''] * 32
    for y in range(16, 200, 8):
        for x in range(8, 184, 8):
            group = rng.randrange(32)
            tiles[group] += f'M{x} {y}h8v8h-8z'
    fragments = ''
    for i, d in enumerate(tiles):
        defs += f'<clipPath id="t{i}"><path d="{d}"/></clipPath>'
        dx, dy = rng.randrange(-9, 22)*8, rng.randrange(-11, 12)*8
        fragments += (f'<g class="tile" style="--x:{dx}px;--y:{dy}px;--t:{i*40}ms">'
                      f'<g clip-path="url(#t{i})"><use href="#hood"/></g></g>')
    return (f'<defs>{defs}</defs><g transform="translate(7 0)">'
            f'<g class="pieces">{fragments}</g><use class="resolved" href="#hood"/></g>')


def wordmark(name):
    if not re.fullmatch(r'[A-Za-z0-9-]{1,39}', name):
        raise ValueError('Use 1–39 letters, numbers or hyphens')
    pitch = min(10, 417 / (6*len(name)-1))
    groups = [''] * 36
    for i, char in enumerate(name):
        for x, column in enumerate(bytes.fromhex(FONT[char])):
            for y in range(7):
                if column & (1 << y):
                    phase = int(26*i/len(name)) + (x*7+y*3+i)%10
                    groups[phase] += f'M{60*i+10*x} {10*y}h8v8h-8z'
    cells = ''.join(f'<path class="cell" style="--t:{920+i*52}ms" d="{d}"/>'
                    for i,d in enumerate(groups) if d)
    return (f'<g transform="translate(205 {96-3.5*pitch:.2f}) scale({pitch/10:.5f})">'
            f'{cells}</g>')
