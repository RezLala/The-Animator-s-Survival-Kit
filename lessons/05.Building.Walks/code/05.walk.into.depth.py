"""Practice for SK05 a walk planned in perspective with posts, then contacts and passing positions."""
from kit import BLUE, INK, RED, SOFT, Sheet, shade
from walk import figure, normal_walk

VP = (1780, 380)
FIRST, SECOND = 190, 560  # screen x of the first two posts
TOP, BASE = 150, 860  # the first post
POSTS = 7


def size(x):
    """How big things are at screen x, against the first post."""
    return (VP[0] - x) / (VP[0] - FIRST)


def top(x):
    return (x, VP[1] + (TOP - VP[1]) * size(x))


def base(x):
    return (x, VP[1] + (BASE - VP[1]) * size(x))


def meet(a, b, c, d):
    """Where the line through a and b meets the line through c and d."""
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a, b, c, d
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    p, q = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return ((p * (x3 - x4) - (x1 - x2) * q) / den, (p * (y3 - y4) - (y1 - y2) * q) / den)


def posts():
    """Each new post: from the top of one, through the middle of the next, down to the ground line."""
    out = [FIRST, SECOND]
    while len(out) < POSTS:
        a, b = out[-2], out[-1]
        middle = (b, (top(b)[1] + base(b)[1]) / 2)
        out.append(meet(top(a), middle, base(FIRST), VP)[0])
    return out


def halfway(a, b):
    """Halfway in depth between two posts: where the diagonals cross."""
    return meet(top(a), base(b), base(a), top(b))[0]


def true_x(n):
    """Screen x of the nth equal space in depth, worked out with real perspective."""
    k = size(FIRST) / size(SECOND) - 1
    return VP[0] - (VP[0] - FIRST) / (1 + n * k)


def stand(sheet, x, p, colour, left=False):
    """Stands the walker with its hips over screen x. left swaps which leg is the dark one."""
    s = size(x) * 1.28
    q = dict(p)
    if left:
        q["near"], q["far"] = p["far"], p["near"]
        q["arm"], q["other"] = p["other"], p["arm"]
    figure(sheet, x - q["x"] * s, base(x)[1], q, colour, s)


def main():
    sheet = Sheet("A walk into depth", "Posts first: each new one is found with a diagonal through the middle of the one "
                  "before. Then right contacts, left contacts, passing positions.", 1920, 1080)
    xs = posts()
    guide = (178, 170, 154)
    sheet.line([(40, VP[1]), (1880, VP[1])], guide, 2)
    sheet.line([top(FIRST), VP, base(FIRST)], guide, 2)
    sheet.line([(FIRST, (TOP + BASE) / 2), VP], (200, 192, 178), 1)
    for i, x in enumerate(xs):
        sheet.line([top(x), base(x)], guide, 3)
        if i < len(xs) - 2:
            sheet.line([top(x), base(xs[i + 2])], (228, 170, 150), 1)
    walk = normal_walk()
    contact, passing = walk[0], walk[6]  # the contact has the same shape for either foot
    for i in range(len(xs) - 2, -1, -1):  # far to near
        mid = halfway(xs[i], xs[i + 1])
        if i < 2:
            stand(sheet, halfway(mid, xs[i + 1]), passing, shade(RED, 0.4), True)
        stand(sheet, mid, contact, BLUE, True)
        if i < 2:
            stand(sheet, halfway(xs[i], mid), passing, shade(RED, 0.4))
        stand(sheet, xs[i], contact, INK)
    for i, x in enumerate(xs[:3]):
        sheet.text((x, base(x)[1] + 22), "right", 22, INK, True, "ma")
        m = halfway(x, xs[i + 1])
        sheet.text((m, base(m)[1] + 22), "left", 22, BLUE, True, "ma")
    sheet.oval(VP[0], VP[1], 7, 7, INK, 2, INK)
    sheet.text((VP[0], VP[1] - 40), "vanishing point", 20, INK, anchor="ma")
    sheet.text((60, 990), "black: right foot contacts, on the posts    blue: left foot contacts, halfway in depth    "
               "faint red: passing positions", 22, SOFT)
    sheet.save("05.walk.into.depth.jpg")

    # checks
    for n, x in enumerate(xs):
        assert abs(x - true_x(n)) < 1e-6, "the diagonal lands on true perspective"
    for n in range(len(xs) - 1):
        assert abs(halfway(xs[n], xs[n + 1]) - true_x(n + 0.5)) < 1e-6, "halfway in depth"
    gaps = [b - a for a, b in zip(xs, xs[1:])]
    sizes = [size(x) for x in xs]
    assert gaps == sorted(gaps, reverse=True) and sizes == sorted(sizes, reverse=True) and sizes[-1] > 0
    print("checks passed:", len(xs), "posts at x", [round(x) for x in xs])


if __name__ == "__main__":
    main()
