"""Two bone legs and arms, and a small side view figure that faces right.

The ends are placed first (hip and foot, shoulder and hand) and the middle joint is worked out.
"""
import math

from kit import FILL, INK, mix, toward


def joint(a, b, upper, lower, bend=1):
    """The middle joint of a two bone limb from a to b. For a limb hanging down, bend 1 puts it to the right."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    far = max(1e-6, math.hypot(dx, dy))
    if far >= upper + lower:  # out of reach: a straight limb
        return (a[0] + dx * upper / (upper + lower), a[1] + dy * upper / (upper + lower))
    along = (upper ** 2 - lower ** 2 + far ** 2) / (2 * far)
    out = math.sqrt(max(0.0, upper ** 2 - along ** 2))
    return (a[0] + dx / far * along + bend * dy / far * out, a[1] + dy / far * along - bend * dx / far * out)


def limb(sheet, a, b, upper, lower, bend=1, colour=INK, width=4, foot=0):
    """Draws the limb and returns its middle joint. foot adds a foot of that length pointing right."""
    k = joint(a, b, upper, lower, bend)
    sheet.line([a, k, b], colour, width)
    if foot:
        sheet.line([b, (b[0] + foot, b[1])], colour, width)
    return k


def figure(sheet, hip, lean, near, far, colour=INK, scale=1.0, hands=None):
    """A stick figure. lean is in degrees forward from upright. near and far are the two foot positions."""
    s = scale
    shoulder = toward(*hip, 90 - lean, 92 * s)
    head = toward(*shoulder, 90 - lean * 0.6, 36 * s)
    pale = tuple(round(mix(c, p, 0.5)) for c, p in zip(colour, FILL))
    hands = hands or ((shoulder[0] + 62 * s, shoulder[1] + 40 * s), (shoulder[0] + 30 * s, shoulder[1] + 56 * s))
    limb(sheet, shoulder, hands[1], 46 * s, 44 * s, -1, pale, 3)
    limb(sheet, hip, far, 74 * s, 74 * s, 1, pale, 4, 22 * s)
    sheet.line([hip, shoulder], colour, 5)
    sheet.oval(head[0], head[1], 22 * s, 22 * s, colour, 3)
    sheet.line([(head[0] + 20 * s, head[1] + 2 * s), (head[0] + 34 * s, head[1] + 8 * s)], colour, 3)
    limb(sheet, hip, near, 74 * s, 74 * s, 1, colour, 4, 22 * s)
    limb(sheet, shoulder, hands[0], 46 * s, 44 * s, -1, colour, 3)
    return head
