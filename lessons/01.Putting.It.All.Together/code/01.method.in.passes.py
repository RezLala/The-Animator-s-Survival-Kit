"""Practice for SK01.03 to SK01.06: one hop built in the lesson's order.

Keys first (circled), then extremes, then passing positions, then straight ahead runs
that add one part at a time: body, arm, head, tail.
"""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, ease, hopper, mix, shade

END = 25


def pose(x, lift, squash, lean, arm, feet=(0, 0), nod=0):
    return {"x": x, "lift": lift, "squash": squash, "lean": lean, "arm": arm, "nod": nod, "feet": feet}


# frame number: pose. x runs from 0 to 1 across the row.
KEYS = {1: pose(0.00, 0, 1.00, 0, 80), 13: pose(0.50, 70, 1.10, 8, 5, (0, 74)), 25: pose(1.00, 0, 1.00, 0, 80)}
EXTREMES = {7: pose(0.17, 10, 1.20, 20, 130, (-34, 0)), 19: pose(0.84, 6, 1.12, -10, 5, (34, 0))}
PASSING = {4: pose(0.04, -18, 0.70, 24, 150), 10: pose(0.32, 46, 1.16, 18, 25, (-24, 34)),
           16: pose(0.69, 50, 1.04, -4, 5, (30, 42)), 22: pose(0.93, -20, 0.68, 14, 55)}
LAYERS = [KEYS, {**KEYS, **EXTREMES}, {**KEYS, **EXTREMES, **PASSING}]


def at(frame, poses):
    """The pose at any frame, eased between the drawings that surround it."""
    marks = sorted(poses)
    a = max(m for m in marks if m <= frame)
    b = min(m for m in marks if m >= frame)
    if a == b:
        return dict(poses[a])
    t = ease((frame - a) / (b - a))
    p, q = poses[a], poses[b]
    out = {k: mix(p[k], q[k], t) for k in p if k != "feet"}
    out["feet"] = (mix(p["feet"][0], q["feet"][0], t), mix(p["feet"][1], q["feet"][1], t))
    return out


def straight_ahead():
    """Run through the frames in order. Each pass adds one thing that reacts to the pass before."""
    full = LAYERS[2]
    body = [at(f, full) for f in range(1, END + 1)]
    arm, head = body[0]["arm"], 0.0
    out = []
    for i, p in enumerate(body):
        p = dict(p)
        arm = mix(arm, p["arm"], 0.65)  # secondary: the arm follows the body a little late
        p["arm"] = arm
        rise = p["lift"] - body[max(0, i - 1)]["lift"]
        head = mix(head, max(-18, min(18, rise * 0.7)), 0.5)  # tertiary: the head is left behind
        p["nod"] = -head
        out.append(p)
    return out


def main():
    sheet = Sheet("One hop, built in passes", "25 frames at 24 per second. Circled numbers are keys. Red = the drawings added on that row.", 1920, 1920)
    rows = [("1  KEYS: the drawings the story cannot do without", LAYERS[0], KEYS),
            ("2  ADD EXTREMES: where the feet leave and meet the ground", LAYERS[1], EXTREMES),
            ("3  ADD PASSING POSITIONS: the drawings halfway between", LAYERS[2], PASSING)]
    x0, span = 150, 1580
    for r, (label, poses, new) in enumerate(rows):
        ground = 520 + r * 370
        sheet.text((48, ground - 314), label, 26, bold=True)
        sheet.line([(60, ground), (1860, ground)], SOFT, 2)
        for f in sorted(poses):
            p = at(f, poses)
            p["x"] = x0 + p["x"] * span
            hopper(sheet, p, ground, RED if f in new and r else INK)
            sheet.number(p["x"], ground + 30, f, f in KEYS)

    ground = 1740
    sheet.text((48, ground - 355), "4  STRAIGHT AHEAD RUNS: body, then arm, then head, then the tail (drawn on twos)", 26, bold=True)
    sheet.line([(60, ground), (1860, ground)], SOFT, 2)
    frames = straight_ahead()
    tip, vel = None, (0.0, 0.0)
    for i, p in enumerate(frames):
        p = dict(p)
        p["x"] = x0 + p["x"] * span
        # fourth pass: a loose tail, solved one frame at a time like a spring
        root = (p["x"] - 30, ground - (62 * p["squash"] + p["lift"]) - 24)
        rest = (root[0] - 38, root[1] + 12)
        tip = tip or rest
        vel = tuple((v + (rest[j] - tip[j]) * 0.30) * 0.66 for j, v in enumerate(vel))
        tip = (tip[0] + vel[0], min(ground - 8, tip[1] + vel[1]))
        if i % 2 == 0:
            f = i + 1
            colour = INK if f in KEYS else shade(BLUE, 0.15)
            mid = ((root[0] + tip[0]) / 2, (root[1] + tip[1]) / 2 + 14)
            hopper(sheet, p, ground, colour, width=4 if f in KEYS else 2, fill=None, tail=[root, mid, tip])
            sheet.number(p["x"], ground + 30 + (26 if i % 4 == 2 else 0), f, f in KEYS)
    odd = list(range(1, END + 1, 2))
    sheet.chart(150, 1840, 1580, [at(f, LAYERS[2])["x"] for f in odd], (1, 13, 25), "", odd)
    sheet.text((48, 1828), "path", 20, SOFT)
    sheet.save("01.method.in.passes.jpg")

    # checks
    assert all(at(f, LAYERS[2])["x"] <= at(f + 1, LAYERS[2])["x"] for f in range(1, END)), "the hop must never travel backwards"
    assert at(1, LAYERS[2])["feet"] == (0, 0) and at(END, LAYERS[2])["feet"] == (0, 0), "start and end on the ground"
    print("checks passed: travels forward only, starts and ends on the ground")


if __name__ == "__main__":
    main()
