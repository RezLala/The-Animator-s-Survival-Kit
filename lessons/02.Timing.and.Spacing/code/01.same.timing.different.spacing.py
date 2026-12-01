"""Practice for SK02 timing against spacing: two discs cross in the same second.

The timing (first frame, last frame) is shared. The spacing between them is not.
"""
from kit import BLUE, INK, RED, SOFT, Sheet, ease, graph, mix, shade

FRAMES = 25  # drawings 1 to 25, on ones: 24 steps, one second at 24 frames a second
LEFT, RIGHT = 160, 1180


def even():
    return [i / (FRAMES - 1) for i in range(FRAMES)]


def uneven():
    """A long slow start, a rush, then a shorter settle."""
    return [ease((i / (FRAMES - 1)) ** 1.4) for i in range(FRAMES)]


def row(sheet, y, positions, name, colour):
    sheet.text((100, y - 130), name, 28, bold=True)
    for i, p in enumerate(positions):
        strong = i in (0, FRAMES - 1, FRAMES // 2)
        sheet.oval(mix(LEFT, RIGHT, p), y, 56, 56, colour if strong else shade(colour, 0.55), 4 if strong else 2, None)
        if strong:
            sheet.text((mix(LEFT, RIGHT, p), y), str(i + 1), 26, colour, True, "mm")
    sheet.chart(LEFT, y + 108, RIGHT - LEFT, positions)


def main():
    sheet = Sheet("Same timing, different spacing", "Both start on frame 1 and arrive on frame 25. Only the places between differ.")
    a, b = even(), uneven()
    row(sheet, 330, a, "Even spacing", BLUE)
    row(sheet, 720, b, "Uneven spacing", RED)
    sheet.text((1320, 180), "Where each disc is, frame by frame", 24, bold=True)
    graph(sheet, 1320, 260, 520, 520, a, 0, 1, BLUE)
    graph(sheet, 1320, 260, 520, 520, b, 0, 1, RED)
    sheet.text((1320, 804), "frame 1", 18, SOFT)
    sheet.text((1840, 804), "frame 25", 18, SOFT, anchor="ra")
    sheet.text((100, 990), "A short gap on the chart is slow on screen. A long gap is fast.", 28, INK)
    sheet.save("01.same.timing.different.spacing.jpg")

    # checks
    gaps_a = [y - x for x, y in zip(a, a[1:])]
    gaps_b = [y - x for x, y in zip(b, b[1:])]
    assert len(a) == len(b) == FRAMES, "same number of frames"
    assert a[0] == b[0] == 0 and abs(a[-1] - 1) < 1e-9 and abs(b[-1] - 1) < 1e-9, "same start and finish"
    assert max(gaps_a) - min(gaps_a) < 1e-9, "even gaps are all alike"
    assert max(gaps_b) > 5 * min(gaps_b) and min(gaps_b) > 0, "uneven gaps differ a lot and never go back"
    furthest = max(abs(x - y) for x, y in zip(a, b))
    assert furthest > 0.15, "the discs are well apart on the way"
    print("checks passed: widest separation", round(furthest, 2), "of the crossing")


if __name__ == "__main__":
    main()
