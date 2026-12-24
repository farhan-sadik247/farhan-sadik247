"""Builds the static cards. Edit the text here, then run:  python scripts/build.py <path to node_modules>"""
import base64
import re
import sys

from theme import CARD, CYAN, LINE, MUTED, PINK, TEXT, VIOLET, W, box, save, svg, text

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


def hero():
    lines = ["Building healthcare web apps", "Angular • Next.js • Python • AWS",
             "Cross-platform apps with React Native", "Exploring AI automation"]
    css = ("<style>.l{opacity:0;animation:s 12s infinite}@keyframes s{0%{opacity:0;transform:translateY(8px)}"
           "4%,22%{opacity:1;transform:none}25%,100%{opacity:0}}.o{animation:f 9s ease-in-out infinite alternate}"
           "@keyframes f{to{transform:translate(40px,14px)}}</style>")
    body = css + "<clipPath id='c'><rect width='850' height='260' rx='20'/></clipPath><g clip-path='url(#c)'>"
    body += "<rect width='850' height='260' fill='#0b0e17'/>"
    for i, (cx, cy, color) in enumerate(((700, 30, VIOLET), (800, 240, CYAN), (60, 270, PINK))):
        body += (f"<radialGradient id='r{i}'><stop offset='0' stop-color='{color}' stop-opacity='.5'/>"
                 f"<stop offset='1' stop-color='{color}' stop-opacity='0'/></radialGradient>"
                 f"<circle class='o' cx='{cx}' cy='{cy}' r='210' fill='url(#r{i})'/>")
    body += text(48, 70, "Assalamualaikum! 👋  I'm", 17, MUTED, 500)
    body += text(46, 128, "Md. Farhan Sadik", 52, "#ffffff", 800, extra="letter-spacing='-1'")
    body += "<rect x='48' y='146' width='88' height='5' rx='2.5' fill='url(#g)'/>"
    body += text(48, 186, "Full-Stack Developer  •  Cloud  •  AI Automation", 19, TEXT, 600)
    for i, line in enumerate(lines):
        body += f"<g class='l' style='animation-delay:{i * 3}s'>{text(48, 222, '› ' + line, 16, CYAN, 500)}</g>"
    return svg(W, 260, body + "</g>")


def button(label, slug=None, devicon=None, color="#fff", width=150):
    body = box(.5, .5, width - 1, 43, 22)
    total = 18 + 9 + len(label) * 7.8
    x = (width - total) / 2
    body += brand(slug, x, 13, 18, color) if slug else icon(devicon, x, 13, 18, "plain", color)
    return svg(width, 44, body + text(x + 27, 27, label, 14, TEXT, 600), gap=0)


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
        body += box(x + .5, .5, 273, 209) + f"<circle cx='{x + 26}' cy='34' r='6' fill='{color}'/>"
        body += text(x + 42, 40, title, 17, TEXT, 700)
        y = 72
        for line in lines:
            if line:
                body += text(x + 20, y, line, 13, MUTED)
                y += 20
            else:
                y += 9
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
    height = 24 + len(groups) * 84
    body = box(.5, .5, W - 1, height - 1)
    for row, (title, items) in enumerate(groups):
        y = 24 + row * 84
        if row:
            body += f"<path d='M24 {y - 12}H826' stroke='{LINE}'/>"
        body += text(28, y + 35, title, 15, TEXT, 700)
        for i, item in enumerate(items):
            x = 160 + i * 112
            body += box(x, y, 100, 60, 12, "#181e2b")
            body += (brand(item[0][3:], x + 37, y + 8, 26, item[2]) if item[0].startswith("si:") else icon(item[0], x + 37, y + 8, 26, *item[2:])) + text(x + 50, y + 50, item[1], 11, MUTED, 600, "middle")
    return svg(W, height, body)


def highlights():
    body = ""
    tiles = [("CTF PLAYER", PINK, ["8th · BUET CTF 2024 Final", "5th · EWU CTF 2024 Final"]),
             ("ASK ME ABOUT", CYAN, ["Angular, Next.js, React Native,", "Python, AWS, AI automation,", "prompt engineering"]),
             ("FUN FACT", VIOLET, ["I use tabs over spaces"])]
    for i, (title, color, lines) in enumerate(tiles):
        x = i * 288
        body += box(x + .5, .5, 273, 111) + text(x + 22, 33, title, 12, color, 800, extra="letter-spacing='1.5'")
        for j, line in enumerate(lines):
            body += text(x + 22, 60 + j * 19, line, 14, TEXT, 500)
    return svg(W, 112, body)


def heading(label):
    return svg(W, 44, f"<rect x='0' y='10' width='6' height='24' rx='3' fill='url(#g)'/>"
                      + text(18, 30, label, 22, "#8b7cf6", 800))


save("hero", hero())
save("portfolio", button("Portfolio", slug="vercel"))
save("linkedin", button("LinkedIn", devicon="linkedin", color="#4aa3f0"))
save("gmail", button("Gmail", slug="gmail", color="#f26d5f"))
save("facebook", button("Facebook", slug="facebook", color="#5b9dff"))
save("whatsapp", button("WhatsApp", slug="whatsapp", color="#3ddc84"))
save("about", about())
save("stack", stack())
save("highlights", highlights())
for name, label in (("h-about", "About me"), ("h-stack", "Tech stack"), ("h-stats", "GitHub activity")):
    save(name, heading(label))
save("footer", svg(W, 70, box(.5, .5, W - 1, 69) + "<rect x='325' y='0' width='200' height='3' fill='url(#g)'/>"
                   + text(425, 42, "Thanks for visiting!", 17, TEXT, 700, "middle")))
