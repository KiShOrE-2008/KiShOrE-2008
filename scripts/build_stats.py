#!/usr/bin/env python3
"""Writes the cards in assets/stats/ from public GitHub data.

Uses the REST API (set GITHUB_TOKEN for a higher rate limit) and the public contributions page
for daily contribution counts. Any failed request stops the run before a card is written, so the
last good cards stay in place.
"""
import json
import os
import re
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date, timedelta

from theme import ACCENT, ACCENT_TEXT, ASSETS, INK, MUTED, RULE, esc, panel, svg

USER = "KiShOrE-2008"
SKIP_REPOS = {USER}
INKS = ["#D9431A", "#15140F", "#E8915F", "#6E6A5E", "#F2C4A4", "#ADA694"]


def fetch(url):
    headers = {"User-Agent": "profile-stats"}
    if url.startswith("https://api.github.com"):
        headers["Accept"] = "application/vnd.github+json"
        if os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = f'Bearer {os.environ["GITHUB_TOKEN"]}'
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode()


def api(path):
    return json.loads(fetch(f"https://api.github.com/{path}"))


def count(path, q):
    return api(f"search/{path}?per_page=1&q={urllib.parse.quote(q, safe=':+')}")["total_count"]


def calendar():
    """Returns ({date: contributions}, total) for the last year.

    Each day's cell only holds a colour level (0-4); the real count is in its tooltip. The total is
    the one GitHub shows. It can be a little higher than the days added up, because it still
    includes days from the week that has just dropped off the start of the grid.
    """
    raw = fetch(f"https://github.com/users/{USER}/contributions")
    cells = {}
    for cell in re.findall(r"<td[^>]*data-date=[^>]*>", raw):
        cell_id = re.search(r'\bid="([^"]+)"', cell).group(1)
        day = date.fromisoformat(re.search(r'data-date="([\d-]+)"', cell).group(1))
        cells[cell_id] = (day, int(re.search(r'data-level="(\d)"', cell).group(1)))
    counts = {}
    for cell_id, text in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)', raw):
        n = re.match(r"\s*([\d,]+) contribution", text)
        counts[cell_id] = int(n.group(1).replace(",", "")) if n else 0
    if len(cells) < 300:
        raise RuntimeError(f"Contribution page looks wrong: only {len(cells)} days found")
    # A coloured day must have a count and an empty day must not, or the counts were misread.
    wrong = [day for cell_id, (day, level) in cells.items()
             if cell_id not in counts or (level > 0) != (counts[cell_id] > 0)]
    if wrong:
        raise RuntimeError(f"Contribution page looks wrong: {len(wrong)} days don't match, first {min(wrong)}")
    days = {day: counts[cell_id] for cell_id, (day, _) in cells.items()}
    shown = re.search(r"([\d,]+)\s+contributions?\s+in the last year", raw)
    total = int(shown.group(1).replace(",", "")) if shown else sum(days.values())
    return dict(sorted(days.items())), total


def streaks(days, today):
    current, longest, run = 0, 0, 0
    for n in days.values():
        run = run + 1 if n else 0
        longest = max(longest, run)
    d = today if days.get(today) else today - timedelta(days=1)
    while days.get(d):
        current, d = current + 1, d - timedelta(days=1)
    return current, longest


def card(title, body, label, w=460, h=250):
    head = (f'<text x="24" y="42" class="c" font-size="24">{esc(title)}</text>'
            f'<path d="M24 58H{w-24}" stroke="{INK}"/>')
    return svg(w, h, panel(w, h) + head + body, label)


def activity(s):
    rows = [("Commits", s["commits"]), ("Pull requests", s["prs"]), ("Merged", s["merged"]),
            ("Public repositories", s["repos"]), ("Stars earned", s["stars"])]
    body = "".join(
        f'<text x="24" y="{88 + i * 34}" font-size="17" style="fill:{MUTED}">{a}</text>'
        f'<text x="436" y="{88 + i * 34}" class="m" font-size="19" text-anchor="end">{v}</text>'
        for i, (a, v) in enumerate(rows))
    return card("Activity", body, "; ".join(f"{a}: {v}" for a, v in rows))


def streak(total, current, longest):
    def block(x, n, name, color=INK):
        return (f'<text x="{x}" y="156" class="m" font-size="60" letter-spacing="-3" style="fill:{color}">{n}</text>'
                f'<text x="{x}" y="192" font-size="16" style="fill:{MUTED}">{name}</text>')
    body = block(24, total, "12 months") + block(186, current, "day streak", ACCENT) + block(330, longest, "longest")
    body += f'<path d="M166 92V204M310 92V204" stroke="{RULE}"/>'
    return card("Contributions and streaks", body, f"{total} contributions in the last 12 months; current streak {current} days; longest {longest} days")


