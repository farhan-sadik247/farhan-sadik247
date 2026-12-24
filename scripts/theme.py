"""Shared look for every profile card."""
from html import escape

W = 850
CARD, LINE, TEXT, MUTED = "#11151f", "#283044", "#e6edf3", "#93a0b4"
VIOLET, CYAN, PINK = "#8b5cf6", "#22d3ee", "#f472b6"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Roboto,Ubuntu,Arial,sans-serif"

# Shared motion. The resting state is always the finished card, so nothing is lost when motion is off.
MOTION = """<style>@media (prefers-reduced-motion:no-preference){
.in{animation:in 1.3s cubic-bezier(.16,1,.3,1) backwards}
.gx,.gy{transform-box:fill-box;animation:gx 1.8s cubic-bezier(.16,1,.3,1) backwards}
.gx{transform-origin:left}.gy{transform-origin:bottom;animation-name:gy}
.ring{transform-box:fill-box;transform-origin:center;animation:ring 5s steps(16) infinite backwards}
@keyframes in{from{opacity:0;transform:translateY(var(--rise,14px))}}
@keyframes gx{from{transform:scaleX(0)}}
@keyframes gy{from{transform:scaleY(0)}}
@keyframes ring{0%{opacity:.8;transform:scale(1)}60%,100%{opacity:0;transform:scale(2.8)}}
}</style>"""


def anim(cls, body, delay=0.0, rise=14):
    return f"<g class='{cls}' style='--rise:{rise}px;animation-delay:{delay * 2:.2f}s'>{body}</g>"


def dot(cx, cy, r, color, delay=0.0):
    """A dot with a soft ring pulsing out of it."""
    return (f"<circle class='ring' style='animation-delay:{delay:.2f}s' cx='{cx}' cy='{cy}' r='{r}' fill='{color}' opacity='0'/>"
            f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='{color}'/>")


def text(x, y, value, size=14, color=TEXT, weight=400, anchor="start", extra=""):
    return (f"<text x='{x}' y='{y}' font-size='{size}' font-weight='{weight}' fill='{color}' "
            f"text-anchor='{anchor}' {extra}>{escape(str(value))}</text>")


def box(x, y, w, h, r=16, fill=CARD, stroke=LINE):
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='{fill}' stroke='{stroke}'/>"


ICONS = {
    "pulse": "M3 12h4l3-8 4 16 3-8h4",
    "flame": "M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0"
             "c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z",
    "trophy": "M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18M4 22h16M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"
              "M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22M18 2H6v7a6 6 0 0 0 12 0V2Z",
    "heart": "M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z",
    "layers": "M12 2 2 7l10 5 10-5-10-5ZM2 12l10 5 10-5M2 17l10 5 10-5",
    "sparkle": "M12 3l1.9 5.8a2 2 0 0 0 1.3 1.3L21 12l-5.8 1.9a2 2 0 0 0-1.3 1.3L12 21l-1.9-5.8a2 2 0 0 0-1.3-1.3L3 12l5.8-1.9a2 2 0 0 0 1.3-1.3Z",
    "chat": "M7.9 20A9 9 0 1 0 4 16.1L2 22Z",
    "code": "M16 18l6-6-6-6M8 6l-6 6 6 6",
}


def panel(i, h, icon, label, color):
    """Card number i (0-2) of a row: tinted, with a gradient border, an icon badge and a title."""
    x = i * 288
    return (f"<linearGradient id='t{i}' x1='0' y1='0' x2='1' y2='1'><stop stop-color='{color}' stop-opacity='.2'/>"
            f"<stop offset='.55' stop-color='{color}' stop-opacity='.02'/></linearGradient>"
            f"<linearGradient id='b{i}' x1='0' y1='0' x2='1' y2='1'><stop stop-color='{color}' stop-opacity='.8'/>"
            f"<stop offset='.5' stop-color='{LINE}'/></linearGradient>"
            + box(x + .5, .5, 273, h, 20) + box(x + .5, .5, 273, h, 20, f"url(#t{i})", f"url(#b{i})")
            + f"<rect x='{x + 20}' y='18' width='34' height='34' rx='10' fill='{color}' fill-opacity='.16'/>"
            f"<path class='icon-{icon}' transform='translate({x + 28} 26) scale(.75)' d='{ICONS[icon]}' fill='none' stroke='{color}' "
            "stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'/>"
            + text(x + 66, 40, label, 14, TEXT, 600))


def svg(width, height, body, gap=12):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height + gap}' viewBox='0 0 {width} {height + gap}' "
            f"font-family=\"{FONT}\"><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='0'>"
            f"<stop offset='0' stop-color='{VIOLET}'/><stop offset='1' stop-color='{CYAN}'/></linearGradient></defs>{MOTION}"
            f"{body}</svg>")


def save(name, content):
    with open(f"assets/{name}.svg", "w", encoding="utf-8") as f:
        f.write(content)
