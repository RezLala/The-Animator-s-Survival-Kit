"""Practice for SK04 in-between the forms, not the lines."""
import math

import head
from kit import BLUE, INK, RED, SOFT, Sheet, mix, shade

PIVOT = (560, -95)  # the hand end of the hammer, measured from the nail's foot
LENGTH = 560  # pivot to the middle of the hammer head
UP, DOWN = 56, 0  # how far the handle is raised, in degrees
NAIL = 90
K = 0.46  # drawing scale of the hammer and nail
SKY, GROUND = 230, 540  # the raindrop's start and the ground it hits


def average(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def line_between(r):
    """The unthinking way: halve each line between two profiles."""
    left, right = head.features(-90, r), head.features(90, r)
    return {"eyes": [average(left["eyes"][0], right["eyes"][-1])], "nose": average(left["nose"], right["nose"])}


def hammer(angle):
    """The hammer head's middle and the tilt of the whole tool."""
    a = math.radians(angle)
    return (PIVOT[0] - LENGTH * math.cos(a), PIVOT[1] - LENGTH * math.sin(a))


def draw_hammer(sheet, ox, oy, angle, colour):
    hx, hy = hammer(angle)
    a = math.radians(angle)
    along = (math.cos(a), math.sin(a))
    across = (-math.sin(a), math.cos(a))
    corners = [(hx + u * across[0] * 70 + v * along[0] * 55, hy + u * across[1] * 70 + v * along[1] * 55)
               for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    sheet.shape([(ox + x * K, oy + y * K) for x, y in corners], colour, 3, None)
    start = (hx + along[0] * 55, hy + along[1] * 55)
    end = (hx + along[0] * 300, hy + along[1] * 300)
    sheet.line([(ox + p[0] * K, oy + p[1] * K) for p in (start, end)], colour, 5)


def nail(bent):
    """Points of the nail from the floor up. bent runs from 0 (straight) to 1 (flattened)."""
    return [(0, 0), (-34 * bent, -NAIL * (1 - 0.45 * bent)), (-90 * bent, -NAIL * (1 - 0.75 * bent))]


def draw_nail(sheet, ox, oy, bent, colour):
    pts = [(ox + x * K, oy + y * K) for x, y in nail(bent)]
    sheet.line(pts, colour, 5)
    sheet.oval(pts[-1][0], pts[-1][1], 9, 4, colour, 2, colour)


def drop(sheet, x, y, colour):
    sheet.shape([(x, y - 62), (x + 9, y - 30), (x + 17, y - 6), (x + 10, y + 8), (x, y + 12), (x - 10, y + 8),
                 (x - 17, y - 6), (x - 9, y - 30)], colour, 3, None)


def splash(sheet, x, y, colour, size):
    for angle in range(0, 360, 45):
        a = math.radians(angle)
        sheet.line([(x + 8 * math.cos(a), y - 8 * math.sin(a) * 0.5),
                    (x + size * math.cos(a), y - size * math.sin(a) * 0.5)], colour, 3)


def rain(thinking):
    """Height and shape of the three drawings: start, middle, hit."""
    return [(SKY, False), ((SKY + GROUND) / 2, not thinking), (GROUND, True)]


def main():
    sheet = Sheet("Forms, not lines", "Think what the object is doing between the two drawings. Halving the lines gives "
                  "something that never happens.", 1920, 1080)
    r = 90
    for row, (name, colour) in enumerate([("forms: the head turns", BLUE), ("lines: halved on the paper, one eye, wrong", RED)]):
        y = 280 + row * 250
        sheet.text((60, y - 140), name, 24, colour, True)
        head.draw(sheet, 170, y, r, -90)
        head.draw(sheet, 630, y, r, 90)
        if row == 0:
            head.draw(sheet, 400, y, r, 0, colour)
        else:
            parts = line_between(r)
            sheet.oval(400, y, r, r * 0.9, colour, 3, None)
            nx, ny = parts["nose"]
            sheet.oval(400 + nx, y + ny, r * 0.17, r * 0.14, colour, 3, None)
            ex, ey = parts["eyes"][0]
            sheet.oval(400 + ex, y + ey, 6, 8, colour, 2, colour)
            sheet.line([(400, y + ny + 14), (400, y + 70)], colour, 3)

    for col, (name, thinking, colour) in enumerate([("falls whole", True, BLUE), ("splashes in the air", False, RED)]):
        x = 1130 + col * 460
        sheet.text((x, 140), name, 24, colour, True, "ma")
        sheet.line([(x - 170, GROUND + 12), (x + 170, GROUND + 12)], SOFT, 2)
        for n, (y, broken) in enumerate(rain(thinking)):
            shade_of = colour if n == 1 else INK
            if broken:
                splash(sheet, x, y, shade_of, 62 if n == 2 else 40)
            else:
                drop(sheet, x, y, shade_of)

    floor = 970
    for col, (name, middle_nail, colour) in enumerate([("thinking: the nail waits", 0.0, BLUE),
                                                      ("asleep: the nail bends early", 0.5, RED)]):
        ox = 420 + col * 900
        sheet.text((ox - 300, 648), name, 24, colour, True)
        sheet.line([(ox - 320, floor), (ox + 420, floor)], SOFT, 2)
        draw_hammer(sheet, ox, floor, UP, shade(INK, 0.5))
        draw_hammer(sheet, ox, floor, (UP + DOWN) / 2, colour)
        draw_hammer(sheet, ox - 240, floor, DOWN, INK)
        draw_nail(sheet, ox, floor, middle_nail, colour)
        draw_nail(sheet, ox - 240, floor, 1.0, INK)
        sheet.text((ox - 240, floor + 16), "the hit", 18, SOFT, anchor="ma")
    sheet.save("05.forms.not.lines.jpg")

    # checks
    turned, flat = head.features(0, r), line_between(r)
    assert len(turned["eyes"]) == 2 and len(flat["eyes"]) == 1, "the form keeps two eyes"
    assert abs(turned["nose"][0]) < 1e-9 and abs(flat["nose"][0]) < 1e-9
    reach = [math.dist(hammer(a), PIVOT) for a in (UP, (UP + DOWN) / 2, DOWN)]
    assert max(reach) - min(reach) < 1e-6, "on the arc the handle keeps its length"
    chord = tuple(mix(a, b, 0.5) for a, b in zip(hammer(UP), hammer(DOWN)))
    assert math.dist(chord, PIVOT) < reach[0] - 20, "a straight halfway would shorten it"
    mid_y = hammer((UP + DOWN) / 2)[1] + 70
    assert mid_y < -NAIL, "the hammer has not reached the nail in the middle drawing"
    assert nail(0)[-1] == (0, -NAIL) and nail(0.5)[-1][1] > -NAIL
    assert [broken for _, broken in rain(True)] == [False, False, True], "water splashes only on contact"
    assert rain(False)[1][1] and rain(False)[1][0] < GROUND
    print("checks passed: eyes", len(turned["eyes"]), "against", len(flat["eyes"]))


if __name__ == "__main__":
    main()
