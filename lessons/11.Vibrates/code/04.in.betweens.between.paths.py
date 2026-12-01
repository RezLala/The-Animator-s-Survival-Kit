"""Practice for SK11 the refinement: two close paths on a snoring lip, then a drawing between every pair."""
from kit import BLUE, INK, RED, SOFT, Sheet, graph, mix, shade, smooth

LAST = 6


def reach(n, side):
    """How far the lips stick out in drawing n (0 to 1). side -1 is the first path, +1 the second, close to it."""
    t = (n - 1) / (LAST - 1)
    return mix(0.0, 0.7, t) + (0.3 if side > 0 else 0.0) * mix(0.6, 1.0, t)


def interleaved():
    """1, 1A, 2, 2A ... as pairs of (name, reach)."""
    return [(f"{n}{'A' if side > 0 else ''}", reach(n, side)) for n in range(1, LAST + 1) for side in (-1, 1)]


def refined():
    """The same, with one in-between from each drawing to the next one shown."""
    base = interleaved()
    out = [base[0]]
    for (_, a), (name, b) in zip(base, base[1:]):
        out += [("", (a + b) / 2), (name, b)]
    return out


def sleeper(sheet, x, y, p, colour=INK, width=4, whole=True):
    """A snoring profile facing left. p pushes the two lips out and parts them."""
    if whole:
        sheet.line(smooth([(x + 190, y - 150), (x + 90, y - 172), (x + 22, y - 96), (x - 34, y - 62),
                           (x - 30, y - 28), (x + 20, y - 22)]), colour, width)
        sheet.line(smooth([(x + 62, y - 92), (x + 88, y - 82), (x + 116, y - 92)]), colour, width)
    lips = [(x + 20, y - 22), (x - 4 - 62 * p, y - 6 - 10 * p), (x + 30 - 14 * p, y + 10),
            (x - 2 - 54 * p, y + 28 + 12 * p), (x + 36, y + 48)]
    sheet.line(smooth(lips), colour, width)
    if whole:
        sheet.line(smooth([(x + 36, y + 48), (x + 30, y + 86), (x + 78, y + 108), (x + 170, y + 104)]),
                   colour, width)


def main():
    sheet = Sheet("In-betweens between the two paths", "Our own snoring lips. Two strings of drawings, very close, "
                  "then one more drawing in every gap.", 1920, 1800)
    for column, (side, label, colour) in enumerate(((-1, "First path, 1 to 6", INK),
                                                    (1, "Second path, 1A to 6A", RED))):
        x = 280 + column * 560
        sheet.text((x + 60, 150), label, 28, colour, True, "ma")
        sleeper(sheet, x, 380, reach(1, side), colour, 4)
        for n in range(2, LAST + 1):
            sleeper(sheet, x, 380, reach(n, side), shade(colour, 0.45), 2, whole=False)
        sleeper(sheet, x, 380, reach(LAST, side), colour, 3, whole=False)
    x = 1500
    sheet.text((x + 60, 150), "One of the new in-betweens", 28, BLUE, True, "ma")
    sleeper(sheet, x, 380, reach(3, -1), shade(INK, 0.6), 2)
    sleeper(sheet, x, 380, reach(3, 1), shade(RED, 0.6), 2, whole=False)
    sleeper(sheet, x, 380, (reach(3, -1) + reach(3, 1)) / 2, BLUE, 4, whole=False)

    plain, soft = interleaved(), refined()
    slots = len(soft)
    for k, (label, order, colour) in enumerate((("Interleaved", plain, RED), ("Refined", soft, BLUE))):
        top = 640 + k * 540
        sheet.text((60, top), f"{label}: {len(order)} frames on ones", 26, colour, True)
        for value, name in ((1, "out"), (0, "in")):
            level = top + 70 + (1 - value) * 340
            sheet.line([(110, level), (1860, level)], shade(SOFT, 0.5), 2)
            sheet.text((90, level), name, 18, SOFT, anchor="rm")
        graph(sheet, 130, top + 70, 1710, 340, [v for _, v in order], 0, 1, colour,
              slots=slots, numbers=[n for n, _ in order])
    sheet.text((60, 1720), "The jumps are half the size and there are twice as many places for the eye to pass.",
               22, SOFT)
    sheet.save("04.in.betweens.between.paths.jpg")

    # checks
    assert len(plain) == 2 * LAST and len(soft) == 2 * len(plain) - 1
    assert soft[::2] == plain, "the original drawings stay, every other frame"
    jumps = lambda o: [abs(b - a) for (_, a), (_, b) in zip(o, o[1:])]
    assert abs(max(jumps(soft)) - max(jumps(plain)) / 2) < 1e-9, "every jump is cut in two"
    for (_, a), (_, m), (_, b) in zip(soft[::2], soft[1::2], soft[2::2]):
        assert min(a, b) < m < max(a, b), "each new drawing sits between its neighbours"
    assert all(reach(n, 1) > reach(n, -1) for n in range(1, LAST + 1))
    print("checks passed: frames", len(plain), len(soft))


if __name__ == "__main__":
    main()
