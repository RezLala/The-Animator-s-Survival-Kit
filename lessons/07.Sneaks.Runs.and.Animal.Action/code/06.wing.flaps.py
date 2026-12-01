"""Practice for SK07 wings: halves spacing for a bird, four drawings for a butterfly, a flight path."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, graph, mix, smooth, toward

HALVES = (0, 1 / 8, 1 / 4, 1 / 2)  # how far along each stroke the four drawings are
TOP, BOTTOM = 62, -62              # wing angle in degrees
# Bird: drawings 1 to 4 go down, 5 to 8 come up.
WING = [mix(TOP, BOTTOM, p) for p in HALVES] + [mix(BOTTOM, TOP, p) for p in HALVES]


def body_height(drawing):
    """Low with the wings up (1), high once they have pushed down (5)."""
    return -24 * math.cos(math.tau * (drawing - 1) / 8)


def bird(sheet, x, y, angle, colour=INK, width=3):
    for side in (1, -1):
        root = (x + side * 24, y)
        a = angle if side == 1 else 180 - angle
        tip = toward(*root, a, 92)
        high = toward(*root, a + side * 20, 54)
        low = toward(*root, a - side * 20, 50)
        sheet.shape(smooth([root, high, tip, low, root]), colour, width)
    sheet.oval(x, y, 34, 40, colour, width)
    for side in (1, -1):
        sheet.oval(x + side * 11, y - 14, 3, 3, colour, 2, colour)
    sheet.shape([(x - 8, y - 4), (x + 8, y - 4), (x, y + 12)], colour, 2)


# Butterfly: wing angle and body rise on drawings 1 to 4. 2 is close to 1 and 4 is close to 3.
FLY_WING = (70, 52, -70, -52)
FLY_BODY = (-20, -12, 20, 12)


def butterfly(sheet, x, y, i, colour=INK):
    for length, spread in ((78, 14), (56, -22)):
        a = FLY_WING[i] + spread
        sheet.shape(smooth([(x, y), toward(x, y, a + 34, length * 0.55), toward(x, y, a + 12, length),
                            toward(x, y, a - 18, length * 0.7), (x, y)]), colour, 3)
    sheet.line([(x - 22, y + 4), (x + 22, y - 4)], colour, 8)
    for dx in (14, 24):
        sheet.line([(x + 20, y - 6), (x + 20 + dx, y - 30)], colour, 2)


# A wandering path, plotted with the position where the wings are up: drawings 1, 5, 9 and so on.
ROUTE = ((120, 1290), (300, 1120), (470, 1180), (430, 1290), (330, 1230), (460, 1100), (700, 1150), (860, 1280),
         (1060, 1200), (1180, 1090), (1400, 1130), (1470, 1290), (1660, 1260), (1780, 1090))


def route_point(u):
    line = smooth(ROUTE, 20)
    k = u * (len(line) - 1)
    i = min(int(k), len(line) - 2)
    return (mix(line[i][0], line[i + 1][0], k - i), mix(line[i][1], line[i + 1][1], k - i))


def main():
    sheet = Sheet("Wings", "The wings push one way and the body goes the other. Drawings gather near the start of "
                  "each stroke.", 1920, 1360)
    sheet.text((60, 140), "Bird, wings going down: drawings 1 to 5", 26, BLUE, True)
    sheet.text((1020, 140), "Coming up: 5 to 8 and back to 1", 26, BLUE, True)
    for i, d in enumerate((1, 2, 3, 4, 5, 6, 7, 8)):
        x = 150 + 235 * i
        colour = RED if d in (4, 8) else INK
        bird(sheet, x, 380 - body_height(d), WING[d - 1], colour)
        sheet.text((x, 530), str(d), 22, colour, True, "ma")
    frames = list(range(1, 10))
    sheet.text((100, 570), "wing angle black, body height blue (drawn three times as large)", 20, SOFT)
    graph(sheet, 100, 610, 1720, 150, [WING[(f - 1) % 8] for f in frames], -75, 75, INK, numbers=frames)
    graph(sheet, 100, 610, 1720, 150, [body_height(f) * 3 for f in frames], -75, 75, BLUE)

    sheet.text((60, 810), "Butterfly: four drawings, and 5 is 1 again", 26, BLUE, True)
    for i in range(5):
        x = 250 + 360 * i
        butterfly(sheet, x, 945 - FLY_BODY[i % 4], i % 4, RED if i == 2 else INK)
        sheet.text((x, 1000), str(i + 1), 22, anchor="ma")
    sheet.line(smooth(ROUTE, 20), SOFT, 2)
    marks = 14
    for n in range(marks):
        px, py = route_point(n / (marks - 1))
        sheet.oval(px, py, 5, 5, BLUE, 2, BLUE)
        sheet.text((px + 8, py - 24), str(1 + 4 * n), 17, BLUE)
    sheet.text((60, 1315), "plot the wings up drawings along the path first, then add the others", 20, SOFT)
    sheet.save("06.wing.flaps.jpg")

    # checks
    down = [abs(b - a) for a, b in zip(WING[:5], WING[1:5])]
    up = [abs(b - a) for a, b in zip(WING[4:] + WING[:1], (WING[4:] + WING[:1])[1:])]
    for stroke in (down, up):
        assert all(a <= b for a, b in zip(stroke, stroke[1:])), "eases out of the start of the stroke"
        assert abs(stroke[-1] - 4 * stroke[0]) < 1e-9, "halves: the last jump is half the stroke"
    assert min(range(1, 9), key=body_height) == 1 and max(range(1, 9), key=body_height) == 5
    assert abs(FLY_WING[1] - FLY_WING[0]) < abs(FLY_WING[2] - FLY_WING[1]) / 3, "2 close to 1"
    assert abs(FLY_WING[3] - FLY_WING[2]) < abs(FLY_WING[0] - FLY_WING[3]) / 3, "4 close to 3"
    assert FLY_BODY[0] == min(FLY_BODY) and FLY_BODY[2] == max(FLY_BODY), "body down at 1, pushed up at 3"
    print("checks passed: bird jumps going down", [round(j, 1) for j in down])


if __name__ == "__main__":
    main()
