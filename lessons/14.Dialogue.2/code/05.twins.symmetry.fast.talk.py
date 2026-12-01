"""Practice for SK14.24, SK14.26 and SK14.27: delaying one hand, symmetry on purpose, and fast talk."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, curve, ease, mix, shade

DELAY = 4
LAST = 40
KEYS = ((1, 0.0), (9, 1.0), (15, 0.15), (23, 0.85), (31, 0.0), (LAST, 0.0))    # how high a hand is
SLOW_ACCENTS = (13, 25, 37)      # main accents and small ones alike would be six; we keep the main three
SLOW_SIZE = 40                   # head travel on an accent, pixels
FAST_SIZE = SLOW_SIZE / 2
FAST_ACCENTS = (7, 19)           # fewer frames, fewer accents


def hand(f):
    if f <= KEYS[0][0]:
        return KEYS[0][1]
    for (a, va), (b, vb) in zip(KEYS, KEYS[1:]):
        if f <= b:
            return mix(va, vb, ease((f - a) / (b - a)))
    return KEYS[-1][1]


def delayed(f):
    return hand(f - DELAY)


def arms(sheet, x, y, left, right, colour=INK):
    """A figure from the front, head centre at (x, y). left and right are hand heights, 0 to 1."""
    sheet.oval(x, y + 82, 36, 52, colour)
    sheet.oval(x, y, 26, 26, colour)
    for side, lift in ((-1, left), (1, right)):
        shoulder = (x + side * 30, y + 52)
        end = (x + side * mix(62, 92, lift), mix(y + 138, y - 8, lift))
        elbow = (x + side * mix(70, 84, lift), mix(y + 100, y + 70, lift))
        sheet.line([shoulder, elbow, end], colour, 4)
        sheet.oval(*end, 10, 10, colour, 3)
    for side in (-1, 1):
        sheet.line([(x + side * 14, y + 132), (x + side * 24, y + 196)], colour, 5)


def head_dip(f, accents, size):
    """Sum of short head pushes: each rises over three frames and falls over five."""
    total = 0.0
    for a in accents:
        if a - 3 <= f <= a:
            total += size * ease((f - a + 3) / 3)
        elif a < f <= a + 5:
            total += size * (1 - ease((f - a) / 5))
    return total


def main():
    sheet = Sheet("Twinned hands, chosen symmetry, fast talk", "Our own figures and counts. Frames at 24 per second.",
                  1920, 1780)
    shown = (5, 9, 13, 19, 23, 27, 33)
    for row, (title, right) in enumerate((("TWINNED: both hands on the same frames", hand),
                                          (f"ONE HAND {DELAY} FRAMES LATE: same drawings, shifted", delayed))):
        y = 220 + row * 320
        sheet.text((60, y - 80), title, 26, bold=True)
        for i, f in enumerate(shown):
            x = 170 + i * 262
            arms(sheet, x, y, hand(f), right(f))
            sheet.text((x, y + 205), f"frame {f}", 18, SOFT, anchor="ma")

    sheet.text((60, 800), "HAND HEIGHT, the second version", 26, bold=True)
    x0, step = 140, 24
    for f in range(1, LAST + 1, 4):
        sheet.line([(x0 + (f - 1) * step, 980), (x0 + (f - 1) * step, 990)], INK, 2)
        sheet.text((x0 + (f - 1) * step, 996), str(f), 16, anchor="ma")
    sheet.line([(x0, 980), (x0 + (LAST - 1) * step, 980)], INK, 2)
    for curve_of, colour in ((hand, INK), (delayed, BLUE)):
        sheet.line([(x0 + (f - 1) * step, 970 - curve_of(f) * 120) for f in range(1, LAST + 1)], colour, 4)
    sheet.text((1120, 880), "black: first hand", 22)
    sheet.text((1120, 916), f"blue: second hand, {DELAY} frames behind", 22, BLUE)

    sheet.text((60, 1070), "SYMMETRY ON PURPOSE: for a speaker laying down the law", 26, bold=True)
    for i, (height, word) in enumerate(((0.0, "waiting"), (1.0, "up!"), (0.45, "and"), (0.05, "down!"))):
        x = 220 + i * 460
        arms(sheet, x, 1150, height, height)
        sheet.text((x, 1360), word, 24, bold=True, anchor="ma")

    sheet.text((60, 1430), "FAST TALK: on ones, only the main accents, head travel halved", 26, bold=True)
    for row, (label, accents, size, step_frames, colour) in enumerate(
            (("ordinary pace, on twos", SLOW_ACCENTS, SLOW_SIZE, 2, INK),
             ("very fast, on ones", FAST_ACCENTS, FAST_SIZE, 1, RED))):
        y = 1550 + row * 120
        sheet.text((60, y - 40), label, 22, colour)
        length = LAST if row == 0 else LAST // 2
        for f in range(1, length + 1, step_frames):
            sheet.oval(440 + (f - 1) * 34, y - head_dip(f, accents, size), 6, 6, colour, 1, colour)
        sheet.line([(440, y + 18), (440 + (length - 1) * 34, y + 18)], shade(SOFT, 0.4), 1)
    sheet.text((1200, 1635), "Half the time for the same line.", 22, SOFT)
    sheet.save("05.twins.symmetry.fast.talk.jpg")

    # checks
    assert all(delayed(f) == hand(f - DELAY) for f in range(1, LAST + 1)), "the same movement, later"
    assert max(abs(hand(f) - delayed(f)) for f in range(1, LAST + 1)) > 0.4, "the delay must show"
    tops = [max(head_dip(f, a, s) for f in range(1, LAST + 1))
            for a, s in ((SLOW_ACCENTS, SLOW_SIZE), (FAST_ACCENTS, FAST_SIZE))]
    assert math.isclose(tops[1], tops[0] / 2), "fast talk moves the head half as far"
    assert len(FAST_ACCENTS) < len(SLOW_ACCENTS)
    print(f"checks passed: hands {DELAY} frames apart, head accents {tops[0]:.0f} then {tops[1]:.0f} pixels")


if __name__ == "__main__":
    main()
