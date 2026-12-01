"""Practice for SK08 the closing exercise: a dancer sways, hips in a figure 8, head against the body, hands on
their own."""
import math

from kit import BLUE, FILL, INK, RED, SOFT, Sheet, graph, mix, shade, smooth

# Drawing numbers on twos, and how far to the side the hips are: 1 is the far left, -1 the far right.
# 1 and 13 are the two poses first drawn; 3 and 15 push each a little further.
HIPS = {1: 0.9, 3: 1.0, 5: 0.86, 7: 0.58, 9: -0.28, 11: -0.74, 13: -0.9,
        15: -1.0, 17: -0.88, 19: -0.74, 21: -0.46, 23: 0.28, 25: 0.66}
CYCLE = 26  # frames, drawing 1 follows 26


def hip_x(frame):
    """frame runs from 1 to 26. Even frames are the ones: halfway between their neighbours."""
    f = (frame - 1) % CYCLE + 1
    if f in HIPS:
        return HIPS[f]
    return (HIPS[f - 1] + HIPS[f % CYCLE + 1]) / 2


def going_over(frame):
    return 3 <= (frame - 1) % CYCLE + 1 < 15


def hips(frame):
    """(side, up). The height follows the side so that the path crosses itself: a figure 8."""
    x = hip_x(frame)
    up = 2 * x * math.sqrt(max(0.0, 1 - x * x))
    return x, up if going_over(frame) else -up


def circle(frame, centre, radius, start, turns):
    a = math.radians(start + turns * 360 * (frame - 1) / CYCLE)
    return (centre[0] + radius[0] * math.cos(a), centre[1] + radius[1] * math.sin(a))


def pose(frame):
    side, up = hips(frame)
    hip = (-46 * side, -186 - 13 * up)
    chest = (6 * side, -268 - 5 * up)
    head = (30 * side, -330 - 4 * up)  # against the hips
    out = dict(hip=hip, chest=chest, head=head)
    for name, sign, start in (("left", -1, 110), ("right", 1, 250)):
        shoulder = (chest[0] + 34 * sign, chest[1] + 4)
        hand = circle(frame, (chest[0] + 112 * sign, chest[1] + (-6 if sign < 0 else 26)), (26, 44), start, sign)
        behind = circle(frame - 3, (0, 0), (1, 1.7), start, sign)  # the fingers follow the wrist late
        trail = circle(frame, (0, 0), (1, 1.7), start, sign)
        tip = (hand[0] + 26 * sign + 14 * (behind[0] - trail[0]), hand[1] - 8 + 14 * (behind[1] - trail[1]))
        elbow = (mix(shoulder[0], hand[0], 0.5) + 6 * sign, mix(shoulder[1], hand[1], 0.5) + 30)
        out[name] = (shoulder, elbow, hand, tip)
    # the leg on the side the hips leave is thrown out on the way back
    kick = max(0.0, 1 - abs((frame - 1) % CYCLE + 1 - 23) / 6)
    out["feet"] = ((-34, 0), (34 + 40 * kick, -34 * kick))
    return out


def dancer(sheet, x, floor, frame, colour=INK, scale=0.82):
    p = pose(frame)

    def at(point):
        return (x + point[0] * scale, floor + point[1] * scale)

    hx, hy = p["hip"]
    cx, cy = p["chest"]
    for sign, foot in zip((-1, 1), p["feet"]):
        top = (hx + 24 * sign, hy + 6)
        # the leg the weight is over stays nearly straight, the other bends
        over = -sign * hx / 46
        knee = (mix(top[0], foot[0], 0.5) - sign * 22 * max(0.0, -over), mix(top[1], foot[1], 0.5))
        sheet.line(smooth([at(top), at(knee), at(foot)]), colour, 4)
        sheet.line([at(foot), at((foot[0] + 18 * sign, foot[1] + 2))], colour, 4)
    left = smooth([at((cx - 34, cy)), at((mix(cx, hx, 0.55) - 20, mix(cy, hy, 0.55))), at((hx - 38, hy))])
    right = smooth([at((cx + 34, cy)), at((mix(cx, hx, 0.55) + 20, mix(cy, hy, 0.55))), at((hx + 38, hy))])
    sheet.shape(left + right[::-1], colour, 4, FILL)
    sheet.shape([at((hx - 38, hy)), at((hx + 38, hy)), at((hx + 62, hy + 58)), at((hx, hy + 42)),
                 at((hx - 62, hy + 58))], colour, 4, shade(colour, 0.82))
    sheet.line([at((cx, cy)), at(p["head"])], colour, 4)
    head = p["head"]
    sheet.oval(*at(head), 24 * scale, 27 * scale, colour, 4)
    sheet.oval(*at((head[0] + 12 * (1 if hx > 0 else -1), head[1] - 30)), 11 * scale, 10 * scale, colour, 3,
               shade(colour, 0.55))
    for side in ("left", "right"):
        sheet.line(smooth([at(q) for q in p[side]]), colour, 4)
    return p


