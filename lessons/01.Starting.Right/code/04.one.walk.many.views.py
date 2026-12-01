"""Practice for SK01 plain figures: one walk with no style, seen from the side, three quarters and the front.

The walk is worked out once in depth. Each view only turns it.
"""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, ease, mix, shade

CYCLE = 32           # film frames for two steps
STRIDE = 150.0       # how far a planted foot travels back under the body
LIFT = 46.0
THIGH = SHIN = 108.0
HIPS, SHOULDERS = 30.0, 46.0  # half widths


def foot(frame, phase):
    """Forward and height of one foot, measured from under the hips. phase is 0 or half a cycle."""
    u = ((frame + phase) % CYCLE) / CYCLE
    if u < 0.5:                                   # planted: slides back at an even pace under the body
        return STRIDE / 2 - STRIDE * u / 0.5, 0.0
    s = (u - 0.5) / 0.5
    return -STRIDE / 2 + STRIDE * ease(s), LIFT * math.sin(math.pi * s)


def hip_height(frame):
    """Low just after each contact, high just after the legs pass."""
    return 196 - 9 * math.cos(math.tau * 2 * (frame / CYCLE - 1 / 16))


def knee(hip, ankle):
    """Two bone leg in the walking plane. Points are (forward, up). The knee leads."""
    dx, dy = ankle[0] - hip[0], ankle[1] - hip[1]
    d = min(math.hypot(dx, dy), THIGH + SHIN - 1e-6)
    a = math.atan2(dy, dx) + math.acos((THIGH ** 2 + d ** 2 - SHIN ** 2) / (2 * THIGH * d))
    return hip[0] + THIGH * math.cos(a), hip[1] + THIGH * math.sin(a)


def body(frame):
    """Every line of the figure as points of (forward, up, across)."""
    h = hip_height(frame)
    lines = []
    for side, phase in ((-1, 0), (1, CYCLE // 2)):
        z = side * HIPS
        f, up = foot(frame, phase)
        k = knee((0.0, h), (f, up))
        lines.append((side, [(0, h, z), (k[0], k[1], z), (f, up, z), (f + 26, up, z + side * 9)]))
        swing = -foot(frame, phase)[0] / (STRIDE / 2)   # each arm goes against the leg on its side
        sz = side * SHOULDERS
        elbow = (62 * math.sin(0.55 * swing), h + 120 - 62 * math.cos(0.55 * swing), sz)
        hand = (elbow[0] + 56 * math.sin(0.55 * swing + 0.35), elbow[1] - 56 * math.cos(0.55 * swing + 0.35), sz)
        lines.append((side, [(0, h + 120, sz), elbow, hand]))
    lines.append((0, [(0, h, -HIPS), (0, h, HIPS), (0, h + 120, SHOULDERS), (0, h + 120, -SHOULDERS), (0, h, -HIPS)]))
    lines.append((0, [(0, h + 120, 0), (3.0, h + 137, 0)]))  # neck
    return lines, (4.0, h + 164, 0.0)


def turn(p, yaw):
    """Screen place of a point when the figure is turned yaw degrees: 0 side on, 90 facing us."""
    a = math.radians(yaw)
    f, up, across = p
    return f * math.cos(a) + across * math.sin(a), up


def draw(sheet, x, floor, frame, yaw, scale=0.7):
    """The figure about the point under its hips, at scale."""
    lines, head = body(frame)

    def at(p):
        sx, up = turn(p, yaw)
        return x + sx * scale, floor - up * scale

    for side, pts in sorted(lines, key=lambda line: line[0]):
        colour = shade(INK, 0.55) if side < 0 else (BLUE if side > 0 else INK)
        sheet.line([at(p) for p in pts], colour, 4)
    sheet.oval(*at(head), 25 * scale, 30 * scale, INK, 3, None)
    sheet.line([at((head[0] + 20, head[1], 0.0)), at((head[0] + 38, head[1] - 5, 0.0))], RED, 3)


def main():
    sheet = Sheet("One walk, many views", "Five drawings of one step in a 32 frame cycle. The blue arm and leg are the same side in every row.")
    frames = (0, 4, 8, 12, 16)
    for r, (name, yaw) in enumerate((("Side on", 0), ("Three quarters", 45), ("Facing us", 90))):
        floor = 420 + r * 290
        sheet.line([(260, floor), (1860, floor)], shade(INK, 0.8), 2)
        sheet.text((60, floor - 150), name, 26, bold=True)
        for c, frame in enumerate(frames):
            x = 440 + c * 320
            draw(sheet, x, floor, frame, yaw)
            if r == 0:
                sheet.text((x, 116), f"frame {frame + 1}", 20, SOFT, anchor="ma")
    for c, word in enumerate(("contact", "down", "passing", "up", "contact")):
        sheet.text((440 + c * 320, 1030), word, 22, anchor="ma")
    sheet.save("04.one.walk.many.views.jpg")

    # checks
    speed = STRIDE / (CYCLE / 2)
    for phase in (0, CYCLE // 2):
        planted = [f for f in range(CYCLE) if ((f + phase) % CYCLE) < CYCLE // 2]
        planted.sort(key=lambda f: (f + phase) % CYCLE)
        world = [foot(f, phase)[0] + speed * ((f + phase) % CYCLE) for f in planted]
        assert max(world) - min(world) < 1e-9, "a planted foot does not slide on the ground"
    assert body(0) == body(CYCLE), "the cycle closes"
    for f in range(CYCLE):
        for side, pts in body(f)[0]:
            if side and len(pts) == 4:
                hip, k, ankle = [(p[0], p[1]) for p in pts[:3]]
                assert abs(math.dist(hip, k) - THIGH) < 1e-6 and abs(math.dist(k, ankle) - SHIN) < 1e-4, "legs keep length"
            for p in pts:
                assert len({round(turn(p, y)[1], 9) for y in (0, 45, 90)}) == 1, "turning never changes a height"
    assert hip_height(2) < hip_height(0) < hip_height(8) < hip_height(10), "down after contact, up after passing"
    print("checks passed: planted feet hold still, heights agree in every view, ground speed", speed, "a frame")


if __name__ == "__main__":
    main()
