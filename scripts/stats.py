"""Builds assets/stats.svg and assets/languages.svg from the GitHub GraphQL API."""
import datetime as dt
import json
import os
import urllib.request

from theme import CYAN, MUTED, PINK, TEXT, VIOLET, W, box, save, svg, text


SKIP_REPOS = {"angular"}  # copies of other people's projects would swamp your own code


def query(q, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


def contribution_days(user):
    years = query("query($u:String!){user(login:$u){contributionsCollection{contributionYears}}}",
                  u=user)["user"]["contributionsCollection"]["contributionYears"]
    today = dt.datetime.now(dt.timezone.utc).date()
    days = {}
    for year in years:
        cal = query(
            "query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t)"
            "{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}",
            u=user, f=f"{year}-01-01T00:00:00Z", t=f"{year}-12-31T23:59:59Z",
        )["user"]["contributionsCollection"]["contributionCalendar"]
        for week in cal["weeks"]:
            for d in week["contributionDays"]:
                date = dt.date.fromisoformat(d["date"])
                if date <= today:
                    days[date] = d["contributionCount"]
    return sorted(days.items())


def streaks(days):
    """Return (total, current, longest); a streak is (length, start, end)."""
    total = sum(c for _, c in days)
    longest = run = (0, None, None)
    for i, (date, count) in enumerate(days):
        if count:
            run = (run[0] + 1, run[1] or date, date)
            longest = max(longest, run, key=lambda s: s[0])
        elif i != len(days) - 1:  # an empty "today" does not break the streak yet
            run = (0, None, None)
    return total, run, longest


def languages(user):
    totals, colors, cursor = {}, {}, None
    while True:
        repos = query(
            "query($u:String!,$c:String){user(login:$u){repositories(first:100,after:$c,ownerAffiliations:OWNER,"
            "isFork:false,privacy:PUBLIC){pageInfo{hasNextPage endCursor}nodes{name languages(first:100)"
            "{edges{size node{name color}}}}}}}",
            u=user, c=cursor,
        )["user"]["repositories"]
        for repo in repos["nodes"]:
            if repo["name"] in SKIP_REPOS:
                continue
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                totals[name] = totals.get(name, 0) + edge["size"]
                colors[name] = edge["node"]["color"] or "#8b949e"
        if not repos["pageInfo"]["hasNextPage"]:
            break
        cursor = repos["pageInfo"]["endCursor"]
    return [(n, s, colors[n]) for n, s in sorted(totals.items(), key=lambda x: -x[1])]


def day(d):
    return f"{d:%b} {d.day}"


def stats_card(days):
    total, current, longest = streaks(days)
    body = ""
    tiles = (
        (0, total, "contributions", "all time", CYAN),
        (288, current[0], "day current streak", day(current[2]) if current[0] else "start one today", PINK),
        (576, longest[0], "day longest streak", f"{day(longest[1])} - {day(longest[2])}" if longest[0] else "-", VIOLET),
    )
    for x, value, label, sub, color in tiles:
        body += box(x + .5, .5, 273, 111) + f"<rect x='{x + 20}' y='22' width='4' height='68' rx='2' fill='{color}'/>"
        body += text(x + 40, 56, f"{value:,}", 36, TEXT, 800) + text(x + 40, 77, label, 13, TEXT, 600) + text(x + 40, 95, sub, 12, MUTED)
    # heatmap of the last 53 weeks, one column per week starting on Sunday
    counts = dict(days)
    end = days[-1][0]
    start = end - dt.timedelta(days=(end.weekday() + 1) % 7 + 52 * 7)
    body += box(.5, 124.5, W - 1, 170) + text(24, 154, "Activity, last 12 months", 15, TEXT, 700)
    peak = max([counts.get(start + dt.timedelta(i), 0) for i in range((end - start).days + 1)] + [1])
    shades = ["#1d2433", "#3b2d6b", "#5b3fc4", "#8b5cf6", "#22d3ee"]
    month = None
    for i in range((end - start).days + 1):
        d = start + dt.timedelta(i)
        n = counts.get(d, 0)
        level = 0 if not n else min(4, 1 + int(3.999 * (n / peak) ** .5))
        x, y = 30 + (i // 7) * 15, 184 + (i % 7) * 14
        body += f"<rect x='{x}' y='{y}' width='11' height='11' rx='3' fill='{shades[level]}'/>"
        if i % 7 == 0 and d.month != month:
            if month is not None and i // 7 < 51:
                body += text(x, 176, f"{d:%b}", 11, MUTED)
            month = d.month
    return svg(W, 295, body)


def language_card(langs):
    total = sum(s for _, s, _ in langs) or 1
    rows = (len(langs) + 3) // 4
    height = 100 + rows * 28
    body = box(.5, .5, W - 1, height - 1) + text(24, 34, "All languages", 15, TEXT, 700)
    body += text(W - 24, 34, "public repositories", 12, MUTED, anchor="end")
    body += "<clipPath id='bar'><rect x='24' y='52' width='802' height='12' rx='6'/></clipPath><g clip-path='url(#bar)'>"
    x = 24.0
    for _, size, color in langs:
        w = 802 * size / total
        body += f"<rect x='{x:.2f}' y='52' width='{w:.2f}' height='12' fill='{color}'/>"
        x += w
    body += "</g>"
    for i, (name, size, color) in enumerate(langs):
        cx, cy = 24 + (i % 4) * 204, 94 + (i // 4) * 28
        pct = 100 * size / total
        body += f"<circle cx='{cx + 5}' cy='{cy - 4}' r='5' fill='{color}'/>" + text(cx + 18, cy, name, 13, TEXT, 600)
        body += text(cx + 184, cy, f"{pct:.1f}%" if pct >= .1 else "<0.1%", 12, MUTED, anchor="end")
    return svg(W, height, body)


def main():
    user = os.environ["GITHUB_USER"]
    os.makedirs("assets", exist_ok=True)
    save("stats", stats_card(contribution_days(user)))
    save("languages", language_card(languages(user)))


if __name__ == "__main__":
    main()
