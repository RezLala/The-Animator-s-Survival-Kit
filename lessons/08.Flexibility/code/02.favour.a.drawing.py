"""Practice for SK08 the middle of a head move: which drawing the breakdown leans towards."""
import math

from kit import BLUE, FILL, INK, RED, SOFT, Sheet, mix, shade


def pose(x, y, tilt, hat_x=None, hat_y=None):
    """x, y: middle of the head. tilt: degrees, positive tips the beak down. hat_x, hat_y: where the
    hat is; left out, it rides on top of the head."""
    a = math.radians(tilt)
    top = (x + 76 * math.sin(-a), y - 76 * math.cos(a))
    return dict(x=x, y=y, tilt=tilt, hat_x=top[0] if hat_x is None else hat_x,
                hat_y=top[1] if hat_y is None else hat_y)


A = pose(190, -20, 0)
B = pose(-60, 30, 34)


def halfway(t=0.5):
    return pose(mix(A["x"], B["x"], t), mix(A["y"], B["y"], t), mix(A["tilt"], B["tilt"], t))


def hat_apart():
    """The hat goes to its plain halfway place, the head tips right past the last drawing."""
    return pose(mix(A["x"], B["x"], 0.5), 34, 48,
                hat_x=mix(A["hat_x"], B["hat_x"], 0.5), hat_y=mix(A["hat_y"], B["hat_y"], 0.5))


mid = halfway()
PANELS = (
    ("Put it in the middle", "position and tilt both halfway", mid),
    ("Favour the first", "halfway along, still carried like drawing A", pose(mid["x"], mid["y"], A["tilt"])),
    ("Favour the last", "halfway along, already carried like drawing B", pose(mid["x"], mid["y"], B["tilt"])),
    ("Split the parts", "hat halfway, head tipped further than either", hat_apart()),
)


def turn(point, centre, degrees):
    """Turn a point round a centre. Positive takes a left facing beak downwards."""
    a = math.radians(-degrees)
    dx, dy = point[0] - centre[0], point[1] - centre[1]
    return (centre[0] + dx * math.cos(a) - dy * math.sin(a), centre[1] + dx * math.sin(a) + dy * math.cos(a))


def bird(sheet, ox, oy, p, colour=INK, width=4):
    c = (ox + p["x"], oy + p["y"])

    def place(dx, dy):
        return turn((c[0] + dx, c[1] + dy), c, p["tilt"])

    beak = [place(-55, -18), place(-165, 6), place(-52, 28)]
    sheet.line(beak, colour, width)
    head = [(c[0] + 62 * math.cos(math.tau * i / 60), c[1] + 62 * math.sin(math.tau * i / 60)) for i in range(61)]
    sheet.line(head, colour, width)
    sheet.oval(*place(-24, -14), 6, 6, colour, 1, colour)
    h = (ox + p["hat_x"], oy + p["hat_y"])
    brim = [turn((h[0] + dx, h[1] + dy), h, p["tilt"]) for dx, dy in ((-52, 12), (52, 12))]
    crown = [turn((h[0] + dx, h[1] + dy), h, p["tilt"]) for dx, dy in ((-28, 12), (-20, -34), (24, -34), (30, 12))]
    sheet.line(brim, colour, width)
    sheet.line(crown, colour, width)


def main():
    sheet = Sheet("Favour a drawing", "The same two drawings, A (black, right) and B (black, left). The red breakdown "
                  "decides how the move feels.", 1920, 1150)
    for i, (name, note, x) in enumerate(PANELS):
        ox = 320 + (i % 2) * 930
        oy = 400 + (i // 2) * 470
        sheet.text((ox - 270, oy - 235), name, 30, BLUE, True)
        sheet.text((ox - 270, oy - 192), note, 20, SOFT)
        bird(sheet, ox + 170, oy, B)
        bird(sheet, ox + 170, oy, A)
        bird(sheet, ox + 170, oy, x, RED)
        sheet.text((ox + 170 + A["x"], oy + 115), "A", 22, INK, True, "ma")
        sheet.text((ox + 170 + B["x"], oy + 160), "B", 22, INK, True, "ma")
        sheet.text((ox + 170 + x["x"], oy + 135), "X", 22, RED, True, "ma")
    sheet.save("02.favour.a.drawing.jpg")

    # checks
    plain, first, last, split = (p[2] for p in PANELS)
    assert plain["tilt"] == (A["tilt"] + B["tilt"]) / 2 and plain["x"] == (A["x"] + B["x"]) / 2
    assert first["tilt"] == A["tilt"] and first["x"] == plain["x"], "A's carriage, halfway place"
    assert last["tilt"] == B["tilt"] and last["x"] == plain["x"], "B's carriage, halfway place"
    assert split["hat_x"] == (A["hat_x"] + B["hat_x"]) / 2, "the hat is halfway"
    assert split["tilt"] > max(A["tilt"], B["tilt"]), "the head goes further than either key"
    rides = pose(split["x"], split["y"], split["tilt"])
    assert math.dist((rides["hat_x"], rides["hat_y"]), (split["hat_x"], split["hat_y"])) > 20, "hat left the head's path"
    print("checks passed: tilts", [round(p[2]["tilt"]) for p in PANELS])


if __name__ == "__main__":
    main()
