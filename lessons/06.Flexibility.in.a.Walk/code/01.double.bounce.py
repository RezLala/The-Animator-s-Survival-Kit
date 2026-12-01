"""SK06.04 to 06: two downs in every step, built both ways on a 16 frame step."""
from kit import BLUE, INK, RED, Sheet, ease, graph, mix
from walk import side

KEYS = [1, 5, 9, 13, 17]
DOWNS_ON_MAIN = [0, 1, 0, 1, 0]  # down on contacts and passing position, up between
UPS_ON_MAIN = [1, 0, 1, 0, 1]    # the other way round


def height(levels, drawing):
    for i in range(4):
        a, b = KEYS[i], KEYS[i + 1]
        if a <= drawing <= b:
            return mix(levels[i], levels[i + 1], ease((drawing - a) / (b - a)))


def check():
    for levels in (DOWNS_ON_MAIN, UPS_ON_MAIN):
        cycle = [height(levels, d) for d in range(1, 17)]
        lows = [i + 1 for i, v in enumerate(cycle) if v < cycle[i - 1] and v < cycle[(i + 1) % 16]]
        assert len(lows) == 2, lows
    for d in range(1, 18):
        assert abs(height(DOWNS_ON_MAIN, d) + height(UPS_ON_MAIN, d) - 1) < 1e-9


def main():
    check()
    sheet = Sheet("Double bounce: two downs per step", "Black contacts, red passing position, blue positions between. "
                  "The graph is hip height, frame by frame.")
    rows = [("Down on contacts and passing position", DOWNS_ON_MAIN, 500),
            ("Up on contacts and passing position", UPS_ON_MAIN, 990)]
    for title, levels, ground in rows:
        sheet.text((60, ground - 366), title, 28, bold=True)
        sheet.line([(60, ground + 3), (1180, ground + 3)], INK, 2)
        for i, d in enumerate(KEYS):
            t = (d - 1) / 16
            colour = RED if d == 9 else BLUE if d in (5, 13) else INK
            lift = 34 * (1 - abs(2 * t - 1))
            x = 170 + i * 230
            side(sheet, x, ground, 128 + 22 * height(levels, d), (50 - 100 * t, 0), (-50 + 100 * t, lift),
                 colour, swing=26 * (2 * t - 1))
            sheet.text((x, ground - 318), f"{d}  {'up' if height(levels, d) else 'down'}", 22, colour, anchor="ma")
        values = [height(levels, d) for d in range(1, 18)]
        graph(sheet, 1300, ground - 190, 540, 140, values, -0.15, 1.15, INK, numbers=range(1, 18))
    sheet.save("01.double.bounce.jpg")


main()
