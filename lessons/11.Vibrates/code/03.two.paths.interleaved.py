"""Practice for SK11 side to side vibration: two paths of drawings going the same way, shown turn and turn about."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, graph, mix, shade

LAST = 17
OFFSET = 0.12  # how far apart the two tracings are at the ends, as a share of the widest gap


def path(side, kind, t):
    """Sideways place of a drawing on path side (-1 or +1) when it is t of the way up (0 to 1).

    wide: two arcs far apart. close: the same arcs nearer. cross: the arcs change sides half way.
    """
    bulge = {"wide": 1.0, "close": 0.4}.get(kind)
    if kind == "cross":
        return side * (OFFSET + 0.9 * math.sin(math.tau * t))
    return side * (OFFSET + (bulge - OFFSET) * math.sin(math.pi * t))


def exposure(last=LAST):
    """1, 1A, 2, 2A ... Each entry is (drawing number, path)."""
    return [(n, side) for n in range(1, last + 1) for side in (-1, 1)]


def level(n):
    return (n - 1) / (LAST - 1)


def name(n, side):
    return f"{n}" if side < 0 else f"{n}A"


def creature(sheet, x, y, r, colour, width, face):
    sheet.oval(x, y, r, r, colour, width, None)
    if face:
        for dx in (-0.32, 0.32):
            sheet.oval(x + dx * r, y - r * 0.25, 4, 6, colour, 1, colour)
        sheet.line([(x - r * 0.45 + i * r * 0.15, y + r * (0.35 + 0.12 * (i % 2))) for i in range(7)], colour, 2)


def main():
    sheet = Sheet("Side to side vibration", "Our own round creature: black drawings make one path, red tracings "
                  "(A) another. The sheet shows 1, 1A, 2, 2A ...", 1920, 1900)
    kinds = (("wide", "Paths far apart"), ("close", "Paths close together"), ("cross", "Paths that cross"))
    for column, (kind, label) in enumerate(kinds):
        x, base, rise, reach = 330 + column * 630, 1010, 700, 190
        sheet.text((x, 180), label, 28, bold=True, anchor="ma")
        for n, side in exposure():
            key = n in (1, 5, 9, 13, 17)
            colour = INK if side < 0 else RED
            px = x + path(side, kind, level(n)) * reach
            py = base - level(n) * rise
            creature(sheet, px, py, 62, colour if key else shade(colour, 0.72), 4 if key else 2, key and n == 9 and kind != "cross")
            if n in (1, 9, 17):
                sheet.text((px + side * 78, py), name(n, side), 22, colour, True, "rm" if side < 0 else "lm")

        # sideways place, frame by frame
        order = exposure()
        sheet.text((x - 280, 1140), "sideways, frame by frame", 20, SOFT)
        sheet.line([(x - 280, 1330), (x + 280, 1330)], shade(SOFT, 0.5), 2)
        graph(sheet, x - 280, 1180, 560, 300, [path(side, kind, level(n)) for n, side in order], -1.05, 1.05, INK)

    sheet.text((60, 1560), "On the exposure sheet, one drawing a frame", 26, bold=True)
    for i, (n, side) in enumerate(exposure()):
        column, row = divmod(i, 2)
        x = 90 + column * 104
        sheet.text((x, 1620 + row * 60), name(n, side), 26, INK if side < 0 else RED, True, "ma")
    sheet.text((60, 1770), f"{len(exposure())} frames. Both paths climb together; nothing is drawn between them.",
               22, SOFT)
    sheet.save("03.two.paths.interleaved.jpg")

    # checks
    order = exposure()
    assert [name(*e) for e in order[:6]] == ["1", "1A", "2", "2A", "3", "3A"]
    assert all(a[1] != b[1] for a, b in zip(order, order[1:])), "turn and turn about"
    assert all(b[0] >= a[0] for a, b in zip(order, order[1:])), "the climb never goes back"
    for side in (-1, 1):
        assert [n for n, s in order if s == side] == list(range(1, LAST + 1)), "each path is a full string"
    for kind in ("wide", "close"):
        gaps = [path(1, kind, level(n)) - path(-1, kind, level(n)) for n in range(1, LAST + 1)]
        assert all(g > 0 for g in gaps), "every frame jumps across"
        assert abs(gaps[0] - 2 * OFFSET) < 1e-9 and gaps[8] == max(gaps), "slightly offset at the ends"
    assert path(1, "close", 0.5) < path(1, "wide", 0.5)
    crossing = [path(1, "cross", level(n)) - path(-1, "cross", level(n)) for n in range(1, LAST + 1)]
    assert max(crossing) > 0 > min(crossing) and all(crossing), "crossed paths change sides, and every frame jumps"
    print("checks passed:", len(order), "frames")


if __name__ == "__main__":
    main()
