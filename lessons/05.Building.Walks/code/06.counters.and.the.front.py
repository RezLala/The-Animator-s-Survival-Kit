"""Practice for SK05 shoulders against hips, the front view of a walk, and a broken knee."""
from kit import BLUE, INK, RED, SOFT, Sheet
from walk import THIGH, SHIN, figure, joint, normal_walk

# how far forward the near shoulder and near hip are, seen from above, on drawings 1, 7 and 13
TWIST = (("first contact", 34, -34), ("passing", 0, 0), ("next contact", -34, 34))


def above(sheet, x, y, shoulder, hip):
    """Seen from above, walking to the right. The near side is at the bottom."""
    sheet.line([(x - hip, y - 58), (x + hip, y + 58)], RED, 10)
    sheet.line([(x - shoulder, y - 92), (x + shoulder, y + 92)], INK, 10)
    sheet.oval(x, y, 30, 30, SOFT, 3)
    sheet.line([(x + 28, y), (x + 54, y)], SOFT, 4)
    for side in (-1, 1):
        sheet.oval(x + side * shoulder, y + side * 92, 9, 9, INK, 2, INK)
        sheet.oval(x + side * hip, y + side * 58, 9, 9, RED, 2, RED)


def front(sheet, x, ground, lifted, knee_out, colour=INK):
    """From the front. lifted raises one foot; knee_out pushes that knee sideways. Returns knee, hip and foot."""
    hip_y = ground - 150
    left_hip, right_hip = (x - 24, hip_y), (x + 24, hip_y + (8 if lifted else 0))
    neck = (x - (4 if lifted else 0), hip_y - 92)
    tip = 6 if lifted else 0
    sheet.line([left_hip, right_hip], colour, 5)
    sheet.line([(x, hip_y + 3), neck], colour, 5)
    sheet.line([(neck[0] - 46, neck[1] + tip), (neck[0] + 46, neck[1] - tip)], colour, 5)
    sheet.oval(neck[0], neck[1] - 34, 22, 24, colour, 3)
    for side in (-1, 1):
        start = (neck[0] + side * 46, neck[1] - side * tip)
        sheet.line([start, (start[0] + side * 20, start[1] + 52), (start[0] + side * 24, start[1] + 100)], colour, 4)
    sheet.line([left_hip, (x - 22, ground - 74), (x - 18, ground), (x - 40, ground)], colour, 5)
    foot = (x + 24, ground - lifted)
    knee = ((right_hip[0] + foot[0]) / 2 + knee_out, (right_hip[1] + foot[1]) / 2)
    sheet.line([right_hip, knee, foot, (foot[0] + 22, foot[1] + 5)], BLUE if knee_out else colour, 5)
    return knee, right_hip, foot


def main():
    sheet = Sheet("Counters, the front view and a broken knee", "When an arm is back, its shoulder is back and the hip "
                  "on that side is forward.", 1920, 1330)
    sheet.text((60, 140), "from above, walking to the right: shoulders black, hips red, near side at the bottom", 24,
               BLUE, True)
    walk = normal_walk()
    used = (walk[0], walk[6], walk[12])
    for k, ((name, shoulder, hip), p) in enumerate(zip(TWIST, used)):
        x = 330 + k * 620
        above(sheet, x, 300, shoulder, hip)
        figure(sheet, x - p["x"], 740, p)
        sheet.text((x, 760), name, 24, INK, True, "ma")
    sheet.line([(80, 744), (1840, 744)], SOFT, 2)
    sheet.text((60, 830), "from the front", 24, BLUE, True)
    fronts = []
    for x, lift, out, name in ((190, 0, 0, "contact"), (450, 52, 0, "passing"), (730, 52, -76, "passing, knee broken")):
        fronts.append(front(sheet, x, 1190, lift, out))
        sheet.text((x, 1215), name, 22, BLUE if out else INK, anchor="ma")
    sheet.text((1010, 830), "from the side: the knee bent as it can, then the other way", 24, BLUE, True)
    passing = used[1]
    figure(sheet, 1190 - passing["x"], 1190, passing, INK)
    figure(sheet, 1590 - passing["x"], 1190, passing, BLUE, near_bend=-1)
    sheet.text((1190, 1215), "sound knee: forward", 22, INK, anchor="ma")
    sheet.text((1590, 1215), "broken for a drawing: backward", 22, BLUE, anchor="ma")
    sheet.line([(80, 1196), (1840, 1196)], SOFT, 2)
    sheet.save("06.counters.and.the.front.jpg")

    # checks
    assert all(s == -h for _, s, h in TWIST), "shoulders and hips twist opposite ways"
    assert TWIST[0][1] == -TWIST[2][1] and TWIST[1][1] == 0, "they swap on the next contact and are square at passing"
    for (_, shoulder, hip), p in ((TWIST[0], used[0]), (TWIST[2], used[2])):
        assert p["arm"] * shoulder > 0, "the shoulder goes with its arm"
        assert (p["near"][0] - p["far"][0]) * hip > 0, "the hip goes with its leg"
    hip = (passing["x"], -passing["height"])
    foot = (passing["near"][0], -passing["near"][1])

    def side(bend):
        """Which side of the hip to foot line the knee sits."""
        kx, ky = joint(hip, foot, THIGH, SHIN, bend)
        return (foot[0] - hip[0]) * (ky - hip[1]) - (foot[1] - hip[1]) * (kx - hip[0])

    assert side(1) * side(-1) < 0, "the broken knee bends the other way"

    def off(shape):
        knee, a, b = shape
        return knee[0] - (a[0] + b[0]) / 2

    assert abs(off(fronts[1])) < 1 and off(fronts[2]) < -60, "from the front only the broken knee leaves the line"
    print("checks passed: counters, front view, broken knee")


if __name__ == "__main__":
    main()
