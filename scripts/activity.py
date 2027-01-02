"""Weekly public commit calendar. Run from the profile repository root."""
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from art import cue, label, svg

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
    languages = Counter()
    for repo in pages(f"users/{USER}/repos?type=owner"):
        if repo["private"] or repo["fork"] or repo["owner"]["login"] != USER:
            continue
        if not repo["size"]:
            continue
        languages[repo["language"] or "Unclassified"] += 1
        commits = pages(f"repos/{USER}/{repo['name']}/commits?author={USER}")
        history.append([c["commit"]["author"]["date"] for c in commits
                        if (c["author"] or {}).get("login") == USER])
    if not any(history):
        raise ValueError("No public history returned")
    return history, languages


def render(history, languages, end):
    start = end - timedelta(days=363)
    days = Counter(datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(
        timezone.utc).date() for repo in history for stamp in repo)
    counts = [days[start + timedelta(days=i)] for i in range(364)]
    longest = run = 0
    for n in counts:
        run = run + 1 if n else 0
        longest = max(run, longest)
    stats = [(sum(counts), "Commits"), (sum(n > 0 for n in counts), "Active days"),
             (longest, "Best streak (days)"), (len(history), "Repos")]
    body = label(22, 30, f"{start:%d %b %Y} – {end:%d %b %Y} UTC", 21, "mono")
    # All four bars use a common linear scale. Keep values visible at zero.
    scale = 300 / max(1, *(n for n, _ in stats))
    for i, (value, name) in enumerate(stats):
        y, t = 79 + 37*i, .16 + .24*i
        body += label(22, y, name, 22)
        bar = f'<rect x="228" y="{y-13}" width="{value*scale:.2f}" height="12" fill="var(--gold)"/>'
        body += cue(t, bar, 'bar') + cue(t+.44, label(615, y, value, 24, 'mono', 'end', 650))

    # Fill a neutral lattice first. Only real active days illuminate.
    colors = ["var(--empty)", "var(--low)", "var(--medium)", "var(--peak)"]
    lattice, active = [], []
    for i,n in enumerate(counts):
        x, y = 10 + 12*(i//7), 225 + 13*(i%7)
        d = f"M{x} {y}h10v11h-10z"
        lattice.append(d)
        if n:
            level = 1 + (n >= 2) + (n >= 5)
            active.append(f'<path d="{d}" fill="{colors[level]}"/>')
    body += f'<path d="{"".join(lattice)}" fill="var(--empty)"/>'
    for i,cell in enumerate(active):
        body += cue(1.28 + i*1.56/max(1,len(active)-1), cell, 'light')
    body += label(20, 354, "Commits per day", 21, "mid")
    for i, name in enumerate(["0", "1", "2–4", "5+"]):
        x = 292 + i*85
        body += f'<rect x="{x}" y="339" width="16" height="16" fill="{colors[i]}"/>'
        body += label(x+24, 354, name, 20)

    body += label(20, 411, "Repositories by primary language", 24, "", "start", 600)
    ranked = sorted(languages.items(), key=lambda pair: (-pair[1], pair[0]))
    step = min(33, 300/ranked[0][1])
    index = 0
    for i, (name, count) in enumerate(ranked):
        y = 457 + i*36
        body += label(22, y, name, 22)
        for j in range(count):
            t = 2.72 + 1.48*index/sum(languages.values())
            cell = (f'<rect x="{242+j*step:.2f}" y="{y-17}" width="{step*.78:.2f}" '
                    'height="18" fill="var(--gold)"/>')
            body += cue(t, cell, 'logo')
            index += 1
        body += cue(t+.12, label(614, y, count, 22, "mono", "end"))
    title = ", ".join(f"{n} {name}" for n,name in stats)
    return svg(title, 450 + 36*len(ranked), body)


if __name__ == "__main__":
    image = render(*collect(), datetime.now(timezone.utc).date())
    Path("activity.svg").write_text(image, encoding="utf-8")
