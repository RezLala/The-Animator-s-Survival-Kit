"""Practice for SK07 the eight legged walk: pairs that answer each other, front to back."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet

CYCLE = 12
# Where each pair is rooted along the body and which way its legs reach, front pair first.
PAIRS = ((62, 96), (28, 46), (-8, -6), (-44, -62))


def phase(pair, side, frame):
    """side 0 is the left leg, 1 the right. Pairs 1 and 3 match, and 2 and 4 do the opposite."""
    return ((frame - 1) / CYCLE + 0.5 * side + 0.5 * (pair % 2)) % 1.0


def swing(p):
    """(reach along the body, lifted) for a leg. The first half stays on the ground and slides back."""
    if p < 0.5:
        return 1 - 4 * p, False
    return -1 + 4 * (p - 0.5), True


def spider(sheet, x, y, frame):
    for pair, (root, reach) in enumerate(PAIRS):
        for side in (0, 1):
            s = -1 if side == 0 else 1
            move, lifted = swing(phase(pair, side, frame))
            colour = RED if pair % 2 == 0 else BLUE
            a = (x + s * 16, y - root * 0.75)
            tip = (x + s * (150 - (30 if lifted else 0)), y - reach - 30 * move)
            knee = (x + s * 92, (a[1] + tip[1]) / 2 - (26 if reach > 0 else -26))
            sheet.line([a, knee, tip], colour, 3 if lifted else 6)
            if not lifted:
                sheet.oval(tip[0], tip[1], 6, 6, colour, 2, colour)
    sheet.oval(x, y + 52, 34, 46, INK, 3)
    sheet.oval(x, y - 20, 24, 34, INK, 3)


def main():
    sheet = Sheet("Eight legs", "Seen from above, heading up the page. Pairs 1 and 3 (red) step alike, "
                  "pairs 2 and 4 (blue) answer them. Thick with a dot: on the ground.", 1920, 1080)
    for i, f in enumerate((1, 4, 7, 10)):
        x = 260 + 466 * i
        spider(sheet, x, 440, f)
        sheet.text((x, 640), f"frame {f}", 22, INK, True, "ma")
    sheet.text((100, 700), "on the ground, frame by frame (left legs L, right legs R)", 22, SOFT)
    for row, (pair, side) in enumerate((p, s) for p in range(4) for s in (0, 1)):
        y = 745 + 34 * row
        sheet.text((100, y), f"pair {pair + 1} {'LR'[side]}", 18)
        for f in range(1, CYCLE + 1):
            x = 230 + 130 * (f - 1)
            down = not swing(phase(pair, side, f))[1]
            fill = (RED if pair % 2 == 0 else BLUE) if down else None
            sheet.shape([(x, y), (x + 116, y), (x + 116, y + 24), (x, y + 24)], SOFT, 1, fill)
    for f in range(1, CYCLE + 1):
        sheet.text((288 + 130 * (f - 1), 1024), str(f), 18, anchor="ma")
    sheet.save("07.eight.legs.jpg")

    # checks
    for f in range(1, CYCLE + 1):
        for side in (0, 1):
            assert phase(0, side, f) == phase(2, side, f), "third pair copies the first"
            assert phase(1, side, f) == phase(3, side, f), "fourth pair copies the second"
            assert abs(abs(phase(0, side, f) - phase(1, side, f)) - 0.5) < 1e-9, "second answers the first"
        down = sum(not swing(phase(p, s, f))[1] for p in range(4) for s in (0, 1))
        assert down == 4, "four legs always on the ground"
    print("checks passed: four down on every frame")


if __name__ == "__main__":
    main()
