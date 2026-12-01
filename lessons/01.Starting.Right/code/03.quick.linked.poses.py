"""Practice for SK01 life study: short related poses, each drawn with the one before showing through.

The lesson uses a live model and thin paper. Here a jointed figure stands in, so the exercise can be tested.
"""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, mix, shade, toward

HOLD = 8  # film frames each drawing is held when flipped: three drawings a second

# keys of one flowing move: lean of the back, hip shift, near arm, far arm, head tip (degrees and units)
KEYS = [
    (0, 0, (-100, -92), (-80, -88), 0),
    (-16, 20, (150, 110), (-60, -30), -14),
    (10, -18, (60, 80), (-150, -120), 14),
    (-4, 4, (-70, -20), (-110, -160), -6),
]
FOOT_L, FOOT_R = (-46.0, 0.0), (46.0, 0.0)


def blend(a, b, t):
    if isinstance(a, tuple):
        return tuple(blend(x, y, t) for x, y in zip(a, b))
    return mix(a, b, t)


def poses():
    """Nine drawings: each key, two steps on the way to the next, and the last key."""
    out = []
    for a, b in zip(KEYS, KEYS[1:]):
        out += [blend(a, b, i / 3) if i else a for i in range(3)]
    return out + [KEYS[-1]][:9 - len(out)]


def knee(hip, foot, side):
    """The knee of two 100 unit bones between hip and foot, bent outwards."""
    d = min(math.dist(hip, foot), 199.999)
    mid = ((hip[0] + foot[0]) / 2, (hip[1] + foot[1]) / 2)
    out = math.sqrt(100 ** 2 - (d / 2) ** 2)
    dx, dy = (foot[0] - hip[0]) / d, (foot[1] - hip[1]) / d
    return (mid[0] + side * dy * out, mid[1] - side * dx * out)


def build(p):
    lean, shift, near, far, tip = p
    hip = (shift, -188.0)
    chest = toward(*hip, 90 + lean, 130)
    head = toward(*chest, 90 + lean + tip, 62)
    parts = {"hip": hip, "chest": chest, "head": head}
    for name, (a, b) in (("near", near), ("far", far)):
        elbow = toward(*chest, a, 80)
        parts[name] = (elbow, toward(*elbow, b, 76))
    parts["legs"] = [(knee(hip, FOOT_L, -1), FOOT_L), (knee(hip, FOOT_R, 1), FOOT_R)]
    return parts


def weight_x(parts):
    """Rough centre of weight, sideways: trunk heaviest, then head, legs and arms."""
    pieces = [((parts["hip"][0] + parts["chest"][0]) / 2, 0.50), (parts["head"][0], 0.08)]
    for k, foot in parts["legs"]:
        pieces.append(((parts["hip"][0] + k[0] + foot[0]) / 3, 0.16))
    for name in ("near", "far"):
        pieces.append(((parts["chest"][0] + parts[name][0][0] + parts[name][1][0]) / 3, 0.05))
    return sum(x * w for x, w in pieces) / sum(w for _, w in pieces)


def draw(sheet, x, y, parts, colour, width, back=None):
    at = lambda p: (x + p[0], y + p[1])
    back = back or colour
    sheet.line([at(parts["chest"]), at(parts["far"][0]), at(parts["far"][1])], back, width)
    for k, foot in parts["legs"]:
        sheet.line([at(parts["hip"]), at(k), at(foot)], colour, width)
    sheet.line([at(parts["hip"]), at(parts["chest"]), at(parts["head"])], colour, width + 2)
    sheet.oval(*at(parts["head"]), 27, 31, colour, width, None)
    sheet.line([at(parts["chest"]), at(parts["near"][0]), at(parts["near"][1])], colour, width)


def main():
    sheet = Sheet("Quick linked poses", "Draw the new pose over the last one. The line below each shows where the weight falls between the feet.")
    frames = poses()
    for i, p in enumerate(frames):
        col, row = i % 5, i // 5
        x, y = 230 + col * 370 + row * 185, 566 + row * 434
        if i:
            draw(sheet, x, y, build(frames[i - 1]), shade(BLUE, 0.7), 2)
        parts = build(p)
        draw(sheet, x, y, parts, INK, 3, shade(INK, 0.35))
        sheet.line([(x + FOOT_L[0], y + 14), (x + FOOT_R[0], y + 14)], SOFT, 3)
        wx = x + weight_x(parts)
        sheet.line([(wx, y + parts["hip"][1] + 30), (wx, y + 22)], RED, 2)
        sheet.text((x - 120, y - 400), str(i + 1), 28, bold=True)
    sheet.text((1650, 780), "faint blue: the drawing\nunder this one", 22, SOFT)
    sheet.text((1650, 870), f"flipped at {HOLD} frames\na drawing:\n{len(frames)} drawings run {len(frames) * HOLD / 24:.0f} seconds", 22, INK)
    sheet.save("03.quick.linked.poses.jpg")

    # checks
    assert len(frames) == 9 and frames[0] == KEYS[0] and frames[3] == KEYS[1] and frames[6] == KEYS[2], "keys in place"
    built = [build(p) for p in frames]
    for parts in built:
        assert FOOT_L[0] < weight_x(parts) < FOOT_R[0], "the weight stays between the feet"
        for k, foot in parts["legs"]:
            assert abs(math.dist(parts["hip"], k) - 100) < 0.01 and abs(math.dist(k, foot) - 100) < 0.01, "legs keep length"
    steps = [math.dist(a["head"], b["head"]) for a, b in zip(built, built[1:])]
    assert max(steps) < 62, "each drawing is close enough to the last to be read against it"
    assert len(frames) * HOLD == 72, "three seconds when flipped"
    print("checks passed: weight between feet in all", len(frames), "drawings; largest head step", round(max(steps)))


if __name__ == "__main__":
    main()
