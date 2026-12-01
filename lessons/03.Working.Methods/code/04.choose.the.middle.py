"""Practice for SK03 going nicely from one pose to another: from a worried face to a glad one.

Halving every line is one answer. Choosing the middle drawing is another.
"""
from kit import BLUE, INK, RED, SOFT, Sheet, curve, mix, shade, smooth


def face(mouth, brow, open_eyes, tall):
    """mouth: -1 down to 1 up. brow: 1 worried to 0 level. open_eyes: 0 shut to 1 open. tall: head shape."""
    return {"mouth": mouth, "brow": brow, "eyes": open_eyes, "tall": tall}


SAD = face(-1.0, 1.0, 0.85, 1.10)
GLAD = face(1.0, 0.0, 1.0, 0.94)
BLINK = face(0.0, 0.25, 0.0, 1.02)  # our chosen middle: eyes shut, mouth level


def blend(a, b, t):
    return {k: mix(a[k], b[k], t) for k in a}


def sequence(middle=None, steps=7):
    """steps drawings from sad to glad, passing through the middle drawing if one is given."""
    out = []
    for i in range(steps):
        t = i / (steps - 1)
        if middle is None:
            out.append(blend(SAD, GLAD, t))
        elif t <= 0.5:
            out.append(blend(SAD, middle, t * 2))
        else:
            out.append(blend(middle, GLAD, t * 2 - 1))
    return out


def draw(sheet, x, y, f, colour=INK, r=84):
    tall = f["tall"]
    sheet.oval(x, y, r / tall ** 0.5, r * tall, colour, 4, None)
    for side in (-1, 1):
        ex, ey = x + side * r * 0.3, y - r * 0.26
        if f["eyes"] > 0.12:
            sheet.oval(ex, ey, r * 0.12, r * 0.17 * f["eyes"], colour, 2, None)
            sheet.oval(ex + 2, ey, r * 0.045, r * 0.06 * f["eyes"], colour, 1, colour)
        else:
            sheet.line(curve((ex - r * 0.13, ey), (ex + r * 0.13, ey), r * 0.05), colour, 3)
        inner, outer = ey - r * (0.27 + 0.13 * f["brow"]), ey - r * (0.27 - 0.05 * f["brow"])
        sheet.line([(ex - side * r * 0.13, inner), (ex + side * r * 0.15, outer)], colour, 3)
    sheet.line(smooth([(x - 7, y + 4), (x, y + 13), (x + 8, y + 4)]), colour, 3)
    my = y + r * 0.46
    sheet.line(curve((x - r * 0.42, my), (x + r * 0.42, my), r * 0.26 * f["mouth"]), colour, 4)


def main():
    sheet = Sheet("Choose the middle", "Two poses are fixed. The drawing between them is a decision.")
    rows = [("Halve every line: the middle is a face with nothing happening", sequence(), 330),
            ("Choose it: a blink in the middle, so the change happens behind shut eyes", sequence(BLINK), 780)]
    for name, faces, y in rows:
        sheet.text((60, y - 175), name, 26, bold=True)
        for i, f in enumerate(faces):
            x = 160 + i * 266
            colour = INK if i in (0, 6) else (RED if i == 3 else shade(BLUE, 0.15))
            draw(sheet, x, y, f, colour)
            label = "key" if i in (0, 6) else ("middle" if i == 3 else "")
            sheet.text((x, y + 128), label, 20, colour, anchor="ma")
    sheet.text((60, 1030), "Both rows start and end on the same two drawings.", 22, SOFT)
    sheet.save("04.choose.the.middle.jpg")

    # checks
    plain, chosen = sequence(), sequence(BLINK)
    for key in SAD:
        assert abs(plain[0][key] - chosen[0][key]) < 1e-9 and abs(plain[-1][key] - chosen[-1][key]) < 1e-9
    assert abs(plain[3]["mouth"]) < 1e-9 and plain[3]["eyes"] > 0.9, "halving gives open eyes and a level mouth"
    assert chosen[3]["eyes"] == 0.0, "the chosen middle is shut"
    assert [f["mouth"] for f in chosen] == sorted(f["mouth"] for f in chosen), "the mouth never goes back"
    assert chosen[3]["brow"] < plain[3]["brow"], "the brow may lead the change"
    print("checks passed: eyes at the middle", round(plain[3]["eyes"], 2), "halved,", chosen[3]["eyes"], "chosen")


if __name__ == "__main__":
    main()
