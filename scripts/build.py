"""Builds the static cards. Edit the text here, then run:  python scripts/build.py <path to node_modules>"""
import base64
import re
import sys

from theme import CYAN, LINE, MUTED, PINK, TEXT, VIOLET, W, anim, box, dot, save, svg, text

NM = sys.argv[1]


def icon(name, x, y, size, variant="original", color=None):
    raw = open(f"{NM}/devicon/icons/{name}/{name}-{variant}.svg", encoding="utf-8").read()
    if color:  # make dark logos visible on the dark cards
        raw = re.sub(r'fill="(?!none)[^"]*"', "", raw).replace("<svg", f'<svg fill="{color}"', 1)
    uri = base64.b64encode(raw.encode()).decode()
    return f"<image x='{x}' y='{y}' width='{size}' height='{size}' href='data:image/svg+xml;base64,{uri}'/>"


def brand(slug, x, y, size, color):
    raw = open(f"{NM}/simple-icons/icons/{slug}.svg", encoding="utf-8").read()
    path = re.search(r' d="([^"]+)"', raw).group(1)
    return f"<path transform='translate({x} {y}) scale({size / 24})' fill='{color}' d='{path}'/>"


def typed(lines, x, y, prefix, slot, key):
    """Types each line one character per frame, then holds it. Returns (css, frames); each line gets `slot` seconds."""
    cycle = slot * len(lines)
    css = (f".f{{animation:k {cycle}s step-end infinite}}.f0{{opacity:0}}@keyframes k{{0%{{opacity:1}}{100 * key / cycle:.4f}%,100%{{opacity:0}}}}")
    frames = ""
    for i, line in enumerate(lines):
        for n in range(len(line)):
            frames += (f"<g class='f' opacity='0' style='animation-delay:{i * slot + n * key:.2f}s'>"
                       + text(x, y, prefix + line[:n] + "▌", 16, CYAN, 500) + "</g>")
        done = len(line) * key
        css += f"@keyframes h{i}{{0%{{opacity:1}}{100 * (slot - done) / cycle:.4f}%,100%{{opacity:0}}}}"
        frames += (f"<g class='f f{i}' opacity='0' style='animation-name:h{i};animation-delay:{i * slot + done:.2f}s'>"
                   + text(x, y, prefix + line, 16, CYAN, 500) + "</g>")
    return ".f0{opacity:1}@media (prefers-reduced-motion:no-preference){" + css + "}", frames


def hero():
    lines = ["Building healthcare web apps", "Angular • Next.js • Python • AWS",
             "Cross-platform apps with React Native", "Exploring AI automation"]
    css, frames = typed(lines, 48, 222, "› ", 6, .09)
    css = ("<style>" + css + "@media (prefers-reduced-motion:no-preference){"
           ".o{animation:f 16s ease-in-out infinite alternate}@keyframes f{to{transform:translate(var(--x),var(--y))}}"
           ".p{animation:p 5s step-end infinite}@keyframes p{0%{opacity:.2}30%{opacity:.6}50%{opacity:1}70%{opacity:.6}}}</style>")
    body = css + "<clipPath id='c'><rect width='850' height='260' rx='20'/></clipPath><g clip-path='url(#c)'>"
    body += "<rect width='850' height='260' fill='#0b0e17'/>"
    for i, (cx, cy, color) in enumerate(((700, 30, VIOLET), (800, 240, CYAN), (60, 270, PINK))):
        body += (f"<radialGradient id='r{i}'><stop offset='0' stop-color='{color}' stop-opacity='.5'/>"
                 f"<stop offset='1' stop-color='{color}' stop-opacity='0'/></radialGradient>"
                 f"<circle class='o' style='--x:{(-70, -50, 80)[i]}px;--y:{(40, -30, -20)[i]}px' cx='{cx}' cy='{cy}' r='210' fill='url(#r{i})'/>")
    for i, (x, y, r) in enumerate(((560, 70, 2), (625, 150, 1.5), (680, 95, 2.5), (735, 190, 2), (780, 60, 1.5), (815, 135, 2))):
        body += f"<circle class='p' style='animation-delay:{-i * 1.1:.1f}s' cx='{x}' cy='{y}' r='{r}' fill='#fff' opacity='.5'/>"
    name = text(46, 128, "Md. Farhan Sadik", 52, "#ffffff", 800, extra="letter-spacing='-1'")
    body += anim("in", text(48, 70, "Assalamualaikum! 👋  I'm", 17, MUTED, 500), .1) + anim("in", name, .2)
    body += "<rect class='gx' style='animation-delay:.5s' x='48' y='146' width='88' height='5' rx='2.5' fill='url(#g)'/>"
    body += anim("in", text(48, 186, "Full-Stack Developer  •  Cloud  •  AI Automation", 19, TEXT, 600), .4)
    body += frames
    return svg(W, 260, body + "</g>")


