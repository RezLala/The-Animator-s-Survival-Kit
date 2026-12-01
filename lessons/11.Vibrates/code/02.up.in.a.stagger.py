"""Practice for SK11 progressive stagger: a laugh that climbs two drawings forward and one back."""
from kit import BLUE, INK, RED, SOFT, Sheet, curve, graph, mix, oval_points, shade

FIRST, LAST = 1, 17
STRAIGHT = list(range(FIRST, LAST + 1))


def two_up_one_back(last=LAST, shakes=2):
    """1, 3, 2, 4, 3, 5 ... up to the top, then the last two drawings alternate."""
    order = []
    for n in range(FIRST, last - 1):
        order += [n, n + 2]
    return order + [last - 1, last] * shakes


def in_runs(last=LAST):
    """Run 1 to 5, drop back to 2 and run to 7, drop back to 3 and run to 9 ... until the top."""
    order, start, end = [], FIRST, FIRST + 4
    while True:
        order += range(start, end + 1)
        if end >= last:
            return order
        start, end = start + 1, min(last, end + 2)


def height(n, travel=1.0):
    """How high drawing n is. travel below 1 keeps the two ends closer together."""
    middle = (FIRST + LAST) / 2
    return (n - middle) / (LAST - middle) * travel


def laugher(sheet, x, y, h, colour=INK, width=4):
    """A big round laughing head on two shoulder lines. h from -1 (down) to 1 (up)."""
    hx, hy = x - 26 * h, y - 90 * h
    for side, bend in ((-70, -18), (62, 14)):
        sheet.line(curve((hx + side * 0.45, hy + 62), (x + side, y + 190), bend), colour, width)
    sheet.shape(oval_points(hx, hy, 62, 70), colour, width)
    sheet.oval(hx - 66, hy - 4, 34, 24, colour, width)
    sheet.line(curve((hx - 22, hy - 30), (hx + 6, hy - 30), -9), colour, width)
    sheet.shape(curve((hx - 58, hy + 24), (hx + 24, hy + 14), 34) + curve((hx + 24, hy + 14), (hx - 58, hy + 24), 6),
                colour, width, shade(colour, 0.5))


def main():
    sheet = Sheet("A stagger that travels", "Our own laugh: even drawings from shoulders down to shoulders up, "
                  "shown out of order on the way.", 1920, 1980)
    for i, n in enumerate((1, 5, 9, 13, 17)):
        laugher(sheet, 220 + i * 350, 340, height(n))
        sheet.text((220 + i * 350, 560), f"drawing {n}", 24, bold=True, anchor="ma")

    rows = (("Straight through: smooth, no laugh in it", STRAIGHT, INK, 1.0),
            ("Two forward, one back", two_up_one_back(), RED, 1.0),
            ("The same order, ends closer together: less violent", two_up_one_back(), BLUE, 0.4),
            ("Runs: 1 to 5, 2 to 7, 3 to 9 ...", in_runs(), shade(INK, 0.3), 1.0))
    slots = max(len(r[1]) for r in rows)
    for k, (label, order, colour, travel) in enumerate(rows):
        top = 620 + k * 335
        sheet.text((60, top), f"{label}   ({len(order)} drawings shown: {len(order)} frames on ones, "
                   f"{2 * len(order)} on twos)", 26, colour, True)
        for value, name in ((1, "up"), (-1, "down")):
            level = top + 62 + (1 - value) * 100
            sheet.line([(110, level), (1860, level)], shade(SOFT, 0.5), 2)
            sheet.text((90, level), name, 18, SOFT, anchor="rm")
        graph(sheet, 130, top + 62, 1710, 200, [height(n, travel) for n in order], -1, 1, colour,
              slots=slots, numbers=order)
    sheet.save("02.up.in.a.stagger.jpg")

    # checks
    zigzag = two_up_one_back()
    assert zigzag[:8] == [1, 3, 2, 4, 3, 5, 4, 6] and zigzag[-6:] == [15, 17, 16, 17, 16, 17]
    steps = [b - a for a, b in zip(zigzag, zigzag[1:])]
    assert steps[:29] == [2, -1] * 14 + [2], "two forward, one back, all the way up"
    runs = in_runs()
    assert runs[:12] == [1, 2, 3, 4, 5, 2, 3, 4, 5, 6, 7, 3] and runs[-1] == LAST
    for order in (zigzag, runs):
        assert set(order) == set(STRAIGHT), "no drawing beyond the straight set"
        assert order[0] == FIRST and order[-1] == LAST
        assert len(order) > len(STRAIGHT), "going back makes it last longer"
    assert height(LAST, 0.4) - height(FIRST, 0.4) < height(LAST) - height(FIRST)
    print("checks passed: shown", len(STRAIGHT), len(zigzag), len(runs))


if __name__ == "__main__":
    main()
