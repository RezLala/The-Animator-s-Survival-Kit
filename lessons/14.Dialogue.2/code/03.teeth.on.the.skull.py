"""Practice for SK14.17, SK14.18 and SK14.20: top teeth fixed to the skull, a jaw on a hinge, and whose teeth show."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, curve, mix, shade

HINGE = (-8, 6)                  # the jaw hinge, measured from the middle of the skull
ANGLES = (0, 7, 14, 24)          # how far the jaw swings open, degrees
UPPER = tuple((x, y) for x in (62, 78, 94, 110) for y in (52,))
LOWER = tuple((x, y) for x in (60, 76, 92, 108) for y in (74,))
TOOTH_W, TOOTH_H = 14, 20


def swing(point, angle):
    """Turn a point round the hinge. A positive angle drops the chin."""
    a = math.radians(angle)
    dx, dy = point[0] - HINGE[0], point[1] - HINGE[1]
    return (HINGE[0] + dx * math.cos(a) - dy * math.sin(a), HINGE[1] + dx * math.sin(a) + dy * math.cos(a))


def upper_teeth(angle):
    """The top teeth do not depend on the jaw angle at all."""
    return [[(x, y), (x + TOOTH_W, y), (x + TOOTH_W, y + TOOTH_H), (x, y + TOOTH_H)] for x, y in UPPER]


def lower_teeth(angle):
    return [[swing(p, angle) for p in ((x, y), (x + TOOTH_W, y), (x + TOOTH_W, y + TOOTH_H), (x, y + TOOTH_H))]
            for x, y in LOWER]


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


def head(sheet, x, y, angle, scale=1.0, show=("upper", "lower"), colour=INK, jaw_colour=BLUE):
    """A profile facing right: skull in ink, jaw in blue, teeth as asked."""
    def p(q):
        return (x + q[0] * scale, y + q[1] * scale)

    cranium = smooth([(10, 70), (-45, 60), (-100, 20), (-110, -50), (-70, -105), (0, -122), (65, -100),
                      (92, -55), (96, -25)])
    skull = [(128, 48), (60, 52), (30, 40)] + cranium + [(138, 12), (104, 20), (128, 48)]
    sheet.line([p(q) for q in skull], colour, 4)
    sheet.oval(*p((55, -30)), 10 * scale, 17 * scale, colour, 3, colour)
    jaw = [HINGE, (4, 52), (22, 100), (88, 122), (122, 112), (124, 94)]
    sheet.line([p(swing(q, angle)) for q in jaw], jaw_colour, 5)
    sheet.line([p(swing((124, 94), angle)), p(swing((52, 92), angle)), p(swing(HINGE, angle))], jaw_colour, 3)
    if "upper" in show:
        for tooth in upper_teeth(angle):
            sheet.shape([p(q) for q in tooth], colour, 2)
    if "lower" in show:
        for tooth in lower_teeth(angle):
            sheet.shape([p(q) for q in tooth], jaw_colour, 2)
    sheet.oval(*p(HINGE), 7 * scale, 7 * scale, RED, 2, RED)


def main():
    sheet = Sheet("Top teeth stay with the skull", "Our own profile. Black belongs to the skull, blue to the jaw.",
                  1920, 1520)
    sheet.text((60, 150), "ONE SKULL, FOUR JAW ANGLES", 28, bold=True)
    for i, angle in enumerate(ANGLES):
        x = 230 + i * 440
        head(sheet, x, 370, angle, 1.35)
        sheet.text((x, 600), f"jaw open {angle} degrees", 22, anchor="ma")

    sheet.text((60, 660), "OVERLAID: only the jaw and the bottom teeth move", 28, bold=True)
    for i, angle in enumerate(ANGLES[1:], 1):
        head(sheet, 330, 910, angle, 1.35, jaw_colour=shade(BLUE, 0.75 - 0.25 * i))
    head(sheet, 330, 910, 0, 1.35, jaw_colour=BLUE)
    # the path of one bottom tooth
    corner = LOWER[-1]
    path = [swing(corner, mix(0, ANGLES[-1], i / 30)) for i in range(31)]
    sheet.line([(330 + q[0] * 1.35 + 40, 910 + q[1] * 1.35) for q in path], RED, 3)
    sheet.text((60, 1130), "a bottom tooth travels on an arc round the hinge", 20, RED)

    sheet.text((1000, 660), "WHOSE TEETH SHOW: choose for each character", 28, bold=True)
    for i, (label, show) in enumerate((("top teeth", ("upper",)), ("bottom teeth", ("lower",)),
                                       ("both", ("upper", "lower")))):
        x = 1050 + i * 310
        head(sheet, x, 910, 18, 0.85, show)
        sheet.text((x + 20, 1070), label, 22, bold=True, anchor="ma")

    sheet.line([(60, 1190), (1860, 1190)], shade(SOFT, 0.4), 1)
    notes = (
        "Draw the top teeth first and keep them in the same place on the skull in every drawing.",
        "Popping them on and off is a cartoon joke: use it only when that is the joke.",
        "Pick the teeth that suit the character, not the ones in your own mirror.",
    )
    for i, note in enumerate(notes):
        sheet.text((60, 1230 + i * 46), note, 24)
    sheet.save("03.teeth.on.the.skull.jpg")

    # checks
    first = upper_teeth(ANGLES[0])
    assert all(upper_teeth(a) == first for a in ANGLES), "the top teeth never move on the skull"
    reach = math.dist(HINGE, corner)
    assert all(abs(math.dist(HINGE, swing(corner, a)) - reach) < 1e-6 for a in ANGLES), "the jaw keeps its length"
    drop = [swing(corner, a)[1] for a in ANGLES]
    assert all(b > a for a, b in zip(drop, drop[1:])), "a wider angle drops the tooth further"
    print("checks passed: bottom tooth height at each angle", [round(d) for d in drop])


if __name__ == "__main__":
    main()
