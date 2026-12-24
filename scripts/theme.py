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


def svg(width, height, body, gap=12):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height + gap}' viewBox='0 0 {width} {height + gap}' "
            f"font-family=\"{FONT}\"><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='0'>"
            f"<stop offset='0' stop-color='{VIOLET}'/><stop offset='1' stop-color='{CYAN}'/></linearGradient></defs>{MOTION}"
            f"{body}</svg>")


def save(name, content):
    with open(f"assets/{name}.svg", "w", encoding="utf-8") as f:
        f.write(content)
