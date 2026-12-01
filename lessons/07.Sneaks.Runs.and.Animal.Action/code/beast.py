"""A simple four legged animal: a chest, a pelvis, a head and four two bone legs, facing right."""
import math

from kit import FILL, INK, mix, smooth
from legs import limb


def foot(phase, stride=96, lift=30):
    """A foot on a treadmill: (forward, height). Phase 0 touches down in front; the first half is on the ground."""
    p = phase % 1.0
    if p < 0.5:
        return (stride / 2 - stride * p / 0.5, 0.0)
    t = (p - 0.5) / 0.5
    return (-stride / 2 + stride * t, lift * math.sin(math.pi * t))


def draw(sheet, x, ground, chest, pelvis, head, feet, colour=INK, scale=1.0, length=1.0, bend=0):
    """chest, pelvis and head are rises above their middle height. feet: rear near, rear far, front near, front far.

    length brings the two ends together or apart. A positive bend arches the back, a negative one hollows it.
    """
    s = scale
    half = 105 * length
    c = (x + half * s, ground - (150 + chest) * s)
    p = (x - half * s, ground - (150 + pelvis) * s)
    h = (x + (half + 113) * s, ground - (205 + head) * s)
    pale = tuple(round(mix(a, b, 0.55)) for a, b in zip(colour, FILL))
    for i, hub, tone in ((1, p, pale), (3, c, pale), (0, p, colour), (2, c, colour)):
        front = i >= 2
        fx, fh = feet[i]
        end = (hub[0] + fx * s, ground - fh * s)
        limb(sheet, (hub[0], hub[1] + 18 * s), end, 74 * s, 76 * s, 1 if front else -1, tone, 4, 15 * s)
        if i == 3:  # the body goes over the far legs
            top = smooth([(p[0] - 46 * s, p[1]), (p[0], p[1] - 40 * s), ((p[0] + c[0]) / 2, (p[1] + c[1]) / 2 - (26 + bend) * s),
                          (c[0], c[1] - 44 * s), (c[0] + 46 * s, c[1] - 6 * s)])
            under = smooth([(c[0] + 46 * s, c[1] - 6 * s), (c[0] + 4 * s, c[1] + 42 * s),
                            ((p[0] + c[0]) / 2, (p[1] + c[1]) / 2 + (26 - 0.6 * bend) * s), (p[0], p[1] + 32 * s),
                            (p[0] - 46 * s, p[1])])
            sheet.shape(top + under, colour, 3)
            sheet.line(smooth([(p[0] - 44 * s, p[1] - 6 * s), (p[0] - 90 * s, p[1] - 20 * s),
                               (p[0] - 118 * s, p[1] + 16 * s)]), colour, 3)
    sheet.line([(c[0] + 14 * s, c[1] - 40 * s), (h[0] - 14 * s, h[1] - 14 * s)], colour, 3)
    sheet.line([(c[0] + 45 * s, c[1] - 8 * s), (h[0], h[1] + 18 * s)], colour, 3)
    sheet.oval(h[0] + 8 * s, h[1], 34 * s, 24 * s, colour, 3)
    sheet.oval(h[0] + 18 * s, h[1] - 6 * s, 3 * s, 3 * s, colour, 2, colour)
    sheet.line([(h[0] - 10 * s, h[1] - 18 * s), (h[0] - 20 * s, h[1] - 42 * s), (h[0] + 4 * s, h[1] - 23 * s)], colour, 3)
