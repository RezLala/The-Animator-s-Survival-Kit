"""Small drawing kit shared by the practice files: sheets, spacing charts and simple practice mouths and heads.

Needs Python 3 and Pillow. Everything is drawn at twice the size and scaled down for smooth lines.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

PAPER = (247, 244, 236)
INK = (32, 32, 36)
SOFT = (150, 146, 138)
BLUE = (80, 132, 196)
RED = (200, 62, 48)
FILL = (255, 253, 248)
S = 2  # supersample
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drawings")


def font(size, bold=False):
    names = ["arialbd.ttf" if bold else "arial.ttf", "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size * S)
        except OSError:
            pass
    return ImageFont.load_default(size * S)


def mix(a, b, t):
    return a + (b - a) * t


def shade(colour, amount):
    """Fade a colour toward the paper. 0 keeps it, 1 is paper."""
    return tuple(round(mix(c, p, amount)) for c, p in zip(colour, PAPER))


def ease(t):
    """Slow out and slow in. Values outside 0 to 1 are held at the ends."""
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class Sheet:
    def __init__(self, title, note, width=1920, height=1080):
        self.w, self.h = width, height
        self.im = Image.new("RGB", (width * S, height * S), PAPER)
        self.d = ImageDraw.Draw(self.im)
        self.text((48, 30), title, 40, bold=True)
        self.text((48, 84), note, 22, SOFT)

    def line(self, pts, colour=INK, width=4):
        p = [(x * S, y * S) for x, y in pts]
        self.d.line(p, fill=colour, width=width * S, joint="curve")
        r = width * S / 2
        for x, y in (p[0], p[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=colour)

    def shape(self, pts, colour=INK, width=4, fill=FILL):
        """A closed outline with a fill. Width 0 draws the fill alone."""
        pts = list(pts)
        if fill:
            self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill)
        if width:
            self.line(pts + [pts[0]], colour, width)

    def oval(self, x, y, rx, ry, colour=INK, width=4, fill=FILL):
        self.shape(oval_points(x, y, rx, ry), colour, width, fill)

    def text(self, xy, s, size=22, colour=INK, bold=False, anchor="la"):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size, bold), fill=colour, anchor=anchor)

    def chart(self, x, y, width, positions, label="", names=None):
        """Spacing chart: one tick for each drawing, placed by how far along the move it is (0 to 1)."""
        self.line([(x, y), (x + width, y)], INK, 2)
        for i, p in enumerate(positions):
            px = x + p * width
            self.line([(px, y - 9), (px, y + 9)], INK, 2)
            self.text((px, y + 16), str(names[i] if names else i + 1), 16, anchor="ma")
        if label:
            self.text((x, y - 34), label, 18)

    def save(self, name):
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, name)
        self.im.resize((self.w, self.h), Image.LANCZOS).save(path, quality=92)
        print("wrote", os.path.normpath(path))


def oval_points(x, y, rx, ry, steps=72):
    return [(x + rx * math.cos(math.tau * i / steps), y + ry * math.sin(math.tau * i / steps)) for i in range(steps)]


def curve(a, b, bend, steps=24):
    """A curve from a to b. A positive bend sags downwards, a negative one arches upwards."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        pts.append((mix(a[0], b[0], t), mix(a[1], b[1], t) + bend * 4 * t * (1 - t)))
    return pts


def front_mouth(sheet, x, y, w, gape=0.0, pucker=0.0, bite=False):
    """A mouth seen from the front. gape opens it (0 to 1), pucker rounds it, bite rests the top teeth on the lip."""
    half = w / 2 * (1 - 0.55 * pucker)
    left, right = (x - half, y), (x + half, y)
    if gape < 0.04:
        sheet.line(curve(left, right, w * 0.03), INK, 4)
        sheet.line(curve((x - half * 0.6, y + w * 0.17), (x + half * 0.6, y + w * 0.17), w * 0.08), SOFT, 3)
        if bite:
            for i in range(-2, 2):
                sheet.shape([(x + i * w * 0.1, y - 2), (x + (i + 1) * w * 0.1, y - 2),
                             (x + (i + 1) * w * 0.1, y + w * 0.1), (x + i * w * 0.1, y + w * 0.1)], INK, 2)
        return
    deep = gape * w * 0.62
    upper = curve(left, right, -deep * (0.18 + 0.3 * pucker))
    lower = curve(right, left, deep)
    sheet.shape(upper + lower, INK, 0, shade(INK, 0.2))
    teeth = curve(left, right, -deep * (0.18 + 0.3 * pucker) + min(deep * 0.35, w * 0.09))
    sheet.shape(curve(left, right, -deep * (0.18 + 0.3 * pucker)) + teeth[::-1], INK, 0, FILL)
    sheet.line(upper, INK, 4)
    sheet.line(lower, INK, 4)


