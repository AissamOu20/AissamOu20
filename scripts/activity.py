"""Weekly public commit calendar. Run from the profile repository root."""
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

USER = "AissamOu20"


def pages(endpoint):
    # A failed request aborts the run before replacing the last good image.
    for page in range(1, 101):
        sep = "&" if "?" in endpoint else "?"
        url = f"https://api.github.com/{endpoint}{sep}per_page=100&page={page}"
        headers = {"User-Agent": "public-activity-calendar"}
        if os.getenv("GH_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
        with urlopen(Request(url, headers=headers), timeout=20) as response:
            rows = json.load(response)
        if not isinstance(rows, list):
            raise ValueError("Unexpected GitHub response")
        yield from rows
        if len(rows) < 100:
            return
    raise RuntimeError("Incomplete API pagination")


def collect():
    history = []
    for repo in pages(f"users/{USER}/repos?type=owner"):
        if repo["private"] or repo["fork"] or repo["owner"]["login"] != USER:
            continue
        if not repo["size"]:
            continue
        commits = pages(f"repos/{USER}/{repo['name']}/commits?author={USER}")
        history.append([c["commit"]["author"]["date"] for c in commits
                        if (c["author"] or {}).get("login") == USER])
    if not any(history):
        raise ValueError("No public history returned")
    return history


def render(history, end):
    start = end - timedelta(days=363)
    days = Counter(datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(
        timezone.utc).date() for repo in history for stamp in repo)
    counts = [days[start + timedelta(days=i)] for i in range(364)]
    summary = f"{sum(counts)} commits across {sum(n > 0 for n in counts)} active days"
    label = f"{start:%d %b %Y} – {end:%d %b %Y} UTC"
    svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 260" width="960" height="260">
<title>{summary}. {label}</title>
<style>
text{{font-family:system-ui,sans-serif;fill:#36392c}}.bg{{fill:#f7f4ea}}
.empty{{fill:#dfdfd1}}.segment{{opacity:0;fill:#51452b}}
@media(prefers-color-scheme:dark){{text{{fill:#f7f4ea}}.bg{{fill:#20231c}}.empty{{fill:#393c31}}.segment{{fill:#ffe4aa}}}}
@media(prefers-reduced-motion:no-preference){{.segment{{animation:snake 4s linear both}}}}
@keyframes snake{{0%{{offset-distance:0%;opacity:0}}3%,96%{{opacity:1}}100%{{offset-distance:100%;opacity:0}}}}
</style>
<rect class="bg" width="960" height="260" rx="20"/>
<text x="38" y="44" font-size="25" font-weight="600">{summary}</text>
<text x="922" y="43" text-anchor="end" font-size="19">{len(history)} public repositories</text>
<text x="38" y="234" font-size="18">{label}</text>
<text x="922" y="234" text-anchor="end" font-size="18">Default branches · forks excluded</text>''']
    route = []
    for i, count in enumerate(counts):
        x, y = 38 + 17 * (i // 7), 80 + 18 * (i % 7)
        color = "#906425" if count >= 5 else "#c2a878" if count >= 2 else "#95966a"
        style = f'fill="{color}"' if count else 'class="empty"'
        svg.append(f'<rect x="{x}" y="{y}" width="14" height="14" rx="3" {style}/>')
        if count:
            route.append((x + 7, y + 7))
    if len(route) > 1:
        path = "M%d %d" % route[0]
        for x, y in route[1:]:
            path += f" H{x} V{y}"
        svg.append(f"""<style>.segment{{offset-path:path('{path}')}}</style>""")
        for i in reversed(range(8)):
            radius = 7.5 - i * 0.65
            svg.append(f'<g class="segment" style="animation-delay:{i * 65}ms">')
            svg.append(f'<circle r="{radius}"/>')
            if i == 0:
                svg.append('<circle cx="3" cy="-3" r="1.6" fill="#ae742c"/>'
                           '<circle cx="3" cy="3" r="1.6" fill="#ae742c"/>')
            svg.append('</g>')
    svg.append("</svg>")
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    image = render(collect(), datetime.now(timezone.utc).date())
    ElementTree.fromstring(image)
    Path("activity.svg").write_text(image, encoding="utf-8")
