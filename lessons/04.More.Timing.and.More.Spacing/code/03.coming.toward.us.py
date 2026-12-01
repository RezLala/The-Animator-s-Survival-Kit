"""Practice for SK04 finding the in-between of something coming toward the viewer."""
from kit import BLUE, INK, RED, SOFT, Sheet, mix, shade

VP = (1800, 300)  # where everything vanishes
NEAR, FAR = 220, 1740  # screen x of the near post and the far post
TALL = 330  # the near post above and below the horizon: top to base is 2 x this
PUSH = 0.04  # our cheat: this much of the whole gap, toward the viewer


def size(x):
    return (VP[0] - x) / (VP[0] - NEAR)


def top(x):
    return (x, VP[1] - TALL * 0.55 * size(x))


def base(x):
    return (x, VP[1] + TALL * 1.45 * size(x))


def meet(a, b, c, d):
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a, b, c, d
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    p, q = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return ((p * (x3 - x4) - (x1 - x2) * q) / den, (p * (y3 - y4) - (y1 - y2) * q) / den)


def halfway(a, b):
    """The middle in depth is where the two diagonals cross."""
    return meet(top(a), base(b), base(a), top(b))[0]


def true_halfway(a, b):
    """The same thing worked out with distances: depth is one over size."""
    z = (1 / size(a) + 1 / size(b)) / 2
    return VP[0] - (VP[0] - NEAR) / z


def cheated(a, b):
    """The true middle pushed slightly toward the viewer (a is the nearer post)."""
    return halfway(a, b) - PUSH * (b - a)


def approach():
    """Posts from far to near: split the nearest gap again and again."""
    xs, near = [FAR], NEAR
    right = FAR
    left = []
    while len(left) < 3:
        right = cheated(near, right)
        left.append(right)
    return [FAR] + left + [near]


def post(sheet, x, colour, width=5):
    sheet.line([top(x), base(x)], colour, width)
    arm = 34 * size(x)
    y = top(x)[1] + 16 * size(x)
    sheet.line([(x - arm, y), (x + arm, y)], colour, max(2, width - 2))


def main():
    sheet = Sheet("Coming toward us", "The middle drawing is not in the middle of the screen. It sits near the far one. "
                  "Then cheat it a little forward.", 1920, 1080)
    sheet.line([(40, VP[1]), (1880, VP[1])], (200, 192, 178), 1)
    for p in (top(NEAR), base(NEAR)):
        sheet.line([p, VP], (200, 192, 178), 1)
    sheet.line([top(NEAR), base(FAR)], shade(BLUE, 0.5), 2)
    sheet.line([base(NEAR), top(FAR)], shade(BLUE, 0.5), 2)
    guess = (NEAR + FAR) / 2
    post(sheet, guess, shade(SOFT, 0.35))
    sheet.text((guess, base(guess)[1] + 18), "screen middle: wrong", 20, SOFT, anchor="ma")
    series = approach()
    for x in series[2:-1]:
        post(sheet, x, shade(INK, 0.45), 4)
    true = halfway(NEAR, FAR)
    post(sheet, true, BLUE)
    post(sheet, series[1], RED)
    sheet.text((true + 14, top(true)[1] - 34), "true middle", 20, BLUE, anchor="la")
    sheet.text((series[1] - 14, base(series[1])[1] + 12), "cheated forward", 20, RED, anchor="ra")
    post(sheet, NEAR, INK, 7)
    post(sheet, FAR, INK, 3)

    # the same on a head: ovals whose sizes follow the posts
    sheet.text((60, 810), "A head coming at us, drawn as ovals on the same spacing (far to near):", 22, INK)
    heads = [FAR] + [cheated(NEAR, FAR)]
    for _ in range(3):
        heads.append(cheated(NEAR, heads[-1]))
    heads.append(NEAR)
    for i, x in enumerate(heads):
        r = 95 * size(x)
        cx = 140 + i * 230
        sheet.oval(cx, 936, r * 0.82, r, INK if i in (0, len(heads) - 1) else BLUE, 3)
        sheet.text((cx, 1066), str(i + 1), 18, SOFT, anchor="ms")
    sheet.save("03.coming.toward.us.jpg")

    # checks
    assert abs(halfway(NEAR, FAR) - true_halfway(NEAR, FAR)) < 1e-6, "diagonals give the middle in depth"
    assert true > (NEAR + FAR) / 2 and (FAR - true) < (true - NEAR) / 5, "the middle clusters in the distance"
    assert (NEAR + FAR) / 2 < series[1] < true, "the cheat is forward, but only slightly"
    assert true - series[1] < 0.05 * (FAR - NEAR)
    gaps = [abs(b - a) for a, b in zip(series, series[1:])]
    assert gaps == sorted(gaps), "the gaps open as it comes closer"
    sizes = [size(x) for x in heads]
    assert sizes == sorted(sizes), "the head only grows"
    print("checks passed: middle at", round(true), "screen middle at", (NEAR + FAR) // 2)


if __name__ == "__main__":
    main()
