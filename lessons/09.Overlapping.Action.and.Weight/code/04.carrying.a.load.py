"""Practice for SK09 carrying weight: a step with a heavy load against a step with nothing,
and what a brick does to the arm that lifts it."""
import math

import figure
from kit import BLUE, FILL, INK, RED, SOFT, Sheet, ease, graph, mix, shade

COUNT = 9  # drawings from one contact to the next
FOOT = 26
ROCK = (-60, 108, 36)  # along from the hips, height, radius: the height never changes
# heights of the hips at contact, down, passing, up, contact
HEAVY_HIPS = (110, 103, 114, 112, 110)
LIGHT_HIPS = (130, 120, 139, 145, 130)


def through(keys, t):
    """Ease from key to key. t runs from 0 to 1 over the whole list."""
    n = len(keys) - 1
    i = min(n - 1, int(t * n))
    return mix(keys[i], keys[i + 1], ease(t * n - i))


def foot(toe, tip):
    """The ankle of a foot whose toe is at (along, height) and which is tipped up by tip degrees."""
    a = math.radians(tip)
    return (toe[0] + FOOT * math.cos(a), toe[1] + FOOT * math.sin(a))


def step(heavy):
    stride, lift, leave = (28, 8, 0.25) if heavy else (46, 30, 0.0)
    out = []
    for i in range(COUNT):
        t = i / (COUNT - 1)
        # the leading foot is planted: it slides back under the body
        planted = -stride + 2 * stride * t
        planted_heel = 0.0 if heavy else 40 * ease((t - 0.5) / 0.5)
        # the other foot swings through; with weight it stays down as long as it can
        if t <= leave:
            swing, height, swing_heel = stride + 2 * stride * t, 0.0, 0.0
        else:
            u = (t - leave) / (1 - leave)
            swing = mix(stride + 2 * stride * leave, -stride, ease(u))
            height = lift * math.sin(math.pi * u)
            swing_heel = (28 if heavy else 40) * (1 - u)
        feet = dict(near=foot((planted - FOOT, 0), planted_heel), near_heel=planted_heel,
                    far=foot((swing - FOOT, height), swing_heel), far_heel=swing_heel)
        hips = through(HEAVY_HIPS if heavy else LIGHT_HIPS, t)
        if heavy:
            pose = figure.pose(hip=(0, hips), lean=76, bulge=-15, nod=100, hand=(ROCK[0] - 6, ROCK[1] - 30), **feet)
        else:
            pose = figure.pose(hip=(0, hips), lean=94, bulge=3, nod=96,
                               hand=(mix(30, -34, ease(t)), hips - 34), **feet)
        out.append(pose)
    return out


def lifting(sheet, x, floor, brick):
    """A figure seen from the front, picking up a silk handkerchief or a brick."""
    drop = 34 if brick else 0
    left, right = (x - 62, floor - 220 + drop), (x + 62, floor - 220 - drop * 0.45)
    hip = (x - drop * 0.35, floor - 105)
    sheet.shape([left, right, (hip[0] + 30, hip[1]), (hip[0] - 30, hip[1])], INK, 4, FILL)
    for side in (-1, 1):
        sheet.line([(hip[0] + side * 18, hip[1]), (x + side * 40, floor - 52), (x + side * 46, floor)], INK, 4)
        sheet.line([(x + side * 46, floor), (x + side * 70, floor)], INK, 5)
    head = (x - drop * 0.4, floor - 262 + drop * 0.45)
    sheet.line([((left[0] + right[0]) / 2, (left[1] + right[1]) / 2), head], INK, 4)
    sheet.oval(*head, 27, 29, INK, 4)
    for side in (-1, 1):
        sheet.oval(head[0] + side * 10, head[1] - 5, 3, 3, INK, 1, INK)
    arm = (62, 62)
    if brick:  # the weight makes one straight line of the arm
        angle = math.radians(262)
        elbow = (left[0] + arm[0] * math.cos(angle), left[1] - arm[0] * math.sin(angle))
        hand = (left[0] + sum(arm) * math.cos(angle), left[1] - sum(arm) * math.sin(angle))
        other = [right, (right[0] + 52, right[1] + 12), (right[0] + 108, right[1] + 4)]
        sheet.shape([(hand[0] - 34, hand[1] + 4), (hand[0] + 34, hand[1] + 4), (hand[0] + 34, hand[1] + 40),
                     (hand[0] - 34, hand[1] + 40)], INK, 4, shade(RED, 0.5))
    else:
        elbow = (left[0] - 48, left[1] + 34)
        hand = (elbow[0] + 22, elbow[1] - 46)
        other = [right, (right[0] + 18, right[1] + 60), (right[0] + 10, right[1] + 118)]
        sheet.shape([hand, (hand[0] + 22, hand[1] + 58), (hand[0] + 4, hand[1] + 46), (hand[0] - 14, hand[1] + 62),
                     (hand[0] - 10, hand[1] + 24)], INK, 3, shade(BLUE, 0.55))
    for line in ([left, elbow, hand], other):
        sheet.line(line, INK, 4)
        sheet.oval(*line[-1], 8, 8, INK, 3)
    sheet.line([left, right], RED, 5)
    return left, elbow, hand, right


