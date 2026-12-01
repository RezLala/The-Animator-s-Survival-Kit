"""Practice for SK02 arcs: in-betweens that cut across, and in-betweens that stay on the curve."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, mix, shade, toward

KEYS = (90, 0, -90, -180, -270)  # drawings 1, 5, 9, 13 and back to 1, as angles
R = 150


def path(bulge):
    """17 places round the loop. bulge 0 joins the keys with straight lines, 1 follows the circle."""
    out = []
    for a, b in zip(KEYS, KEYS[1:]):
        for i in range(4):
            t = i / 4
            p, q = toward(0, 0, a, R), toward(0, 0, b, R)
            straight = (mix(p[0], q[0], t), mix(p[1], q[1], t))
            curved = toward(0, 0, mix(a, b, t), R)
            out.append((mix(straight[0], curved[0], bulge), mix(straight[1], curved[1], bulge)))
    return out


def arm(t):
    """Shoulder, elbow, wrist and finger tip of a lifting arm, t from 0 (low) to 1 (high)."""
    shoulder = (0.0, 0.0)
    upper = mix(-80, 55, t)
    fore = upper + mix(25, 45, t)
    elbow = toward(*shoulder, upper, 170)
    wrist = toward(*elbow, fore, 150)
    tip = toward(*wrist, fore + mix(-35, 30, t), 78)
    return shoulder, elbow, wrist, tip


def main():
    sheet = Sheet("Arcs", "The four black drawings are fixed. Only the drawings between them change.")
    for k, (name, bulge) in enumerate([("Joined straight", 0.0), ("Neither one nor the other", 0.5), ("On the arc", 1.0)]):
        x, y = 240 + k * 390, 400
        sheet.text((x, 140), name, 26, bold=True, anchor="ma")
        pts = [(x + px, y + py) for px, py in path(bulge)]
        sheet.line(pts + [pts[0]], shade(INK, 0.75), 1)
        for i, (px, py) in enumerate(pts):
            key = i % 4 == 0
            sheet.oval(px, py, 11 if key else 8, 11 if key else 8, INK if key else RED, 2, INK if key else None)
            if key:
                dx, dy = (px - x) * 0.18, (py - y) * 0.18
                sheet.text((px + dx, py + dy), str(i + 1), 22, INK, True, "mm")

    sheet.text((1530, 140), "A lifting arm makes three arcs", 26, bold=True, anchor="ma")
    x, y = 1380, 580
    poses = [arm(i / 8) for i in range(9)]
    for i, joints in enumerate(poses):
        strong = i in (0, 8)
        sheet.line([(x + px, y + py) for px, py in joints], INK if strong else shade(INK, 0.75), 6 if strong else 2)
    for joint, colour in ((1, BLUE), (2, RED), (3, INK)):
        trail = [(x + px, y + py) for px, py in (arm(i / 60)[joint] for i in range(61))]
        sheet.line(trail, colour, 2)
        for p in poses:
            sheet.oval(x + p[joint][0], y + p[joint][1], 7, 7, colour, 1, colour)
    for k, (label, colour) in enumerate((("elbow", BLUE), ("wrist", RED), ("finger tip", INK))):
        sheet.text((1120, 920 + k * 34), label, 24, colour, True)
    sheet.text((100, 690), "Straight joins pull every middle drawing in toward the centre.", 26, SOFT)
    sheet.save("05.arcs.jpg")

    # checks
    radius = lambda pts: [math.hypot(*p) for p in pts]
    assert all(abs(r - R) < 1e-9 for r in radius(path(1.0))), "the arc keeps its distance from the centre"
    assert abs(min(radius(path(0.0))) - R * math.cos(math.pi / 4)) < 1e-9, "straight joins sag by about 29 percent"
    assert min(radius(path(0.0))) < min(radius(path(0.5))) < R, "the half measure is still short"
    for i in range(0, 16, 4):
        assert math.dist(path(0.0)[i], path(1.0)[i]) < 1e-9, "every version shares the keys"
    lengths = [[math.dist(a, b) for a, b in zip(j, j[1:])] for j in poses]
    assert all(abs(v - w) < 1e-9 for row in lengths for v, w in zip(row, lengths[0])), "bones keep their length"
    print("checks passed: straight middle at", round(min(radius(path(0.0))), 1), "of", R)


if __name__ == "__main__":
    main()
