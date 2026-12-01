"""Practice for SK10 a motion blur instead of squash and stretch: a fast look, and a hammering fist."""
import math

import head
from kit import BLUE, INK, RED, SOFT, Sheet, graph, mix, shade, toward

LEFT, RIGHT = -1.0, 1.0  # where the look starts and ends
SPAN = 40  # how far the head slides each side of the middle of its box


def sharp(at, hold):
    """A normal drawing: at is the place along the turn, -1 to 1."""
    return ("sharp", at, at, hold)


def blur(a, b):
    """A smeared drawing covering the turn from a to b, always shown for one frame."""
    return ("blur", a, b, 1)


def look(blurs, hold=2):
    """Two drawings leaving, the blurs, two drawings arriving. blurs is how many smears fill the gap."""
    out = [sharp(LEFT, hold), sharp(LEFT + 0.12, hold)]
    first, last = LEFT + 0.12, RIGHT - 0.12
    step = (last - first) / blurs if blurs else 0
    out += [blur(first + i * step, first + (i + 1) * step) for i in range(blurs)]
    return out + [sharp(last, hold), sharp(RIGHT, hold)]


def shoulders(sheet, x, floor, head_x):
    """Shoulders that stay put, and a neck that follows the head."""
    sheet.line([(x - 76, floor + 6), (x - 44, floor - 8), (x + 44, floor - 8), (x + 76, floor + 6)], INK, 4)
    for side in (-1, 1):
        sheet.line([(x + side * 16, floor - 8), (head_x + side * 18, floor - 30)], INK, 4)


def draw_look(sheet, x, floor, drawing):
    kind, a, b, _ = drawing
    if kind == "sharp":
        shoulders(sheet, x, floor, x + a * SPAN)
        head.draw(sheet, x, floor, head.pose(x=a * SPAN / 0.85, look=a), INK, 4, scale=0.85, shoulders=False)
        return
    cy = floor - 74 * 0.85
    left, right = x + a * SPAN - 52, x + b * SPAN + 52
    shoulders(sheet, x, floor, (left + right) / 2)
    sheet.oval((left + right) / 2, cy, (right - left) / 2, 46, shade(INK, 0.35), 3)
    for i in range(4):  # the features repeat all along the smear
        fx = mix(left + 20, right - 20, i / 3)
        sheet.oval(fx, cy - 13, 6, 7, shade(INK, 0.3), 2, shade(INK, 0.3))
        sheet.oval(fx + 9, cy + 6, 8, 6, shade(INK, 0.45), 2, None)
    sheet.line([(left + 22, cy + 25), (right - 22, cy + 25)], shade(INK, 0.35), 3)
    for dy, reach in ((-58, 0.75), (-32, 1.12), (39, 1.12), (57, 0.65)):
        half = (right - left) / 2 * reach
        sheet.line([((left + right) / 2 - half, cy + dy), ((left + right) / 2 + half, cy + dy)],
                   shade(INK, 0.5), 2)


HAMMER = [1, 2, 3, 2] * 6  # three drawings, out and back, on ones
WALL, SHOULDER, ELBOW = 150, 250, 118


def hammer(sheet, x, y, n, colour=INK, width=5):
    """A forearm swinging between the head (1) and the wall (3). Drawing 2 is the blur between them."""
    sheet.line([(x, y - 240), (x, y + 40)], INK, 4)
    elbow = (x + 120, y)
    sheet.line([(x + 290, y - 20), (x + SHOULDER, y), elbow], colour, width)
    sheet.line([(x + 298, y - 54), (x + 290, y - 20), (x + 312, y + 40)], colour, width)
    sheet.oval(x + 300, y - 95, 42, 42, colour, width)
    sheet.oval(x + 286, y - 103, 5, 5, colour, 1, colour)
    ends = {1: 52, 3: 150}  # forearm angle: back by the face, or out against the wall
    if n in ends:
        hand = toward(*elbow, ends[n], ELBOW)
        sheet.line([elbow, hand], colour, width)
        sheet.oval(*hand, 24, 24, colour, width)
        return
    for i in range(6):
        angle = mix(ends[1], ends[3], i / 5)
        hand = toward(*elbow, angle, ELBOW)
        sheet.line([toward(*elbow, angle, ELBOW * 0.35), hand], shade(colour, 0.55), 2)
        sheet.oval(*hand, 24, 24, shade(colour, 0.4), 2, None)
    for reach in (1.18, 0.82, 0.55):
        sheet.line([toward(*elbow, mix(ends[1], ends[3], i / 12), ELBOW * reach) for i in range(13)],
                   shade(colour, 0.35), 2)


def main():
    sheet = Sheet("A blur in place of the stretch", "Our own figures. A fast move gets a smeared drawing for one "
                  "frame.", 1920, 2040)
    y = 330
    for blurs in (1, 2, 3):
        drawings = look(blurs)
        frames = sum(d[3] for d in drawings)
        sheet.text((60, y - 190), f"{blurs} blur{'s' if blurs > 1 else ''}: head on twos, blurs on ones "
                   f"({frames} frames)", 28, BLUE, True)
        for i, drawing in enumerate(drawings):
            x = 190 + i * 255
            draw_look(sheet, x, y, drawing)
            blurred = drawing[0] == "blur"
            sheet.text((x, y + 24), f"{i + 1}   ({drawing[3]}f)", 24, RED if blurred else INK, blurred, "ma")
        y += 340
    sheet.text((60, 1140), "Hammering: three drawings, the same blur going and coming", 28, BLUE, True)
    for i, (n, label) in enumerate(((1, "1: by the face"), (2, "2: the blur"), (3, "3: on the wall"))):
        x = 110 + i * 600
        hammer(sheet, x, 1500, n)
        sheet.text((x + 170, 1570), label, 24, anchor="ma")
    sheet.text((60, 1640), f"drawing shown on each frame ({len(HAMMER)} frames on ones)", 20, SOFT)
    graph(sheet, 130, 1690, 1710, 240, [-n for n in HAMMER], -3, -1, RED, numbers=HAMMER)
    for n in (1, 2, 3):
        sheet.text((90, 1690 + (n - 1) * 120), str(n), 18, SOFT, anchor="rm")
    sheet.save("06.motion.blurs.jpg")

    # checks
    for blurs in (1, 2, 3):
        drawings = look(blurs)
        smears = [d for d in drawings if d[0] == "blur"]
        assert len(smears) == blurs and all(d[3] == 1 for d in smears), "blurs on ones"
        assert all(d[3] == 2 for d in drawings if d[0] == "sharp"), "the head on twos"
        assert abs(smears[0][1] - drawings[1][2]) < 1e-9, "the first blur starts where the head left"
        assert abs(smears[-1][2] - drawings[-2][1]) < 1e-9, "the last ends where it arrives"
        assert all(abs(a[2] - b[1]) < 1e-9 for a, b in zip(smears, smears[1:])), "no gap between blurs"
    assert HAMMER[:9] == [1, 2, 3, 2, 1, 2, 3, 2, 1] and set(HAMMER) == {1, 2, 3}
    assert all(abs(a - b) == 1 for a, b in zip(HAMMER, HAMMER[1:])), "always through the blur"
    print("checks passed: looks", [len(look(b)) for b in (1, 2, 3)], "hammer frames", len(HAMMER))


if __name__ == "__main__":
    main()
