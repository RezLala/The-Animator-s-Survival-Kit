"""Practice for SK01 one method at any size: the same keys and chart, played tiny, medium and broad."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, ease, graph, mix, shade, toward

SIZES = (("Tiny", 0.12, BLUE), ("Medium", 0.5, INK), ("Broad", 1.2, RED))
FRAMES = 13
SPACING = [ease(i / (FRAMES - 1)) for i in range(FRAMES)]  # one chart shared by all three


def pose(t, size):
    """A bow from the hips. size scales how far every part travels, never when it travels."""
    hip = (0.0, 0.0)
    bend = size * 62 * t                       # degrees the back tips forward
    chest = toward(*hip, 90 - bend, 190)
    neck_tip = bend + size * 22 * t
    head = toward(*chest, 90 - neck_tip, 70)
    arm = -90 + size * 55 * t                  # the hand swings back as the body goes forward
    hand = toward(*chest, arm - 2 * bend * 0.4, 165)
    return hip, chest, head, hand


def travel(size, joint=2):
    path = [pose(t, size)[joint] for t in SPACING]
    return sum(math.dist(a, b) for a, b in zip(path, path[1:]))


def figure(sheet, x, y, joints, colour, width):
    hip, chest, head, hand = [(x + px, y + py) for px, py in joints]
    for side in (-34, 34):
        sheet.line([hip, (x + side, y + 190)], colour, width)
    sheet.line([hip, chest, head], colour, width)
    sheet.line([chest, hand], colour, width)
    sheet.oval(head[0], head[1], 38, 38, colour, width, None)


def main():
    sheet = Sheet("Tiny or broad, one method", "First and last drawing, with the middle ones faint. Same 13 frames, same chart.")
    for k, (name, size, colour) in enumerate(SIZES):
        x = 280 + k * 560
        sheet.text((x, 150), name, 30, bold=True, anchor="ma")
        for i in (3, 6, 9):
            figure(sheet, x, 520, pose(SPACING[i], size), shade(colour, 0.78), 2)
        figure(sheet, x, 520, pose(0, size), shade(colour, 0.45), 3)
        figure(sheet, x, 520, pose(1, size), colour, 5)
        trail = [pose(t, size)[2] for t in SPACING]
        for px, py in trail:
            sheet.oval(x + px, 520 + py, 4, 4, colour, 1, colour)
        sheet.chart(x - 200, 800, 400, SPACING, "head chart")
        sheet.text((x, 860), f"head travels {travel(size):.0f} units", 24, colour, True, "ma")
    sheet.text((100, 940), "Subtle and broad differ in how far, not in how the move is built.", 28)
    sheet.text((100, 990), "A tiny move needs a tool fine enough to hold it: under a line's width, hand drawings start to shimmer.", 24, SOFT)
    sheet.save("02.tiny.or.broad.jpg")

    # checks
    for _, size, _ in SIZES:
        start, end = pose(0, size), pose(1, size)
        assert start == pose(0, 1.0), "all three start from one pose"
        assert end != start, "all three move"
        for t in SPACING:
            joints = pose(t, size)
            assert abs(math.dist(joints[0], joints[1]) - 190) < 1e-9, "the back keeps its length"
            assert abs(math.dist(joints[1], joints[2]) - 70) < 1e-9, "the neck keeps its length"
        angle = [math.degrees(math.atan2(pose(t, size)[1][0], -pose(t, size)[1][1])) for t in SPACING]
        assert all(abs(a / angle[-1] - s) < 1e-9 for a, s in zip(angle, SPACING)), "the chart is the same at every size"
    assert travel(1.2) > 8 * travel(0.12), "broad travels many times further"
    widest_tiny = max(math.dist(pose(a, 0.12)[2], pose(b, 0.12)[2]) for a, b in zip(SPACING, SPACING[1:]))
    print("checks passed: head travel", [round(travel(s)) for _, s, _ in SIZES], "widest tiny gap", round(widest_tiny, 1))


if __name__ == "__main__":
    main()
