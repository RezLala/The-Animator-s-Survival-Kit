"""Our practice figure: the same head on a thin body with a round middle that can move on its own."""
import head
from kit import FILL, INK, mix, shade, smooth, toward

ARMS_DOWN = (250, 262, 290, 278)  # left upper, left forearm, right upper, right forearm, in degrees


def pose(top=190, belly=108, knees=0.0, face=None, arms=ARMS_DOWN, side=0.0, lift=0.0, feet=(0.0, 0.0), hip=90):
    """Heights are above the floor.

    top: the shoulders. hip: the hips. belly: the middle of the round part, free to leave the body
    behind. knees: 0 straight to 1 deep. face: a head pose. side: the shoulders and head move sideways.
    lift: the whole figure off the floor. feet: how far each foot (left, right) is raised on its own.
    """
    return dict(top=top, belly=belly, knees=knees, face=face or head.pose(), arms=arms, side=side,
                lift=lift, feet=feet, hip=hip)


def between(a, b, t):
    out = {k: mix(a[k], b[k], t) for k in ("top", "belly", "knees", "side", "lift", "hip")}
    out["face"] = head.between(a["face"], b["face"], t)
    out["arms"] = tuple(mix(p, q, t) for p, q in zip(a["arms"], b["arms"]))
    out["feet"] = tuple(mix(p, q, t) for p, q in zip(a["feet"], b["feet"]))
    return out


def chain(keys, charts):
    drawings, numbers = [keys[0]], [1]
    for a, b, chart in zip(keys, keys[1:], charts):
        drawings += [between(a, b, t) for t in chart] + [b]
        numbers.append(len(drawings))
    return drawings, numbers


def draw(sheet, x, floor, p, colour=INK, width=4, scale=1.0, mass=None):
    """mass fills the round middle with a colour."""
    s = scale

    def point(px, up):
        return (x + px * s, floor - (up + p["lift"]) * s)

    belly = p["belly"]
    hip = p["hip"]
    for i, side in enumerate((-1, 1)):
        raised = p["feet"][i]
        foot = point(side * 30, raised)
        knee = point(side * (22 + 46 * p["knees"]), (hip + raised) * 0.5)
        sheet.line([point(side * 12, hip), knee, foot], colour, width)
        sheet.line([foot, point(side * 54, raised)], colour, width)
    neck = point(p["side"], p["top"])
    for side in (-1, 1):
        sheet.line(smooth([neck, point(side * 24 + p["side"] * 0.5, (p["top"] + hip) * 0.5),
                           point(side * 12, hip)]), colour, width)
    for i, side in enumerate((-1, 1)):
        shoulder = point(p["side"] + side * 12, p["top"] - 12)
        elbow = toward(*shoulder, p["arms"][i * 2], 58 * s)
        hand = toward(*elbow, p["arms"][i * 2 + 1], 54 * s)
        sheet.line([shoulder, elbow, hand], colour, width)
        sheet.oval(*hand, 9 * s, 9 * s, colour, 3)
    bx, by = point(p["side"] * 0.3, belly)
    sheet.oval(bx, by, 36 * s, 36 * s, colour, width, shade(mass, 0.55) if mass else FILL)
    # the head sits on a neck above the shoulders
    rx, ry = (r * 0.55 for r in head.radii(p["face"]))
    middle = (point(p["side"], 0)[0], neck[1] - (ry + 14 * s))
    sheet.line([neck, middle], colour, width)
    face = dict(p["face"], y=0.0, x=0.0)
    head.draw(sheet, middle[0], middle[1] + 74 * 0.55 * s, face, colour, max(3, width - 1), FILL,
              scale=0.55 * s, shoulders=False)
    return dict(neck=neck, head=middle, belly=(bx, by))
