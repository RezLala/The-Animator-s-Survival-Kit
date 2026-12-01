"""Practice for SK07 runs: three positions to go round, both feet off the ground, and a heavy runner."""
from kit import BLUE, INK, RED, SOFT, Sheet, graph, toward
from legs import figure

# Six drawings, two steps: (name, hip height, near foot, far foot). Feet are (forward, height).
STEP = (
    ("contact", 134, (44, 0), (-62, 52)),
    ("down", 118, (0, 0), (-22, 62)),
    ("off the ground", 160, (-66, 28), (70, 46)),
)
RUN = STEP + tuple((name, hip, far, near) for name, hip, near, far in STEP)

# A heavy runner, 12 frames a step: highest on 1, lowest on 3, then ten frames back up.
HEAVY = [150, 118, 86] + [86 + (150 - 86) * ((i / 10) ** 0.9) for i in range(1, 11)]


def turns(positions):
    """The turn from one position of a wheel spoke to the next, between -180 and 180 degrees."""
    step = 360 / positions
    return (step + 180) % 360 - 180


def wheel(sheet, x, y, positions):
    for i in range(positions):
        cx = x + 210 * i
        sheet.oval(cx, y, 62, 62, INK, 3)
        sheet.line([(cx, y), toward(cx, y, 90 - 360 * i / positions, 58)], INK, 4)
        sheet.text((cx, y + 76), str(i + 1), 20, anchor="ma")


def main():
    sheet = Sheet("Runs", "A wheel needs three positions to turn. A true run has both feet off the ground. "
                  "A heavy runner falls fast and climbs slowly.", 1920, 1560)
    sheet.text((60, 140), "Two positions only flicker", 28, RED, True)
    wheel(sheet, 140, 270, 2)
    sheet.text((800, 140), "Three go round", 28, BLUE, True)
    wheel(sheet, 880, 270, 3)

    sheet.text((60, 420), "Three drawings a step, six for two steps", 28, BLUE, True)
    ground = 760
    for i, (name, hip, near, far) in enumerate(RUN + RUN[:1]):
        x = 150 + 265 * i
        colour = RED if name == "off the ground" else INK
        shoulder = toward(x, ground - hip, 72, 92)
        hands = tuple((shoulder[0] + 20 - 0.7 * foot[0], shoulder[1] + 48) for foot in (near, far))
        figure(sheet, (x, ground - hip), 18, (x + near[0], ground - near[1]), (x + far[0], ground - far[1]), colour,
               hands=hands)
        sheet.text((x, ground + 20), f"{i % 6 + 1} {name}", 20, colour, anchor="ma")
    sheet.line([(60, ground + 2), (1860, ground + 2)], SOFT, 2)

    sheet.text((60, 840), "A heavy runner, 12 frames a step: hip height on every frame", 28, BLUE, True)
    pts = graph(sheet, 120, 920, 1680, 240, HEAVY, 70, 165, INK, numbers=range(1, 14))
    sheet.text((pts[2][0] + 20, pts[2][1] + 8), "2 frames to fall", 22, RED)
    sheet.text((pts[7][0], pts[7][1] + 40), "10 frames to lift it all back", 22, BLUE)
    for f in (1, 3, 8, 13):
        x = 120 + 1680 * (f - 1) / 12
        x = min(max(x, 190), 1720)
        hip = HEAVY[f - 1]
        figure(sheet, (x, 1500 - hip), 12, (x + 30, 1500), (x - 54, 1500 - 40), INK)
        sheet.oval(x + 6, 1500 - hip - 34, 36, 42, INK, 3)
        sheet.text((x, 1516), f"frame {f}", 20, anchor="ma")
    sheet.line([(60, 1502), (1860, 1502)], SOFT, 2)
    sheet.save("03.runs.jpg")

    # checks
    assert abs(turns(2)) == 180, "with two positions either direction is the same"
    assert turns(3) == 120, "with three the direction is clear"
    airborne = [n + 1 for n, (_, _, near, far) in enumerate(RUN) if near[1] > 0 and far[1] > 0]
    assert airborne == [3, 6], "one drawing in each step has both feet off the ground"
    assert all(RUN[i][2] == RUN[i + 3][3] and RUN[i][1] == RUN[i + 3][1] for i in range(3)), "legs swap"
    low, high = HEAVY.index(min(HEAVY)) + 1, max(range(2, 13), key=HEAVY.__getitem__) + 1
    assert HEAVY[0] == max(HEAVY) and low == 3 and high == 13, "down in 2 frames, up in 10"
    print("checks passed: airborne drawings", airborne, "and the heavy low is on frame", low)


if __name__ == "__main__":
    main()
