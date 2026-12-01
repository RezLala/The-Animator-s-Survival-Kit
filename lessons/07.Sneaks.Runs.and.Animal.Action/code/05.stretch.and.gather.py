"""Practice for SK07 the gallop: stretched and compressed, chest up and rear up, in 12 frames."""
import math

import beast
from kit import BLUE, INK, RED, SOFT, Sheet, graph, mix

FRAMES = 12
# On frames 1, 4, 7, 10: (name, length, bend, chest, rear, feet). Feet are (forward, height).
KEYS = (
    ("chest up, rear down", 1.00, 0, 26, -18, ((50, 0), (20, 0), (95, 62), (62, 46))),
    ("compressed", 0.74, 26, 12, 14, ((58, 36), (36, 52), (-34, 40), (-14, 58))),
    ("chest down, rear up", 1.00, 0, -18, 28, ((-52, 56), (-80, 44), (18, 0), (-14, 0))),
    ("stretched", 1.30, -16, 8, 10, ((-112, 44), (-86, 30), (112, 36), (88, 20))),
)


def pose(frame):
    i, t = divmod((frame - 1) % FRAMES, 3)
    a, b = KEYS[i], KEYS[(i + 1) % 4]
    t = t / 3
    feet = [(mix(p[0], q[0], t), mix(p[1], q[1], t)) for p, q in zip(a[5], b[5])]
    return tuple(mix(a[k], b[k], t) for k in (1, 2, 3, 4)) + (feet,)


def draw(sheet, x, ground, frame, colour=INK, scale=0.82):
    length, bend, chest, rear, feet = pose(frame)
    beast.draw(sheet, x, ground, chest, rear, chest * 0.5, feet, colour, scale, length, bend)


def main():
    sheet = Sheet("Stretch and gather", "Ask where it is stretched, where it is squeezed, what is up and what is down, "
                  "and where the weight goes next.", 1920, 1240)
    for i, key in enumerate(KEYS):
        x = 260 + 465 * i
        f = 1 + 3 * i
        colour = RED if key[0] == "compressed" else (BLUE if key[0] == "stretched" else INK)
        draw(sheet, x, 520, f, colour, 0.8)
        sheet.text((x, 545), f"{f}: {key[0]}", 22, colour, True, "ma")
    sheet.line([(40, 522), (1880, 522)], SOFT, 2)
    frames = list(range(1, FRAMES + 2))
    sheet.text((120, 630), "body length, frame by frame", 22, SOFT)
    graph(sheet, 120, 670, 1680, 180, [pose(f)[0] for f in frames], 0.7, 1.34, INK, numbers=frames)
    sheet.text((120, 920), "height: chest blue, rear red", 22, SOFT)
    graph(sheet, 120, 960, 1680, 200, [pose(f)[2] for f in frames], -22, 32, BLUE, numbers=frames)
    graph(sheet, 120, 960, 1680, 200, [pose(f)[3] for f in frames], -22, 32, RED)
    sheet.save("05.stretch.and.gather.jpg")

    # checks
    lengths = [pose(f)[0] for f in range(1, 13)]
    assert lengths.index(min(lengths)) + 1 == 4 and lengths.index(max(lengths)) + 1 == 10
    assert pose(1)[2] > pose(1)[3] and pose(7)[2] < pose(7)[3], "the ends seesaw"
    assert pose(4)[1] > 0 > pose(10)[1], "the back arches when gathered and hollows when stretched"
    assert pose(13) == pose(1), "the cycle repeats"
    assert all(h == 0 for _, h in KEYS[0][5][:2]) and all(h == 0 for _, h in KEYS[2][5][2:]), "weight rear then front"
    assert all(h > 0 for _, h in KEYS[1][5]) and all(h > 0 for _, h in KEYS[3][5]), "off the ground in both"
    print("checks passed: shortest on frame 4, longest on frame 10")


if __name__ == "__main__":
    main()
