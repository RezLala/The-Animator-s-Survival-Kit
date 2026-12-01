"""SK06.41 to 44: a 14 frame step with a broken back leg and a back that reverses."""
from kit import BLUE, INK, RED, SOFT, Sheet, ease, graph, mix
from walk import GREEN, side

KEYS = [1, 7, 13, 15]
ARCH = [1.0, -1.0, 1.0, 1.0]   # +1 hollow back, -1 humped
RISE = [0.45, 0.0, 1.0, 0.45]  # hips: highest on 13, falling on the contact
SHOWN = [1, 3, 5, 7, 9, 11, 13, 15]
COLOURS = [INK, GREEN, BLUE, RED, GREEN, BLUE, GREEN, INK]


def at(values, drawing):
    for i in range(len(KEYS) - 1):
        a, b = KEYS[i], KEYS[i + 1]
        if a <= drawing <= b:
            return mix(values[i], values[i + 1], ease((drawing - a) / (b - a)))


def knees(drawing):
    """Near leg, far leg. The back one breaks on the contacts: the far leg on 1, the near leg on 15."""
    return {1: (1, -1), 15: (-1, 1)}.get(drawing, (1, 1))


def check():
    assert at(ARCH, 1) > 0 > at(ARCH, 7) and at(ARCH, 13) > 0
    heights = {d: at(RISE, d) for d in range(1, 16)}
    assert max(heights, key=heights.get) == 13 and heights[15] < heights[13]
    assert knees(1)[1] == knees(15)[0] == -1 and knees(7) == (1, 1)


def main():
    check()
    sheet = Sheet("Reverse the back", "One step on drawings 1 to 15. Broken back leg on the contacts, back reversing on 7 "
                  "and again before 15.")
    sheet.line([(50, 623), (1870, 623)], INK, 2)
    for i, d in enumerate(SHOWN):
        t = (d - 1) / 14
        lift = 56 * (1 - abs(2 * t - 1))
        # the near leg leads on 1, is planted, and ends behind; the far leg swings through and lands ahead
        near, far = (56 - 112 * t, 0), (-56 + 112 * t, lift)
        bends = knees(d)  # a broken leg has its foot on backwards as well
        x = 160 + i * 225
        side(sheet, x, 620, 122 + 26 * at(RISE, d), near, far, COLOURS[i], 1.5, lean=24, arch=at(ARCH, d),
             swing=34 * (2 * t - 1), knees=bends, toes=bends)
        name = {1: "contact", 7: "passing", 13: "highest", 15: "contact"}.get(d, "")
        sheet.text((x, 148), f"{d}", 26, COLOURS[i], True, "ma")
        sheet.text((x, 182), name, 18, SOFT, anchor="ma")
    for values, y, label, lo in ((ARCH, 690, "Back: hollow above, humped below", -1.2), (RISE, 880, "Hip height", -0.15)):
        sheet.text((60, y), label, 20)
        graph(sheet, 160, y + 36, 1575, 100, [at(values, d) for d in range(1, 16)], lo, 1.2, INK,
              numbers=range(1, 16) if values is RISE else None)
    sheet.save("04.reverse.the.back.jpg")


main()
