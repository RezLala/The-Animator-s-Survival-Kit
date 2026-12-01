"""A side view walker facing right, and the normal walk on 12s built key by key."""
import math

from kit import INK, ease, mix, shade, smooth, toward

THIGH = SHIN = 75
LEG = THIGH + SHIN
STRIDE = 120  # how far apart the planted feet are
KEYS = (1, 4, 7, 10, 13)  # contact, down, passing, up, next contact
CONTACT = math.sqrt(LEG ** 2 - (STRIDE / 2) ** 2)  # hip height with both legs straight
HIPS = (CONTACT, 124, 145, 146.9, CONTACT)
BETWEEN = {2: 131, 3: 126, 5: 128, 6: 137, 8: 146.2, 9: 146.7, 11: 144.5, 12: 141}
ARMS = (26, 36, 0, -18, -26)  # the near arm, degrees forward of hanging; the far arm is the opposite
LIFTS = (0, 24, 40, 20, 0)  # the swinging foot


def joint(a, b, upper, lower, bend=1):
    """The middle joint of a two bone limb from a to b. For a limb hanging down, bend 1 puts it to the right."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    far = max(1e-6, math.hypot(dx, dy))
    if far >= upper + lower:  # out of reach: a straight limb
        return (a[0] + dx * upper / (upper + lower), a[1] + dy * upper / (upper + lower))
    along = (upper ** 2 - lower ** 2 + far ** 2) / (2 * far)
    out = math.sqrt(max(0.0, upper ** 2 - along ** 2))
    return (a[0] + dx / far * along + bend * dy / far * out, a[1] + dy / far * along - bend * dx / far * out)


def pose(x, height, near, far, arm, lean=4, bow=0, other_arm=None):
    """near and far are (x, lift, foot angle). bow curves the back."""
    return {"x": x, "height": height, "near": near, "far": far, "arm": arm,
            "other": -arm if other_arm is None else other_arm, "lean": lean, "bow": bow}


def normal_walk():
    """Thirteen drawings of one step. The far foot stays planted; the near foot swings past it."""
    keys = dict(zip(KEYS, HIPS))
    heights = [keys.get(n, BETWEEN.get(n)) for n in range(1, 14)]
    arms = [p[1] for p in smooth(list(zip(KEYS, ARMS)), 3)]
    lifts = [max(0.0, p[1]) for p in smooth(list(zip(KEYS, LIFTS)), 3)]
    out = []
    for i in range(13):
        t = i / 12
        x = STRIDE * (0.5 + t)
        height = min(heights[i], math.sqrt(LEG ** 2 - (x - STRIDE) ** 2))  # never longer than the leg
        swing = 2 * STRIDE * mix(t, ease(t), 0.5)
        tilt = -30 * math.sin(math.pi * t) + 18 * max(0.0, t - 0.75) * 4 * (1 - t) * 4
        out.append(pose(x, height, (swing, lifts[i], tilt), (STRIDE, 0, 0), arms[i]))
    return out


def figure(sheet, x0, ground, p, colour=INK, scale=1.0, near_bend=1, pale=0.55):
    """Draws the pose with its x measured from x0. Returns the head centre and the near knee."""
    s = scale
    hip = (x0 + p["x"] * s, ground - p["height"] * s)
    shoulder = toward(*hip, 90 - p["lean"], 90 * s)
    mid = ((hip[0] + shoulder[0]) / 2 - p["bow"] * s, (hip[1] + shoulder[1]) / 2)
    head = toward(*shoulder, 90 - p["lean"] * 0.6 - p["bow"] * 0.5, 34 * s)
    back = shade(colour, pale)
    thick = max(2, round(5 * s))

    def leg(foot, c, bend):
        ankle = (x0 + foot[0] * s, ground - foot[1] * s)
        knee = joint(hip, ankle, THIGH * s, SHIN * s, bend)
        sheet.line([hip, knee, ankle, toward(*ankle, foot[2], 26 * s)], c, thick)
        return knee

    def arm(a, c):
        elbow = toward(*shoulder, 270 + a, 46 * s)
        sheet.line([shoulder, elbow, toward(*elbow, 270 + a * 1.3 + 16, 42 * s)], c, max(2, thick - 1))

    arm(p["other"], back)
    leg(p["far"], back, 1)
    sheet.line(smooth([hip, mid, shoulder], 10), colour, thick)
    sheet.oval(head[0], head[1], 20 * s, 20 * s, colour, max(2, thick - 2))
    sheet.line([(head[0] + 18 * s, head[1] + s), (head[0] + 32 * s, head[1] + 8 * s)], colour, max(2, thick - 2))
    knee = leg(p["near"], colour, near_bend)
    arm(p["arm"], colour)
    return head, knee
