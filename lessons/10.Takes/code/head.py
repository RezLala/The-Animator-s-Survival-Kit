"""Our practice character for the head takes: a round head with two feelers, drawn from a few numbers.

A pose is a dictionary. stretch is how tall the head is against how wide, and the area never changes.
"""
import math

from kit import FILL, INK, RED, mix, shade

SIZE = 62  # radius of the head at rest


def pose(stretch=1.0, y=0.0, eyes=1.0, mouth=0.0, nose=0.0, x=0.0, tilt=0.0, look=0.0):
    """y and x move the middle of the head (up is positive y). eyes and mouth run from 0 shut to 1 open.

    nose drops the nose down the face, 0 to 1. tilt leans the head, in degrees, positive to the right.
    look slides the face across the head, -1 left to 1 right.
    """
    return dict(stretch=stretch, y=y, eyes=eyes, mouth=mouth, nose=nose, x=x, tilt=tilt, look=look)


def between(a, b, t):
    """A drawing t of the way from pose a to pose b. t comes from the spacing chart."""
    return {key: mix(a[key], b[key], t) for key in a}


def radii(p):
    """(half width, half height). Their product is always SIZE squared."""
    k = math.sqrt(p["stretch"])
    return SIZE / k, SIZE * k


def draw(sheet, x, floor, p, colour=INK, width=4, fill=FILL, scale=1.0, shoulders=True):
    """floor is the line the shoulders sit on. shoulders=False draws the head alone."""
    rx, ry = (r * scale for r in radii(p))
    cx = x + p["x"] * scale
    cy = floor - (74 + p["y"]) * scale
    lean = math.radians(p["tilt"])

    def at(u, v):
        """A point on the head: u across, v down, both as part of the radius. The lean turns it."""
        px, py = u * rx, v * ry
        return (cx + px * math.cos(lean) - py * math.sin(lean), cy + px * math.sin(lean) + py * math.cos(lean))

    thin = max(2, width - 1)
    # shoulders, then the neck, which reaches from them to the chin
    for side in (-1, 1) if shoulders else ():
        sheet.line([(x + side * 74 * scale, floor + 8 * scale), (x + side * 46 * scale, floor - 18 * scale),
                    at(side * 0.45, 0.8)], colour, width)
    # feelers trail the head: long when it is stretched
    for side in (-1, 1):
        base, mid = at(side * 0.28, -0.93), at(side * 0.42, -1.22)
        tip = at(side * 0.62, -1.34)
        sheet.line([base, mid, tip], colour, thin)
        sheet.oval(*tip, 8 * scale, 8 * scale, colour, thin, fill and colour)
    sheet.shape([at(math.cos(math.tau * i / 72), math.sin(math.tau * i / 72)) for i in range(72)],
                colour, width, fill)
    turn = 0.34 * p["look"]
    for side in (-1, 1):
        ex, ey = side * 0.34 + turn, -0.26
        if p["eyes"] < 0.2:  # squeezed shut
            sheet.line([at(ex - 0.2, ey - 0.02 * side), at(ex, ey + 0.05), at(ex + 0.2, ey + 0.02 * side)],
                       colour, thin)
        else:
            open_ = p["eyes"]
            ring = [at(ex + 0.17 * math.cos(math.tau * i / 36), ey + 0.17 * open_ * math.sin(math.tau * i / 36))
                    for i in range(36)]
            sheet.shape(ring, colour, thin, fill)
            sheet.oval(*at(ex, ey), 4.5 * scale, 4.5 * scale, colour, 1, colour)
    drop = 0.02 + 0.68 * p["nose"]
    nose = [at(turn * 1.35 + 0.15 * math.cos(math.tau * i / 36), drop + 0.12 * math.sin(math.tau * i / 36)) for i in range(36)]
    my = 0.5
    if p["mouth"] < 0.12:
        sheet.line([at(turn - 0.3, my - 0.02), at(turn, my + 0.07), at(turn + 0.3, my - 0.02)], colour, thin)
    else:
        hole = [at(turn + 0.22 * math.cos(math.tau * i / 36), my + 0.27 * p["mouth"] * math.sin(math.tau * i / 36))
                for i in range(36)]
        sheet.shape(hole, colour, thin, shade(colour, 0.35) if fill else fill)
    sheet.shape(nose, colour, thin, fill)
    return (cx, cy, rx, ry)


def exposure(holds):
    """[(drawing, frames held), ...] to one entry a frame."""
    return [d for d, n in holds for _ in range(n)]


def chain(keys, charts):
    """Drawings from key poses and spacing charts.

    keys is a list of poses. charts has one entry for each leg: the fraction of the way each in-between
    sits, in order. Returns (drawings, numbers of the keys). Drawing 1 is the first.
    """
    drawings, numbers = [keys[0]], [1]
    for a, b, chart in zip(keys, keys[1:], charts):
        drawings += [between(a, b, t) for t in chart] + [b]
        numbers.append(len(drawings))
    return drawings, numbers


def strip(sheet, y, drawings, keys, colour=INK, left=60, width=1800):
    """All the drawings side by side, keys dark and numbered in red."""
    step = width / len(drawings)
    for i, p in enumerate(drawings):
        key = i + 1 in keys
        x = left + step * (i + 0.5)
        draw(sheet, x, y, p, colour if key else shade(colour, 0.25), 4 if key else 3, scale=min(0.9, step / 175))
        sheet.text((x, y + 34), str(i + 1), 26 if key else 20, RED if key else INK, key, "ma")


def charts_row(sheet, y, keys, charts, names, left=100, width=1720):
    """The spacing chart for each leg, side by side."""
    step = width / len(charts)
    for k, (chart, name) in enumerate(zip(charts, names)):
        first, last = keys[k], keys[k + 1]
        sheet.chart(left + k * step, y, step - 90, [0.0] + list(chart) + [1.0], f"{name}: {first} to {last}",
                    list(range(first, last + 1)))
