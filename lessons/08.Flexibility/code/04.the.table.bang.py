"""Practice for SK08 an arm banging a table: the elbow leads up and down, and lands first."""
import math

import arm
from kit import BLUE, INK, RED, SOFT, Sheet, graph, shade

LENGTHS = (150, 140, 75)
SHOULDER = 110  # height of the shoulder over the table
FLAT = -math.degrees(math.asin(SHOULDER / LENGTHS[0]))  # upper arm angle that puts the elbow on the table
# name, (upper arm, forearm, hand), frames held
UP = (
    ("lying", (FLAT, 0, 0), 6),
    ("elbow leads", (-14, -30, -2), 2),
    ("hand left behind", (22, -34, -50), 2),
    ("top", (50, 18, -12), 2),
)
DOWN = (
    ("top", (50, 18, -12), 2),
    ("hand still rising", (30, 44, 42), 1),
    ("elbow dives", (2, 56, 68), 1),
    ("nearly there", (-26, 56, 78), 1),
    ("elbow hits", (FLAT, 46, 68), 1),
    ("then the wrist", (FLAT, 0, 30), 1),
    ("then the fingers", (FLAT, 0, 0), 8),
)
KEYS = UP + DOWN[1:]


def heights(angles):
    """Height of elbow, wrist and fingertip over the table."""
    pts = arm.joints((0, -SHOULDER), angles, LENGTHS)
    return [-p[1] for p in pts[1:]]


def panel(sheet, x, table, drawings, label, first):
    sheet.text((x - 20, 150), label, 28, BLUE, True)
    sheet.line([(x + 60, table), (x + 470, table)], INK, 4)
    sheet.line([(x + 60, table), (x + 60, table + 70)], INK, 4)
    shoulder = (x, table - SHOULDER)
    sheet.line([(x - 45, table + 130), (x - 52, table - 40), (x - 25, table - 130), shoulder], SOFT, 3)
    sheet.oval(x - 20, table - 178, 30, 27, SOFT, 3)
    labels = []
    for n, (name, angles, _) in enumerate(drawings):
        colour = RED if "hits" in name else (BLUE if n % 2 else INK)
        pts = arm.joints(shoulder, angles, LENGTHS)
        arm.draw(sheet, pts, colour, 3)
        labels.append(((pts[-1][0] + 20, pts[-1][1] - 26), str(first + n), colour))
    for place, number, colour in labels:
        sheet.text(place, number, 22, colour, True, "ma")


def frames_of(drawings):
    out = []
    for n, (_, _, hold) in enumerate(drawings):
        out += [n] * hold
    return out


def main():
    sheet = Sheet("The elbow gets there first", "Numbers sit by the fingertips and give the order of the drawings. "
                  "Red is the elbow landing.", 1920, 1380)
    panel(sheet, 170, 560, UP, "Going up: elbow first, hand dragging", 1)
    panel(sheet, 810, 560, DOWN[:4], "Starting down: hand still rising", 4)
    panel(sheet, 1420, 560, DOWN[3:], "Landing: elbow, wrist, fingers", 7)
    order = frames_of(KEYS)
    sheet.text((60, 800), "height over the table, frame by frame: elbow black, wrist blue, fingertip red", 20, SOFT)
    for i, colour in enumerate((INK, BLUE, RED)):
        values = [heights(KEYS[n][1])[i] for n in order]
        graph(sheet, 100, 860, 1760, 440, values, -10, 360, colour, numbers=[n + 1 for n in order] if i == 0 else None)
    sheet.text((100, 1340), f"{len(order)} frames; the small numbers are the drawing on each frame", 20, INK)
    sheet.save("04.the.table.bang.jpg")

    # checks
    h = [heights(k[1]) for k in KEYS]
    assert min(min(row) for row in h) > -1e-6, "nothing goes through the table"
    rise = [b - a for a, b in zip(h[0], h[1])]
    assert rise[0] > 4 * rise[1] > 0 and rise[0] > 10 * abs(rise[2]), "the elbow starts up first"
    top = len(UP) - 1
    assert h[top + 1][0] < h[top][0] and h[top + 1][2] > h[top][2], "elbow comes down while the fingertip goes up"
    land = [next(n for n in range(top + 1, len(h)) if h[n][i] < 0.5) for i in range(3)]
    assert land[0] < land[1] < land[2], "elbow lands, then wrist, then fingers"
    assert len(frames_of(DOWN)) < len(frames_of(UP)) + 10, "short and sharp"
    print("checks passed: elbow, wrist and fingers land on drawings", [n + 1 for n in land])


if __name__ == "__main__":
    main()
