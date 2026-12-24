"""Builds assets/stats.svg and assets/languages.svg from the GitHub GraphQL API."""
import datetime as dt
import json
import os
import urllib.request
from collections import deque

from theme import CARD, CYAN, LINE, MUTED, PINK, TEXT, VIOLET, W, anim, box, save, svg, text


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


def bfs(start, goals, walls):
    """Shortest path from start to the nearest goal, as a list of (column, row) steps without the start."""
    came, queue = {start: None}, deque([start])
    found = []
    while queue:
        level, queue = queue, deque()
        found = [c for c in level if c in goals and c != start]
        if found:
            break
        for col, row in level:
            for nxt in ((col + 1, row), (col, row + 1), (col, row - 1), (col - 1, row)):
                if nxt not in came and nxt not in walls and 0 <= nxt[1] < 7 and 0 <= nxt[0] < 53:
                    came[nxt] = (col, row)
                    queue.append(nxt)
    if not found:
        return []
    cell, path = min(found), []  # equally near: take the oldest day first
    while cell != start:
        path.append(cell)
        cell = came[cell]
    return path[::-1]


def hunt(cells, walls):
    """Pac-Man's endless walk. BFS to the nearest uneaten day until all are eaten, then BFS from one regrown day
    to the next on the way back. It ends on the square where it began, so the loop has no seam."""
    home = min(cells, default=(0, 3))
    walk, legs = [home], []

    def go(goals):
        leg = bfs(walk[-1], goals, walls)
        if leg:
            legs.append((len(walk) - 1, [walk[-1]] + leg))
            walk.extend(leg)
        return bool(leg)

    left = set(cells) - {home}
    while left and go(left):
        left.discard(walk[-1])
    if len(walk) < 40:  # hardly any days yet: patrol the board
        go({(51, 3)})
    first_round = len(legs)
    while walk[-1] != home:
        fresh = set(cells) - set(walk[-int(REGROW / STEP) - 2:])
        if not go({c for c in fresh if c[0] < walk[-1][0]}):
            go({home})
    return walk, legs, first_round


def ghost_walk(pac, others, walls):
    """A ghost keeps three squares from Pac-Man: it follows him, but steps aside when he turns around.
    pac is a closed walk, and so is the result."""
    n = len(pac) - 1

    def lap(start, home=None):
        walk, step = [start], (1, 0)
        for t in range(1, n + 1):
            here, ahead = walk[-1], pac[(t + 1) % n]

            def cost(move):
                c = (here[0] + move[0], here[1] + move[1])
                if c in walls or not (0 <= c[1] < 7 and 0 <= c[0] < 53):
                    return 99999
                near = min(abs(c[0] - q[0]) + abs(c[1] - q[1]) for q in (pac[t], pac[t - 1], ahead))
                gap = abs(c[0] - ahead[0]) + abs(c[1] - ahead[1])
                crowd = any(abs(c[0] - o[t][0]) + abs(c[1] - o[t][1]) < 2 for o in others)
                back = move == (-step[0], -step[1]) and move != (0, 0)
                late = home and abs(c[0] - home[0]) + abs(c[1] - home[1]) > n - t  # must be home when the loop closes
                return (9000 if late else 0) + (near < 2) * 500 + (near < 3) * 20 + crowd * 60 + abs(gap - 4) * 4 + back * 3 + (move != step)

            step = min(((1, 0), (0, 1), (0, -1), (-1, 0), (0, 0)), key=cost)
            walk.append((here[0] + step[0], here[1] + step[1]))
        return walk

    home = lap((26, 3))[-1]  # a warm-up lap finds where the ghost naturally is when the loop restarts
    return lap(home, home)


STEP = .24  # seconds per square
REGROW = 2  # seconds until an eaten day is back