def button(label, slug=None, devicon=None, color="#fff", width=150, order=0):
    body = box(.5, .5, width - 1, 43, 22)
    total = 18 + 9 + len(label) * 7.8
    x = (width - total) / 2
    body += brand(slug, x, 13, 18, color) if slug else icon(devicon, x, 13, 18, "plain", color)
    body += text(x + 27, 27, label, 14, TEXT, 600)
    return svg(width, 44, anim("in", body, order * .08, rise=0), gap=0)


def about():
    cols = [
        ("Right now", CYAN, ["Building healthcare apps with", "Angular, Python, Firebase and AWS.", "",
                             "Hands-on with AWS, Firebase Cloud", "Functions, REST APIs and", "cloud-based apps."]),
        ("What I do", VIOLET, ["Full-stack development with Angular,", "React.js, Next.js, Node.js and Python.", "",
                               "Mobile apps with React Native.", "", "Built academic systems, e-commerce",
                               "apps and a Python learning platform."]),
        ("Exploring", PINK, ["AWS Cloud, AI automation and", "AI-assisted development workflows.", "",
                             "Prompt engineering, AI-powered apps", "and how AI can solve real-world", "problems."]),
    ]
    body = ""
    for i, (title, color, lines) in enumerate(cols):
        x = i * 288
        card = box(x + .5, .5, 273, 209) + dot(x + 26, 34, 6, color, i * 1.2)
        card += text(x + 42, 40, title, 17, TEXT, 700)
        y = 72
        for line in lines:
            if line:
                card += text(x + 20, y, line, 13, MUTED)
                y += 20
            else:
                y += 9
        body += anim("in", card, i * .12)
    return svg(W, 210, body)


