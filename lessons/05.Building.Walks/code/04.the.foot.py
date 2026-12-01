"""Practice for SK05 the foot: the heel leads, 8s divide in halves, 12s in thirds, and a strut turns the timing round."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, ease, graph, mix, shade, toward

GREEN = (62, 142, 82)
KEY_AT = (0, 0.25, 0.5, 0.75, 1)


def foot(t):
    """Along one step of the swinging foot: how far along (0 to 1), heel height, angle (0 flat, above 0 toe up)."""
    height = 110 * math.sin(math.pi * min(1.0, t * 1.08)) if t < 1 else 0.0
    angles = (0, -62, -68, -22, 28)
    i = min(3, int(t * 4))
    return t, max(0.0, height), mix(angles[i], angles[i + 1], t * 4 - i)


def drawings(frames):
    """(number, how far along, is it a key) for each drawing of a step of 8 or 12 frames."""
    each = frames // 4
    return [(n + 1, n / frames, n % each == 0) for n in range(frames + 1)]


def draw_foot(sheet, x, ground, t, colour, width):
    along, height, angle = foot(t)
    heel = (x + along * width, ground - height)
    toe = toward(*heel, angle, 74)
    ankle = toward(*heel, angle + 62, 30)
    sheet.line([heel, toe, ankle, heel], colour, 3)
    sheet.line([ankle, toward(*ankle, 100 + angle * 0.35, 62)], colour, 3)
    return heel


def panel(sheet, x, ground, frames, title):
    sheet.text((x, ground - 280), title, 28, BLUE, True)
    heels = []
    for n, t, key in drawings(frames):
        heels.append(draw_foot(sheet, x + 40, ground, t, INK if key else shade(GREEN, 0.3), 740))
    sheet.line(heels, RED, 2)
    sheet.line([(x, ground + 4), (x + 880, ground + 4)], SOFT, 2)
    marks = drawings(frames)
    sheet.chart(x + 40, ground + 90, 740, [t for _, t, _ in marks], "", [n for n, _, _ in marks])


def timing(rise, fall):
    """Height of the back foot on each frame: up over `rise` frames, down over `fall`."""
    up = [ease(f / rise) for f in range(rise + 1)]
    return up + [1 - ease(f / fall) for f in range(1, fall + 1)]


def main():
    sheet = Sheet("The foot", "The heel leads and the rest follows. Keys in black, in-betweens in green.", 1920, 1280)
    panel(sheet, 60, 440, 8, "on 8s: every in-between is a half")
    panel(sheet, 990, 440, 12, "on 12s: the gaps are cut in thirds")
    normal, strut = timing(8, 4), timing(4, 8)
    sheet.text((60, 650), "the back foot's height, frame by frame", 28, BLUE, True)
    sheet.text((60, 700), "a normal step (black): up slowly, down quickly", 22, INK)
    sheet.text((60, 736), "the strut (red): up quickly, down slowly", 22, RED)
    graph(sheet, 100, 800, 1700, 380, normal, 0, 1.08, INK, numbers=range(1, 14))
    graph(sheet, 100, 800, 1700, 380, strut, 0, 1.08, RED)
    sheet.save("04.the.foot.jpg")

    # checks
    for frames, parts in ((8, 2), (12, 3)):
        each = frames // 4
        assert each == parts and [n for n, _, k in drawings(frames) if k] == list(range(1, frames + 2, each))
        for a, b in zip(KEY_AT, KEY_AT[1:]):
            inside = [t for _, t, _ in drawings(frames) if a < t < b]
            want = [a + (b - a) * i / parts for i in range(1, parts)]
            assert len(inside) == len(want) and all(abs(p - q) < 1e-9 for p, q in zip(inside, want))
    assert foot(1)[1] == 0 and foot(1)[2] > 0, "it lands toe up: the heel touches first"
    assert foot(0.5)[2] < 0, "in the air the toe trails below the heel"
    assert len(normal) == len(strut) == 13
    assert normal.index(max(normal)) == 8 and strut.index(max(strut)) == 4, "the strut turns the timing round"
    print("checks passed: halves on 8s, thirds on 12s, strut up in 4 and down in 8")


if __name__ == "__main__":
    main()
