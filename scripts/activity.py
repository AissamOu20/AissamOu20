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
    body = label(30, 38, f"{start:%d %b %Y} – {end:%d %b %Y} UTC", 20, "mono")
    for i, ((value, name), x) in enumerate(zip(stats, [78, 221, 403, 563])):
        body += cue(.2*i, label(x, 91, value, 37, "", "middle", 650))
        body += label(x, 121, name, 19, "mid", "middle")

    # Group the seven squares in each column by intensity.
    colors = ["var(--empty)", "var(--low)", "var(--medium)", "var(--peak)"]
    for week in range(52):
        cells = [""] * 4
        for day in range(7):
            n = counts[7*week + day]
            level = (n > 0) + (n >= 2) + (n >= 5)
            cells[level] += f"M{35+11*week} {150+12*day}h9v10h-9z"
        column = "".join(f'<path d="{d}" fill="{c}"/>' for d,c in zip(cells,colors) if d)
        body += cue(.6+week*.035, column)
    body += label(34, 269, "Commits per day", 19, "mid")
    for i, name in enumerate(["0", "1", "2–4", "5+"]):
        x = 310 + i*78
        body += f'<rect x="{x}" y="255" width="14" height="14" fill="{colors[i]}"/>'
        body += label(x+21, 269, name, 18)

    body += label(32, 323, "Repositories by primary language", 23, "", "start", 600)
    ranked = sorted(languages.items(), key=lambda pair: (-pair[1], pair[0]))
    for i, (name, count) in enumerate(ranked):
        y = 363 + i*33
        body += label(33, y, name, 20)
        width = round(322 * count / ranked[0][1], 1)
        bar = f'<rect x="236" y="{y-12}" width="{width}" height="10" fill="var(--gold)"/>'
        body += cue(2.4+i/len(ranked), bar, "bar") + label(605, y, count, 20, "mono", "end")
    title = ", ".join(f"{n} {name}" for n,name in stats)
    return svg(title, 365 + 33*len(ranked), body)


if __name__ == "__main__":
    image = render(*collect(), datetime.now(timezone.utc).date())
    Path("activity.svg").write_text(image, encoding="utf-8")
