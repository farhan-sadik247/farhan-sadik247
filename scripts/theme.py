"""Shared look for every profile card."""
from html import escape

W = 850
CARD, LINE, TEXT, MUTED = "#11151f", "#283044", "#e6edf3", "#93a0b4"
VIOLET, CYAN, PINK = "#8b5cf6", "#22d3ee", "#f472b6"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Roboto,Ubuntu,Arial,sans-serif"


def text(x, y, value, size=14, color=TEXT, weight=400, anchor="start", extra=""):
    return (f"<text x='{x}' y='{y}' font-size='{size}' font-weight='{weight}' fill='{color}' "
            f"text-anchor='{anchor}' {extra}>{escape(str(value))}</text>")


def box(x, y, w, h, r=16, fill=CARD, stroke=LINE):
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='{fill}' stroke='{stroke}'/>"


def svg(width, height, body, gap=12):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height + gap}' viewBox='0 0 {width} {height + gap}' "
            f"font-family=\"{FONT}\"><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='0'>"
            f"<stop offset='0' stop-color='{VIOLET}'/><stop offset='1' stop-color='{CYAN}'/></linearGradient></defs>"
            f"{body}</svg>")


def save(name, content):
    with open(f"assets/{name}.svg", "w", encoding="utf-8") as f:
        f.write(content)