def pacman(cells, walls, y0):
    """The animated round. cells: {(column, row): contributions}; walls: days that have not happened yet."""
    walk, legs, first_round = hunt(cells, walls)
    ghosts = []
    for _ in range(2):
        ghosts.append(ghost_walk(walk, ghosts, walls))
    lap = (len(walk) - 1) * STEP
    wait = 3.5  # seconds to look at the graph before the first move

    def pct(seconds):
        return f"{100 * seconds / lap:.3f}%"

    def spot(cell):
        return 35.5 + cell[0] * 15, y0 + 5.5 + cell[1] * 14

    def route(name, steps):
        """Keyframes through the corners of a walk; straight runs need no frames in between."""
        def move(cell):
            return "{transform:translate(%gpx,%gpx)}" % spot(cell)

        frames = "0%" + move(steps[0])
        for i, cell in enumerate(steps):
            if 0 < i < len(steps) - 1 and all(2 * cell[k] == steps[i - 1][k] + steps[i + 1][k] for k in (0, 1)):
                continue
            frames += pct(i * STEP) + move(cell)
        frames += "100%" + move(steps[-1])
        return f"@keyframes {name}{{{frames}}}"

    css = route("walk", walk) + "".join(route(f"g{i}", g) for i, g in enumerate(ghosts))
    turns = {(1, 0): "none", (-1, 0): "scaleX(-1)", (0, 1): "rotate(90deg)", (0, -1): "rotate(-90deg)"}
    face, last = "", None
    for i, (a, b) in enumerate(zip(walk, walk[1:])):
        way = (b[0] - a[0], b[1] - a[1])
        if way != last:
            face += f"{pct(i * STEP)}{{transform:{turns[way]}}}"
            last = way

    # every pass over a day hides it; it is back REGROW seconds after the last pass, even across the loop's seam
    passes = {}
    for i, cell in enumerate(walk[1:], 1):
        if cell in cells:
            passes.setdefault(cell, []).append((i - .35) * STEP)
    for (col, row), times in passes.items():
        spans = []
        for t in times + [t + lap for t in times]:  # two laps, of which the second is the steady state
            if spans and t <= spans[-1][1] + .3:
                spans[-1][1] = t + REGROW
            else:
                spans.append([t, t + REGROW])
        marks = {0: 1}
        for t, back in spans:
            for moment, opacity in ((t, 0), (back, .5), (back + .2, 1)):
                if moment < 2 * lap:
                    marks[max(moment - lap, 0)] = opacity
        css += f"@keyframes e{col}-{row}{{" + "".join(f"{pct(t)}{{opacity:{o}}}" for t, o in sorted(marks.items())) + "}"

    score, total, digits = "0%{transform:none}", 0, text(826, y0 - 30, "0", 15, "#facc15", 800, "end")
    aim, routes = "0%{opacity:0}", ""
    for n, (i, leg) in enumerate(legs, 1):
        total += cells.get(leg[-1], 0)
        ate = (i + len(leg) - 1 - .35) * STEP
        score += f"{pct(ate)}{{transform:translateY({-n * 24}px)}}"
        digits += text(826, y0 - 30 + n * 24, f"{total:,}", 15, "#facc15", 800, "end")
        x, y = spot(leg[-1])
        aim += f"{pct(i * STEP)}{{opacity:1;transform:translate({x}px,{y}px)}}"
        if len(leg) > 2:  # show the route BFS found
            css += f"@keyframes r{n}{{0%{{opacity:0}}{pct(i * STEP)}{{opacity:.75}}{pct(ate)}{{opacity:0}}}}"
            points = " ".join("%g,%g" % spot(c) for c in leg)
            routes += f"<polyline class='r' style='animation-name:r{n}' points='{points}' opacity='0'/>"
    css += (f".e,.r,.aim,.face,.score{{animation:{lap:.2f}s step-end {wait}s infinite backwards}}.aim{{animation-name:aim}}.face{{animation-name:face}}"
            f".score{{animation-name:score}}.walk{{opacity:1;animation:walk {lap:.2f}s linear {wait}s infinite backwards}}"
            f"@keyframes aim{{{aim}}}@keyframes face{{{face}}}@keyframes score{{{score}}}"
            ".m{animation:m .56s step-end infinite}@keyframes m{0%{opacity:1}25%,100%{opacity:0}}"
            ".m2{animation:m2 .6s step-end infinite}@keyframes m2{0%{opacity:1}50%,100%{opacity:0}}")

    # mouth frames: closed, half open, wide open, half open
    half, wide = "M0 0L8.6-2.8A9 9 0 1 0 8.6 2.8Z", "M0 0L6.6-6.1A9 9 0 1 0 6.6 6.1Z"
    pac = "".join(f"<path class='m' style='animation-delay:{i * .14:.2f}s' d='{d}' opacity='0'/>"
                  for i, d in enumerate(("M9 0A9 9 0 1 0 9 .01Z", half, wide, half)))
    feet = ("M-8 8V0A8 8 0 0 1 8 0V8L5.3 5.5 2.7 8 0 5.5-2.7 8-5.3 5.5Z", "M-8 6V0A8 8 0 0 1 8 0V6L6 8 3 5.5 0 8-3 5.5-6 8Z")
    ghost = "".join(f"<path class='m2' style='animation-delay:{i * .3:.1f}s' d='{d}' opacity='0'/>" for i, d in enumerate(feet))
    eyes = ("<g fill='#fff'><circle cx='-3' cy='-1' r='2.3'/><circle cx='3' cy='-1' r='2.3'/></g>"
            f"<g fill='{CARD}'><circle cx='-2.4' cy='-1' r='1.1'/><circle cx='3.6' cy='-1' r='1.1'/></g>")
    actors = f"<g fill='none' stroke='#facc15' stroke-width='2' stroke-dasharray='2 5' stroke-linecap='round'>{routes}</g>"
    actors += "<rect class='aim' x='-7.5' y='-7.5' width='15' height='15' rx='4' fill='none' stroke='#facc15' stroke-width='1.5' opacity='0'/>"
    for i, color in enumerate((PINK, CYAN)):
        actors += f"<g class='walk' style='animation-name:g{i}' opacity='0'><g fill='{color}'>{ghost}</g>{eyes}</g>"
    actors += f"<g class='walk' opacity='0'><g class='face' fill='#facc15'>{pac}</g></g>"
    return (f"<style>@media (prefers-reduced-motion:no-preference){{{css}}}</style>"
            f"<clipPath id='card'><rect x='1' y='{y0 - 59}' width='848' height='169' rx='16'/></clipPath>"
            f"<clipPath id='digits'><rect x='600' y='{y0 - 46}' width='230' height='22'/></clipPath>"
            + text(770, y0 - 30, "SCORE", 11, MUTED, 700, "end", "letter-spacing='1.5'")
            # without motion the counter rests on the full total
            + f"<g clip-path='url(#digits)'><g class='score' transform='translate(0 {-first_round * 24})'>{digits}</g></g>"
            + f"<g clip-path='url(#card)'>{actors}</g>")


