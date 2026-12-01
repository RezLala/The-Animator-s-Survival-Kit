"""Practice for SK03 the combined method: lock the main action, then add one straight ahead run at a time.

Each run goes through the scene from the first frame to the last, and every drawing of the new
part is made from the drawing before it. The main action never changes.
"""
import math

from figure import HEAD, at, draw, planned, skeleton
from kit import BLUE, INK, RED, SOFT, Sheet, shade, smooth

LAST = 97  # the posting key
END = 145  # the body then holds while the loose parts settle
SHOWN = [1, 13, 25, 37, 49, 61, 75, 85, 97]
SCALE = 0.62
GREEN, PLUM = (60, 130, 84), (128, 72, 140)


def primary():
    """Pass one, got right first: the body on every frame."""
    drawings = planned()
    return [skeleton(at(f, drawings)) for f in range(1, END + 1)]


def head_run(body, spring=0.09, damp=0.78):
    """A loose head: it is left behind when the neck moves and catches up afterwards."""
    x, y = body[0]["head"]
    vx = vy = 0.0
    out = []
    for k in body:
        tx, ty = k["head"]
        vx, vy = (vx + (tx - x) * spring) * damp, (vy + (ty - y) * spring) * damp
        x, y = x + vx, y + vy
        out.append((x, y))
    return out


def chain_run(roots, links, length, drop=1.6, damp=0.72, hang=(-0.5, -1.0)):
    """A string of points hung from a moving root: hair, cloth or a tail."""
    norm = math.hypot(*hang)
    now = [(roots[0][0] + hang[0] / norm * length * i, roots[0][1] + hang[1] / norm * length * i)
           for i in range(links + 1)]
    before, out = list(now), []
    for root in roots:
        new = [root]
        for i in range(1, links + 1):
            x = now[i][0] + (now[i][0] - before[i][0]) * damp
            y = now[i][1] + (now[i][1] - before[i][1]) * damp - drop
            dx, dy = x - new[i - 1][0], y - new[i - 1][1]
            d = math.hypot(dx, dy) or 1.0
            x, y = new[i - 1][0] + dx / d * length, new[i - 1][1] + dy / d * length
            new.append((x, max(2.0, y)))
        before, now = now, new
        out.append(new)
    return out


def runs(body):
    """The passes in order, most important first."""
    head = head_run(body)
    hair = chain_run([(h[0] - HEAD * 0.7, h[1] + HEAD * 0.55) for h in head], 3, 22.0)
    scarf = chain_run([k["neck"] for k in body], 4, 26.0, drop=0.9, damp=0.76, hang=(-1.0, -0.8))
    tail = chain_run([k["hip"] for k in body], 5, 28.0, drop=1.2, damp=0.78, hang=(-1.0, -0.4))
    return head, hair, scarf, tail


def main():
    sheet = Sheet("Runs on top", "Get the main action right first. Then go straight through the scene again "
                  "for each extra part.", 1920, 1470)
    body = primary()
    head, hair, scarf, tail = runs(body)
    drawings = planned()
    names = ["1  The main action: posed, tested, locked", "2  A run for the loose head",
             "3  Then hair and a scarf", "4  The tail goes last"]
    for row, name in enumerate(names):
        ground = 400 + row * 330
        sheet.text((60, ground - 285), name, 26, bold=True)
        sheet.line([(40, ground), (1880, ground)], SOFT, 2)
        for i, f in enumerate(SHOWN):
            n = f - 1
            origin = (150 + i * 206 - body[n]["hip"][0] * SCALE, ground)

            def to(q):
                return (origin[0] + q[0] * SCALE, origin[1] - q[1] * SCALE)

            draw(sheet, at(f, drawings), origin, SCALE, INK if row == 0 else shade(INK, 0.25), 4, head=row == 0)
            if row >= 1:
                c = to(head[n])
                sheet.line([to(body[n]["neck"]), c], RED, 2)
                sheet.oval(c[0], c[1], HEAD * 0.86 * SCALE, HEAD * SCALE, RED, 3, None)
            if row >= 2:
                sheet.line(smooth([to(q) for q in hair[n]]), BLUE, 6)
                sheet.line(smooth([to(q) for q in scarf[n]]), GREEN, 5)
            if row >= 3:
                sheet.line(smooth([to(q) for q in tail[n]]), PLUM, 4)
                tip = to(tail[n][-1])
                sheet.oval(tip[0], tip[1], 7, 7, PLUM, 2, PLUM)
            sheet.text((150 + i * 206, ground + 12), str(f), 19, SOFT, anchor="ma")
    sheet.save("06.runs.on.top.jpg")

    # checks
    assert body == primary(), "adding parts leaves the main action alone"
    cut = 50
    early = runs(body[:cut])
    for whole, part in zip((head, hair, scarf, tail), early):
        assert whole[:cut] == part, "a straight ahead run needs only the frames before it"
    assert body[LAST - 1] == body[-1], "the body is still after the last key"
    for name, path in (("head", [[h] for h in head]), ("hair", hair), ("scarf", scarf), ("tail", tail)):
        def moved(n):
            return max(math.dist(a, b) for a, b in zip(path[n], path[n - 1]))

        assert moved(LAST) > 0.4, f"the {name} carries on after the body stops"
        assert moved(END - 1) < moved(LAST) / 3, f"the {name} settles"
    for path, length in ((hair, 22.0), (scarf, 26.0), (tail, 28.0)):
        assert all(math.dist(p[0], p[1]) <= length + 1e-6 for p in path), "parts do not stretch"
    print("checks passed:", len(names), "passes over", END, "frames")


if __name__ == "__main__":
    main()