def main():
    sheet = Sheet("The sway", "A 26 frame cycle. Black drawings are the first two poses, red the passing positions, "
                  "blue the poses pushed further.", 1920, 1610)
    colours = {1: INK, 13: INK, 9: RED, 23: RED, 3: BLUE, 15: BLUE}
    rows = (("Going over", (1, 3, 5, 7, 9, 11, 13), 470), ("Coming back", (15, 17, 19, 21, 23, 25), 890))
    for label, numbers, floor in rows:
        sheet.text((48, floor - 340), label, 28, BLUE, True)
        for i, n in enumerate(numbers):
            x = 190 + i * 255
            sheet.line([(x - 90, floor), (x + 90, floor)], SOFT, 2)
            dancer(sheet, x, floor, n, colours.get(n, shade(INK, 0.25)))
            sheet.text((x, floor + 16), str(n), 22, colours.get(n, INK), True, "ma")
    sheet.text((60, 975), "path of the hips (made four times larger): a figure 8", 20, SOFT)
    path = [(490 - 330 * hips(f)[0], 1265 - 165 * hips(f)[1]) for f in range(1, CYCLE + 2)]
    sheet.line(smooth(path), RED, 3)
    for n in HIPS:
        px, py = path[n - 1]
        sheet.oval(px, py, 5, 5, INK, 1, INK)
        place = (px, py - 30 if hips(n)[1] >= 0 else py + 10)
        if n in (3, 15):  # the two ends: label to the side
            place = (px - 20 if n == 3 else px + 20, py - 10)
        sheet.text(place, str(n), 17, anchor="ma")
    sheet.text((1000, 975), "side to side, frame by frame: hips black, head blue, one hand red", 20, SOFT)
    frames = range(1, CYCLE + 1)
    for values, colour in (([pose(f)["hip"][0] for f in frames], INK), ([pose(f)["head"][0] for f in frames], BLUE),
                           ([pose(f)["left"][2][0] - pose(f)["chest"][0] + 112 for f in frames], RED)):
        graph(sheet, 1010, 1035, 850, 460, values, -60, 60, colour)
    names = (3, 5, 7, 9, 11, 13, 15)
    sheet.chart(100, 1555, 760, [(1.0 - HIPS[n]) / 2 for n in names], "chart of the hips going over", names)
    sheet.save("06.the.sway.jpg")

    # checks
    assert len(HIPS) * 2 == CYCLE and sorted(HIPS) == list(range(1, CYCLE, 2)), "thirteen drawings on twos"
    over = [HIPS[n] for n in (3, 5, 7, 9, 11, 13, 15)]
    back = [HIPS[n] for n in (15, 17, 19, 21, 23, 25, 1, 3)]
    assert over == sorted(over, reverse=True) and back == sorted(back), "one way over, one way back"
    steps = [a - b for a, b in zip(over, over[1:])]
    assert max(steps) in steps[1:4] and steps[0] < max(steps) and steps[-1] < max(steps), "slow ends, quick middle"
    assert HIPS[3] > HIPS[1] and HIPS[15] < HIPS[13], "3 and 15 push further"
    assert HIPS[9] < 0 < HIPS[23], "passing 9 leans toward 13, passing 23 toward 1"
    assert hips(5)[1] > 0 > hips(11)[1] and hips(19)[1] > 0 > hips(25)[1], "the path crosses over itself"
    for f in range(1, CYCLE + 1):
        h, head = pose(f)["hip"][0], pose(f)["head"][0]
        assert h * head <= 0, "the head is always on the other side from the hips"
    hand = [pose(f)["left"][2][1] - pose(f)["chest"][1] for f in range(1, CYCLE + 1)]
    other = [pose(f)["right"][2][1] - pose(f)["chest"][1] for f in range(1, CYCLE + 1)]
    assert max(hand) - min(hand) > 60 and hand.index(max(hand)) != other.index(max(other)), "hands on their own"
    assert all(abs(a - b) < 1e-6 for a, b in zip(pose(1)["hip"], pose(CYCLE + 1)["hip"])), "the cycle closes"
    print("checks passed: cycle", CYCLE, "frames")


if __name__ == "__main__":
    main()