ICONS = {
    "pulse": "M3 12h4l3-8 4 16 3-8h4",
    "flame": "M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0"
             "c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z",
    "trophy": "M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"
              "M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22M18 2H6v7a6 6 0 0 0 12 0V2Z",
}


def tile(i, icon, label, value, unit, sub, color, chart):
    x = i * 288
    card = (f"<linearGradient id='t{i}' x1='0' y1='0' x2='1' y2='1'><stop stop-color='{color}' stop-opacity='.2'/>"
            f"<stop offset='.55' stop-color='{color}' stop-opacity='.02'/></linearGradient>"
            f"<linearGradient id='b{i}' x1='0' y1='0' x2='1' y2='1'><stop stop-color='{color}' stop-opacity='.8'/>"
            f"<stop offset='.5' stop-color='{LINE}'/></linearGradient>")
    card += box(x + .5, .5, 273, 149, 20) + box(x + .5, .5, 273, 149, 20, f"url(#t{i})", f"url(#b{i})")
    card += f"<rect x='{x + 20}' y='18' width='34' height='34' rx='10' fill='{color}' fill-opacity='.16'/>"
    card += (f"<path transform='translate({x + 28} 26) scale(.75)' d='{ICONS[icon]}' fill='none' stroke='{color}' stroke-width='2.2' "
             "stroke-linecap='round' stroke-linejoin='round'/>")
    card += text(x + 66, 40, label, 14, TEXT, 600)
    card += (f"<text x='{x + 20}' y='102' font-size='40' font-weight='800' fill='#fff'>{value:,}"
             f"<tspan dx='7' font-size='14' font-weight='600' fill='{MUTED}'>{unit}</tspan></text>")
    return anim("in", card + text(x + 20, 129, sub, 12, MUTED) + chart, i * .12)


def bars(values, x, width, color):
    """Little columns standing on y=104, right-aligned in the tile."""
    slot, peak = min(width / max(len(values), 1), 12), max(values, default=1) or 1
    x += width - slot * len(values)
    return "".join(
        f"<rect class='gy' style='animation-delay:{.8 + i * .06:.2f}s' x='{x + i * slot:.1f}' y='{104 - h:.1f}' "
        f"width='{slot * .62:.1f}' height='{h:.1f}' rx='{min(slot * .31, 2):.1f}' fill='{color}' fill-opacity='{.45 + .55 * v / peak:.2f}'/>"
        for i, v in enumerate(values) for h in [4 + 38 * v / peak])


def week(days, x, color):
    """The last seven days: filled when you contributed, today outlined."""
    marks = ""
    for i, (date, count) in enumerate(days[-7:]):
        cx = x + i * 19
        marks += f"<circle cx='{cx}' cy='82' r='6.5' fill='{color if count else '#1d2433'}'/>"
        if i == 6:
            marks += f"<circle cx='{cx}' cy='82' r='9' fill='none' stroke='{color}' stroke-opacity='.6' stroke-width='1.5'/>"
        marks += text(cx, 107, f"{date:%a}"[0], 10, MUTED, 600, "middle")
    return marks


