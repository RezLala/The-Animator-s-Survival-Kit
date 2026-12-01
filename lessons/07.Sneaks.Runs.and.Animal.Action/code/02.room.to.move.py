"""Practice for SK07 too much action in too short a space of time: the same hopping step, more drawings."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, mix, shade
from legs import figure

STRIDE = 150
LIFT = 96


def foot(t):
    """The swinging foot over one step, t from 0 to 1: (x, height)."""
    return (mix(-STRIDE / 2, STRIDE / 2, t), LIFT * math.sin(math.pi * t))


def places(frames, size=1.0):
    return [(foot(i / frames)[0] * size, foot(i / frames)[1] * size) for i in range(frames + 1)]


def biggest_jump(frames, size=1.0):
    p = places(frames, size)
    return max(math.dist(a, b) for a, b in zip(p, p[1:]))


def panel(sheet, x, ground, frames, size, label):
    colour = RED if biggest_jump(frames, size) > 40 else INK
    for i, (px, h) in enumerate(places(frames, size)):
        sheet.oval(x + px, ground - h, 7, 7, BLUE, 2, BLUE if i in (0, frames) else None)
    tx, th = foot(0.5)
    hip = (x - 10, ground - 128 * size)
    figure(sheet, hip, 14, (x + tx * size, ground - th * size), (x + 8, ground), INK, size)
    sheet.line([(x - 190, ground + 2), (x + 190, ground + 2)], SOFT, 2)
    sheet.text((x, ground + 16), label, 22, INK, True, "ma")
    sheet.text((x, ground + 48), f"biggest jump {biggest_jump(frames, size):.0f}", 20, colour, anchor="ma")


def main():
    sheet = Sheet("Give the step room", "Each dot is where the swinging foot is on one frame. "
                  "The same path, shared among more frames, has smaller jumps.", 1920, 1180)
    counts = (4, 8, 12, 16)
    verdict = ("too much action", "still too much", "works (best)", "slow, still works")
    for i, (n, v) in enumerate(zip(counts, verdict)):
        panel(sheet, 270 + 460 * i, 500, n, 1.0, f"{n} frames a step: {v}")
    sheet.text((60, 640), "At 6 frames a step, short legs have less ground to cover", 28, BLUE, True)
    panel(sheet, 500, 1040, 6, 1.0, "long legs, 6 frames")
    panel(sheet, 1360, 1040, 6, 0.45, "short legs, 6 frames")
    sheet.save("02.room.to.move.jpg")

    # checks
    jumps = [biggest_jump(n) for n in counts]
    assert all(a > b for a, b in zip(jumps, jumps[1:])), "more frames, smaller jumps"
    assert jumps[0] > 2.5 * jumps[2], "four frames asks far more of each frame than twelve"
    assert biggest_jump(6, 0.45) < 0.5 * biggest_jump(6, 1.0), "short legs fit a fast step"
    assert all(places(n)[0] == places(4)[0] for n in counts), "same start"
    assert all(math.dist(places(n)[-1], places(4)[-1]) < 1e-9 for n in counts), "same end"
    print("checks passed: biggest jumps", [round(j) for j in jumps])


if __name__ == "__main__":
    main()