def front_face(sheet, x, y, r, gape=0.0, pucker=0.0, bite=False):
    """The practice character seen from the front: only the mouth changes."""
    sheet.oval(x, y, r, r * 1.15, INK, 4)
    for side in (-1, 1):
        sheet.oval(x + side * r * 0.36, y - r * 0.34, r * 0.07, r * 0.09, INK, 1, INK)
    sheet.line([(x, y - r * 0.18), (x - r * 0.1, y + r * 0.1), (x + r * 0.06, y + r * 0.12)], INK, 3)
    front_mouth(sheet, x, y + r * 0.45, r * 1.05, gape, pucker, bite)


def smooth(points, steps=8):
    """A rounded line through the points (Catmull-Rom)."""
    ends = [points[0]] + list(points) + [points[-1]]
    out = []
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        for i in range(steps):
            t = i / steps
            out.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t
                                    + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)))
    return out + [points[-1]]


def profile(sheet, x, y, r, gape=0.0, tongue=None, colour=INK, width=4):
    """A head in profile facing right. The nose and top lip stay put; the jaw drops as gape rises.

    tongue is None (not shown), "up" (behind the top teeth) or "down" (on the floor of the mouth).
    """
    def p(u, v):
        return (x + u * r, y + v * r)

    drop = gape * 0.75
    corner = (-0.16, 0.26)
    lip_up, lip_low = (0.5, 0.18), (0.46, 0.25 + drop)
    brow = smooth([p(-0.1, -1.05), p(0.2, -0.78), p(0.3, -0.52)])
    nose = smooth([p(0.3, -0.52), p(0.62, -0.5), p(0.92, -0.32), p(0.88, -0.1), p(0.6, -0.05), p(0.36, -0.08)])
    lip = smooth([p(0.36, -0.08), p(0.42, 0.06), p(*lip_up)])
    jaw = smooth([p(*lip_low), p(0.34, 0.38 + drop), p(0.34, 0.56 + drop), p(0.14, 0.72 + drop),
                  p(-0.12, 0.74 + drop * 0.85), p(-0.14, 1.0 + drop * 0.5), p(-0.02, 1.35 + drop * 0.3)])
    roof = curve(p(*lip_up), p(*corner), r * 0.03)
    floor = curve(p(*corner), p(*lip_low), r * (0.02 + 0.12 * gape))
    if gape > 0.04 or tongue:
        sheet.shape(roof + floor, colour, 0, shade(INK, 0.72))
    if tongue:
        assert tongue in ("up", "down")
        if tongue == "up":
            sheet.oval(*p(0.17, 0.34), r * 0.21, r * 0.08, RED, 3, shade(RED, 0.5))
        else:  # lie along the floor of the mouth, just inside the lower line
            line = curve(corner, lip_low, 0.02 + 0.12 * gape)
            (u0, v0), (u, v), (u1, v1) = line[7], line[13], line[19]
            lean = math.atan2(v1 - v0, u1 - u0)
            u, v = u + math.sin(lean) * 0.09, v - math.cos(lean) * 0.09
            sheet.shape([p(u + 0.2 * math.cos(a) * math.cos(lean) - 0.07 * math.sin(a) * math.sin(lean),
                           v + 0.2 * math.cos(a) * math.sin(lean) + 0.07 * math.sin(a) * math.cos(lean))
                         for a in (math.tau * i / 36 for i in range(36))], RED, 3, shade(RED, 0.5))
        for i in range(3):  # top teeth, fixed to the skull
            sheet.shape([p(0.18 + i * 0.09, 0.22), p(0.26 + i * 0.09, 0.21), p(0.26 + i * 0.09, 0.33),
                         p(0.18 + i * 0.09, 0.34)], colour, 2)
    for part in (brow, nose, lip, roof, floor, jaw):
        sheet.line(part, colour, width)
    sheet.oval(*p(0.14, -0.62), r * 0.055, r * 0.085, colour, 1, colour)
