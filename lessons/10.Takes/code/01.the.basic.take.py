"""Practice for SK10 the basic take: see it, squash down, pop up stretched, settle."""
import head
from kit import BLUE, SOFT, Sheet, graph

SEE = head.pose(stretch=1.0, mouth=0.0)
SQUASH = head.pose(stretch=0.58, y=-34, eyes=0.0, mouth=0.0)
POP = head.pose(stretch=1.75, y=100, eyes=1.0, mouth=1.0)
SETTLE = head.pose(stretch=1.06, y=8, eyes=1.0, mouth=0.35)


def take(down, up, back, down_holds, up_holds, back_holds):
    """Build a take from three spacing charts.

    Each chart is the list of fractions for the in-betweens of one leg. Holds are frames for each
    drawing that leaves a key: the key itself first, then its in-betweens. Returns drawings and sheet.
    """
    drawings, holds = [], []
    for a, b, chart, hold in ((SEE, SQUASH, down, down_holds), (SQUASH, POP, up, up_holds),
                              (POP, SETTLE, back, back_holds)):
        for t, n in zip([0.0] + chart, hold):
            p = head.between(a, b, t)
            if a is SQUASH and 0 < t < 1:
                p["eyes"] = 0.0  # shut all the way up, so that they open with a pop
            drawings.append(p)
            holds.append(n)
    drawings.append(SETTLE)
    holds.append(1)
    return drawings, [(i + 1, n) for i, n in enumerate(holds)]


# the standard formula: drawings 1, 3, 6 and 10 are the keys
PLAIN_CHARTS = ([0.5], [0.25, 0.5], [0.5, 0.74, 0.88])
PLAIN = take(*PLAIN_CHARTS, [2, 2], [2, 1, 1], [2, 2, 2, 2])
# the variation: more drawings down, on ones, two frames at the top, twos on the way home
RICHER_CHARTS = ([0.25, 0.5, 0.75], [0.12, 0.25, 0.5], [0.5, 0.74, 0.88])
RICHER = take(*RICHER_CHARTS, [1, 1, 1, 1], [1, 1, 1, 1], [2, 2, 2, 2])


def main():
    sheet = Sheet("The basic take", "Our own character: see it, squash to get ready, pop up past it, settle back. "
                  "The head keeps the same amount of stuff in it.", 1920, 1650)
    versions = (("Standard formula: down on twos, up on ones, down on twos", PLAIN, (1, 3, 6, 10),
                 PLAIN_CHARTS, 130),
                ("Variation: more drawings down on ones, two frames at the top", RICHER, (1, 5, 9, 13),
                 RICHER_CHARTS, 900))
    for label, (drawings, sheet_order), keys, charts, top in versions:
        sheet.text((60, top), label, 28, BLUE, True)
        head.strip(sheet, top + 330, drawings, keys)
        head.charts_row(sheet, top + 450, keys, charts, ("down", "up", "settle"))
        frames = head.exposure(sheet_order)
        sheet.text((60, top + 515), f"height of the head's middle, frame by frame ({len(frames)} frames)", 20, SOFT)
        heights = [drawings[n - 1]["y"] for n in frames]
        graph(sheet, 130, top + 550, 1710, 120, heights, SQUASH["y"], POP["y"], BLUE, slots=24, numbers=frames)
    sheet.save("01.the.basic.take.jpg")

    # checks
    for (drawings, order), keys in ((PLAIN, (1, 3, 6, 10)), (RICHER, (1, 5, 9, 13))):
        assert len(drawings) == keys[-1], "the keys fall on their numbers"
        for k, key in zip(keys, (SEE, SQUASH, POP, SETTLE)):
            assert drawings[k - 1] == key, f"drawing {k} is the key"
        for p in drawings:
            rx, ry = head.radii(p)
            assert abs(rx * ry - head.SIZE ** 2) < 1e-6, "same mass in every drawing"
        y = [p["y"] for p in drawings]
        a, b, c, d = (k - 1 for k in keys)
        assert all(q < p for p, q in zip(y[a:b + 1], y[a + 1:b + 1])), "goes down first"
        assert all(q > p for p, q in zip(y[b:c + 1], y[b + 1:c + 1])), "then up"
        assert all(q < p for p, q in zip(y[c:d + 1], y[c + 1:d + 1])), "then settles down"
        assert y[c] > y[d] > y[a], "it ends between the start and the highest point"
        assert all(p["eyes"] == 0 for p in drawings[b:c]), "eyes shut until the top"
        steps = [p - q for p, q in zip(y[c:d], y[c + 1:d + 1])]
        assert all(q < p for p, q in zip(steps, steps[1:])), "the settle cushions"
    holds = [n for _, n in PLAIN[1]]
    assert holds[:2] == [2, 2] and holds[3:5] == [1, 1] and holds[5:9] == [2, 2, 2, 2]
    assert [n for _, n in RICHER[1]][:8] == [1] * 8 and RICHER[1][8] == (9, 2)
    print("checks passed: frames", len(head.exposure(PLAIN[1])), len(head.exposure(RICHER[1])))


if __name__ == "__main__":
    main()
