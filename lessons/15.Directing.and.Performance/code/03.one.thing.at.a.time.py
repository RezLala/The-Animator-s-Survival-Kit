"""Practice for SK15.09 and SK15.15 to SK15.18: one thing at a time, and a face that is seen to think."""
from kit import BLUE, INK, RED, SOFT, Sheet, blend, ease, face, pose, shade

PLEASED = pose(turn=0.5, lid=0.5, pupil=(0.3, 0.1), smile=1.0, brow_l=0.4, brow_r=0.4)

# (what moves, start frame, new values). Each part waits for the one before it. Frame choices are ours.
LENGTH = 6
DISAPPOINTED = (
    ("the eyes", 3, {"lid": 0.1, "pupil": (0.7, 0.0)}),
    ("the mouth drops", 11, {"smile": -0.7}),
    ("the eyebrows reverse", 19, {"tilt": -1.0}),
    ("the brow furrows", 27, {"crease": 1.0}),
    ("the chin goes in", 35, {"chin": 1.0}),
)

STILL = pose()
THOUGHT = (
    # name, frames to get there, frames held, new values (measured from the still face)
    ("still", 0, 12, {}),
    ("the opposite first: brows up", 6, 2, {"brow_l": 0.8, "brow_r": 0.8, "tilt": -0.2}),
    ("frown", 8, 16, {"tilt": 1.0, "brow_l": -0.5, "brow_r": -0.5, "lid": 0.35}),
    ("opposite again: brows level", 4, 2, {"tilt": 0.2, "brow_l": -0.7, "brow_r": -0.7, "lid": 0.5}),
    ("one brow lifts", 6, 8, {"tilt": 0.5, "brow_l": -0.6, "brow_r": 1.0, "lid": 0.3}),
    ("a glance aside", 4, 16, {"tilt": 0.5, "brow_l": -0.6, "brow_r": 1.0, "lid": 0.3, "pupil": (0.9, 0.0)}),
)


def on_twos(frame):
    """Hold each drawing for two frames: frames 1 and 2 show drawing 1, and so on."""
    return frame - (frame - 1) % 2


def disappointed(frame):
    p = dict(PLEASED)
    for _, start, new in DISAPPOINTED:
        t = ease((on_twos(frame) - start + 1) / LENGTH)
        p = blend(p, {**p, **new}, t)
    return p


def moving_parts(frame):
    before, now = disappointed(frame - 1), disappointed(frame)
    return [name for name, _, new in DISAPPOINTED if any(before[k] != now[k] for k in new)]


def main():
    sheet = Sheet("One thing at a time", "A pleased face turns disappointed part by part, on twos. Then a face is seen to think.",
                  1920, 1560)
    sheet.text((60, 140), "DISAPPOINTED: each part waits for the one before", 28, bold=True)
    ends = [1] + [start + LENGTH for _, start, _ in DISAPPOINTED]
    labels = ["pleased"] + [name for name, _, _ in DISAPPOINTED]
    for i, (f, label) in enumerate(zip(ends, labels)):
        x = 200 + i * 304
        face(sheet, x, 300, 90, disappointed(f))
        sheet.text((x, 420), label, 21, anchor="ma")
        sheet.text((x, 450), f"frame {f}", 17, SOFT, anchor="ma")
    last = ends[-1]
    for row, (name, start, _) in enumerate(DISAPPOINTED):
        y = 500 + row * 36
        sheet.text((60, y + 2), name, 18)
        for f in range(1, last + 1):
            x = 290 + (f - 1) * 38
            on = name in moving_parts(f) if f > 1 else False
            sheet.shape([(x, y), (x + 33, y), (x + 33, y + 26), (x, y + 26)], shade(SOFT, 0.3), 1,
                        BLUE if f >= start and f < start + LENGTH else None)
            if on:
                sheet.oval(x + 16, y + 13, 5, 5, RED, 1, RED)
    for f in range(1, last + 1, 4):
        sheet.text((290 + (f - 1) * 38 + 16, 500 + 5 * 36 + 6), str(f), 16, anchor="ma")
    sheet.text((60, 710), "blue: the frames given to that part.  red dot: a new drawing of that part on this frame.", 18, SOFT)

    sheet.text((60, 780), "THINKING: a change of shape shows the thought. Pause on each idea.", 28, bold=True)
    poses, previous, clock = [], STILL, 0
    for name, travel, hold, new in THOUGHT:
        target = {**STILL, **new}
        clock += travel + hold
        poses.append((name, travel, hold, target, clock))
        previous = target
    for i, (name, travel, hold, target, end) in enumerate(poses):
        x = 200 + i * 304
        face(sheet, x, 960, 90, target)
        sheet.text((x, 1090), name, 20, anchor="ma")
        sheet.text((x, 1120), f"{travel} frames to move, {hold} held", 17, SOFT, anchor="ma")
    x, y = 60, 1200
    step = 1800 / poses[-1][4]
    for i, (name, travel, hold, target, end) in enumerate(poses):
        for width, colour in ((travel, BLUE), (hold, None)):
            if width:
                sheet.shape([(x, y), (x + width * step - 2, y), (x + width * step - 2, y + 34), (x, y + 34)], INK, 2, colour)
            x += width * step
        sheet.text((x - hold * step / 2, y + 44), str(i + 1), 18, anchor="ma")
    sheet.text((60, y + 80), f"{poses[-1][4]} frames in all.  blue: moving.  white: held, so the audience can read it.", 18, SOFT)

    sheet.text((60, 1340), "The same ending with every part changed at once reads as a jump:", 22, bold=True)
    for i, (f, label) in enumerate(((0.0, "before"), (0.5, "halfway: every part half done"), (1.0, "after"))):
        face(sheet, 360 + i * 520, 1440, 62, blend(PLEASED, disappointed(last), f), width=3)
        sheet.text((360 + i * 520 + 84, 1470), label, 18, SOFT)
    sheet.save("03.one.thing.at.a.time.jpg")

    # checks
    assert all(len(moving_parts(f)) <= 1 for f in range(2, last + 1)), "two parts moved on the same frame"
    for (_, start, _), (_, next_start, _) in zip(DISAPPOINTED, DISAPPOINTED[1:]):
        assert next_start >= start + LENGTH, "a part started before the one before it finished"
    still, antic, frown = poses[0][3], poses[1][3], poses[2][3]
    assert (antic["brow_l"] - still["brow_l"]) * (frown["brow_l"] - still["brow_l"]) < 0, "the antic must go the other way"
    print(f"checks passed: {len(DISAPPOINTED)} parts one after another, antic opposite to the frown")


if __name__ == "__main__":
    main()
