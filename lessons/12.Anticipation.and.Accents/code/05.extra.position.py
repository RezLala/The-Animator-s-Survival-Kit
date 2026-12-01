"""Practice for SK12.36 to SK12.40: one more drawing that is not on the straight road."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, head, mix, pointing_arm, shade

FOLDED, STRAIGHT = (-42.0, 44.0), (0.0, 0.0)  # upper arm and forearm angles, in degrees
ALONG = (0.0, 0.07, 0.17, 0.42, None, 1.0)    # drawings 1 to 6; drawing 5 is the extra position
BACKWARD = (13.0, -11.0)                      # the elbow bent the other way


def arm(extra):
    """Six drawings, one a frame. With extra, drawing 5 bends the elbow the opposite way."""
    drawings = []
    for t in ALONG:
        if t is None:
            drawings.append(BACKWARD if extra else tuple(mix(a, b, 0.82) for a, b in zip(FOLDED, STRAIGHT)))
        else:
            drawings.append(tuple(mix(a, b, t) for a, b in zip(FOLDED, STRAIGHT)))
    return drawings


def bend(drawing):
    """Above 0 the elbow hangs below the line from shoulder to wrist; below 0 it sticks up."""
    return drawing[1] - drawing[0]


# a take, our own: name, lean (x), height, squash, mouth
TAKE = (("sees it", 0, 0, 1.0, 0.1), ("goes down", 20, -60, 0.68, 0.0), ("yells", 60, 80, 1.5, 1.0),
        ("settles", 55, 0, 0.95, 0.15))
EXTRA = ("the extra position", -50, 70, 0.8, 0.0)  # swung back and up before settling


def take(extra):
    return TAKE[:3] + (EXTRA,) + TAKE[3:] if extra else TAKE


def off_road(a, b, p):
    """How far the point p is from the straight road between a and b."""
    ax, ay, bx, by, px, py = *a, *b, *p
    return abs((bx - ax) * (ay - py) - (ax - px) * (by - ay)) / math.hypot(bx - ax, by - ay)


def arm_row(sheet, y, drawings, label, extra):
    sheet.text((60, y - 170), label, 25, bold=True)
    for i, d in enumerate(drawings):
        x = 90 + i * 300
        colour = RED if extra and i == 4 else INK
        sheet.line([(x, y), (x + 232, y)], shade(SOFT, 0.55), 1)
        pointing_arm(sheet, x, y, 92, 92, d[0], d[1], colour, 6)
        sheet.text((x + 110, y + 130), str(i + 1), 22, colour, anchor="ma")


def take_row(sheet, y, poses, label):
    sheet.text((60, y - 230), label, 25, bold=True)
    path = []
    for i, (name, lean, height, squash, mouth) in enumerate(poses):
        x = 180 + i * 360
        colour = RED if name == EXTRA[0] else INK
        sheet.line([(x - 90, y + 80), (x + 90, y + 80)], shade(SOFT, 0.5), 2)
        sheet.line([(x, y + 80), (x + lean, y - height + 30)], colour, 5)
        head(sheet, x + lean, y - height, 52, squash, look=height / 160, mouth=mouth, colour=colour)
        sheet.text((x, y + 100), f"{i + 1}. {name}", 21, colour, anchor="ma")
        path.append((lean, height))
    return path


def road(sheet, x, y, poses):
    """The head's path through the poses, drawn from one starting spot."""
    pts = [(x + lean * 1.8, y - height * 1.2) for _, lean, height, _, _ in poses]
    sheet.line(pts, BLUE if len(poses) == len(TAKE) else RED, 4)
    for i, (px, py) in enumerate(pts):
        sheet.oval(px, py, 8, 8, INK, 2)
        sheet.text((px + 14, py), str(i + 1), 20, anchor="lm")


def main():
    sheet = Sheet("Hunt for the extra position", "Our own arm and head.", 1920, 2100)
    arm_row(sheet, 330, arm(False), "STRAIGHT THERE: six drawings", False)
    arm_row(sheet, 680, arm(True), "SNAP: drawing 5 bends the elbow the opposite way for one frame", True)
    take_row(sheet, 1160, take(False), "A TAKE IN FOUR POSITIONS")
    take_row(sheet, 1560, take(True), "WITH ONE MORE, UP AT THE BACK, BEFORE IT SETTLES")
    sheet.text((60, 1710), "The road the head takes", 26, bold=True)
    road(sheet, 300, 1960, take(False))
    road(sheet, 1160, 1960, take(True))
    sheet.save("05.extra.position.jpg")

    # checks
    plain, snap = arm(False), arm(True)
    assert len(plain) == len(snap) == 6
    assert [d for i, d in enumerate(plain) if i != 4] == [d for i, d in enumerate(snap) if i != 4], "one drawing only"
    assert snap[0] == FOLDED and snap[-1] == STRAIGHT
    assert all(bend(d) > 0 for d in snap[:4]) and bend(snap[4]) < 0 and bend(snap[5]) == 0, "opposite for one frame"
    assert all(bend(d) >= 0 for d in plain)
    with_extra = take(True)
    assert len(with_extra) == len(TAKE) + 1 and with_extra[:3] == TAKE[:3] and with_extra[-1] == TAKE[-1]
    away = off_road((TAKE[2][1], TAKE[2][2]), (TAKE[3][1], TAKE[3][2]), (EXTRA[1], EXTRA[2]))
    assert away > 60, "the extra position is well off the straight road between its neighbours"
    print("checks passed: elbow bend by drawing", [round(bend(d)) for d in snap], "extra is", round(away), "off")


if __name__ == "__main__":
    main()
