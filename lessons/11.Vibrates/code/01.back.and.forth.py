"""Practice for SK11 back and forth vibration: two ends, even in-betweens, then swap sides toward the middle."""
from kit import BLUE, INK, RED, SOFT, Sheet, curve, graph, shade

TOP, MIDDLE, BOTTOM = 1, 9, 17


def swing(n):
    """Where drawing n sits: 1 is the top end, 0 is rest (drawing 9), -1 is the bottom end."""
    return (MIDDLE - n) / (MIDDLE - TOP)


def settle(step=1.0, twice=(), first=1):
    """The order on the exposure sheet: top, bottom, one nearer, one nearer ... and rest.

    step is the gap between neighbouring drawing numbers (0.5 adds an in-between everywhere).
    first repeats the two ends that many times. twice lists drawing numbers whose pair is shown twice.
    """
    order, n = [], float(TOP)
    while n < MIDDLE:
        times = first if n == TOP else 2 if n in twice else 1
        order += [n, TOP + BOTTOM - n] * times
        n += step
    return order + [float(MIDDLE)]


PLAIN = settle()
EXTRA = settle(step=0.5)
LONGER = settle(twice=(2, 3, 4), first=4)


def number(n):
    return str(int(n)) if n == int(n) else f"{n:g}"


def board(sheet, x, y, length, reach, n, colour, width):
    """A plank fixed on the right whose free end is at drawing n."""
    tip = (x, y - swing(n) * reach)
    pts = curve(tip, (x + length, y), swing(n) * reach * 0.22)
    sheet.line(pts, colour, width)
    sheet.line([(x + length, y - 34), (x + length, y + 34)], INK, 8)
    return tip


def main():
    sheet = Sheet("Back and forth vibration", "Our own plank: an end, the other end, then nearer and nearer to rest.",
                  1920, 1900)
    x, y, length, reach = 130, 400, 560, 210
    for i in range(TOP, BOTTOM + 1):
        key = i in (TOP, MIDDLE, BOTTOM)
        tip = board(sheet, x, y, length, reach, i, INK if key else shade(BLUE, 0.45), 5 if key else 2)
        if key:
            sheet.text((tip[0] - 24, tip[1]), str(i), 26, bold=True, anchor="rm")
    sheet.text((x, 150), "The drawings: 1 and 17 are the ends, 9 is rest", 26, bold=True)

    # the assistant's work: halves, then halves again
    sheet.text((850, 150), "Even in-betweens from 1 to 9: the middle one first", 26, bold=True)
    for row, (label, names) in enumerate((("first 5", (1, 5, 9)), ("then 3 and 7", (1, 3, 5, 7, 9)),
                                          ("then 2, 4, 6, 8", tuple(range(1, 10))))):
        sheet.chart(880, 250 + row * 110, 880, [(n - 1) / 8 for n in names], label, list(names))
    sheet.text((880, 590), "9 to 17 is spaced the same way.", 22, SOFT)

    rows = (("Plain settle", PLAIN, RED),
            ("The same drawings, pairs repeated: lasts longer", LONGER, BLUE),
            ("Extra in-betweens everywhere: a gentler landing", EXTRA, INK))
    slots = max(len(order) for _, order, _ in rows)
    for k, (label, order, colour) in enumerate(rows):
        top = 720 + k * 390
        sheet.text((60, top), f"{label}   ({len(order)} frames on ones, {len(set(order))} drawings)", 26, colour, True)
        for value, name in ((1, "1"), (0, "9"), (-1, "17")):
            level = top + 70 + (1 - value) * 115
            sheet.line([(110, level), (1860, level)], shade(SOFT, 0.5), 2)
            sheet.text((90, level), name, 18, SOFT, anchor="rm")
        graph(sheet, 130, top + 70, 1710, 230, [swing(n) for n in order], -1, 1, colour,
              slots=slots, numbers=[number(n) if n == int(n) else "" for n in order])
    sheet.save("01.back.and.forth.jpg")

    # checks
    for order in (PLAIN, EXTRA, LONGER):
        sides = [swing(n) for n in order[:-1]]
        assert all(a * b < 0 for a, b in zip(sides, sides[1:])), "every frame jumps to the other side"
        assert all(abs(b) <= abs(a) for a, b in zip(sides, sides[1:])), "the swing never grows"
        assert order[0] == TOP and order[-1] == MIDDLE, "from drawing 1 to rest"
    assert PLAIN[:6] == [1, 17, 2, 16, 3, 15] and PLAIN[-3:] == [8, 10, 9]
    assert sorted(PLAIN) == list(range(1, 18)), "each drawing once"
    assert set(LONGER) == set(PLAIN) and len(LONGER) > len(PLAIN), "longer without one new drawing"
    shrink = lambda o: max(abs(swing(a)) - abs(swing(c)) for a, c in zip(o[:-1], o[2:]))
    assert abs(shrink(EXTRA) - shrink(PLAIN) / 2) < 1e-9, "extra in-betweens halve the step toward rest"
    print("checks passed: frames", len(PLAIN), len(LONGER), len(EXTRA))


if __name__ == "__main__":
    main()
