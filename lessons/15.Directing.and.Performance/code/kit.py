"""Small drawing kit shared by the practice files: sheets, spacing charts and a simple practice face.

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


NEUTRAL = {
    "turn": 0.0,                      # -1 looks to the left of the picture, 1 to the right
    "lid": 0.15,                      # 0 wide open, 1 shut
    "pupil": (0.0, 0.0),              # -1 to 1, across and down
    "brow_l": 0.0, "brow_r": 0.0,     # height of each brow, positive is raised
    "tilt": 0.0,                      # inner ends of the brows: positive is down (frown), negative up (worry)
    "crease": 0.0,                    # lines between the brows, 0 to 1
    "smile": 0.0,                     # -1 corners down, 1 corners up
    "open": 0.0,                      # mouth opening, 0 to 1
    "chin": 0.0,                      # 0 to 1 pulled in
}


def pose(**changes):
    """The neutral face with some parts changed."""
    unknown = set(changes) - set(NEUTRAL)
    assert not unknown, f"unknown face part: {unknown}"
    return {**NEUTRAL, **changes}


def blend(a, b, t):
    """Part way from face a to face b."""
    out = {k: mix(a[k], b[k], t) for k in a if k != "pupil"}
    out["pupil"] = (mix(a["pupil"][0], b["pupil"][0], t), mix(a["pupil"][1], b["pupil"][1], t))
    return out


def eye(sheet, x, y, r, lid=0.0, pupil=(0.0, 0.0), colour=INK, width=3):
    """One eye. The lid comes down over the ball; the pupil narrows as it nears the side, to show the form."""
    sheet.oval(x, y, r, r, colour, width)
    px, py = x + pupil[0] * r * 0.62, y + pupil[1] * r * 0.62
    pr = r * 0.3
    sheet.oval(px, py, pr * (1 - 0.55 * abs(pupil[0])), pr, colour, 1, colour)
    if lid >= 0.98:
        sheet.oval(x, y, r, r, colour, width)
        sheet.line(curve((x - r * 0.92, y + r * 0.35), (x + r * 0.92, y + r * 0.35), r * 0.35), colour, width)
        return
    if lid <= 0.02:
        return
    edge = y - r + 2 * r * lid
    half = math.sqrt(max(0.0, r * r - (edge - y) ** 2))
    sag = min(r * 0.22, (y + r - edge) * 0.6)
    lower = curve((x + half, edge), (x - half, edge), sag)
    start = math.asin(max(-1.0, min(1.0, (edge - y) / r)))
    top = [(x + r * math.cos(a), y + r * math.sin(a))
           for a in (mix(math.pi - start, math.tau + start, i / 36) for i in range(37))]
    sheet.shape(top + lower, colour, width)


def face(sheet, x, y, r, p, colour=INK, width=4, fill=FILL):
    """The practice character's head, radius r, in the pose p."""
    shift = p["turn"] * r * 0.3
    jaw = p["chin"] * r * 0.2
    head = []
    for i in range(72):
        t = math.tau * i / 72
        u, v = math.cos(t) * r, math.sin(t) * r * 1.12
        if v > 0:
            near = (v / (r * 1.12)) ** 3
            v -= jaw * near
            u += shift * 0.25 * near
        head.append((x + u, y + v))
    sheet.shape(head, colour, width, fill)
    for side in (-1, 1):
        near = 1 - 0.4 * max(0.0, side * p["turn"])   # the far side of the face is foreshortened
        ex = x + shift + side * r * 0.33 * near
        ey = y - r * 0.18
        eye(sheet, ex, ey, r * 0.19, p["lid"], p["pupil"], colour, max(2, width - 1))
        lift = p["brow_l" if side < 0 else "brow_r"]
        by = ey - r * 0.34 - lift * r * 0.22
        inner = (ex - side * r * 0.2, by + p["tilt"] * r * 0.17)
        outer = (ex + side * r * 0.22 * near, by - p["tilt"] * r * 0.07)
        sheet.line(curve(outer, inner, -r * 0.07), colour, width)
        if p["crease"] > 0.05:
            cx = x + shift + side * r * 0.06
            sheet.line([(cx, y - r * 0.48), (cx + side * r * 0.03, y - r * 0.48 - r * 0.24 * p["crease"])], colour, 2)
    # one simple nose line, pointing the way the head looks
    tip = r * 0.04 + p["turn"] * r * 0.26
    nose = x + shift * 1.4
    sheet.line([(nose - r * 0.02, y - r * 0.04), (nose + tip, y + r * 0.23), (nose - r * 0.06, y + r * 0.27)],
               colour, width)
    my = y + r * 0.6 - jaw * 0.7
    half = r * 0.3
    left, right = (x + shift - half, my - p["smile"] * r * 0.12), (x + shift + half, my - p["smile"] * r * 0.12)
    upper = curve(left, right, p["smile"] * r * 0.2)
    if p["open"] > 0.05:
        lower = curve(right, left, p["smile"] * r * 0.2 + p["open"] * r * 0.4)
        sheet.shape(upper + lower, colour, width, shade(INK, 0.25))
    else:
        sheet.line(upper, colour, width)
