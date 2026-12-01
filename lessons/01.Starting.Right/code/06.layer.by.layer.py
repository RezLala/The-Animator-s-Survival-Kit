"""Practice for SK01 layer by layer: a basic hop first, then two more things built on top without disturbing it."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, ease, shade

CYCLE = 24
RADIUS = 34.0
HIGH = 110.0
EAR = 40.0
LAG = (2, 4)  # frames the first and second ear joints run behind the body


def height(frame):
    """Layer 1: the basic bounce. Quick off the floor, slow over the top."""
    u = (frame % CYCLE) / CYCLE
    return HIGH * 4 * u * (1 - u)


def stretch(frame):
    """Layer 2: flat on the contact, long when travelling fast, round at the top."""
    f = frame % CYCLE
    if f == 0:
        return 0.7
    speed = abs(height(f + 0.5) - height(f - 0.5)) / (HIGH * 4 / CYCLE)
    return 1 + 0.28 * ease(speed)


def ear(frame):
    """Layer 3: two joints that lean back from where the body was heading a few frames before."""
    points = [(0.0, 0.0)]
    for lag in LAG:
        rise = (height(frame - lag + 0.5) - height(frame - lag - 0.5)) / (HIGH * 4 / CYCLE)
        angle = math.radians(115 + 55 * max(-1.0, min(1.0, rise)))   # rising: ear droops. falling: ear lifts
        x, y = points[-1]
        points.append((x + EAR * math.cos(angle), y + EAR * math.sin(angle)))
    return points


def centre(frame):
    return height(frame) + RADIUS * stretch(frame)  # the underside stays on the bounce


def draw(sheet, x, floor, frame, layers, colour, width):
    s = stretch(frame) if layers >= 2 else 1.0
    cy = floor - height(frame) - RADIUS * s
    if layers >= 3:
        top = cy - RADIUS * s + 8
        sheet.line([(x + px, top - py) for px, py in ear(frame)], RED if width > 2 else colour, width + 1)
    sheet.oval(x, cy, RADIUS / s, RADIUS * s, colour, width, None)


def main():
    sheet = Sheet("Layer by layer", "One hop of 24 frames, every third frame. Each row adds one thing and leaves the rows above as they were.")
    names = ("1  The bounce", "2  Add the shape", "3  Add the thing that follows")
    frames = list(range(0, CYCLE + 1, 3))
    for layer, name in enumerate(names, 1):
        floor = 118 + layer * 304
        sheet.text((70, floor - 272), name, 28, bold=True)
        sheet.line([(70, floor), (1850, floor)], SOFT, 3)
        for i, frame in enumerate(frames):
            x = 190 + i * 192
            draw(sheet, x, floor, frame, layer, BLUE if layer == 1 else INK, 4)
            sheet.text((x, floor + 10), str(frame + 1), 18, SOFT, anchor="ma")
    sheet.save("06.layer.by.layer.jpg")

    # checks
    for f in range(CYCLE):
        assert abs((centre(f) - RADIUS * stretch(f)) - height(f)) < 1e-9, "the underside follows the basic bounce"
        assert abs((RADIUS / stretch(f)) * (RADIUS * stretch(f)) - RADIUS ** 2) < 1e-9, "the shape keeps its area"
        joints = ear(f)
        assert all(abs(math.dist(a, b) - EAR) < 1e-9 for a, b in zip(joints, joints[1:])), "the ear keeps its length"
    assert height(0) == height(CYCLE) == 0 and height(CYCLE / 2) == HIGH, "contact and top"
    assert ear(0) == ear(CYCLE) and stretch(0) == stretch(CYCLE) == 0.7, "every layer closes the cycle"
    turn = lambda f, j: math.atan2(ear(f)[j + 1][1] - ear(f)[j][1], ear(f)[j + 1][0] - ear(f)[j][0])
    flips = [next(f for f in range(CYCLE // 4, CYCLE) if turn(f, j) < math.radians(115)) for j in (0, 1)]
    assert CYCLE / 2 < flips[0] < flips[1], "the ear turns after the body does, tip last"
    print("checks passed: body turns at frame", CYCLE // 2 + 1, "ear joints turn at frames", [f + 1 for f in flips])


if __name__ == "__main__":
    main()
