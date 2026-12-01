"""SK06.59 to 67: two 12 frame steps built in passes: contacts, passing, downs, ups, then thirds."""
from kit import BLUE, INK, RED, SOFT, Sheet, mix, shade
from walk import GREEN, side

AMBER = (196, 126, 30)

PASSES = [("1  Contacts", [1, 13, 25], INK), ("2  Passing positions", [7, 19], RED),
          ("3  Downs", [4, 16], BLUE), ("4  Ups", [10, 22], GREEN)]
KEYS = [1, 4, 7, 10, 13, 16, 19, 22, 25]
RISE = {1: 0.45, 4: 0.0, 7: 0.75, 10: 1.0, 13: 0.45, 16: 0.0, 19: 0.75, 22: 1.0, 25: 0.45}
KNEE = {1: 0, 4: 22, 7: 40, 10: 62, 13: 0, 16: 22, 19: 40, 22: 62, 25: 0}  # height of the free foot
PLACED = {23: 76, 24: 68}  # set by thought, not on thirds


def rise(d):
    if d in RISE:
        return RISE[d]
    a = max(k for k in KEYS if k < d)
    return mix(RISE[a], RISE[a + 3], (d - a) / 3)


def knee(d):
    if d in PLACED:
        return PLACED[d]
    if d in KNEE:
        return KNEE[d]
    a = max(k for k in KEYS if k < d)
    return mix(KNEE[a], KNEE[a + 3], (d - a) / 3)


def check():
    assert sorted(d for _, ds, _ in PASSES for d in ds) == KEYS
    assert min(range(1, 14), key=rise) == 4 and max(range(1, 14), key=rise) == 10
    assert abs(rise(2) - mix(rise(1), rise(4), 1 / 3)) < 1e-9
    assert abs(rise(3) - mix(rise(1), rise(4), 2 / 3)) < 1e-9
    assert max(range(13, 26), key=knee) == 23 and knee(24) > knee(22) and knee(25) == 0


def draw(sheet, d, ground, colour):
    first = d < 13 or d == 25          # which leg is planted
    t = ((d - 1) % 12) / 12
    planted, free = (40 - 80 * t, 0), (-40 + 80 * t, knee(d))
    near, far = (planted, free) if first else (free, planted)
    swing = 30 * (2 * t - 1) * (1 if first else -1)
    side(sheet, 70 + (d - 1) * 74, ground, 106 + 24 * rise(d), near, far, colour, 0.82, swing=swing,
         elbows=(65, 65))


def main():
    check()
    sheet = Sheet("Layer the walk", "Main things first. Each row adds a pass; the last adds in-betweens on thirds, "
                  "except 23 and 24 (amber).", height=1290)
    done = []
    rows = [(PASSES[0][0], PASSES[0]), (PASSES[1][0], PASSES[1]), ("3 and 4  Downs and ups", None),
            ("5  In-betweens", "all")]
    for i, (title, what) in enumerate(rows):
        ground = 380 + i * 290
        new = [what] if isinstance(what, tuple) else PASSES[2:] if what is None else []
        sheet.text((48, ground - 254), title, 24, bold=True)
        sheet.line([(40, ground + 3), (1880, ground + 3)], SOFT, 2)
        fresh = {d: c for _, ds, c in new for d in ds}
        if what == "all":
            for d in range(1, 26):
                if d not in KEYS:
                    draw(sheet, d, ground, AMBER if d in PLACED else shade(INK, 0.55))
            for d, c in done:
                draw(sheet, d, ground, c)
        else:
            for d, c in done:
                draw(sheet, d, ground, shade(c, 0.7))
            for d, c in sorted(fresh.items()):
                draw(sheet, d, ground, c)
        done += sorted(fresh.items())
        shown = range(1, 26) if what == "all" else [d for d, _ in done]
        for d in shown:
            sheet.text((70 + (d - 1) * 74, ground + 14), str(d), 17, dict(done).get(d, SOFT), anchor="ma")
    sheet.save("06.layer.the.walk.jpg")


main()
