#!/usr/bin/env python3
"""Generate chromedp.json, the chromedp logo as a Lottie animation.

The animation is made from the shapes of chromedp.svg, so run gen.py first
when the logo changes. The Chrome mark turns counterclockwise, once every 12
seconds, and the gear around it turns clockwise and slower, once every 18
seconds. The motion is slow, so that it stays subtle. The loop lasts 36
seconds, which is 3 turns of the mark and 2 turns of the gear, so it
repeats with no jump.

    python3 gen_lottie.py

The site at https://chromedp.dev makes the same animation from the same SVG
with scripts/logo-lottie.mjs of chromedp/chromedp-site.
"""

import json
import math
import re

FPS = 30
LOOP = 36  # seconds
FRAMES = FPS * LOOP
GEAR_TURNS = 2  # clockwise, in one loop
MARK_TURNS = 3  # counterclockwise, in one loop


def color(hex_color):
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c + c for c in h)
    n = int(h, 16)
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255, 1]


def still(k):
    return {"a": 0, "k": k}


def group(name, shapes, fill, rule=1):
    """A group of shapes with one fill. Rule 2 is even-odd."""
    return {
        "ty": "gr",
        "nm": name,
        "it": shapes
        + [
            {"ty": "fl", "c": still(color(fill)), "o": still(100), "r": rule},
            {
                "ty": "tr",
                "p": still([0, 0]),
                "a": still([0, 0]),
                "s": still([100, 100]),
                "r": still(0),
                "o": still(100),
                "sk": still(0),
                "sa": still(0),
            },
        ],
    }


def ellipse(cx, cy, r):
    return {"ty": "el", "p": still([cx, cy]), "s": still([2 * r, 2 * r]), "d": 1}


def path(v, i, o):
    return {"ty": "sh", "ks": still({"c": True, "v": v, "i": i, "o": o})}


def wedge(cx, cy, r, p1, p2):
    """A piece of a pie: a line from the center to p1, an arc clockwise to p2,
    and a line back. Lottie has no arcs, so the arc is cubic curves of at most
    90 degrees each."""
    a1 = math.atan2(p1[1] - cy, p1[0] - cx)
    delta = math.atan2(p2[1] - cy, p2[0] - cx) - a1
    while delta <= 0:
        delta += 2 * math.pi
    n = math.ceil(delta / (math.pi / 2))
    step = delta / n
    k = 4 / 3 * math.tan(step / 4) * r
    v, i, o = [[cx, cy]], [[0, 0]], [[0, 0]]
    for j in range(n + 1):
        t = a1 + j * step
        v.append([cx + r * math.cos(t), cy + r * math.sin(t)])
        tan = [-math.sin(t), math.cos(t)]
        i.append([0, 0] if j == 0 else [-k * tan[0], -k * tan[1]])
        o.append([0, 0] if j == n else [k * tan[0], k * tan[1]])
    return path(v, i, o)


def layer(ind, name, shapes, degrees, center):
    """A layer that turns by degrees in one loop, around the center."""
    return {
        "ddd": 0,
        "ind": ind,
        "ty": 4,
        "nm": name,
        "sr": 1,
        "ks": {
            "o": still(100),
            "r": {
                "a": 1,
                "k": [
                    {"t": 0, "s": [0], "o": {"x": [0], "y": [0]}, "i": {"x": [1], "y": [1]}},
                    {"t": FRAMES, "s": [degrees]},
                ],
            },
            "p": still(center + [0]),
            "a": still(center + [0]),
            "s": still([100, 100, 100]),
        },
        "ao": 0,
        "shapes": shapes,
        "ip": 0,
        "op": FRAMES,
        "st": 0,
        "bm": 0,
    }


def nums(s):
    return [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)]


def main():
    svg = open("chromedp.svg").read()
    _, _, width, height = nums(re.search(r'viewBox="([^"]+)"', svg).group(1))
    center = [width / 2, height / 2]

    # The gear: one path of straight lines, and a circle that the even-odd
    # rule cuts out of it.
    m = re.search(r'<path fill="(#[0-9A-Fa-f]+)" fill-rule="evenodd" d="([^"]+)"', svg)
    outline, hole = re.split(r" (?=M)", m.group(2), maxsplit=1)
    pts = nums(outline)
    points = [[pts[j], pts[j + 1]] for j in range(0, len(pts), 2)]
    zero = [[0, 0] for _ in points]
    hole_r = nums(hole)[3]
    gear = group("gear", [path(points, zero, zero), ellipse(center[0], center[1], hole_r)], m.group(1), 2)

    # The Chrome mark: three pieces of a pie, then the white and the blue
    # circles on them. Lottie draws the first shape of a layer on top.
    pieces = []
    for fill, d in re.findall(r'<path fill="(#[0-9A-Fa-f]+)" d="M([^"]+)Z"/>', svg):
        cx, cy, x1, y1, r, *_, x2, y2 = nums(d)
        pieces.append(group(f"piece {fill}", [wedge(cx, cy, r, [x1, y1], [x2, y2])], fill))
    circles = [
        group(f"circle {fill}", [ellipse(float(cx), float(cy), float(r))], fill)
        for cx, cy, r, fill in re.findall(
            r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)" fill="(#[0-9A-Fa-f]+)"/>', svg
        )
    ]
    if len(pieces) != 3 or len(circles) != 2:
        raise SystemExit(f"chromedp.svg: want 3 pieces and 2 circles, got {len(pieces)} and {len(circles)}")

    anim = {
        "v": "5.12.0",
        "fr": FPS,
        "ip": 0,
        "op": FRAMES,
        "w": width,
        "h": height,
        "nm": "chromedp",
        "ddd": 0,
        "assets": [],
        "layers": [
            layer(1, "chrome", circles[::-1] + pieces, -360 * MARK_TURNS, center),
            layer(2, "gear", [gear], 360 * GEAR_TURNS, center),
        ],
    }
    with open("chromedp.json", "w") as f:
        json.dump(anim, f, separators=(",", ":"))
    print(f"wrote chromedp.json: {FRAMES} frames at {FPS} frames per second")


if __name__ == "__main__":
    main()
