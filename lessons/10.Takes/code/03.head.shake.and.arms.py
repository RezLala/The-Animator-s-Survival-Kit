"""Practice for SK10 a head shake on the way up, and arms that counter each other after the take."""
import body
import head
from kit import BLUE, INK, RED, SOFT, Sheet, graph, mix, shade, toward

SEE = head.pose(stretch=1.0)
POP = head.pose(stretch=1.7, y=95, mouth=1.0)
SETTLE = head.pose(stretch=1.06, y=8, mouth=0.35)


def shaking(count=4, swing=34, lean=22):
    """Drawings low down that jump from one side to the other while they creep upwards, on ones."""
    out = []
    for i in range(count):
        side = 1 if i % 2 == 0 else -1
        part = i / (count - 1)
        out.append(head.pose(stretch=mix(0.55, 0.72, part), y=mix(-34, -12, part), eyes=0.0,
                             x=side * swing, tilt=side * lean))
    return out


def take():
    """(drawings, holds): see it, down, side to side on ones, a burst to the top, cushion home."""
    down = [SEE, head.between(SEE, shaking()[0], 0.5)]
    shake = shaking()
    top = [POP] + [head.between(POP, SETTLE, t) for t in (0.5, 0.74, 0.88)] + [SETTLE]
    return down + shake + top, [2, 2] + [1] * len(shake) + [2, 2, 2, 2, 1]


# one arm's path: (upper arm, forearm) in degrees, all the way round from hanging back to hanging
ARM_KEYS = [(250, 262), (200, 165), (130, 95), (60, 25), (-20, -50), (-110, -98)]
LAG = 2  # drawings the second arm starts after the first


def one_arm(between=2):
    out = []
    for a, b in zip(ARM_KEYS, ARM_KEYS[1:]):
        for i in range(between + 1):
            out.append(tuple(mix(p, q, i / (between + 1)) for p, q in zip(a, b)))
    return out + [ARM_KEYS[-1]]


def arm_drawings():
    """Both arms for each drawing. The second is the mirror of the first, so it turns the other way."""
    path = one_arm()
    first = path + [path[-1]] * LAG
    second = [path[0]] * LAG + path
    return [(u, f, 540 - v, 540 - g) for (u, f), (v, g) in zip(first, second)]


def main():
    sheet = Sheet("A shake on the way up, then the arms", "Our own character. The head throws itself from side to "
                  "side while it is still low, then bursts up.", 1920, 2020)
    drawings, holds = take()
    sheet.text((60, 140), "The take, drawing by drawing (red numbers: the shake, one frame each)", 28, BLUE, True)
    for i, p in enumerate(drawings):
        shake = 2 <= i < 6
        col, row = i % 6, i // 6
        x, y = 170 + col * 310, 450 + row * 400
        head.draw(sheet, x, y, p, INK, 4)
        sheet.text((x, y + 30), f"{i + 1}   ({holds[i]}f)", 24, RED if shake else INK, shake, "ma")
    frames = [i for i, n in enumerate(holds) for _ in range(n)]
    sheet.text((60, 1000), f"side to side, frame by frame ({len(frames)} frames)", 20, SOFT)
    graph(sheet, 130, 1040, 1710, 110, [drawings[i]["x"] for i in frames], -40, 40, RED,
          numbers=[i + 1 for i in frames])
    sheet.text((60, 1195), "height, frame by frame", 20, SOFT)
    graph(sheet, 130, 1230, 1710, 110, [drawings[i]["y"] for i in frames], -40, 95, INK)

    sheet.text((60, 1400), "Once it has settled: one arm goes round one way, the other arm the other way", 28,
               BLUE, True)
    arms = arm_drawings()
    for k, i in enumerate((0, 3, 7, 10, 13, 17)):
        x = 190 + k * 308
        body.draw(sheet, x, 1890, body.pose(face=head.pose(stretch=1.06, mouth=0.35), arms=arms[i]), scale=1.0)
        joint = body.pose()["top"] - 12
        for side, colour in ((0, BLUE), (1, RED)):
            trail = []
            for a in arms[max(0, i - 3):i + 1]:
                shoulder = (x + (-12 if side == 0 else 12), 1890 - joint)
                elbow = toward(*shoulder, a[side * 2], 58)
                trail.append(toward(*elbow, a[side * 2 + 1], 54))
            if len(trail) > 1:
                sheet.line(trail, shade(colour, 0.3), 2)
        sheet.text((x, 1920), f"arm drawing {i + 1}", 22, anchor="ma")
    sheet.text((60, 1970), "blue: the path of one hand, red: the other", 20, SOFT)
    sheet.save("03.head.shake.and.arms.jpg")

    # checks
    shake = drawings[2:6]
    assert holds[2:6] == [1, 1, 1, 1], "the shake is on ones"
    assert all(a["x"] * b["x"] < 0 for a, b in zip(shake, shake[1:])), "every drawing changes side"
    assert all(b["y"] > a["y"] for a, b in zip(shake, shake[1:])), "and creeps upwards"
    assert max(d["y"] for d in shake) < SEE["y"], "all of it happens below the starting place"
    assert drawings[6] == POP and POP["y"] - shake[-1]["y"] > 100, "then one jump to the top"
    for d in drawings:
        rx, ry = head.radii(d)
        assert abs(rx * ry - head.SIZE ** 2) < 1e-6
    turn = [(b[0] - a[0], b[2] - a[2]) for a, b in zip(arms, arms[1:])]
    assert all(left <= 0 <= right and (left or right) for left, right in turn), "the arms only turn opposite ways"
    assert arms[0] == (*body.ARMS_DOWN[:2], *body.ARMS_DOWN[2:])
    assert any(a[0] + a[2] != 540 for a in arms), "one arm runs behind the other, so they counter"
    print("checks passed: frames", len(frames), "arm drawings", len(arms))


if __name__ == "__main__":
    main()
