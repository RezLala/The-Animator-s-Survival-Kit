"""Practice for SK07 the slow sneak and the faster one: two contacts, a passing position far in front."""
from kit import BLUE, INK, RED, SOFT, Sheet, graph, mix, toward
from legs import figure

# How far along each half the body is on each drawing, in halves of halves.
SLOW = (0, 1 / 16, 1 / 8, 1 / 4, 1 / 2, 3 / 4, 7 / 8, 15 / 16, 1)
FAST = (0, 1 / 8, 1 / 4, 1 / 2, 3 / 4, 7 / 8, 1)


def poses(stride, drop):
    """Contact, passing and next contact: hip x, hip height, lean, near foot x, far foot x."""
    first = (0.38 * stride, 112, -26, 0, stride)
    passing = (1.10 * stride, 112 - drop, 52, 0.68 * stride, stride)
    last = (1.38 * stride, 112, -26, 2 * stride, stride)
    return first, passing, last


def between(a, b, t):
    return tuple(mix(p, q, t) for p, q in zip(a, b))


def drawings(stride, drop, spacing):
    """Every second frame: (frame number, pose, lift of the near foot)."""
    first, passing, last = poses(stride, drop)
    steps = len(spacing) - 1
    out = []
    for half, (a, b) in enumerate(((first, passing), (passing, last))):
        for i, t in enumerate(spacing):
            if half and not i:
                continue
            along = (half * steps + i) / (2 * steps)
            lift = 4 * along * (1 - along)
            out.append((1 + 2 * (half * steps + i), between(a, b, t), lift))
    return out


def draw(sheet, x, ground, pose, lift, colour):
    hip, height, lean, near, far = pose
    figure(sheet, (x + hip, ground - height), lean, (x + near, ground - 40 * lift), (x + far, ground), colour)


def row(sheet, top, ground, title, stride, drop, spacing):
    out = drawings(stride, drop, spacing)
    first, passing, last = out[0], out[len(out) // 2], out[-1]
    sheet.text((60, top), title, 28, BLUE, True)
    for (n, pose, lift), colour, x, name in ((first, INK, 150, "contact"), (passing, RED, 700, "passing"),
                                              (last, INK, 1250, "next contact")):
        draw(sheet, x, ground, pose, lift if colour == RED else 0, colour)
        sheet.text((x + stride * 0.6, ground + 14), f"{name}, frame {n}", 20, colour, anchor="ma")
    sheet.line([(80, ground + 2), (1840, ground + 2)], SOFT, 2)
    half = len(spacing) - 1
    names = [d[0] for d in out]
    sheet.chart(120, ground + 120, 780, list(spacing), "body, contact to passing", names[: half + 1])
    sheet.chart(1020, ground + 120, 780, list(spacing), "passing to the next contact", names[half:])
    return out


def reach(pose):
    """How far forward the head gets."""
    hip, height, lean = pose[:3]
    return toward(*toward(hip, 0, 90 - lean, 92), 90 - lean * 0.6, 36)[0]


def main():
    sheet = Sheet("The sneak", "The two contacts and the odd passing position come first. "
                  "The body eases out of each and into the next.", 1920, 1500)
    slow = row(sheet, 140, 480, "Slow: drawings 1 to 33", 170, 30, SLOW)
    fast = row(sheet, 690, 1030, "Faster, with less action: drawings 1 to 25", 125, 20, FAST)
    sheet.text((60, 1240), "how far forward the hips are on every drawing: slow black, faster blue", 20, SOFT)
    graph(sheet, 100, 1290, 1720, 170, [d[1][0] for d in slow], 0, 320, INK, slots=len(slow))
    graph(sheet, 100, 1290, 1720, 170, [d[1][0] for d in fast], 0, 320, BLUE, slots=len(slow))
    sheet.save("01.the.sneak.jpg")

    # checks
    assert [d[0] for d in slow][::len(SLOW) - 1] == [1, 17, 33], "contacts on 1 and 33, passing on 17"
    assert [d[0] for d in fast][::len(FAST) - 1] == [1, 13, 25], "contacts on 1 and 25, passing on 13"
    for run, stride in ((slow, 170), (fast, 125)):
        a, p, b = run[0][1], run[len(run) // 2][1], run[-1][1]
        assert abs((b[0] - a[0]) - stride) < 1e-9 and a[1:3] == b[1:3], "the same pose one step further on"
        assert reach(p) > reach(b) and p[1] < a[1], "at the passing position the head is furthest on, and low"
        assert p[0] - a[0] > 0.6 * (b[0] - a[0]), "the hips are most of the way there"
        moves = [q[1][0] - r[1][0] for r, q in zip(run, run[1:])]
        first = moves[: len(moves) // 2]
        assert first[0] < max(first) and first[-1] < max(first), "eases out and in"
        assert all(m > 0 for m in moves), "always going forward"
    assert len(fast) < len(slow) and poses(125, 20)[2][3] < poses(170, 30)[2][3], "faster means less action"
    print("checks passed:", len(slow), "slow drawings,", len(fast), "faster ones, on twos")


if __name__ == "__main__":
    main()
