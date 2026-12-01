"""Practice for SK11 uneven staggers, and a back and forth stagger run through two interleaved paths."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, graph, mix, shade, smooth

LAST = 17

# our own uneven climb: (drawing, frames held). Long holds and big drops first, small shakes last.
ERRATIC = ((1, 2), (4, 5), (9, 4), (3, 2), (6, 4), (10, 1), (5, 1), (11, 2), (7, 3), (13, 1), (8, 1), (12, 2),
           (10, 1), (15, 1), (9, 1), (13, 2), (11, 1), (16, 1), (12, 1), (14, 2), (13, 1), (17, 1), (14, 1),
           (16, 2), (15, 1), (17, 1), (16, 1), (17, 5))


def progressive():
    """The same climb done evenly: two forward, one back, one frame each."""
    order = []
    for n in range(1, LAST - 1):
        order += [n, n + 2]
    return order + [LAST - 1, LAST]


def frames(pairs):
    return [n for n, hold in pairs for _ in range(hold)]


def combined():
    """Drawings 1, 3, 5 ... 17 and their A tracings. The stagger picks the number, the frames take turns on
    the two paths."""
    odd = list(range(1, LAST + 1, 2))
    numbers = []
    for a, b in zip(odd, odd[1:]):
        numbers += [a, a, b, b, a, a]
    numbers += [LAST] * 4
    return [(n, "A" if i % 2 else "") for i, n in enumerate(numbers)]


def place(n, side=""):
    """Tip of the tail in drawing n: (stretch 0 to 1, lift). The A path rides higher in the middle."""
    t = (n - 1) / (LAST - 1)
    lift = 0.5 * math.sin(math.pi * t) * (1 if side else -1) + (0.12 if side else -0.12)
    return t, lift


def tail(sheet, x, y, n, side="", colour=INK, width=4):
    t, lift = place(n, side)
    tip = (x + mix(330, 440, t), y - lift * 80 + mix(-20, 30, t))
    sheet.line(smooth([(x, y), (x + 110, y - 22 - lift * 20), (x + 220, y - 18 - lift * 50), tip]), colour, width)
    heart = [(tip[0], tip[1]), (tip[0] + 22, tip[1] - 30), (tip[0] + 52, tip[1] - 14), (tip[0] + 86, tip[1] + 34),
             (tip[0] + 40, tip[1] + 22), (tip[0] + 6, tip[1] + 30), (tip[0], tip[1])]
    sheet.line(smooth(heart), colour, width)
    sheet.line([(x + 18, y - 60), (x - 18, y + 60)], SOFT, 3)


def main():
    sheet = Sheet("Uneven, and both at once", "Our own order of drawings, and our own pointed tail.", 1920, 2000)
    even = progressive()
    rough = frames(ERRATIC)
    slots = max(len(even), len(rough))
    for k, (label, order, colour) in enumerate((("Even spacing: two forward, one back", even, INK),
                                                ("Erratic: uneven drops and uneven holds", rough, RED))):
        top = 150 + k * 380
        sheet.text((60, top), f"{label}   ({len(order)} frames)", 26, colour, True)
        for value, name in ((LAST, str(LAST)), (1, "1")):
            level = top + 60 + (LAST - value) / (LAST - 1) * 240
            sheet.line([(110, level), (1860, level)], shade(SOFT, 0.5), 2)
            sheet.text((90, level), name, 18, SOFT, anchor="rm")
        graph(sheet, 130, top + 60, 1710, 240, order, 1, LAST, colour, slots=slots)

    sheet.text((60, 940), "Side to side and back and forth together", 26, bold=True)
    for column, (side, label, colour) in enumerate((("", "path 1, 3, 5 ... 17", INK),
                                                    ("A", "path 1A, 3A ... 17A", RED))):
        x = 140 + column * 900
        sheet.text((x, 990), label, 22, colour, True)
        for n in range(1, LAST + 1, 2):
            key = n in (1, LAST)
            tail(sheet, x, 1150, n, side, colour if key else shade(colour, 0.55), 4 if key else 2)

    show = combined()
    for k, (label, pick, lo, hi) in enumerate((("how far out (back and forth)", 0, 0, 1),
                                               ("how high (side to side)", 1, -0.65, 0.65))):
        top = 1330 + k * 330
        sheet.text((60, top), label, 22, SOFT)
        graph(sheet, 130, top + 40, 1710, 210, [place(*d)[pick] for d in show], lo, hi, BLUE)
    for i, (n, side) in enumerate(show):
        if i % 2 == 0:
            sheet.text((130 + 1710 * i / (len(show) - 1), 1960), f"{n}{side}", 14, anchor="ma")
    sheet.save("05.erratic.and.combined.jpg")

    # checks
    assert rough[0] == 1 and rough[-1] == LAST
    steps = [b[0] - a[0] for a, b in zip(ERRATIC, ERRATIC[1:])]
    assert any(s < 0 for s in steps) and len({abs(s) for s in steps}) > 3, "drops of many sizes"
    assert len({h for _, h in ERRATIC}) > 3, "holds of many lengths"
    third = len(steps) // 3
    mean = lambda s: sum(abs(v) for v in s) / len(s)
    assert mean(steps[-third:]) < mean(steps[:third]), "the shaking narrows as it arrives"
    thirds = [sum(rough[i * len(rough) // 3:(i + 1) * len(rough) // 3]) for i in range(3)]
    assert thirds[0] < thirds[1] < thirds[2], "and the trend is still upward"
    assert all((s == "A") == bool(i % 2) for i, (_, s) in enumerate(show)), "paths take turns every frame"
    numbers = [n for n, _ in show]
    assert any(b < a for a, b in zip(numbers, numbers[1:])), "the number also runs back"
    assert numbers[0] == 1 and numbers[-1] == LAST and set(numbers) == set(range(1, LAST + 1, 2))
    print("checks passed: frames", len(even), len(rough), len(show))


if __name__ == "__main__":
    main()
