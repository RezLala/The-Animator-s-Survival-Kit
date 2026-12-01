"""Small drawing kit shared by the practice files: sheets, a simple hopper character, timing charts.

Needs Python 3 and Pillow. Everything is drawn at twice the size and scaled down for smooth lines.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

PAPER = (247, 244, 236)
INK = (32, 32, 36)
SOFT = (170, 166, 158)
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
    """Slow out and slow in."""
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

    def oval(self, x, y, rx, ry, colour=INK, width=4, fill=FILL, angle=0.0):
        a = math.radians(angle)
        pts = []
        for i in range(73):
            t = math.tau * i / 72
            u, v = rx * math.cos(t), ry * math.sin(t)
            pts.append((x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)))
        if fill:
            self.d.polygon([(px * S, py * S) for px, py in pts], fill=fill)
        self.line(pts, colour, width)

    def text(self, xy, s, size=22, colour=INK, bold=False, anchor="la"):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size, bold), fill=colour, anchor=anchor)

    def number(self, x, y, n, key=False, colour=INK):
        """A drawing number. Keys are circled."""
        self.text((x, y), str(n), 22, colour, key, "mm")
        if key:
            self.oval(x, y, 19, 19, RED, 3, None)

    def chart(self, x, y, width, positions, circled=(), label="", names=None):
        """Spacing chart: one tick for each drawing, placed by how far along the move it is (0 to 1)."""
        self.line([(x, y), (x + width, y)], INK, 2)
        for i, p in enumerate(positions):
            px = x + p * width
            name = names[i] if names else i + 1
            big = name in circled
            self.line([(px, y - (14 if big else 8)), (px, y + (14 if big else 8))], RED if big else INK, 3 if big else 2)
            self.text((px, y + (24 if i % 2 == 0 else 44)), str(name), 15, RED if big else INK, big, "ma")
        if label:
            self.text((x, y - 42), label, 20, INK)

    def save(self, name):
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, name)
        self.im.resize((self.w, self.h), Image.LANCZOS).save(path, quality=92)
        print("wrote", os.path.normpath(path))


def knee(hip, foot, upper, lower, bend=1):
    """Two bone leg: where the knee goes for a hip and a foot. Returns knee and foot."""
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]
    d = max(1e-6, math.hypot(dx, dy))
    reach = min(d, upper + lower - 0.01)
    if reach < d:
        foot = (hip[0] + dx / d * reach, hip[1] + dy / d * reach)
    a = math.acos(max(-1, min(1, (upper ** 2 + reach ** 2 - lower ** 2) / (2 * upper * reach))))
    base = math.atan2(dy, dx) - bend * a
    return (hip[0] + upper * math.cos(base), hip[1] + upper * math.sin(base)), foot


def chain(root, lengths, angles):
    """Joint chain. Angles are in degrees, each one measured from the screen's right, downwards positive."""
    pts = [root]
    for length, ang in zip(lengths, angles):
        x, y = pts[-1]
        pts.append((x + length * math.cos(math.radians(ang)), y + length * math.sin(math.radians(ang))))
    return pts


def hopper(sheet, pose, ground, colour=INK, scale=1.0, width=4, fill=FILL, tail=None):
    """The practice character. pose: x, lift, squash, lean, arm, nod, feet (x offset, height)."""
    k = scale
    x, squash = pose["x"], pose["squash"]
    foot_x, foot_h = pose.get("feet", (0, 0))
    foot = (x + foot_x * k, ground - foot_h * k)
    hip = (x, ground - (62 * squash + pose["lift"]) * k)
    for side, c in ((-1, shade(colour, 0.45)), (1, colour)):
        f = (foot[0] + side * 12 * k, foot[1])
        h = (hip[0] + side * 8 * k, hip[1])
        kn, f = knee(h, f, 38 * k, 38 * k, 1)
        sheet.line([h, kn, f, (f[0] + 20 * k, f[1])], c, width)
    lean = math.radians(pose["lean"])
    ry = 50 * k * squash
    rx = 36 * k / math.sqrt(squash)  # keeps the volume close to constant
    body = (hip[0] + math.sin(lean) * ry, hip[1] - math.cos(lean) * ry + 8 * k)
    if tail:
        sheet.line(tail, colour, max(2, width - 1))
        sheet.oval(*tail[-1], 8 * k, 8 * k, colour, width, fill)
    sheet.oval(body[0], body[1], rx, ry, colour, width, fill, pose["lean"])
    nod = math.radians(pose["lean"] + pose["nod"])
    head = (body[0] + math.sin(nod) * (ry + 24 * k), body[1] - math.cos(nod) * (ry + 24 * k))
    sheet.oval(*head, 27 * k, 27 * k, colour, width, fill)
    sheet.oval(head[0] + 13 * k, head[1] - 4 * k, 3 * k, 5 * k, colour, 3, colour)
    sheet.line([(head[0] + 25 * k, head[1] + 2 * k), (head[0] + 38 * k, head[1] + 8 * k), (head[0] + 24 * k, head[1] + 13 * k)], colour, width)
    shoulder = (body[0] + 6 * k, body[1] - ry * 0.35)
    arm = chain(shoulder, [34 * k, 32 * k], [pose["arm"], pose["arm"] - pose.get("elbow", 35)])
    sheet.line(arm, colour, width)
    sheet.oval(*arm[-1], 7 * k, 7 * k, colour, width, fill)
    return {"hip": hip, "body": body, "head": head, "hand": arm[-1], "back": (body[0] - rx * 0.9, body[1] + ry * 0.35)}
