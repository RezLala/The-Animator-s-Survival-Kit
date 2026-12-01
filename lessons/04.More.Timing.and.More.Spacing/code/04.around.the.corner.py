"""Practice for SK04 spacing around a corner, displaced head turns and the blink."""
import math

import head
from kit import BLUE, INK, RED, SOFT, Sheet, shade

STEPS = 16  # drawings in one turn of the ball
R = 300
TURN = {"straight": (0, 0), "displaced": (60, 0), "displaced and dropped": (60, 70)}
WITH_BLINK = 8  # drawings in a calm head turn
NO_BLINK = 7  # and in an alert one
BLINK_AT = (4, 5)


def ball(i):
    """Place on the circle: x across the screen, z toward the viewer."""
    a = math.tau * (i + 0.5) / STEPS
    return (R * math.cos(a), R * math.sin(a))


def middle(shift, drop):
    """The head's middle drawing between a start at (0, 0) and an end at (400, 0)."""
    return (200 - shift, drop)


def blinks(count, calm):
    return [calm and n in BLINK_AT for n in range(1, count + 1)]


def main():
    sheet = Sheet("Around the corner", "Even steps seen from above bunch at the edges seen from the side. A head turn is "
                  "an arc in depth too, so throw its middle drawing off the line.", 1920, 1080)
    cx = 470
    sheet.text((60, 150), "from the side", 22, INK, True)
    sheet.text((60, 330), "from the top", 22, INK, True)
    for i in range(STEPS):
        x, z = ball(i)
        front = z > 0
        colour = INK if front else shade(BLUE, 0.2)
        sheet.oval(cx + x, 240 + z * 0.12, 30, 30, colour, 2, None)
        sheet.oval(cx + x, 700 + z, 30, 30, colour, 2, None)
        sheet.line([(cx + x, 280), (cx + x, 296)], SOFT, 2)
    sheet.oval(cx, 700, 6, 6, INK, 2, INK)

    for row, (name, (shift, drop)) in enumerate(TURN.items()):
        y = 230 + row * 230
        sheet.text((950, y - 100), name, 22, INK, True)
        mx, my = middle(shift, drop)
        sheet.line([(1060, y), (1700, y)], (200, 192, 178), 1)
        head.draw(sheet, 1060, y, 72, -90)
        head.draw(sheet, 1060 + mx * 1.6, y + my, 72, -45, RED)
        head.draw(sheet, 1700, y, 72, 0)

    y = 940
    for row, (count, calm) in enumerate([(WITH_BLINK, True), (NO_BLINK, False)]):
        label = f"calm: {count} drawings on twos, blink in the middle" if calm else f"alert: {count} drawings, eyes open"
        sheet.text((950, y - 100 + row * 110), label, 18, INK)
        for n, shut in enumerate(blinks(count, calm)):
            head.draw(sheet, 990 + n * 112, y - 40 + row * 110, 34, -80 + 160 * n / (count - 1), RED if shut else INK, shut)
    sheet.save("04.around.the.corner.jpg")

    # checks
    top = [ball(i) for i in range(STEPS)]
    steps = [math.dist(top[i], top[(i + 1) % STEPS]) for i in range(STEPS)]
    side = [abs(top[(i + 1) % STEPS][0] - top[i][0]) for i in range(STEPS)]
    assert max(steps) - min(steps) < 1e-6, "even from above"
    edge = min(range(STEPS), key=lambda i: -abs(top[i][0] + top[(i + 1) % STEPS][0]))
    centre = min(range(STEPS), key=lambda i: abs(top[i][0] + top[(i + 1) % STEPS][0]))
    assert side[edge] == min(side) and abs(side[centre] - max(side)) < 1e-6, "bunched at edges, open in the middle"
    xs = [x for x, _ in top]
    assert max(sum(1 for b in xs if abs(a - b) < 1e-6) for a in xs) == 2, "front and back drawings cover each other"
    straight, moved, dropped = (middle(*v) for v in TURN.values())
    assert straight == (200, 0) and moved[0] != 200 and moved[1] == 0 and dropped[1] > 0, "off the line"
    calm, alert = blinks(WITH_BLINK, True), blinks(NO_BLINK, False)
    assert calm.index(True) + 1 == BLINK_AT[0] and not any(alert) and not calm[0] and not calm[-1]
    print("checks passed: side steps", [round(s) for s in side[:5]])


if __name__ == "__main__":
    main()
