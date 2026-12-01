"""SK06.28 to 33: one arm swing, made limber in five steps. 32 frames: 16 forward and 16 back."""
import math

from kit import BLUE, INK, SOFT, Sheet, shade, smooth, toward
from walk import arm

NAMES = ["Mechanical", "Drag the hand", "Break the elbow", "Overlap the hand", "Move the shoulder on an arc"]
CENTRE = (0, 0)
REACH = 30


def pose(stage, frame):
    turn = math.tau * frame / 32
    swing = -48 * math.cos(turn)  # back on frame 0, forward on frame 16
    speed = math.sin(turn)        # positive while the arm comes forward
    elbow = -34 * speed if stage >= 3 else 0.0
    hand = 0.0
    if stage >= 2:
        late = math.sin(turn - math.tau * 4 / 32) if stage >= 4 else speed
        hand = -42 * late
    angle = 90 + (34 * math.cos(turn) if stage >= 5 else 0)
    shoulder = toward(*CENTRE, angle, REACH)
    return shoulder, swing, elbow, hand


def check():
    for f in range(32):
        assert pose(1, f)[2] == 0 and pose(2, f)[2] == 0
        assert math.dist(pose(5, f)[0], CENTRE) - REACH < 1e-6
    assert pose(2, 8)[3] < 0 < pose(2, 24)[3]        # the hand trails both ways
    assert pose(3, 8)[2] < 0 < pose(3, 24)[2]        # bent the wrong way coming forward
    assert abs(pose(4, 18)[3]) > abs(pose(2, 18)[3])  # still trailing after the turn
    xs = [pose(5, f)[0][0] for f in range(32)]
    assert max(xs) - min(xs) > 30 and len({round(pose(4, f)[0][0], 3) for f in range(32)}) == 1


def main():
    check()
    sheet = Sheet("Limber up the arm swing", "Top: the swing forward, frames 0 to 16. Bottom: the swing back. "
                  "The thin line is the path of the fingertips.")
    for n, name in enumerate(NAMES, 1):
        x = 210 + (n - 1) * 375
        sheet.text((x, 160), f"{n}  {name}", 24, bold=True, anchor="ma")
        for frames, y, colour in ((range(0, 17, 4), 360, INK), (range(16, 33, 4), 770, BLUE)):
            sheet.oval(x - 4, y - 84, 26, 26, SOFT, 2)
            path = []
            for f in range(frames.start, frames.stop):
                s, swing, elbow, hand = pose(n, f)
                at = (x + s[0] * 1.2, y + s[1] * 1.2)
                e = toward(*at, -90 + swing, 46 * 1.9)
                w = toward(*e, -90 + swing + elbow, 42 * 1.9)
                path.append(toward(*w, -90 + swing + elbow + hand, 18 * 1.9))
            sheet.line(smooth(path, 3), shade(colour, 0.5), 2)
            for i, f in enumerate(frames):
                s, swing, elbow, hand = pose(n, f)
                at = (x + s[0] * 1.2, y + s[1] * 1.2)
                c = shade(colour, 0.6 - 0.15 * i)
                e, w, _ = arm(sheet, at, swing, elbow, hand, c, 4, 1.9)
                for px, py in (at, e, w):
                    sheet.oval(px, py, 5, 5, c, 2)
            sheet.text((x, y + 240), f"frames {frames.start} to {frames.stop - 1}", 18, colour, anchor="ma")
    sheet.save("03.arm.swing.jpg")


main()
