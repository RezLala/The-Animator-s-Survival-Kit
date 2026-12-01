"""Practice for SK05 the invention method: one pair of contacts, many passing positions, and the head caution."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet
from walk import CONTACT, STRIDE, figure, pose

# name, hip height, lean, swinging foot (lift, angle), near arm, back bow
VARIANTS = (
    ("passing up: the contacts act as the down", 150, 4, (30, -30), 0, 0),
    ("passing down", 112, 8, (22, -20), 0, 0),
    ("leaning back", 140, -24, (46, 6), 60, 0),
    ("high stepper", 150, -4, (104, -55), -50, 0),
    ("bent like a peanut", 120, 30, (30, -40), 40, 30),
)


def contacts():
    first = pose(STRIDE * 0.5, CONTACT, (0, 0, 0), (STRIDE, 0, 0), 26)
    last = pose(STRIDE * 1.5, CONTACT, (2 * STRIDE, 0, 0), (STRIDE, 0, 0), -26)
    return first, last


def passing(height, lean, foot, arm, bow):
    return pose(STRIDE, height, (STRIDE - 4, foot[0], foot[1]), (STRIDE, 0, 0), arm, lean, bow)


def head_path(kind, n=8):
    """Head offsets over one cycle, y downwards."""
    out = []
    for i in range(n):
        a = math.tau * i / n
        if kind == "up and down":
            out.append((0.0, 34 * math.sin(a)))
        elif kind == "circle":
            out.append((34 * math.cos(a), 34 * math.sin(a)))
        else:
            out.append((40 * math.sin(a), 28 * math.sin(2 * a)))
    return out


def main():
    sheet = Sheet("Where the passing position goes", "The same two contacts every time. Only the middle changes, "
                  "and with it the walk.", 1920, 1500)
    made = []
    for k, (name, *spec) in enumerate(VARIANTS):
        x, top = 60 + (k % 2) * 940, 140 + (k // 2) * 450
        ground = top + 370
        first, last = contacts()
        middle = passing(*spec)
        sheet.text((x, top), name, 28, BLUE, True)
        figure(sheet, x + 110 - first["x"], ground, first)
        figure(sheet, x + 410 - middle["x"], ground, middle, RED)
        figure(sheet, x + 710 - last["x"], ground, last)
        sheet.line([(x + 10, ground + 4), (x + 850, ground + 4)], SOFT, 2)
        hips = [(x + 110, ground - first["height"]), (x + 410, ground - middle["height"]),
                (x + 710, ground - last["height"])]
        sheet.line(hips, RED, 1)
        made.append((first, middle, last))
    x, top = 1000, 1040
    sheet.text((x, top), "the head: be careful with loops", 28, BLUE, True)
    paths = (("up and down", "safe: up and down", 4), ("circle", "circle: a pigeon", 4),
             ("eight", "figure of eight: the same", 6))
    for k, (kind, label, heads) in enumerate(paths):
        cx, cy = x + 130 + k * 300, top + 190
        pts = [(cx + dx, cy + dy) for dx, dy in head_path(kind, 48)]
        colour = INK if k == 0 else RED
        for dx, dy in head_path(kind, heads):
            sheet.oval(cx + dx, cy + dy, 26, 26, SOFT, 2, None)
            sheet.line([(cx + dx + 24, cy + dy), (cx + dx + 40, cy + dy + 9)], SOFT, 2)
        sheet.line(pts + [pts[0]], colour, 4)
        sheet.text((cx, top + 300), label, 20, colour, anchor="ma")
    sheet.save("02.the.passing.position.jpg")

    # checks
    first, last = made[0][0], made[0][2]
    assert all(m[0] == first and m[2] == last for m in made), "every walk starts from the same contacts"
    assert made[0][1]["height"] > CONTACT > made[1][1]["height"], "up is above the contacts, down below"
    assert made[2][1]["lean"] < 0 < made[4][1]["lean"], "one leans back, one is bent forward"
    assert made[3][1]["near"][1] == max(m[1]["near"][1] for m in made), "the high stepper lifts highest"
    wide = {}
    for kind, _, _ in paths:
        xs = [p[0] for p in head_path(kind)]
        wide[kind] = max(xs) - min(xs)
    assert wide["up and down"] == 0 and wide["circle"] > 0 and wide["eight"] > 0, "only the safe path stays in line"
    print("checks passed:", len(made), "walks from one pair of contacts")


if __name__ == "__main__":
    main()
