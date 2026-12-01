"""Practice for SK01.14, SK01.15 and the timing table: two different walks, a four frame step run, dialogue that goes somewhere."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, chain, ease, hopper, knee, mix, shade

# name, frames per step, step length, body height at contact, down, passing, up, lean
WALKS = [("quick and light", 12, 70, 66, 58, 76, 84, 4),
         ("slow and heavy", 16, 54, 60, 44, 62, 66, 14)]
RUN_STEP = 4


def walk_pose(walk, frame):
    """Contact, down, passing, up, then the next contact. Returns hip height and both feet."""
    _, step, length, contact, down, passing, up, _ = walk
    t = (frame % step) / step
    heights = [contact, down, passing, up, contact]
    i = min(3, int(t * 4))
    h = mix(heights[i], heights[i + 1], ease(t * 4 - i))
    planted = (length / 2 - length * t, 0)                       # slides back under the body
    swinging = (-length / 2 + length * ease(t), math.sin(math.pi * t) * 26)
    first = (frame // step) % 2 == 0
    return h, (planted, swinging) if first else (swinging, planted)


def stick(sheet, x, ground, hip_h, feet, lean, colour=INK, arm_swing=0.0, width=4):
    hip = (x, ground - hip_h)
    for j, (fx, fh) in enumerate(feet):
        c = colour if j == 0 else shade(colour, 0.5)
        kn, foot = knee(hip, (x + fx, ground - fh), 44, 44, 1)
        sheet.line([hip, kn, foot, (foot[0] + 18, foot[1])], c, width)
    top = (x + math.sin(math.radians(lean)) * 66, hip[1] - math.cos(math.radians(lean)) * 66)
    sheet.line([hip, top], colour, width)
    sheet.oval(top[0] + 4, top[1] - 24, 22, 22, colour, width)
    for side in (-1, 1):
        a = 90 - side * arm_swing
        sheet.line(chain((top[0], top[1] + 12), [34, 30], [a, a - 20]), colour if side > 0 else shade(colour, 0.5), width)


def head(sheet, x, y, mouth, tilt, colour):
    sheet.oval(x, y, 58, 66, colour, 3, None, tilt)
    sheet.line([(x + 55, y - 12), (x + 80, y + 8), (x + 54, y + 16)], colour, 3)
    sheet.oval(x + 28, y - 18, 5, 8, colour, 3, colour)
    sheet.oval(x + 28, y + 36, 18, max(2, mouth * 18), colour, 3, None, tilt)


def main():
    sheet = Sheet("Walks, a run and dialogue", "Frames at 24 per second. The quick walk shows every third frame, the heavy walk every second frame.", 1920, 1700)
    for r, walk in enumerate(WALKS):
        name, step, length = walk[0], walk[1], walk[2]
        ground = 420 + r * 390
        sheet.text((60, ground - 280), f"WALK, {name}: {step} frames a step", 26, bold=True)
        sheet.line([(60, ground), (1860, ground)], SOFT, 2)
        for k, f in enumerate(range(0, step + 1, 3 if step == 12 else 2)):
            h, feet = walk_pose(walk, f)
            x = 160 + k * (400 if step == 12 else 200)
            stick(sheet, x, ground, h, feet, walk[7], arm_swing=30 * math.cos(math.pi * f / step) * (1 if r == 0 else 0.5))
            label = {0: "contact", step // 4: "down", step // 2: "passing", 3 * step // 4: "up", step: "contact"}.get(f, "")
            sheet.number(x, ground + 28, f + 1, f in (0, step))
            sheet.text((x, ground + 48), label, 19, BLUE, anchor="ma")

    ground = 1200
    sheet.text((60, ground - 280), f"RUN, {RUN_STEP} frames a step, a new drawing on every frame", 26, bold=True)
    sheet.line([(60, ground), (1860, ground)], SOFT, 2)
    phases = [((22, 0), (-40, 30), 66), ((-4, 0), (-20, 46), 58), ((-34, 6), (16, 40), 72), ((-46, 24), (30, 20), 84)]
    for f in range(2 * RUN_STEP + 1):
        a, b, h = phases[f % RUN_STEP]
        feet = (a, b) if (f // RUN_STEP) % 2 == 0 else (b, a)
        x = 160 + f * 200
        stick(sheet, x, ground, h, feet, 22, arm_swing=55 * math.cos(math.pi * f / RUN_STEP))
        sheet.number(x, ground + 28, f + 1, f % RUN_STEP == 0)

    sheet.text((60, 1320), "DIALOGUE: the whole head travels somewhere while the mouth works", 26, bold=True)
    mouths = [0.1, 0.55, 0.9, 0.3, 0.7, 1.0, 0.45, 0.1]
    for k, m in enumerate(mouths):
        t = ease(k / (len(mouths) - 1))
        x, y, tilt = 150 + k * 220 + t * 40, mix(1490, 1530, t), mix(-12, 16, t)
        head(sheet, x, y, m, tilt, INK)
        sheet.number(150 + k * 220, 1640, k + 1)
    sheet.line([(150 + k * 220 + 40 * ease(k / 7), mix(1400, 1440, ease(k / 7))) for k in range(8)], RED, 3)
    sheet.text((60, 1365), "red line: the path of the head", 19, RED)
    sheet.save("04.walks.runs.dialogue.jpg")

    # checks
    for walk in WALKS:
        for f in range(walk[1] * 2):
            _, feet = walk_pose(walk, f)
            assert min(h for _, h in feet) == 0, "a walk always has a foot on the ground"
    assert any(min(a[1], b[1]) > 0 for a, b, _ in phases), "a run leaves the ground"
    print("checks passed: both walks keep a foot down, the run leaves the ground")


if __name__ == "__main__":
    main()