def stack():
    D = "#e6edf3"
    groups = [
        ("Languages", [("python", "Python"), ("javascript", "JavaScript"), ("typescript", "TypeScript"),
                       ("c", "C"), ("html5", "HTML"), ("css3", "CSS")]),
        ("Frontend", [("angular", "Angular"), ("react", "React / Native"), ("si:nextdotjs", "Next.js", D),
                      ("tailwindcss", "Tailwind"), ("sass", "Sass")]),
        ("Backend", [("nodejs", "Node.js"), ("express", "Express", "original", D), ("django", "Django", "plain", "#44b78b")]),
        ("Cloud", [("amazonwebservices", "AWS", "original", D), ("firebase", "Firebase"),
                   ("supabase", "Supabase"), ("vercel", "Vercel", "original", D)]),
        ("Databases", [("postgresql", "PostgreSQL"), ("mongodb", "MongoDB"), ("mysql", "MySQL", "original", "#4db3d6"),
                       ("prisma", "Prisma", "original", D)]),
        ("Tools", [("git", "Git"), ("github", "GitHub", "original", D), ("docker", "Docker"),
                   ("postman", "Postman"), ("vscode", "VS Code")]),
    ]
    top, slot = 80, 5  # height of the terminal bar, seconds per category
    cycle = slot * len(groups)
    height = top + len(groups) * 84
    # a terminal asks for one category at a time; that row answers and its icons hop in turn
    css, frames = typed([f"stack --show {title.lower()}" for title, _ in groups], 84, 38, "$ ", slot, .09)
    css += ("@media (prefers-reduced-motion:no-preference){"
            f".row{{animation:row {cycle}s step-end infinite}}@keyframes row{{0%{{opacity:1}}{100 * 2.7 / cycle:.3f}%,100%{{opacity:0}}}}"
            f".hop{{animation:hop {cycle}s step-end infinite}}@keyframes hop{{0%{{transform:none}}"
            + "".join(f"{100 * i * .09 / cycle:.3f}%{{transform:translateY({-lift}px)}}" for i, lift in enumerate((2, 4, 5, 6, 5, 4, 2, 0))) + "}}")
    body = f"<style>{css}</style>" + box(.5, .5, W - 1, height - 1)
    body += "".join(f"<circle cx='{28 + i * 16}' cy='32' r='5' fill='{c}'/>" for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")))
    body += frames + f"<path d='M1 60H849' stroke='{LINE}'/>"
    for row, (title, items) in enumerate(groups):
        y = top + row * 84
        answer = row * slot + 2.2  # the command is typed by then
        if row:
            body += f"<path d='M24 {y - 12}H826' stroke='{LINE}'/>"
        body += anim("in", text(28, y + 35, title, 15, TEXT, 700)
                     + f"<g class='row' opacity='0' style='animation-delay:{answer:.2f}s'>"
                     + text(28, y + 35, title, 15, CYAN, 700) + f"<rect x='28' y='{y + 43}' width='22' height='3' fill='{CYAN}'/></g>", row * .08)
        for i, item in enumerate(items):
            x = 160 + i * 112
            tile = box(x, y, 100, 60, 12, "#181e2b")
            tile += f"<g class='hop' style='animation-delay:{answer + i * .3:.2f}s'>" + (brand(item[0][3:], x + 37, y + 8, 26, item[2]) if item[0].startswith("si:") else icon(item[0], x + 37, y + 8, 26, *item[2:])) + "</g>" + text(x + 50, y + 50, item[1], 11, MUTED, 600, "middle")
            body += anim("in", tile, row * .08 + i * .05)
    return svg(W, height, body)


def highlights():
    body = ""
    tiles = [("CTF PLAYER", PINK, ["8th · BUET CTF 2024 Final", "5th · EWU CTF 2024 Final"]),
             ("ASK ME ABOUT", CYAN, ["Angular, Next.js, React Native,", "Python, AWS, AI automation,", "prompt engineering"]),
             ("FUN FACT", VIOLET, ["I use tabs over spaces"])]
    for i, (title, color, lines) in enumerate(tiles):
        x = i * 288
        card = box(x + .5, .5, 273, 111) + dot(x + 250, 28, 4, color, i * 1.2) + text(x + 22, 33, title, 12, color, 800, extra="letter-spacing='1.5'")
        for j, line in enumerate(lines):
            card += text(x + 22, 60 + j * 19, line, 14, TEXT, 500)
        body += anim("in", card, i * .12)
    return svg(W, 112, body)


def heading(label):
    return svg(W, 44, "<rect class='gy' x='0' y='10' width='6' height='24' rx='3' fill='url(#g)'/>"
                      + anim("in", text(18, 30, label, 22, "#8b7cf6", 800), .15))


save("hero", hero())
save("portfolio", button("Portfolio", slug="vercel"))
save("linkedin", button("LinkedIn", devicon="linkedin", color="#4aa3f0", order=1))
save("gmail", button("Gmail", slug="gmail", color="#f26d5f", order=2))
save("facebook", button("Facebook", slug="facebook", color="#5b9dff", order=3))
save("whatsapp", button("WhatsApp", slug="whatsapp", color="#3ddc84", order=4))
save("about", about())
save("stack", stack())
save("highlights", highlights())
for name, label in (("h-about", "About me"), ("h-stack", "Tech stack"), ("h-stats", "GitHub activity")):
    save(name, heading(label))
save("footer", svg(W, 70, box(.5, .5, W - 1, 69) + "<rect class='gx' x='325' y='0' width='200' height='3' fill='url(#g)'/>"
                   + text(425, 42, "Thanks for visiting!", 17, TEXT, 700, "middle")))
