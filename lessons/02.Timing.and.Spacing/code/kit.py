"""Small drawing kit shared by the practice files: sheets, spacing charts and frame graphs.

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
        last, end = -1e9, x + positions[-1] * width
        for i, p in enumerate(positions):
            px = x + p * width
            self.line([(px, y - 9), (px, y + 9)], INK, 2)
            final = i == len(positions) - 1
            if final or (px - last >= 24 and end - px >= 24):  # skip numbers that would collide
                self.text((px, y + 16), str(names[i] if names else i + 1), 16, anchor="ma")
                last = px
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


def toward(x, y, angle, length):
    """The point length away from (x, y). Angles are in degrees: 0 is to the right, 90 is up."""
    a = math.radians(angle)
    return (x + length * math.cos(a), y - length * math.sin(a))


def graph(sheet, x, y, width, height, values, lo, hi, colour=INK, slots=None, numbers=None):
    """Where the thing is, frame by frame. values run from lo (bottom) to hi (top); (x, y) is the top left.

    slots sets how many frames the width stands for, so that two graphs can share one scale.
    numbers writes a drawing number under each frame.
    """
    slots = slots or len(values)
    pts = [(x + width * i / max(1, slots - 1), y + height * (hi - v) / (hi - lo)) for i, v in enumerate(values)]
    sheet.line(pts, colour, 3)
    for px, py in pts:
        sheet.oval(px, py, 4, 4, colour, 1, colour)
    if numbers:
        for (px, _), n in zip(pts, numbers):
            sheet.text((px, y + height + 14), str(n), 15, colour, anchor="ma")
    return pts
