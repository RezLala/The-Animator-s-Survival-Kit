"""Practice for SK03 the order of work: keys, extremes, breakdowns, then in-betweens."""
from figure import (ANCHORS, EXTREMES, KEYS, RISE, at, breakdown_frames, breakdowns, draw, planned, scenery,
                    skeleton)
from kit import BLUE, INK, RED, SOFT, Sheet, shade

SCALE = 0.62
GREEN = (60, 130, 84)


def main():
    sheet = Sheet("Build the scene in order", "Each pass has one job. The earlier drawings never move "
                  "when a later pass arrives.", 1920, 1180)
    breaks = breakdowns()
    placed = planned()
    betweens = {f: at(f, placed) for f in range(1, max(placed) + 1, 2) if f not in placed}
    passes = [
        ("1  Keys: the story", {f: (p, INK) for f, p in KEYS.items()}),
        ("2  Extremes: mostly contacts", {f: (p, RED) for f, p in EXTREMES.items()}),
        ("3  Breakdowns, or passing positions", {f: (p, BLUE) for f, p in breaks.items()}),
        ("4  In-betweens, on twos", {f: (p, GREEN) for f, p in betweens.items()}),
    ]
    shown = {}
    for i, (name, new) in enumerate(passes):
        x, y = 60 + (i % 2) * 940, 190 + (i // 2) * 480
        origin = (x + 80, y + 330)
        sheet.text((x, y - 40), name, 26, bold=True)
        scenery(sheet, origin, SCALE, letter=i < 3)
        for p, colour in shown.values():
            draw(sheet, p, origin, SCALE, shade(colour, 0.65), 2)
        for p, colour in new.values():
            draw(sheet, p, origin, SCALE, shade(colour, 0.2) if i == 3 else colour, 2 if i == 3 else 3)
        shown.update(new)
        sheet.text((x + 80, y + 356), f"{len(new)} new, {len(shown)} drawings so far", 20, SOFT)
    sheet.save("02.build.in.order.jpg")

    # checks
    names = [set(new) for _, new in passes]
    assert sum(len(n) for n in names) == len(set().union(*names)), "no pass redraws an earlier frame"
    assert set().union(*names) >= set(range(1, 98, 2)), "every odd frame has its drawing"
    for f, p in ANCHORS.items():
        assert at(f, placed) == p, "later passes leave the placed drawings alone"
    for f, (a, b) in breakdown_frames().items():
        assert a < f < b, "a breakdown sits between its two extremes"
    for a, f, b in ((1, 7, 13), (13, 19, 25), (25, 31, 37)):
        high = skeleton(placed[f])["head"][1]
        ends = max(skeleton(placed[a])["head"][1], skeleton(placed[b])["head"][1])
        assert high > ends + RISE * 0.8, "head and hips ride up on the passing position"
    print("checks passed:", len(shown), "drawings in", len(passes), "passes")


if __name__ == "__main__":
    main()
