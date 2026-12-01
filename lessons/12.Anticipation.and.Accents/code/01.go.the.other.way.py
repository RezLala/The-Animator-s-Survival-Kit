"""Practice for SK12.05 to SK12.09: before the action goes one way, first go the other."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, ease, mix, shade, toward

THIGH, SHIN, TORSO = 96.0, 108.0, 150.0
FOOT = (96.0, 0.0)  # planted, relative to the floor under the seat

# name, hip (x, y) above the floor, torso angle (90 is upright, more leans back)
POSES = (
    ("sit", (0.0, 108.0), 92.0),
    ("back", (0.0, 108.0), 112.0),
    ("forward and down", (14.0, 106.0), 32.0),
    ("up", (80.0, 202.0), 88.0),
)
# our own frame counts: a move into each later pose, and the hold on it
MOVES = ((12, 8), (16, 6), (24, 12))


def knee(hip):
    """Where the knee must be for both leg bones to keep their length, bent forwards."""
    dx, dy = FOOT[0] - hip[0], FOOT[1] - hip[1]
    d = min(math.hypot(dx, dy), THIGH + SHIN - 1e-6)
    along = (THIGH ** 2 - SHIN ** 2 + d ** 2) / (2 * d)
    off = math.sqrt(max(0.0, THIGH ** 2 - along ** 2))
    ux, uy = dx / d, dy / d
    return hip[0] + ux * along - uy * off, hip[1] + uy * along + ux * off


def neck(hip, angle):
    a = math.radians(angle)
    return hip[0] + TORSO * math.cos(a), hip[1] + TORSO * math.sin(a)


def figure(sheet, x, y, pose, colour=INK, width=7):
    _, hip, angle = pose

    def p(point):
        return x + point[0], y - point[1]

    top = neck(hip, angle)
    sheet.line([p(hip), p(knee(hip)), p(FOOT), p((FOOT[0] + 42, 0))], colour, width)
    sheet.line([p(hip), p(top)], colour, width)
    hx, hy = toward(*p(top), angle, 34)
    sheet.oval(hx, hy, 34, 34, colour, width - 2)
    hand = knee(hip) if angle < 100 else (hip[0] + 50, hip[1] + 14)
    shoulder = (mix(hip[0], top[0], 0.85), mix(hip[1], top[1], 0.85))
    sheet.line([p(shoulder), p(hand)], colour, width - 3)


def chair(sheet, x, y):
    sheet.line([(x - 40, y), (x - 40, y - 230)], SOFT, 5)
    sheet.line([(x - 40, y - 100), (x + 60, y - 100)], SOFT, 5)
    sheet.line([(x + 54, y - 100), (x + 54, y)], SOFT, 5)
    sheet.line([(x - 110, y), (x + 220, y)], shade(SOFT, 0.5), 2)


def point_out(anticipation, back=10, thrust=7):
    """Where a pointing hand is, frame by frame. It starts at 0 and ends at 100. Negative is behind."""
    if not anticipation:
        return [100 * ease(i / (back + thrust)) for i in range(back + thrust + 1)]
    first = [-anticipation * ease(i / back) for i in range(back + 1)]
    return first + [mix(-anticipation, 100, ease(i / thrust)) for i in range(1, thrust + 1)]


def graph(sheet, x, y, width, height, series):
    low, high = -75, 105

    def level(v):
        return y - (v - low) / (high - low) * height

    for value, label in ((0, "start"), (100, "the point")):
        sheet.line([(x, level(value)), (x + width, level(value))], shade(SOFT, 0.4), 2)
        sheet.text((x + width + 10, level(value)), label, 18, SOFT, anchor="lm")
    count = len(series[0][0])
    for i in range(count):
        sheet.text((x + width * i / (count - 1), y + 12), str(i + 1), 16, anchor="ma")
    for n, (values, colour, label) in enumerate(series):
        pts = [(x + width * i / (count - 1), level(v)) for i, v in enumerate(values)]
        sheet.line(pts, colour, 4)
        for px, py in pts:
            sheet.oval(px, py, 4, 4, colour, 1, colour)
        sheet.text((x + 30, level(100) + 18 + n * 32), label, 21, colour, bold=True)


def main():
    sheet = Sheet("Go the other way first",
                  "Our own sitter. Back before forward, down before up.", 1920, 1500)
    for i, pose in enumerate(POSES):
        x = 130 + i * 470
        chair(sheet, x, 560)
        if i:
            figure(sheet, x, 560, POSES[i - 1], shade(BLUE, 0.55), 5)
        figure(sheet, x, 560, pose, RED if 0 < i < 3 else INK)
        sheet.text((x + 40, 590), f"{i + 1}. {pose[0]}", 24, anchor="ma")
        if i:
            move, hold = MOVES[i - 1]
            sheet.text((x + 40, 626), f"{move} frames in, held {hold}", 20, SOFT, anchor="ma")
    sheet.text((60, 700), "Red drawings are the anticipation. The faint drawing is the pose before.", 24)

    sheet.text((60, 780), "A pointing hand: how far along, frame by frame", 26, bold=True)
    graph(sheet, 100, 1420, 1660, 580, (
        (point_out(0), BLUE, "straight there: weak"),
        (point_out(25), INK, "a small anticipation back"),
        (point_out(60), RED, "a bigger one: stronger"),
    ))
    sheet.save("01.go.the.other.way.jpg")

    # checks
    for _, hip, _ in POSES:
        k = knee(hip)
        assert abs(math.dist(hip, k) - THIGH) < 0.01 and abs(math.dist(k, FOOT) - SHIN) < 0.01, "bones keep length"
    heads = [neck(hip, angle) for _, hip, angle in POSES]
    assert heads[1][0] < heads[0][0] < heads[3][0], "back before going forward"
    assert heads[2][1] < heads[0][1] < heads[3][1], "down before going up"
    small, big = point_out(25), point_out(60)
    for values in (small, big):
        assert values[1] < values[0], "the first movement is away from the target"
        turn = values.index(min(values))
        assert all(b > a for a, b in zip(values[turn:], values[turn + 1:])), "one clean drive afterwards"
        assert values[-1] == 100
    assert min(big) < min(small) < 0
    assert len(point_out(0)) == len(small) == len(big) and min(point_out(0)) == 0
    assert max(b - a for a, b in zip(big, big[1:])) > max(b - a for a, b in zip(small, small[1:])), \
        "going further back makes a faster drive in the same time"
    print("checks passed: furthest back", min(small), min(big))


if __name__ == "__main__":
    main()
