"""Practice for SK01 a plain figure driving one device: a hand taken round a figure of eight in 24 frames."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, mix, shade

CYCLE = 24
SHOULDER = (0.0, 0.0)
UPPER, FORE = 190.0, 180.0
STICK = 90.0
DRAG = 3  # frames the stick trails behind the hand


def hand(frame):
    """The wrist goes round an upright figure of eight, beside and below the shoulder."""
    a = math.tau * frame / CYCLE
    return 205 + 85 * math.sin(2 * a), -20 - 215 * math.sin(a)


def elbow(wrist):
    """Two bone arm. The elbow stays on the outer, lower side."""
    d = math.dist(SHOULDER, wrist)
    base = math.atan2(wrist[1], wrist[0])
    bend = math.acos((UPPER ** 2 + d ** 2 - FORE ** 2) / (2 * UPPER * d))
    a = base + bend
    return UPPER * math.cos(a), UPPER * math.sin(a)


def tip(frame):
    """The stick points the way the hand was heading a few frames ago, from the elbow's side."""
    w, then = hand(frame), hand(frame - DRAG)
    e = elbow(w)
    along = math.atan2(w[1] - e[1], w[0] - e[0])
    behind = math.atan2(then[1] - w[1], then[0] - w[0])
    mixed = math.atan2(0.5 * math.sin(along) + 0.5 * math.sin(behind), 0.5 * math.cos(along) + 0.5 * math.cos(behind))
    return w[0] + STICK * math.cos(mixed), w[1] + STICK * math.sin(mixed)


def arm(sheet, x, y, frame, colour, width, stick):
    at = lambda p: (x + p[0], y + p[1])
    w = hand(frame)
    sheet.line([at(SHOULDER), at(elbow(w)), at(w)], colour, width)
    sheet.line([at(w), at(tip(frame))], stick, max(1, width - 1))
    sheet.oval(*at(tip(frame)), 9, 9, stick, 2, None)


def torso(sheet, x, y, s=1.0):
    """A body to hang the arm on, with the shoulder at (x, y)."""
    sheet.shape([(x + s * dx, y + s * dy) for dx, dy in ((-74, -6), (8, -6), (-6, 250), (-60, 250))], INK, 3, None)
    sheet.oval(x - 34 * s, y - 62 * s, 36 * s, 44 * s, INK, 3, None)


def main():
    sheet = Sheet("An arm on a figure of eight", f"One loop is {CYCLE} frames on ones. A plain figure shows the device and nothing else.")
    x, y = 320, 520
    torso(sheet, x, y)
    path = [(x + hand(f / 4)[0], y + hand(f / 4)[1]) for f in range(CYCLE * 4 + 1)]
    sheet.line(path, shade(BLUE, 0.4), 2)
    for f in range(0, CYCLE, 4):
        arm(sheet, x, y, f, shade(INK, 0.7), 2, shade(RED, 0.7))
    arm(sheet, x, y, 4, INK, 6, RED)
    for f in range(CYCLE):
        px, py = x + hand(f)[0], y + hand(f)[1]
        sheet.oval(px, py, 5, 5, BLUE, 1, BLUE)
    sheet.text((100, 1010), "Dots on the path: closer round the outside of each loop, wider through the crossing.", 24)

    for i, f in enumerate(range(0, CYCLE, 3)):
        col, row = i % 4, i // 4
        px, py = 880 + col * 270, 370 + row * 450
        sheet.line([(px + 0.5 * (hand(g / 4)[0]), py + 0.5 * hand(g / 4)[1]) for g in range(CYCLE * 4 + 1)], shade(BLUE, 0.7), 1)
        w = hand(f)
        pts = [(px + 0.5 * p[0], py + 0.5 * p[1]) for p in (SHOULDER, elbow(w), w)]
        sheet.line(pts, INK, 4)
        end = (px + 0.5 * tip(f)[0], py + 0.5 * tip(f)[1])
        sheet.line([pts[-1], end], RED, 3)
        sheet.oval(*end, 5, 5, RED, 2, None)
        torso(sheet, px, py, 0.5)
        sheet.text((px - 40, py - 200), f"frame {f + 1}", 20, SOFT)
    sheet.save("05.arm.on.a.figure.of.eight.jpg")

    # checks
    for f in range(CYCLE):
        w = hand(f)
        e = elbow(w)
        assert abs(math.dist(SHOULDER, e) - UPPER) < 1e-6 and abs(math.dist(e, w) - FORE) < 1e-6, "bones keep their length"
        assert abs(math.dist(w, tip(f)) - STICK) < 1e-6, "the stick keeps its length"
    assert math.dist(hand(0), hand(CYCLE)) < 1e-9, "the loop closes"
    assert math.dist(hand(0), hand(CYCLE / 2)) < 1e-9, "the path crosses itself half way round"
    gaps = [math.dist(hand(f), hand(f + 1)) for f in range(CYCLE)]
    assert max(gaps) > 1.6 * min(gaps), "the spacing varies round the loop"
    turns = [math.atan2(*reversed(elbow(hand(f)))) for f in range(CYCLE + 1)]
    assert max(abs(a - b) for a, b in zip(turns, turns[1:])) < 0.6, "the elbow never jumps"
    print("checks passed: gaps from", round(min(gaps)), "to", round(max(gaps)), "units a frame")


if __name__ == "__main__":
    main()
