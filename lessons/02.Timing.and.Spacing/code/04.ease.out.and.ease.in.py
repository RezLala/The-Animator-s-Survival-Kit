"""Practice for SK02 easing out and easing in: a swinging weight with more and more drawings."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, mix, shade, toward

SWING = (-132, -48)  # degrees: the two extremes, hanging down is -90


def even(n):
    return [i / (n - 1) for i in range(n)]


def eased(n):
    """Cosine spacing: tight at both ends, wide through the middle."""
    return [(1 - math.cos(math.pi * i / (n - 1))) / 2 for i in range(n)]


def cycle(positions):
    """There and back, on ones. The two ends are shown once each."""
    return positions + positions[-2:0:-1]


TESTS = [("5 drawings, no ease", even(5)), ("7 drawings, slight ease", eased(7)),
         ("9 drawings", eased(9)), ("13 drawings", eased(13))]


def main():
    sheet = Sheet("Ease out and ease in", "Two extremes, a breakdown in the middle, and the other drawings placed toward the ends.")
    for k, (name, positions) in enumerate(TESTS):
        x, y = 262 + k * 465, 300
        sheet.text((x, 170), name, 28, bold=True, anchor="ma")
        middle = len(positions) // 2
        for i, p in enumerate(positions):
            end, mid = i in (0, len(positions) - 1), i == middle
            colour = INK if end else (RED if mid else shade(BLUE, 0.35))
            bob = toward(x, y, mix(*SWING, p), 285)
            sheet.line([(x, y), bob], colour, 3 if end or mid else 1)
            sheet.oval(*bob, 38, 38, colour, 3 if end or mid else 1, None)
        sheet.chart(x - 200, 720, 400, positions)
        sheet.text((x, 800), f"there and back: {len(cycle(positions))} frames", 24, SOFT, anchor="ma")
    sheet.text((100, 990), "Black: extremes. Red: breakdown. Blue: in-betweens.", 26)
    sheet.save("04.ease.out.and.ease.in.jpg")

    # checks
    assert [len(cycle(p)) for _, p in TESTS] == [8, 12, 16, 24], "cycle lengths on ones"
    for name, positions in TESTS:
        gaps = [b - a for a, b in zip(positions, positions[1:])]
        assert abs(positions[len(positions) // 2] - 0.5) < 1e-9, "the breakdown is in the middle"
        assert all(abs(a - b) < 1e-9 for a, b in zip(gaps, gaps[::-1])), "out and in match"
        if "no ease" not in name:
            half = gaps[:len(gaps) // 2]
            assert half == sorted(half) and half[0] < half[-1], "gaps widen away from an extreme"
    print("checks passed: smallest gap", [round(min(b - a for a, b in zip(p, p[1:])), 3) for _, p in TESTS])


if __name__ == "__main__":
    main()
