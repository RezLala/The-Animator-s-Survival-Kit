"""Walking figures for this lesson: a side view that faces right and a front view.

Feet and hips are placed first and each knee is worked out. A bend of 1 is a normal knee, -1 a broken one.
"""
import math

from kit import FILL, INK, curve, mix, shade, smooth, toward

GREEN = (62, 142, 92)


def joint(a, b, upper, lower, bend=1):
    """The middle joint of a two bone limb from a to b. For a limb hanging down, bend 1 puts it to the right."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    far = max(1e-6, math.hypot(dx, dy))
    if far >= upper + lower:  # out of reach: a straight limb
        return (a[0] + dx * upper / (upper + lower), a[1] + dy * upper / (upper + lower))
    along = (upper ** 2 - lower ** 2 + far ** 2) / (2 * far)
    out = math.sqrt(max(0.0, upper ** 2 - along ** 2))
    return (a[0] + dx / far * along + bend * dy / far * out, a[1] + dy / far * along - bend * dx / far * out)


def arm(sheet, shoulder, swing, elbow, hand=0.0, colour=INK, width=4, s=1.0):
    """Angles in degrees. swing is from straight down, forward positive. A negative elbow bends the wrong way."""
    e = toward(*shoulder, -90 + swing, 46 * s)
    w = toward(*e, -90 + swing + elbow, 42 * s)
    h = toward(*w, -90 + swing + elbow + hand, 18 * s)
    sheet.line([shoulder, e, w, h], colour, width)
    return e, w, h


def side(sheet, x, ground, hip_h, near, far, colour=INK, s=1.0, lean=6, arch=0.0, swing=24,
         knees=(1, 1), toes=(1, 1), elbows=(35, 35)):
    """near and far are (distance ahead of the hips, height off the ground). arch bows the back."""
    hip = (x, ground - hip_h * s)
    shoulder = toward(*hip, 90 - lean, 78 * s)
    head = toward(*shoulder, 90 - lean * 0.5, 32 * s)
    pale = shade(colour, 0.5)

    def leg(foot, k, toe, c, w):
        f = (x + foot[0] * s, ground - foot[1] * s)
        knee = joint(hip, f, 80 * s, 80 * s, k)
        sheet.line([hip, knee, f, (f[0] + toe * 22 * s, f[1])], c, w)

    arm(sheet, shoulder, -swing, elbows[1], 0, pale, 3, s)
    leg(far, knees[1], toes[1], pale, 4)
    mid = (mix(hip[0], shoulder[0], 0.5) + arch * 22 * s, mix(hip[1], shoulder[1], 0.5))
    sheet.line(smooth([hip, mid, shoulder]), colour, 5)
    sheet.oval(head[0], head[1], 19 * s, 19 * s, colour, 3)
    sheet.line([(head[0] + 17 * s, head[1]), (head[0] + 29 * s, head[1] + 6 * s)], colour, 3)
    leg(near, knees[0], toes[0], colour, 4)
    arm(sheet, shoulder, swing, elbows[0], 0, colour, 3, s)
    return hip, shoulder, head


def front(sheet, x, ground, p, colour=INK, s=1.0):
    """p holds: lift (which foot is off the ground, -1, 0 or 1), rise, shift (hips across), shoulders and hips
    (tilt in degrees), bend (body bowed sideways), knee (break of the front leg), head (tilt in degrees)."""
    get = p.get
    hy = ground - (118 + get("rise", 0)) * s
    hx = x + get("shift", 0) * s

    def across(cx, cy, half, tilt):
        return [toward(cx, cy, 180 + tilt, half * s), toward(cx, cy, tilt, half * s)]

    hips = across(hx, hy, 24, get("hips", 0))
    sx, sy = x + get("shift", 0) * 0.4 * s, hy - 82 * s
    sho = across(sx, sy, 32, get("shoulders", 0))
    for i, side_of in enumerate((-1, 1)):
        up = 30 if get("lift", 0) == side_of else 0
        foot = (x + side_of * 20 * s, ground - up * s)
        broken = get("knee", 0) * s if get("front", 1) == side_of else 0
        knee = ((hips[i][0] + foot[0]) / 2 - broken, (hips[i][1] + foot[1]) / 2 - up * 0.2 * s)
        sheet.line([hips[i], knee, foot, (foot[0] + side_of * 12 * s, foot[1] + 4 * s)], colour, 4)
        sheet.oval(knee[0], knee[1], 4 * s, 4 * s, colour, 2)
        hand = (sho[i][0] + side_of * 20 * s, sho[i][1] + 82 * s)
        elbow = (sho[i][0] + side_of * 26 * s, sho[i][1] + 44 * s)
        sheet.line([sho[i], elbow, hand], colour, 3)
    b = get("bend", 0) * s
    mx, my = (hx + sx) / 2 + b, (hy + sy) / 2
    left = smooth([sho[0], (mx - 25 * s, my), hips[0]])
    right = smooth([hips[1], (mx + 25 * s, my), sho[1]])
    sheet.shape(left + right, colour, 3, FILL)
    tilt = get("head", 0)
    hc = (sx + b * -0.2, sy - 27 * s)
    sheet.oval(hc[0], hc[1], 19 * s, 21 * s, colour, 3)
    sheet.line([toward(*hc, 90 - tilt, 27 * s), toward(*hc, 270 - tilt, 21 * s)], colour, 2)
    for ex in (-7, 7):
        e = toward(*toward(*hc, 90 - tilt, 3 * s), -tilt, ex * s)
        sheet.oval(e[0], e[1], 2 * s, 2 * s, colour, 1, colour)
    return hips, sho, (mx, my)