def languages(sizes):
    top = sizes.most_common(6)
    total = sum(sizes.values())
    x, bar, legend = 24.0, "", ""
    for i, (name, size) in enumerate(top):
        pct = size / total
        width = 412 * pct
        bar += f'<rect x="{x:.1f}" y="78" width="{max(width, 2):.1f}" height="18" fill="{INKS[i]}"/>'
        x += width
        lx, ly = 24 + (i % 2) * 212, 134 + (i // 2) * 38
        legend += (f'<rect x="{lx}" y="{ly-12}" width="13" height="13" fill="{INKS[i]}"/>'
                   f'<text x="{lx+22}" y="{ly}" font-size="16">{esc(name)}</text>'
                   f'<text x="{lx+200}" y="{ly}" font-size="15" text-anchor="end" style="fill:{MUTED}">{pct*100:.1f}%</text>')
    label = ", ".join(f"{n} {s/total*100:.1f}%" for n, s in top)
    return card("Languages", bar + legend, label)


def recent(days, today):
    span = [today - timedelta(days=29 - i) for i in range(30)]
    vals = [days.get(d, 0) for d in span]
    top = max(max(vals), 1)
    x0, x1, y0, y1 = 24, 436, 200, 76
    px = lambda i: x0 + (x1 - x0) * i / 29
    py = lambda v: y0 - (y0 - y1) * v / top
    grid = "".join(f'<path d="M{x0} {y}H{x1}" stroke="{RULE}"/>' for y in range(y1, y0 + 1, 31))
    pts = " ".join(f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(vals))
    peak = vals.index(max(vals))
    body = (grid + f'<polyline points="{pts}" fill="none" stroke="{ACCENT}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<text x="{x0}" y="228" font-size="14" style="fill:{MUTED}">{span[0]:%d %b}</text>'
            f'<text x="{x1}" y="228" font-size="14" text-anchor="end" style="fill:{MUTED}">{span[-1]:%d %b}</text>'
            f'<text x="230" y="228" font-size="14" text-anchor="middle" style="fill:{ACCENT_TEXT}">peak {max(vals)} on {span[peak]:%d %b}</text>')
    return card("Last 30 days", body, f"Daily contributions from {span[0]} to {span[-1]}, peaking at {max(vals)}")


def heatmap(days, today, total):
    first = min(days)
    start = first - timedelta(days=(first.weekday() + 1) % 7)
    hi = max(max(days.values()), 1)
    weeks = (max(days) - start).days // 7 + 1
    pitch = 912 / weeks
    cell, x0, y0 = pitch - 3.4, 24, 92
    cells, months, seen = [], [], None
    for d, n in days.items():
        wk = (d - start).days // 7
        dow = (d.weekday() + 1) % 7
        x, y = x0 + wk * pitch, y0 + dow * pitch
        level = f'fill="{ACCENT}" fill-opacity="{0.3 + 0.7 * (min(n, hi) / hi) ** 0.5:.2f}"' if n else f'fill="{RULE}" fill-opacity=".55"'
        cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" {level}/>')
        if d.month != seen and d.day <= 7 and wk < weeks - 1:
            months.append(f'<text x="{x:.1f}" y="{y0-9}" font-size="14" style="fill:{MUTED}">{d:%b}</text>')
            seen = d.month
    head = (f'<text x="24" y="42" class="c" font-size="24">Contribution heatmap</text>'
            f'<text x="936" y="41" font-size="15" text-anchor="end" style="fill:{MUTED}"><tspan class="m" style="fill:{ACCENT_TEXT}">{total}</tspan>'
            f' contributions, refreshed {today:%d %b %Y}</text><path d="M24 58H936" stroke="{INK}"/>')
    h = round(y0 + 7 * pitch + 20)
    return svg(960, h, panel(960, h) + head + "".join(months) + "".join(cells),
               f"{total} contributions in the last 12 months")


def main():
    today = date.today()
    days, total = calendar()
    repos = [r for r in api(f"users/{USER}/repos?per_page=100") if r["name"] not in SKIP_REPOS]
    sizes = Counter()
    for r in repos:
        if not r["fork"]:
            sizes.update(api(f'repos/{USER}/{r["name"]}/languages'))
    stats = {"commits": count("commits", f"author:{USER}"),
             "prs": count("issues", f"author:{USER} type:pr"),
             "merged": count("issues", f"author:{USER} type:pr is:merged"),
             "repos": len(repos) + 1,
             "stars": sum(r["stargazers_count"] for r in repos)}
    current, longest = streaks(days, today)
    out = ASSETS / "stats"
    out.mkdir(parents=True, exist_ok=True)
    cards = {"activity": activity(stats), "streak": streak(total, current, longest),
             "languages": languages(sizes), "recent": recent(days, today),
             "heatmap": heatmap(days, today, total)}
    for name, content in cards.items():
        (out / f"{name}.svg").write_text(content)


if __name__ == "__main__":
    main()
