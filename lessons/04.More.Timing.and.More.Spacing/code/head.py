"""A round cartoon head that can turn: its features sit on a ball, so every angle keeps its form.

turn is in degrees: -90 faces left, 0 faces us, 90 faces right.
"""
import math

from kit import INK

NOSE = 1.13  # how far the nose tip stands out, in head radii


def features(turn, r):
    """Where the parts land on screen, measured from the middle of the head."""
    a = math.radians(turn)
    eyes = []
    for side in (-24, 24):
        at = math.radians(turn + side)
        if math.cos(at) > -0.05:  # on the side we can see
            eyes.append((r * 0.86 * math.sin(at), -r * 0.22))
    nose = (r * (1.0 + (NOSE - 1.0) * abs(math.sin(a))) * math.sin(a), r * 0.08)
    mouth = []
    for i in range(-30, 31, 6):
        at = math.radians(turn + i)
        if math.cos(at) > -0.05:
            mouth.append((r * 0.82 * math.sin(at), r * (0.52 - 0.16 * (i / 30) ** 2)))
    return {"eyes": eyes, "nose": nose, "mouth": mouth}


def draw(sheet, x, y, r, turn, colour=INK, shut=False, fill=None):
    parts = features(turn, r)
    sheet.oval(x, y, r, r * 0.9, colour, 3, fill)
    nx, ny = parts["nose"]
    sheet.oval(x + nx, y + ny, r * 0.17, r * 0.14, colour, 3)
    for ex, ey in parts["eyes"]:
        if shut:
            sheet.line([(x + ex - r * 0.09, y + ey), (x + ex + r * 0.09, y + ey)], colour, 3)
        else:
            sheet.oval(x + ex, y + ey, r * 0.05, r * 0.08, colour, 2, colour)
    if len(parts["mouth"]) > 1:
        sheet.line([(x + mx, y + my) for mx, my in parts["mouth"]], colour, 3)
