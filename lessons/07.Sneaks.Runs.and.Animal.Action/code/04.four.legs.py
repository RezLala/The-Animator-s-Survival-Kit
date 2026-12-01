"""Practice for SK07 the four legged walk, a 20 frame cycle, and how a trot differs."""
import math

import beast
from kit import BLUE, INK, RED, SOFT, Sheet, graph

CYCLE = 20
RISE = 15


def wave(frame, low_at):
    """-1 on frame low_at, +1 half a step later. One step is half the cycle."""
    return -math.cos(math.tau * (frame - low_at) / (CYCLE / 2))


def walk(frame):
    """Rear contact on drawing 1; the front end is a quarter of the cycle away, so it passes then."""
    rear = (frame - 1) / CYCLE
    front = rear + 0.25
    pelvis = RISE * wave(frame, 1)
    chest = RISE * wave(frame, 1 + CYCLE / 4)
    feet = [beast.foot(rear), beast.foot(rear + 0.5), beast.foot(front), beast.foot(front + 0.5)]
    return chest, pelvis, -chest * 1.2, feet


def trot(frame):
    """16 frames: opposite legs move together, and both ends go down and up together."""
    u = (frame - 1) / 16
    both = -RISE * math.cos(math.tau * (frame - 1) / 8)
    feet = [beast.foot(u), beast.foot(u + 0.5), beast.foot(u + 0.5), beast.foot(u)]
    return both, both, -both * 0.6, feet


def main():
    sheet = Sheet("Four legs", "Walk: each end is a two legged walk, down on its contact and up on its passing "
                  "position, and one end is up while the other is down.", 1920, 1700)
    sheet.text((60, 140), "Walk, 20 frames", 28, BLUE, True)
    for i, f in enumerate((1, 6, 11, 16)):
        x = 250 + 460 * i
        beast.draw(sheet, x, 500, *walk(f), scale=0.9)
        rear = "rear contact" if f in (1, 11) else "rear passing"
        front = "front passing" if f in (1, 11) else "front contact"
        sheet.text((x, 520), f"{f}: {rear}, {front}", 20, anchor="ma")
    sheet.line([(40, 502), (1880, 502)], SOFT, 2)
    frames = list(range(1, CYCLE + 2))
    for row, colour in ((1, INK), (0, BLUE), (2, RED)):
        values = [walk(f)[row] for f in frames]
        graph(sheet, 120, 610, 1680, 200, values, -20, 20, colour, numbers=frames if row == 1 else None)
    sheet.text((120, 570), "height frame by frame: pelvis black, chest blue, head red", 20, SOFT)

    sheet.text((60, 880), "Trot: front and rear go down together and up together", 28, BLUE, True)
    for i, f in enumerate((1, 3, 5, 7)):
        x = 250 + 460 * i
        beast.draw(sheet, x, 1240, *trot(f), scale=0.9)
        sheet.text((x, 1260), f"frame {f}", 20, anchor="ma")
    sheet.line([(40, 1242), (1880, 1242)], SOFT, 2)
    frames_t = list(range(1, 18))
    graph(sheet, 120, 1350, 1680, 200, [trot(f)[1] for f in frames_t], -20, 20, INK, numbers=frames_t)
    graph(sheet, 120, 1350, 1680, 200, [trot(f)[0] + 1.5 for f in frames_t], -20, 20, BLUE)
    sheet.text((120, 1630), "the two lines are drawn a hair apart so that both show", 20, SOFT)
    sheet.save("04.four.legs.jpg")

    # checks
    for f in range(1, CYCLE + 1):
        chest, pelvis, head, feet = walk(f)
        assert abs(walk(f + CYCLE)[0] - chest) < 1e-9, "the cycle repeats"
        assert chest * head <= 1e-9, "head down as the front comes up"
        assert abs(chest + pelvis) < 1e-9, "one end is up while the other is down"
    assert walk(1)[1] == -RISE and abs(walk(1)[0] - RISE) < 1e-9, "pelvis down on its contact, chest up passing"
    assert abs(walk(6)[1] - RISE) < 1e-9 and abs(walk(6)[0] + RISE) < 1e-9, "and the other way a quarter later"
    for f in range(1, 17):
        chest, pelvis, _, feet = trot(f)
        assert chest == pelvis, "trot ends move together"
        assert feet[0] == feet[3] and feet[1] == feet[2], "opposite legs lift and land together"
    print("checks passed: walk counters, trot moves as one")


if __name__ == "__main__":
    main()
