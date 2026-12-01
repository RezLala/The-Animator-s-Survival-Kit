"""Our own jointed figure and our own scene for lesson 03: walk in, pick up a letter, post it.

A pose is a handful of numbers (hips, lean, two feet, two hands). Every drawing in the practice
files is one pose, and frames are counted at 24 a second.
"""
import math

from kit import INK, SOFT, mix

FLOOR = 0.0  # poses are measured up from the floor, in the figure's own units
THIGH = SHIN = 100.0
TORSO = 130.0
UPPER = FORE = 78.0
HEAD = 32.0
STAND = 188.0  # hip height in a walking contact
RISE = 14.0  # how much higher the hips travel on a passing position

LETTER_X = 690.0
BOX_X = 900.0


def pose(hip, lean, near_foot, far_foot, near_hand, far_hand):
    """hip, feet and hands are (x, height). lean is degrees forward from upright."""
    return {"hip": hip, "lean": lean, "near_foot": near_foot, "far_foot": far_foot,
            "near_hand": near_hand, "far_hand": far_hand}


# The storytelling drawings: what a comic strip of the scene would show.
KEYS = {
    1: pose((70, 188), 6, (130, 0), (10, 0), (28, 150), (118, 150)),
    61: pose((550, 128), 76, (605, 0), (520, 0), (692, 8), (500, 120)),
    97: pose((815, 190), 10, (860, 0), (770, 0), (892, 232), (790, 150)),
}

# The drawings that have to be there: mostly contacts, plus the other turning points.
EXTREMES = {
    13: pose((190, 188), 6, (130, 0), (250, 0), (238, 150), (148, 150)),
    25: pose((310, 188), 6, (370, 0), (250, 0), (268, 150), (358, 150)),
    37: pose((430, 188), 8, (370, 0), (490, 0), (478, 150), (390, 150)),
    49: pose((530, 170), 28, (605, 0), (490, 0), (590, 100), (590, 140)),
    75: pose((600, 160), 36, (605, 0), (600, 0), (700, 80), (550, 130)),  # rising with the letter
    85: pose((730, 188), 4, (790, 0), (680, 0), (770, 150), (700, 150)),
}

ANCHORS = {**KEYS, **EXTREMES}


def blend(a, b, t):
    out = {}
    for name, value in a.items():
        if isinstance(value, tuple):
            out[name] = (mix(value[0], b[name][0], t), mix(value[1], b[name][1], t))
        else:
            out[name] = mix(value, b[name], t)
    return out


def passing(a, b):
    """The middle position between two extremes. In a step the hips and head ride higher
    and the travelling foot lifts as it goes by."""
    mid = blend(a, b, 0.5)
    for foot in ("near_foot", "far_foot"):
        if abs(b[foot][0] - a[foot][0]) > 60:
            mid[foot] = (mid[foot][0], 44.0)
            mid["hip"] = (mid["hip"][0], mid["hip"][1] + RISE)
    return mid


