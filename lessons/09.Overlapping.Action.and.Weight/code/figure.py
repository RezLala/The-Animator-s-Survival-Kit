"""Our practice figure seen from the side, facing left: a bending spine, jointed arms and legs, a cap.

Places inside a pose are (along, up): along runs to the right, up is the height above the floor.
"""
import math

from kit import FILL, INK, RED, mix, shade

SPINE = 95
THIGH = SHIN = 70
UPPER = FORE = 64


def pose(hip=(0, 137), lean=91, bulge=0.0, nod=95, hand=(-6, 100), near=(-6, 0), far=(16, 0),
         near_heel=0.0, far_heel=0.0):
    """hip: where the hips are. lean: the angle of the line from hips to shoulders (90 upright, more is
    bent forward). bulge: how far the back curves, positive rounded (convex), negative hollow (concave).
    nod: the angle of the neck. hand: where the hands are. near and far: where the ankles are.
    near_heel and far_heel: how far each foot has tipped up onto its toe, in degrees.
    """
    return dict(hip=hip, lean=lean, bulge=bulge, nod=nod, hand=hand, near=near, far=far,
                near_heel=near_heel, far_heel=far_heel)


def between(a, b, t):
    """A drawing t of the way from pose a to pose b. t comes from the spacing chart."""
    out = {}
    for key, value in a.items():
        if isinstance(value, tuple):
            out[key] = tuple(mix(p, q, t) for p, q in zip(value, b[key]))
        else:
            out[key] = mix(value, b[key], t)
    return out


def joint(root, target, first, second, side):
    """Two bones from root toward target (screen points). side, 1 or -1, picks the way the joint bends."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    far = max(1e-6, math.hypot(dx, dy))
    reach = max(abs(first - second) + 0.001, min(far, first + second - 0.001))
    ux, uy = dx / far, dy / far
    along = (first ** 2 - second ** 2 + reach ** 2) / (2 * reach)
    out = math.sqrt(max(0.0, first ** 2 - along ** 2))
    middle = (root[0] + ux * along - uy * out * side, root[1] + uy * along + ux * out * side)
    return middle, (root[0] + ux * reach, root[1] + uy * reach)


def draw(sheet, x, floor, p, colour=INK, width=4, scale=1.0, spine=RED, ball=None):
    """ball is (along, up, radius) for something held; it is drawn between the far and the near limbs."""
    s = scale

    def at(place):
        return (x + place[0] * s, floor - place[1] * s)

    hip = at(p["hip"])
    a = math.radians(p["lean"])
    top = (hip[0] + SPINE * s * math.cos(a), hip[1] - SPINE * s * math.sin(a))
    dx, dy = (top[0] - hip[0]) / (SPINE * s), (top[1] - hip[1]) / (SPINE * s)
    back = (-dy, dx)  # points out of the character's back

    def along_spine(t, out):
        bend = 4 * t * (1 - t)
        return (mix(hip[0], top[0], t) + back[0] * out * s * 1.0, mix(hip[1], top[1], t) + back[1] * out * s), bend

    def side_line(offset, share):
        pts = []
        for i in range(25):
            t = i / 24
            bend = 4 * t * (1 - t)
            out = offset + p["bulge"] * bend * share
            pts.append((mix(hip[0], top[0], t) + back[0] * out * s, mix(hip[1], top[1], t) + back[1] * out * s))
        return pts

    behind = side_line(11, 1.0)
    front = side_line(-13, 0.65)
    points = {"hip": hip, "top": top, "back": behind}
    thin = max(2, width - 1)

    def leg(foot, heel, tone):
        ankle = at(foot)
        knee, end = joint(hip, ankle, THIGH * s, SHIN * s, 1)
        sheet.line([hip, knee, end], tone, width)
        tip = math.radians(heel)
        sheet.line([end, (end[0] - 26 * s * math.cos(tip), end[1] + 26 * s * math.sin(tip))], tone, width)
        return knee, end

    def arm(tone, shift):
        shoulder = (mix(hip[0], top[0], 0.9) + shift, mix(hip[1], top[1], 0.9))
        hand = at((p["hand"][0] + shift / s, p["hand"][1]))
        elbow, end = joint(shoulder, hand, UPPER * s, FORE * s, -1)
        sheet.line([shoulder, elbow, end], tone, width)
        sheet.oval(*end, 8 * s, 8 * s, tone, thin)
        points["hand"] = end
        points["elbow"] = elbow

    points["far_knee"], points["far_foot"] = leg(p["far"], p["far_heel"], shade(colour, 0.45))
    arm(shade(colour, 0.45), 9 * s)
    sheet.shape(behind + front[::-1], colour, width, FILL)
    if spine:
        sheet.line(behind, spine, width + 1)
    if ball:
        centre = at(ball[:2])
        sheet.oval(*centre, ball[2] * s, ball[2] * s, colour, width)
        points["ball"] = centre
    points["near_knee"], points["near_foot"] = leg(p["near"], p["near_heel"], colour)
    # neck, head, nose, eye and cap
    n = math.radians(p["nod"])
    head = (top[0] + 30 * s * math.cos(n), top[1] - 30 * s * math.sin(n))
    sheet.line([top, head], colour, width)
    sheet.oval(*head, 21 * s, 21 * s, colour, width)
    sheet.oval(head[0] - 23 * s, head[1] + 3 * s, 8 * s, 6 * s, colour, thin)
    sheet.oval(head[0] - 8 * s, head[1] - 4 * s, 2.5 * s, 2.5 * s, colour, 1, colour)
    cap = [(head[0] + 20 * s * math.cos(math.radians(d)), head[1] - 20 * s * math.sin(math.radians(d)))
           for d in range(35, 146, 10)]
    sheet.shape(cap, colour, thin, shade(colour, 0.55))
    sheet.line([cap[-1], (cap[-1][0] - 14 * s, cap[-1][1] + 2 * s)], colour, width)
    arm(colour, 0.0)
    points["head"] = head
    return points
