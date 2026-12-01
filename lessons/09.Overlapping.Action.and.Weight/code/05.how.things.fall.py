"""Practice for SK09 weight in falling things: how much the air holds a thing back, what it does when it
lands, and bounces where only the spacing says heavy or light."""
import math

from kit import BLUE, FILL, INK, RED, SOFT, Sheet, mix, shade

FLOOR = 860
START = 320
DROP = FLOOR - START
PULL = 2.0  # pixels a frame, added every frame


def fall(drag, sway=0.0, period=36):
    """One (across, down) place a frame until the floor. drag is how strongly the air holds it back."""
    down, speed, frame, out = 0.0, 0.0, 0, [(0.0, 0.0)]
    while down < DROP:
        speed += PULL - drag * speed
        down = min(DROP, down + speed)
        frame += 1
        out.append((sway * math.sin(math.tau * frame / period), down))
    return out


def bounce(keep, across=11.0, height=270.0, frames=150):
    """A dropped ball. keep is the share of its speed it has left after hitting the floor.
    Returns (place along, height) a frame, and the height of each bounce."""
    up, speed, out, tops, top, hit = height, 0.0, [], [], 0.0, False
    for f in range(frames):
        out.append((f * across, up))
        speed -= PULL
        up += speed
        if up <= 0:
            up = 0.0
            speed = -speed * keep
            if hit and top:
                tops.append(top)
            hit, top = True, 0.0
            if speed < 3 * PULL:
                speed = 0.0
        top = max(top, up)
        if len(out) > 6 and all(h == 0 for _, h in out[-6:]) or f * across > 1500:
            break
    return out, tops


THINGS = (  # name, how it behaves, drag, sway, shape
    ("bowling ball", "nothing holds it back", 0.0, 0.0, "ball"),
    ("heavy coat", "catches some air, drops fast", 0.05, 0.0, "coat"),
    ("silk handkerchief", "catches the air", 0.26, 16.0, "silk"),
    ("leaf", "swings from side to side", 0.34, 62.0, "leaf"),
)


def thing(sheet, x, y, shape, frame, landed, colour):
    if shape == "ball":
        sheet.oval(x, y - 34, 34, 34, colour, 4)
    elif shape == "coat":
        if landed:
            pts = [(-66, 0), (-48, -20), (-10, -14), (14, -30), (46, -16), (70, 0)]
        else:
            pts = [(-24, 0), (-32, -52), (-14, -72), (14, -72), (32, -52), (24, 0), (6, -6)]
        sheet.shape([(x + u, y + v) for u, v in pts], colour, 4, shade(colour, 0.7))
    elif shape == "silk":
        if landed:
            pts = [(-62, 0), (-30, -8), (8, -4), (40, -10), (66, 0)]
        else:
            wave = 7 * math.sin(frame / 4)
            pts = [(-46, wave), (-30, -28), (0, -40), (30, -28), (46, -wave), (16, -14 + wave), (-16, -14 - wave)]
        sheet.shape([(x + u, y + v) for u, v in pts], colour, 3, shade(BLUE, 0.7))
    else:
        tilt = 0.0 if landed else 0.7 * math.cos(math.tau * frame / 36)

        def turn(u, v):
            return (x + u * math.cos(tilt) - v * math.sin(tilt), y - 10 + u * math.sin(tilt) + v * math.cos(tilt))

        edge = [turn(34 * math.cos(math.tau * i / 40), 12 * math.sin(math.tau * i / 40)) for i in range(40)]
        sheet.shape(edge, colour, 3, shade(RED, 0.7))
        sheet.line([turn(-40, 0), turn(30, 0)], colour, 2)


def main():
    sheet = Sheet("How things fall", "Same height, one pull downwards. The air and the landing tell what each "
                  "thing is made of. Fading drawings are every 4th frame.", 1920, 1780)
    paths = []
    for i, (name, note, drag, sway, shape) in enumerate(THINGS):
        x = 260 + i * 466
        path = fall(drag, sway)
        paths.append(path)
        last = len(path) - 1
        for f in range(0, last, 4):
            thing(sheet, x + path[f][0], START + path[f][1], shape, f, False,
                  shade(INK, 0.75 - 0.4 * f / last))
        thing(sheet, x + path[last][0], FLOOR, shape, last, True, INK)
        sheet.line([(x - 180, FLOOR + 3), (x + 180, FLOOR + 3)], SOFT, 2)
        sheet.text((x, 140), name, 28, BLUE, True, "ma")
        sheet.text((x, 180), note, 20, SOFT, anchor="ma")
        sheet.text((x, FLOOR + 24), f"{last} frames to the floor", 24, INK, anchor="ma")
    balls = (("A heavy ball: hardly leaves the floor again", 0.25, 30, 1340),
             ("A ping pong ball: bounce after bounce", 0.8, 12, 1730))
    sheet.text((60, 935), "Dropped balls, one drawing a frame, moving to the right. Only the spacing and the bounce "
               "tell them apart.", 20, SOFT)
    results = []
    for label, keep, radius, floor in balls:
        places, tops = bounce(keep)
        results.append(tops)
        sheet.text((60, floor - 350 if floor == 1340 else floor - 300), label, 28, BLUE, True)
        sheet.line([(60, floor + 2), (1860, floor + 2)], SOFT, 2)
        squeeze = 0.86 if floor == 1340 else 0.78
        for f, (along, up) in enumerate(places):
            sheet.oval(150 + along, floor - radius - up * squeeze, radius, radius,
                       shade(INK, 0.35) if f % 2 else INK, 3 if radius > 20 else 2, None if f else FILL)
    sheet.save("05.how.things.fall.jpg")

    # checks
    frames = [len(p) - 1 for p in paths]
    assert frames == sorted(frames) and len(set(frames)) == 4, "ball, coat, silk, leaf: slower and slower"
    assert frames[1] < 1.4 * frames[0] and frames[2] > 2.5 * frames[1], "the coat drops fast, the silk floats"
    silk = [b[1] - a[1] for a, b in zip(paths[2], paths[2][1:])]
    late = silk[-20:-1]
    assert max(late) - min(late) < 0.1, "the air holds the silk to a steady speed"
    steps = [b[0] - a[0] for a, b in zip(paths[3], paths[3][1:])]
    changes = sum(p * q < 0 for p, q in zip(steps, steps[1:]))
    assert changes >= 3, "the leaf keeps changing direction"
    heavy, light = results
    assert len(light) > len(heavy) + 2, "the light ball bounces many more times"
    assert heavy[0] < 0.1 * 270 and light[0] > 0.5 * 270, "and far higher"
    print("checks passed: frames to the floor", frames, "bounces", len(heavy), len(light))


if __name__ == "__main__":
    main()