def breakdown_frames():
    marks = sorted(ANCHORS)
    return {(a + b) // 2: (a, b) for a, b in zip(marks, marks[1:])}


def breakdowns():
    return {f: passing(ANCHORS[a], ANCHORS[b]) for f, (a, b) in breakdown_frames().items()}


def planned():
    """Keys, extremes and breakdowns together: every drawing placed before any in-betweening."""
    return dict(sorted({**ANCHORS, **breakdowns()}.items()))


def at(frame, drawings=None):
    """The pose on any frame, run through the placed drawings. The curve is a straight mix
    between neighbours, which is all an in-between is."""
    drawings = drawings or planned()
    marks = sorted(drawings)
    if frame <= marks[0]:
        return drawings[marks[0]]
    for a, b in zip(marks, marks[1:]):
        if frame <= b:
            return blend(drawings[a], drawings[b], (frame - a) / (b - a))
    return drawings[marks[-1]]


def joint(root, end, first, second, side):
    """Two bones from root toward end. side picks which way the middle joint bends."""
    dx, dy = end[0] - root[0], end[1] - root[1]
    d = max(1e-6, math.hypot(dx, dy))
    reach = min(d, first + second - 1e-3)
    a = (first ** 2 - second ** 2 + reach ** 2) / (2 * reach)
    h = math.sqrt(max(0.0, first ** 2 - a ** 2))
    ux, uy = dx / d, dy / d
    mid = (root[0] + ux * a - uy * h * side, root[1] + uy * a + ux * h * side)
    tip = (root[0] + ux * reach, root[1] + uy * reach)
    return mid, tip


def skeleton(p):
    hip = p["hip"]
    lean = math.radians(p["lean"])
    neck = (hip[0] + TORSO * math.sin(lean), hip[1] + TORSO * math.cos(lean))
    head = (neck[0] + HEAD * 1.15 * math.sin(lean * 0.5), neck[1] + HEAD * 1.15 * math.cos(lean * 0.5))
    shoulder = (mix(hip[0], neck[0], 0.88), mix(hip[1], neck[1], 0.88))
    parts = {"hip": hip, "neck": neck, "head": head, "shoulder": shoulder}
    for side in ("near", "far"):
        parts[side + "_knee"], parts[side + "_foot"] = joint(hip, p[side + "_foot"], THIGH, SHIN, 1)
        parts[side + "_elbow"], parts[side + "_hand"] = joint(shoulder, p[side + "_hand"], UPPER, FORE, -1)
    return parts


def draw(sheet, p, origin, scale=1.0, colour=INK, width=4, faint=None, head=True):
    """Draw a pose. origin is the screen point of x = 0 on the floor. Heights go up."""
    k = skeleton(p)

    def to(q):
        return (origin[0] + q[0] * scale, origin[1] - q[1] * scale)

    far = faint or tuple(round(mix(c, 255, 0.45)) for c in colour)
    for side, tone in (("far", far), ("near", colour)):
        if side == "near":
            sheet.line([to(k["hip"]), to(k["neck"])], colour, width + 2)
            if head:
                c = to(k["head"])
                sheet.oval(c[0], c[1], HEAD * 0.86 * scale, HEAD * scale, colour, max(1, width - 1))
                nose = (k["head"][0] + HEAD * 0.82, k["head"][1] + 4)
                sheet.line([to(nose), to((nose[0] + 12, nose[1] - 6)), to((nose[0] - 2, nose[1] - 9))],
                           colour, max(1, width - 2))
        foot = k[side + "_foot"]
        sheet.line([to(k["hip"]), to(k[side + "_knee"]), to(foot), to((foot[0] + 26, foot[1]))], tone, width)
        sheet.line([to(k["shoulder"]), to(k[side + "_elbow"]), to(k[side + "_hand"])], tone, width)
    return {name: to(q) for name, q in k.items()}


def scenery(sheet, origin, scale=1.0, letter=True, colour=SOFT):
    """The floor, the letter lying on it and the post box."""
    def to(x, y):
        return (origin[0] + x * scale, origin[1] - y * scale)

    sheet.line([to(-30, 0), to(1010, 0)], colour, 2)
    if letter:
        sheet.shape([to(LETTER_X - 22, 2), to(LETTER_X + 24, 2), to(LETTER_X + 30, 16), to(LETTER_X - 16, 16)],
                    colour, 2)
    sheet.line([to(BOX_X + 34, 0), to(BOX_X + 34, 190)], colour, 4)
    sheet.shape([to(BOX_X - 4, 190), to(BOX_X + 72, 190), to(BOX_X + 72, 272), to(BOX_X + 34, 292),
                 to(BOX_X - 4, 272)], colour, 3)
    sheet.line([to(BOX_X - 4, 236), to(BOX_X + 30, 236)], INK, 4)
