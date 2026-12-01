"""Practice for SK12.41 to SK12.43: the same travelling bend, with a snap or without one."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, mix, shade, smooth, toward

LINKS = 8
CYCLE = 20    # frames for the whip to come round once
SLOW = 40     # frames for the wave
LAG = 0.42    # in the wave: how far, in radians, each link runs behind the one before
WHIP_LAG = 0.25
SNAP = 0.95   # how strongly the whip's time is bunched (0 would be even)


def wave(frame, link):
    """The angle of one link in the slow version: even, cushioned at both ends, later toward the tip."""
    phase = math.tau * frame / SLOW - link * LAG
    return (16 + 5 * link) * math.sin(phase)


def whip(frame, link):
    """The same travelling bend, bunched in time: slow to gather, very fast through the snap."""
    phase = math.tau * frame / CYCLE - link * WHIP_LAG
    sharp = phase + SNAP * math.sin(phase)
    return (22 + 9 * link) * math.sin(sharp)


def chain(action, frame, x, y, length=40):
    pts = [(x, y)]
    for link in range(LINKS):
        pts.append(toward(*pts[-1], action(frame, link), length))
    return pts


def tip_steps(action, cycle):
    """How far the tip moves from each frame to the next, over one cycle."""
    tips = [chain(action, f, 0, 0)[-1] for f in range(cycle + 1)]
    return [math.dist(a, b) for a, b in zip(tips, tips[1:])]


def peak(action, cycle, link):
    return max(range(cycle), key=lambda f: action(f, link))


def exact_peak(action, cycle, link):
    return max((f / 100 for f in range(cycle * 100)), key=lambda f: action(f, link))


# our blink: how far the lid is shut on each frame (1 is shut). The lashes follow one frame behind.
LID = (0.0, 0.45, 1.0, 1.0, 0.7, 0.3, 0.05, 0.0, 0.0)


def lash(frame):
    """Where the lash tips are: the lid, a frame late."""
    return LID[max(0, frame - 1)]


def eye(sheet, x, y, r, shut, trail, colour=INK):
    edge = y - r + 2 * r * shut * 0.82
    if shut < 0.9:
        sheet.oval(x, y, r, r, colour, 4)
        sheet.oval(x + r * 0.2, max(y, edge + r * 0.3), r * 0.2, r * 0.2, colour, 1, colour)
    lid = [(x - r * 1.05, y), (x - r * 0.6, mix(y, edge, 0.85)), (x, edge), (x + r * 0.6, mix(y, edge, 0.85)),
           (x + r * 1.05, y)]
    sheet.line(smooth(lid), colour, 6)
    # lashes lean the way the lid has just come from
    drag = shut - trail
    for i in (-1, 0, 1, 2):
        root = (x + i * r * 0.32, edge + abs(i) * r * 0.07)
        angle = 90 - i * 22 - shut * 150 + drag * 85
        mid = toward(*root, angle + drag * 30, r * 0.32)
        sheet.line(smooth([root, mid, toward(*mid, angle, r * 0.3)]), colour, 3)


def trails(sheet, x, y, action, cycle, label, colour):
    sheet.text((x - 40, y - 300), label, 26, colour, bold=True)
    frames = range(0, cycle, max(1, cycle // 10))
    for n, f in enumerate(frames):
        sheet.line(smooth(chain(action, f, x, y)), shade(colour, 0.8 - 0.75 * n / (len(frames) - 1)), 4)
    tips = [chain(action, f, x, y)[-1] for f in range(cycle + 1)]
    sheet.line(tips, shade(INK, 0.55), 1)
    for px, py in tips:
        sheet.oval(px, py, 4, 4, INK, 1, INK)
    sheet.oval(x, y, 9, 9, colour, 1, colour)
    sheet.text((x - 40, y + 260), "a dot is the tip on one frame", 19, SOFT)


def main():
    sheet = Sheet("Whip and wave", "Our own eight link line, held at the left end.", 1920, 1800)
    trails(sheet, 120, 450, whip, CYCLE, f"WHIP: {CYCLE} frames, bunched", RED)
    trails(sheet, 720, 450, wave, SLOW, f"WAVE: {SLOW} frames, even", BLUE)
    sheet.text((1320, 150), "How far the tip moves each frame", 26, bold=True)
    for n, (action, cycle, colour) in enumerate(((whip, CYCLE, RED), (wave, SLOW, BLUE))):
        steps = tip_steps(action, cycle)
        top = max(tip_steps(whip, CYCLE))
        base = 420 + n * 260
        width = 520 / SLOW
        for i, s in enumerate(steps):
            px = 1320 + i * width
            sheet.shape([(px, base), (px + width - 3, base), (px + width - 3, base - s / top * 200),
                         (px, base - s / top * 200)], colour, 0, colour)
        sheet.line([(1320, base), (1840, base)], SOFT, 2)
        sheet.text((1320, base + 10), "whip" if action is whip else "wave", 20, colour, bold=True)

    sheet.text((60, 800), "Each link turns a little later than the one before (whip, one cycle)", 26, bold=True)
    x, y, width, height = 100, 1300, 1740, 400
    for link, colour in ((0, shade(RED, 0.6)), (3, RED), (7, INK)):
        values = [whip(f, link) for f in range(CYCLE + 1)]
        pts = [(x + width * f / CYCLE, y - (v + 90) / 180 * height) for f, v in enumerate(values)]
        sheet.line(pts, colour, 4)
        best = peak(whip, CYCLE, link)
        sheet.oval(*pts[best], 9, 9, colour, 3)
        left = link == 0  # keeps this label clear of the next line
        sheet.text((pts[best][0] - (16 if left else 0), pts[best][1] - (8 if left else 18)),
                   f"link {link + 1}: frame {best + 1}", 19, colour, bold=True, anchor="rb" if left else "mb")
    for f in range(CYCLE + 1):
        sheet.text((x + width * f / CYCLE, y + 10), str(f + 1), 16, anchor="ma")

    sheet.text((60, 1380), "THE SAME IDEA ON AN EYE: the lashes arrive a frame after the lid, one drawing a frame",
               26, bold=True)
    for i, shut in enumerate(LID):
        px = 150 + i * 200
        eye(sheet, px, 1580, 54, shut, lash(i))
        sheet.text((px, 1720), str(i + 1), 20, anchor="ma")
    sheet.save("06.whip.and.wave.jpg")

    # checks
    for action, cycle in ((whip, CYCLE), (wave, SLOW)):
        assert all(abs(action(f, k) - action(f + cycle, k)) < 1e-6 for f in range(cycle) for k in range(LINKS)), \
            "it repeats"
        peaks = [exact_peak(action, cycle, k) for k in range(LINKS)]
        later = [(b - a) % cycle for a, b in zip(peaks, peaks[1:])]
        assert all(0 < d < cycle / 4 for d in later), "each link peaks after the one before it"
        swing = [max(action(f, k) for f in range(cycle)) - min(action(f, k) for f in range(cycle))
                 for k in range(LINKS)]
        assert all(b > a for a, b in zip(swing, swing[1:])), "the swing grows toward the tip"

    def bunching(action, cycle):
        steps = tip_steps(action, cycle)
        return max(steps) / (sum(steps) / len(steps))

    assert bunching(whip, CYCLE) > bunching(wave, SLOW) * 1.2, "the whip saves its speed for the snap"
    assert all(lash(i) == LID[i - 1] for i in range(1, len(LID))), "lashes follow the lid"
    print("checks passed: peaks", [peak(whip, CYCLE, k) + 1 for k in range(LINKS)], "bunching",
          round(bunching(whip, CYCLE), 2), round(bunching(wave, SLOW), 2))


if __name__ == "__main__":
    main()
