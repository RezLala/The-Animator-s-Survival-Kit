"""Practice for SK03 the three ways: straight ahead, pose to pose, and what each one costs.

A bouncing creature crosses the page toward a flag. Its size and path are made three ways.
"""
import math
import random

from kit import BLUE, INK, RED, SOFT, Sheet, mix, shade

FRAMES = 49
START, GOAL = 170.0, 1700.0
SIZE = 46.0
POSES = [1, 13, 25, 37, 49]
BOUNCE = 90.0


def straight_ahead(seed=7):
    """Each drawing is made from the one before it. Small differences pile up."""
    rng = random.Random(seed)
    x, size, phase, out = START, SIZE, 0.0, []
    for _ in range(FRAMES):
        out.append((x, abs(math.sin(phase)) * BOUNCE * rng.uniform(0.7, 1.5), size))
        x += (GOAL - START) / (FRAMES - 1) * rng.uniform(0.55, 1.1)
        size *= rng.uniform(0.992, 1.030)
        phase += math.pi / 12 * rng.uniform(0.8, 1.25)
    return out


def key_pose(frame):
    t = (frame - 1) / (FRAMES - 1)
    return (mix(START, GOAL, t), 0.0 if (frame - 1) % 24 == 0 else BOUNCE, SIZE)


def pose_to_pose():
    """Exact poses with even in-betweens. Clear and on size, but it moves in straight lines."""
    out = []
    for f in range(1, FRAMES + 1):
        a = max(p for p in POSES if p <= f)
        b = min(p for p in POSES if p >= f)
        t = 0.0 if a == b else (f - a) / (b - a)
        out.append(tuple(mix(u, v, t) for u, v in zip(key_pose(a), key_pose(b))))
    return out


def combined():
    """The same poses, then a run straight through them: the height follows a round arc."""
    out = []
    for f, (x, _, size) in enumerate(pose_to_pose(), 1):
        phase = ((f - 1) % 24) / 24
        out.append((x, math.sin(math.pi * phase) * BOUNCE if phase else 0.0, size))
    return out


def creature(sheet, x, ground, height, size, colour, width=3):
    y = ground - height - size
    sheet.oval(x, y, size * 0.9, size, colour, width, None)
    sheet.oval(x + size * 0.32, y - size * 0.25, size * 0.1, size * 0.13, colour, 1, colour)


def main():
    sheet = Sheet("Three ways to work", "Every fourth drawing of a hop to the flag. Blue marks the planned poses.", 1920, 1150)
    rows = [("1  Straight ahead: lively, but the size and the timing wander", straight_ahead(), 480),
            ("2  Pose to pose: clear and exact, but stiff between the poses", pose_to_pose(), 800),
            ("3  Both: planned poses, then a run through them", combined(), 1110)]
    for name, path, ground in rows:
        sheet.text((60, ground - 305 if ground == 480 else ground - 255), name, 26, bold=True)
        sheet.line([(60, ground), (1860, ground)], SOFT, 2)
        sheet.line([(GOAL + 100, ground), (GOAL + 100, ground - 150)], INK, 3)
        sheet.shape([(GOAL + 100, ground - 150), (GOAL + 160, ground - 132), (GOAL + 100, ground - 112)],
                    RED, 3, shade(RED, 0.6))
        trail = [(x, ground - h - s) for x, h, s in path]
        sheet.line(trail, shade(INK, 0.75), 2)
        for f in range(1, FRAMES + 1, 4):
            x, h, s = path[f - 1]
            planned = f in POSES and ground != 480
            creature(sheet, x, ground, h, s, BLUE if planned else shade(INK, 0.2), 4 if planned else 2)
    sheet.save("03.straight.ahead.and.pose.to.pose.jpg")

    # checks
    wild, stiff, both = straight_ahead(), pose_to_pose(), combined()
    assert wild[-1][2] > SIZE * 1.4, "straight ahead has changed size badly by the end"
    assert abs(wild[-1][0] - GOAL) > 60, "straight ahead misses its mark"
    assert straight_ahead() == wild, "the same seed gives the same run"
    for f in POSES:
        for path in (stiff, both):
            assert all(abs(a - b) < 1e-9 for a, b in zip(path[f - 1], key_pose(f))), "planned poses are hit"
    assert all(abs(s - SIZE) < 1e-9 for _, _, s in stiff + both), "posed versions keep their size"

    def steps(path, a, b):
        return [round(path[i + 1][1] - path[i][1], 6) for i in range(a - 1, b - 1)]

    assert len(set(steps(stiff, 1, 13))) == 1, "plain in-betweens move by equal steps"
    assert len(set(steps(both, 1, 13))) > 8, "the run through the poses eases into the top"
    print("checks passed: straight ahead ends at size", round(wild[-1][2]), "instead of", round(SIZE),
          "and at x", round(wild[-1][0]), "instead of", round(GOAL))


if __name__ == "__main__":
    main()