def stats_card(days):
    total, current, longest = streaks(days)
    counts = dict(days)
    end = days[-1][0]
    start = end - dt.timedelta(days=(end.weekday() + 1) % 7 + 52 * 7)
    year = [counts.get(start + dt.timedelta(i), 0) for i in range((end - start).days + 1)]
    best = [c for d, c in days if longest[0] and longest[1] <= d <= longest[2]]
    span = "{} - {}".format
    body = tile(0, "pulse", "Contributions", total, "total", f"{sum(year):,} in the last 12 months", CYAN,
                bars([sum(year[i:i + 28]) for i in range(len(year) % 28, len(year), 28)], 172, 82, CYAN))
    body += tile(1, "flame", "Current streak", current[0], "day" if current[0] == 1 else "days",
                 span(day(current[1]), day(current[2])) if current[0] else "Start one today", PINK, week(days, 288 + 130, PINK))
    body += tile(2, "trophy", "Longest streak", longest[0], "day" if longest[0] == 1 else "days",
                 span(day(longest[1]), day(longest[2])) if longest[0] else "-", VIOLET, bars(best[-30:], 576 + 140, 114, VIOLET))
    # heatmap of the last 53 weeks, one column per week starting on Sunday
    top = 222
    body += box(.5, top - 59.5, W - 1, 170) + text(24, top - 30, "Activity, last 12 months", 15, TEXT, 700)
    body += text(212, top - 30, "Pac-Man hunts the nearest day with BFS", 12, MUTED)
    peak = max(year + [1])
    shades = ["#1d2433", "#3b2d6b", "#5b3fc4", "#8b5cf6", "#22d3ee"]
    month = None
    active = {}
    for i in range((end - start).days + 1):
        d = start + dt.timedelta(i)
        n = counts.get(d, 0)
        level = 0 if not n else min(4, 1 + int(3.999 * (n / peak) ** .5))
        x, y = 30 + (i // 7) * 15, top + (i % 7) * 14
        if i % 7 == 0:
            body += ("</g>" if i else "") + f"<g class='in' style='animation-delay:{i // 7 * .045:.2f}s'>"
        body += f"<rect x='{x}' y='{y}' width='11' height='11' rx='3' fill='{shades[0]}'/>"
        if n:
            active[i // 7, i % 7] = n
            body += (f"<rect class='e' style='animation-name:e{i // 7}-{i % 7}' x='{x}' y='{y}' width='11' height='11' "
                     f"rx='3' fill='{shades[level]}'/>")
        if i % 7 == 0 and d.month != month:
            if month is not None and i // 7 < 51:
                body += text(x, top - 8, f"{d:%b}", 11, MUTED)
            month = d.month
    body += "</g>"
    future = {(52, row) for row in range(i % 7 + 1, 7)}
    body += pacman(active, future, top)
    return svg(W, top + 111, body)


def language_card(langs):
    total = sum(s for _, s, _ in langs) or 1
    rows = (len(langs) + 3) // 4
    height = 100 + rows * 28
    body = box(.5, .5, W - 1, height - 1) + text(24, 34, "All languages", 15, TEXT, 700)
    body += text(W - 24, 34, "public repositories", 12, MUTED, anchor="end")
    body += "<clipPath id='bar'><rect x='24' y='52' width='802' height='12' rx='6'/></clipPath><g clip-path='url(#bar)'><g class='gx'>"
    x = 24.0
    for _, size, color in langs:
        w = 802 * size / total
        body += f"<rect x='{x:.2f}' y='52' width='{w:.2f}' height='12' fill='{color}'/>"
        x += w
    body += "</g></g>"
    for i, (name, size, color) in enumerate(langs):
        cx, cy = 24 + (i % 4) * 204, 94 + (i // 4) * 28
        pct = 100 * size / total
        row = f"<circle cx='{cx + 5}' cy='{cy - 4}' r='5' fill='{color}'/>" + text(cx + 18, cy, name, 13, TEXT, 600)
        row += text(cx + 184, cy, f"{pct:.1f}%" if pct >= .1 else "<0.1%", 12, MUTED, anchor="end")
        body += anim("in", row, .2 + i * .04)
    return svg(W, height, body)


def main():
    user = os.environ["GITHUB_USER"]
    os.makedirs("assets", exist_ok=True)
    save("stats", stats_card(contribution_days(user)))
    save("languages", language_card(languages(user)))


if __name__ == "__main__":
    main()
