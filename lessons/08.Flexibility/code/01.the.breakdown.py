"""Practice for SK08 the breakdown drawing: one happy face, one sad face, five ways through the middle."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, curve, mix

HAPPY = dict(wide=1.0, tall=1.0, jaw=0.0, eyes=1.0, eye_y=-22.0, nose_y=2.0, mouth_y=26.0, mouth_w=42.0, bend=26.0)
SAD = dict(wide=1.0, tall=1.0, jaw=0.0, eyes=1.0, eye_y=-22.0, nose_y=2.0, mouth_y=40.0, mouth_w=36.0, bend=-17.0)


def between(a, b, t):
    return {k: mix(a[k], b[k], t) for k in a}


def middle(**change):
    """The plain halfway face, with some things sent somewhere else."""
    out = between(HAPPY, SAD, 0.5)
    out.update(change)
    return out


ROWS = (
    ("Straight halfway", "works, and is dull", middle()),
    ("Blink on the way", "the eyes shut in the middle", middle(eyes=0.0)),
    ("Keep the first face", "same drawing, mouth a touch lower: the change comes late",
     dict(HAPPY, mouth_y=HAPPY["mouth_y"] + 6)),
    ("Squash it low", "the face spreads at the jaw before it settles",
     middle(tall=0.86, wide=1.08, jaw=0.2, mouth_y=44.0, bend=-4.0, eye_y=-12.0, nose_y=10.0)),
    ("Go up first", "the mouth rises, then falls past: somewhere neither face goes",
     middle(mouth_y=4.0, bend=30.0, mouth_w=46.0, tall=0.9, wide=1.07, eye_y=-30.0, nose_y=-14.0)),
)
LEGS = (1 / 3, 2 / 3, 1.0)


def action(x):
    """Seven drawings: happy, two in-betweens, the breakdown, two in-betweens, sad."""
    return [HAPPY] + [between(HAPPY, x, t) for t in LEGS] + [between(x, SAD, t) for t in LEGS]


def face(sheet, cx, cy, p, colour=INK, radius=72):
    outline = []
    for i in range(90):
        a = math.tau * i / 90
        spread = 1 + p["jaw"] * max(0.0, math.sin(a)) ** 2
        outline.append((cx + radius * p["wide"] * spread * math.cos(a), cy + radius * p["tall"] * math.sin(a)))
    sheet.shape(outline, colour, 4)
    for side in (-22, 22):
        x, y = cx + side, cy + p["eye_y"]
        if p["eyes"] > 0.25:
            sheet.oval(x, y, 4.5, 6 * p["eyes"], colour, 1, colour)
        else:
            sheet.line(curve((x - 9, y), (x + 9, y), 4), colour, 3)
    sheet.oval(cx, cy + p["nose_y"], 15, 10, colour, 3)
    y = cy + p["mouth_y"]
    sheet.line(curve((cx - p["mouth_w"], y), (cx + p["mouth_w"], y), p["bend"]), colour, 4)


def main():
    sheet = Sheet("The breakdown drawing", "Both keys stay the same in every row. Only the red middle drawing changes, "
                  "and the straight in-betweens follow it.", 1920, 1500)
    step = 215
    for i, name in enumerate(("key A", "", "", "breakdown", "", "", "key B")):
        sheet.text((500 + step * i, 145), name, 22, RED if i == 3 else INK, True, "ma")
    for row, (name, note, x) in enumerate(ROWS):
        cy = 270 + row * 245
        sheet.text((48, cy - 45), name, 28, BLUE, True)
        words, line = note.split(), ""
        lines = []
        for w in words:
            if len(line) + len(w) > 30:
                lines.append(line.strip())
                line = ""
            line += w + " "
        lines.append(line.strip())
        for n, text in enumerate(lines):
            sheet.text((48, cy + n * 26), text, 19, SOFT)
        for i, p in enumerate(action(x)):
            face(sheet, 500 + step * i, cy, p, RED if i == 3 else INK)
    sheet.text((48, 1450), "On twos each row is 7 drawings: 14 frames at 24 a second.", 22, INK)
    sheet.save("01.the.breakdown.jpg")

    # checks
    plain = between(HAPPY, SAD, 0.5)
    drawings = [action(x) for _, _, x in ROWS]
    assert all(d[0] == HAPPY and all(abs(d[-1][k] - SAD[k]) < 1e-9 for k in SAD) for d in drawings), "same keys"
    assert all(len(d) == 7 and d[3] == x for d, (_, _, x) in zip(drawings, ROWS)), "the breakdown sits in the middle"
    assert ROWS[0][2] == plain, "the first row is the straight halfway"
    assert all(x != plain for _, _, x in ROWS[1:]), "the others go somewhere else"
    assert ROWS[1][2]["eyes"] == 0 and drawings[1][0]["eyes"] == drawings[1][-1]["eyes"] == 1, "blink inside"
    held = ROWS[2][2]
    assert [k for k in held if held[k] != HAPPY[k]] == ["mouth_y"], "only the mouth moves"
    steps = [abs(b["bend"] - a["bend"]) for a, b in zip(drawings[2], drawings[2][1:])]
    assert max(steps[:3]) == 0 and min(steps[3:]) > 0, "nothing of the curve changes until after the breakdown"
    low = min(HAPPY["tall"], SAD["tall"])
    assert ROWS[3][2]["tall"] < low, "squashed further than either key"
    assert ROWS[4][2]["mouth_y"] < min(HAPPY["mouth_y"], SAD["mouth_y"]), "the mouth goes above both keys"
    print("checks passed: rows", len(ROWS))


if __name__ == "__main__":
    main()
