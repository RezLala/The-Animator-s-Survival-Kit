"""Practice for SK08 successive breaking of joints: an arm goes up and comes down, stiff and then limber."""
import arm
from kit import BLUE, INK, RED, SOFT, Sheet, graph, shade

LOW = (-72, -72, -72)  # hanging, a little away from the body
HIGH = (80, 80, 80)
FRAMES = 24
TOGETHER = ((0, 24), (0, 24), (0, 24))
IN_TURN = ((0, 14), (4, 19), (8, 24))  # elbow end first, then the wrist, then the hand
DRAWINGS = (0, 4, 8, 12, 16, 20, 24)
ROWS = (
    ("Up, all at once", "a straight arm sweeps round: stiff", LOW, HIGH, TOGETHER),
    ("Up, one joint after another", "the upper arm leads, forearm and hand trail underneath", LOW, HIGH, IN_TURN),
    ("Down, one joint after another", "the upper arm leads again, so the elbow breaks the other way", HIGH, LOW, IN_TURN),
)


def figure(sheet, x, y, colour=INK):
    """A plain body behind the arm. (x, y) is the shoulder."""
    sheet.oval(x - 34, y - 8, 24, 21, colour, 3)
    sheet.line([(x - 42, y - 13), (x - 41, y - 12)], colour, 5)
    sheet.line([(x - 25, y - 13), (x - 24, y - 12)], colour, 5)
    sheet.line([(x - 42, y + 1), (x - 26, y + 2)], colour, 2)
    sheet.line([(x - 52, y + 18), (x - 58, y + 130)], colour, 3)
    sheet.line([(x - 8, y + 14), (x - 4, y + 130)], colour, 3)


def main():
    sheet = Sheet("Break the joints one at a time", "Same start, same end and the same 24 frames. Every fourth frame "
                  "is drawn. Blue marks the breakdown, frame 8.", 1920, 1960)
    for row, (name, note, a, b, timing) in enumerate(ROWS):
        top = 150 + row * 485
        sheet.text((48, top), name, 30, BLUE, True)
        sheet.text((48, top + 42), note, 20, SOFT)
        for i, f in enumerate(DRAWINGS):
            x, y = 200 + i * 260, top + 275
            colour = BLUE if f == 8 else INK
            figure(sheet, x, y, colour)
            pts = arm.joints((x, y), arm.timed(a, b, f, timing), (80, 70, 36))
            arm.draw(sheet, pts, colour, 3, (15, 12, 9))
            sheet.text((x - 20, y + 142), f"frame {f}", 17, SOFT, anchor="ma")
    sheet.text((48, 1630), "angle of each bone, frame by frame, going up one after another: upper arm black, "
               "forearm blue, hand red", 20, SOFT)
    for i, colour in enumerate((INK, BLUE, RED)):
        values = [arm.timed(LOW, HIGH, f, IN_TURN)[i] for f in range(FRAMES + 1)]
        graph(sheet, 100, 1680, 1740, 240, values, -80, 90, colour)
    sheet.save("03.break.the.joints.jpg")

    # checks
    stiff = [arm.timed(LOW, HIGH, f, TOGETHER) for f in range(FRAMES + 1)]
    assert all(abs(p[1] - p[0]) < 1e-9 and abs(p[2] - p[0]) < 1e-9 for p in stiff), "stiff: no joint ever bends"
    for a, b, sign in ((LOW, HIGH, -1), (HIGH, LOW, 1)):
        poses = [arm.timed(a, b, f, IN_TURN) for f in range(FRAMES + 1)]
        assert poses[0] == a and all(abs(p - q) < 1e-9 for p, q in zip(poses[-1], b)), "same keys"
        for p in poses[1:-1]:
            assert (p[1] - p[0]) * sign >= -1e-9 and (p[2] - p[1]) * sign >= -1e-9, "trails the right way"
        assert (poses[12][1] - poses[12][0]) * sign > 20, "a clear break in the middle drawing"
        done = arm.arrival(a, b, IN_TURN, FRAMES)
        assert done[0] < done[1] < done[2], "upper arm arrives first, hand last"
    limber = arm.timed(LOW, HIGH, 8, IN_TURN)
    middle = arm.joints((0, 0), limber)
    straight = arm.joints((0, 0), (limber[0],) * 3)  # the same upper arm with no joint broken
    assert middle[3][1] > straight[3][1] + 80, "going up, the hand is still low in the middle (screen y is down)"
    print("checks passed: bones arrive on frames", arm.arrival(LOW, HIGH, IN_TURN, FRAMES))


if __name__ == "__main__":
    main()
