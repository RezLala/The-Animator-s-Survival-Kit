"""Practice for SK08 breaking the joints in small actions: a finger unfurling and a hammer hitting a nail."""
import arm
from kit import BLUE, INK, RED, SOFT, Sheet, shade, smooth

FINGER = (92, 70, 54)
CURLED = (60, -40, -140)
POINTING = (90, 90, 90)
FINGER_FRAMES = 16
TOGETHER = ((0, 16),) * 3
ROOT_FIRST = ((0, 9), (3, 13), (6, 16))

HAMMER = (210, 157, 112)  # upper arm, forearm, hand with the hammer
RAISED = (-20, 100, 160)
STRUCK = (-55, 6, 0)
SPACING = (0.0, 0.05, 0.14, 0.3, 0.52, 0.76, 1.0)  # small steps at the top, big ones into the hit
# how far each bone has got on every drawing of the limber hit: the wrist arrives, the hand comes after
UPPER_FOREARM = (0.0, 0.07, 0.2, 0.42, 0.7, 1.0, 1.0)
HAND = (0.0, -0.04, -0.06, 0.0, 0.2, 0.5, 1.0)


def finger_drawings(timing):
    return [arm.timed(CURLED, POINTING, f, timing) for f in range(0, FINGER_FRAMES + 1, 2)]


def hit(chart_a, chart_b):
    """chart_a moves the upper arm and forearm, chart_b the hand and hammer."""
    out = []
    for p, q in zip(chart_a, chart_b):
        out.append(tuple(s + (e - s) * t for s, e, t in zip(RAISED, STRUCK, (p, p, q))))
    return out


def tone(n, count):
    return shade(INK, 0.7 * (1 - n / (count - 1)))


def finger_panel(sheet, x, y, drawings, label):
    sheet.text((x - 300, y - 290), label, 26, BLUE, True)
    sheet.line([(x - 120, y + 120), (x - 60, y + 60), (x - 14, y + 8)], INK, 4)
    path = []
    for n, angles in enumerate(drawings):
        pts = arm.joints((x, y), angles, FINGER)
        arm.draw(sheet, pts, tone(n, len(drawings)), 3, (26, 22, 18))
        path.append(pts[-1])
    sheet.line(smooth(path), RED, 3)
    for p in path:
        sheet.oval(*p, 5, 5, RED, 1, RED)


def hammer_panel(sheet, x, y, drawings, label):
    sheet.text((x - 230, y - 270), label, 26, BLUE, True)
    nail = arm.joints((x, y), STRUCK, HAMMER)[-1]
    path = []
    for n, angles in enumerate(drawings):
        pts = arm.joints((x, y), angles, HAMMER)
        colour = tone(n, len(drawings))
        arm.draw(sheet, pts, colour, 3, (22, 18, 9))
        tip, wrist = pts[-1], pts[-2]
        dx, dy = (tip[0] - wrist[0]) / HAMMER[2], (tip[1] - wrist[1]) / HAMMER[2]
        sheet.line([(tip[0] - dy * 34, tip[1] + dx * 34), (tip[0] + dy * 34, tip[1] - dx * 34)], colour, 17)
        path.append(tip)
        sheet.text((tip[0] + 12, tip[1] - 56), str(n + 1), 18, colour, True)
    sheet.line(smooth(path), RED, 3)
    sheet.line([(nail[0] - 50, nail[1] + 62), (nail[0] + 200, nail[1] + 62)], INK, 4)
    sheet.line([(nail[0], nail[1] + 30), (nail[0], nail[1] + 62)], INK, 6)


def main():
    sheet = Sheet("Even in little things", "Darker is later. The red line is the path of the tip.", 1920, 1320)
    finger_panel(sheet, 400, 450, finger_drawings(TOGETHER), "Finger: all joints together")
    finger_panel(sheet, 1360, 450, finger_drawings(ROOT_FIRST), "Finger: root, then middle, then tip")
    hammer_panel(sheet, 330, 940, hit(SPACING, SPACING), "Hammer: arm in one piece of timing")
    hammer_panel(sheet, 1290, 940, hit(UPPER_FOREARM, HAND), "Hammer: the wrist arrives, the hand snaps after")
    sheet.chart(110, 1250, 800, SPACING, "spacing of the hit: close at the top, wide at the nail")
    sheet.save("05.little.things.jpg")

    # checks
    together, in_turn = finger_drawings(TOGETHER), finger_drawings(ROOT_FIRST)
    assert together[0] == in_turn[0] == CURLED
    assert all(abs(p - q) < 1e-9 for p, q in zip(in_turn[-1], POINTING)), "same end"
    done = arm.arrival(CURLED, POINTING, ROOT_FIRST, FINGER_FRAMES)
    assert done[0] < done[1] < done[2], "the root arrives first, the tip last"
    bend = [abs(p[2] - p[1]) - abs(q[2] - q[1]) for p, q in zip(in_turn, together)]
    assert max(bend) > 25, "the tip stays curled longer"
    steps = [b - a for a, b in zip(SPACING, SPACING[1:])]
    assert steps == sorted(steps), "every step into the nail is bigger than the last"
    assert UPPER_FOREARM.index(1.0) < HAND.index(1.0), "the wrist arrives before the hand"
    assert min(HAND) < 0, "the hand is left behind at the start"
    plain, limber = hit(SPACING, SPACING), hit(UPPER_FOREARM, HAND)
    assert plain[0] == limber[0] and plain[-1] == limber[-1], "same keys"
    arrive = UPPER_FOREARM.index(1.0)
    wrists = [arm.joints((0, 0), a, HAMMER) for a in limber]
    assert wrists[arrive][2] == wrists[-1][2] and wrists[arrive][3][1] < wrists[-1][3][1] - 25, "hand still up"
    print("checks passed: finger bones arrive on frames", done)


if __name__ == "__main__":
    main()