def main():
    heavy, light = step(True), step(False)
    sheet = Sheet("Carrying a load", "One step, contact to contact. With weight the body stays low and hardly rises, "
                  "the load does not rise at all, and the heel stays down as long as it can.", 1920, 1680)
    names = {0: "contact", 2: "down", 4: "passing", 6: "up", 8: "contact"}
    for label, poses, top, rock in (("Carrying a heavy rock (the pink line stays at the rock's height)", heavy, 140, ROCK),
                                    ("Walking with nothing", light, 520, None)):
        sheet.text((60, top), label, 28, BLUE, True)
        floor = top + 320
        sheet.line([(60, floor), (1860, floor)], SOFT, 2)
        for i, p in enumerate(poses):
            x = 170 + i * 200
            figure.draw(sheet, x, floor, p, scale=0.92, ball=rock)
            sheet.text((x, floor + 18), f"{i + 1} {names.get(i, '')}", 20, INK, anchor="ma")
    level = 140 + 320 - ROCK[1] * 0.92
    sheet.line([(60, level), (1860, level)], shade(RED, 0.55), 2)
    sheet.text((60, 920), "height above the floor: hips with the load red, hips without it blue, the rock dark", 20, SOFT)
    for values, colour in (([p["hip"][1] for p in heavy], RED), ([p["hip"][1] for p in light], BLUE),
                           ([ROCK[1]] * COUNT, INK)):
        graph(sheet, 170, 955, 1600, 190, values, 95, 150, colour)
    sheet.text((60, 1200), "A silk handkerchief weighs nothing, so nothing else changes", 28, BLUE, True)
    sheet.text((990, 1200), "A brick straightens the arm and drags the shoulder down", 28, BLUE, True)
    results = []
    for brick, x in ((False, 430), (True, 1380)):
        sheet.line([(x - 260, 1620), (x + 260, 1620)], SOFT, 2)
        results.append(lifting(sheet, x, 1620, brick))
    sheet.save("04.carrying.a.load.jpg")

    # checks
    def rise(poses):
        return poses[4]["hip"][1] - poses[0]["hip"][1]

    assert 0 < rise(heavy) < rise(light) / 2, "rises only slightly on the passing position"
    assert max(p["hip"][1] for p in heavy) < min(p["hip"][1] for p in light), "kept closer to the ground"
    for p in heavy:
        for ankle in (p["near"], p["far"]):
            assert math.dist(p["hip"], ankle) < figure.THIGH + figure.SHIN - 8, "knees stay bent"
    assert max(p["far"][1] for p in heavy) < max(p["far"][1] for p in light) / 1.8, "feet barely leave the floor"

    def flat(poses):
        return sum((p["near_heel"] == 0) + (p["far_heel"] == 0) for p in poses)

    assert all(p["near_heel"] == 0 for p in heavy) and flat(heavy) > flat(light), "heel down longer"
    (_, _, silk_hand, silk_right), (shoulder, elbow, hand, other) = results
    assert abs(math.dist(shoulder, hand) - math.dist(shoulder, elbow) - math.dist(elbow, hand)) < 1e-6, "straight"
    assert shoulder[1] > other[1] + 40, "that shoulder is pulled down"
    assert abs(results[0][0][1] - silk_right[1]) < 1e-6, "level shoulders for the handkerchief"
    print("checks passed: hip rise", round(rise(heavy), 1), "against", round(rise(light), 1),
          "flat heels", flat(heavy), "against", flat(light))


if __name__ == "__main__":
    main()
