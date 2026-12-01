"""Practice for SK01 change: turning one thing into another, against one thing that changes as it moves.

Both rows change from drawing to drawing. Only the second keeps being the same thing.
"""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, ease, mix, shade, smooth

N = 72          # points round every outline
DRAWINGS = 7


def circle(r):
    return [(r * math.cos(math.tau * i / N), r * math.sin(math.tau * i / N)) for i in range(N)]


def star(r):
    """A five pointed star, sampled at the same angles as the circle so the points pair up."""
    out = []
    for i in range(N):
        a = math.tau * i / N
        k = abs((a * 5 / math.tau) % 1 - 0.5) * 2  # 1 at a tip, 0 in a notch
        rr = r * (0.55 + 0.75 * k)
        out.append((rr * math.cos(a), rr * math.sin(a)))
    return out


def area(pts):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def morph(t):
    return [(mix(p[0], q[0], t), mix(p[1], q[1], t)) for p, q in zip(circle(80), star(80))]


# a hop: how tall the sack is (stretch), how far it leans, and how high its base is
HOP = [
    (1.00, 0.00, 0),    # stands
    (0.68, -0.10, 0),   # gathers
    (1.38, 0.28, 30),   # springs
    (1.08, 0.18, 120),  # top
    (1.30, -0.22, 40),  # drops, feet first
    (0.70, 0.10, 0),    # lands
    (1.00, 0.00, 0),    # settles
]


def sack(stretch, lean):
    """A sack drawn about its base. Width goes down as height goes up, so its bulk stays."""
    base = [(-62, 0), (-74, -34), (-52, -88), (-24, -128), (-34, -160), (0, -146),
            (34, -160), (24, -128), (52, -88), (74, -34), (62, 0), (0, 6)]
    out = smooth(base + [base[0]], 6)[:-1]
    shaped = [(x / stretch, y * stretch) for x, y in out]
    return [(x - lean * y, y) for x, y in shaped]  # shear leans it without changing its area


def main():
    sheet = Sheet("Change inside the move", "Two ways to keep a picture changing.")
    xs = [200 + i * 250 for i in range(DRAWINGS)]

    sheet.text((70, 150), "One thing into another: all change, nobody to follow", 28, bold=True)
    for i, x in enumerate(xs):
        t = ease(i / (DRAWINGS - 1))
        pts = [(x + px, 330 + py) for px, py in morph(t)]
        sheet.shape(pts, RED, 4)
        sheet.text((x, 460), str(i + 1), 20, anchor="ma")

    sheet.text((70, 560), "One thing staying itself through changes: gather, spring, top, drop, land", 28, bold=True)
    floor = 930
    sheet.line([(70, floor), (1850, floor)], SOFT, 3)
    for i, (x, (s, lean, up)) in enumerate(zip(xs, HOP)):
        if i:  # the drawing before, faint, in the same place, to show how much changed
            ps, pl, pu = HOP[i - 1]
            sheet.shape([(x + px, floor - pu + py) for px, py in sack(ps, pl)], shade(BLUE, 0.72), 2, None)
        sheet.shape([(x + px, floor - up + py) for px, py in sack(s, lean)], BLUE, 4, None)
        sheet.oval(x - 16 - lean * -96 * s, floor - up - 96 * s, 5, 5, INK, 1, INK)
        sheet.oval(x + 16 - lean * -96 * s, floor - up - 96 * s, 5, 5, INK, 1, INK)
        sheet.text((x, 950), str(i + 1), 20, anchor="ma")
    sheet.text((70, 1010), "Bulk and face stay put, so the eye can follow one character while everything else changes.", 26)
    sheet.save("01.change.inside.the.move.jpg")

    # checks
    morph_areas = [area(morph(i / 6)) for i in range(7)]
    sack_areas = [area(sack(s, lean)) for s, lean, _ in HOP]
    assert len(circle(80)) == len(star(80)) == N, "every point has a partner"
    assert max(morph_areas) - min(morph_areas) > 0.05 * morph_areas[0], "the morph does not keep its bulk"
    assert max(sack_areas) - min(sack_areas) < 0.001 * sack_areas[0], "the sack keeps its bulk"
    heights = [-min(y for _, y in sack(s, lean)) for s, lean, _ in HOP]
    assert max(heights) > 1.8 * min(heights), "and still changes a great deal"
    print("checks passed: sack height changes", round(max(heights) / min(heights), 2), "times, bulk not at all")


if __name__ == "__main__":
    main()
