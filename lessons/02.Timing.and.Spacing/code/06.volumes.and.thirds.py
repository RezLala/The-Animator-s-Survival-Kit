"""Practice for SK02 holding volumes in the in-betweens, and not handing thirds to an assistant."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, mix, oval_points

W, H, DEPTH = 66, 200, 22  # half width of the rim, height of the pot, half depth of the rim


def pot(angle, depth=DEPTH):
    """A plant pot leaning by angle degrees about its base: rim points then base points."""
    a = math.radians(angle)
    rim = [(x, y - H) for x, y in oval_points(0, 0, W, depth)]
    base = [(x * 0.68, y * 0.68) for x, y in oval_points(0, 0, W, depth)]
    return [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in rim + base]


def halved(first, last, t):
    """Every point moved along the straight line to where it ends up."""
    return [(mix(p[0], q[0], t), mix(p[1], q[1], t)) for p, q in zip(first, last)]


def height(points):
    n = len(points) // 2
    top = [sum(c) / n for c in zip(*points[:n])]
    bottom = [sum(c) / n for c in zip(*points[n:])]
    return math.dist(top, bottom)


def draw(sheet, x, y, points, colour, width):
    n = len(points) // 2
    rim, base = points[:n], points[n:]
    for ring in (rim, base):
        sheet.shape([(x + px, y + py) for px, py in ring], colour, width, None)
    across = (rim[0][0] - rim[n // 2][0], rim[0][1] - rim[n // 2][1])
    for i in (0, n // 2):
        sheet.line([(x + rim[i][0], y + rim[i][1]), (x + base[i][0], y + base[i][1])], colour, width)


def reachable(known, rounds):
    """Every place an assistant can reach by only ever halving between drawings already made."""
    places = set(known)
    for _ in range(rounds):
        ordered = sorted(places)
        places |= {(a + b) / 2 for a, b in zip(ordered, ordered[1:])}
    return places


def main():
    sheet = Sheet("Hold the volumes", "Assistant work is volume control, and so is animating.")
    first, last = pot(-52), pot(52)
    rows = [("Halve every point: the middle drawings shrink", False, 430), ("Build each drawing: lean, then draw the same pot", True, 800)]
    for name, built, y in rows:
        sheet.text((80, y - 280), name, 28, bold=True)
        for i in range(5):
            t = i / 4
            points = pot(mix(-52, 52, t)) if built else halved(first, last, t)
            colour = INK if i in (0, 4) else (BLUE if built else RED)
            x = 320 + i * 320
            draw(sheet, x, y, points, colour, 4)
            sheet.text((x, y + 50), f"{i + 1}:  {round(height(points))} tall", 22, colour, anchor="ma")
    # thirds
    sheet.text((80, 880), "Thirds: drawings 1 to 4", 28, bold=True)
    sheet.chart(80, 965, 760, [0, 1 / 3, 2 / 3, 1], "", ["1", "2 (animator)", "3 (assistant)", "4"])
    sheet.text((920, 930), "The animator draws 2. Then 3 is a plain half, between 2 and 4.", 26)
    sheet.text((920, 975), "From 1 and 4 alone, halving never lands on a third.", 26, SOFT)
    sheet.save("06.volumes.and.thirds.jpg")

    # checks
    middle = halved(first, last, 0.5)
    assert abs(height(first) - H) < 1e-9 and abs(height(last) - H) < 1e-9, "the extremes are full size"
    assert height(middle) < 0.65 * H, "halving loses well over a third of the height"
    for t in (0.25, 0.5, 0.75):
        assert abs(height(pot(mix(-52, 52, t))) - H) < 1e-9, "built drawings keep the height"
    assert min(abs(p - 1 / 3) for p in reachable({0.0, 1.0}, 8)) > 1e-4, "no third from the ends"
    assert abs((1 / 3 + 1.0) / 2 - 2 / 3) < 1e-12, "with 2 drawn, 3 is halfway"
    print("checks passed: halved middle", round(height(middle)), "tall against", H)


if __name__ == "__main__":
    main()
