"""Practice for SK04 the contact drawing, the harder hit and the early contact."""
from kit import BLUE, INK, RED, SOFT, Sheet, shade

R = 46
FLOOR = 520
# a bounce, drawing by drawing: (x, y of the middle, width, height) with width and height in ball radii
FALL = [(150, 190, 0.96, 1.04), (230, 265, 0.88, 1.14), (300, 355, 0.80, 1.28)]
TOUCH = (352, FLOOR - R * 1.34, 0.76, 1.34)  # still long, already touching
SQUASH = (400, FLOOR - R * 0.62, 1.42, 0.62)
LEAVE = (448, FLOOR - R * 1.30, 0.78, 1.30)  # long again, still touching
RISE = [(500, 355, 0.80, 1.28), (570, 270, 0.90, 1.12), (650, 200, 0.97, 1.03)]
WALL = 1800  # the cliff in the strong hit
LONG = 90  # length of the flying figure
FLIGHT = [WALL - LONG / 2 - 300 * (5 - i) for i in range(6)]  # middles of drawings 1 to 6; the sixth meets the wall


def bounce(soft):
    middle = [TOUCH, SQUASH, LEAVE] if soft else [SQUASH]
    return FALL + middle + RISE


def touches(drawing):
    return abs(drawing[1] + drawing[3] * R - FLOOR) < 1e-6


def shape_jump(drawings):
    """The biggest change in height from one drawing to the next."""
    return max(abs(b[3] - a[3]) for a, b in zip(drawings, drawings[1:]))


def flight(kind):
    """(left end, right end) of each drawing before the splat."""
    ends = [(x - LONG / 2, x + LONG / 2) for x in FLIGHT]
    if kind == "normal":
        return ends
    if kind == "stronger":
        return ends[:5]
    return ends[:4] + [(WALL - 2 * LONG, WALL)]  # a new fifth drawing, twice as long, on the wall


def last_gap(drawings):
    """The jump from the last flying drawing to the wall, nose to wall."""
    return WALL - drawings[-1][1]


def flyer(sheet, left, right, y, colour):
    sheet.shape([(left, y), (right - 26, y - 11), (right - 14, y), (right - 26, y + 11)], colour, 3, None)
    sheet.oval(right - 9, y - 4, 9, 9, colour, 3, None)


def main():
    sheet = Sheet("Contact and change of shape", "An extra drawing that touches gives more change of shape and a softer hit. "
                  "Take drawings away and the hit gets harder.", 1920, 1080)
    for col, (name, soft) in enumerate([("soft hit: touch, squash, leave", True), ("harder: squash only", False)]):
        shift = col * 920 + 40
        sheet.text((shift + 400, 130), name, 24, INK, True, "ma")
        sheet.line([(shift + 80, FLOOR), (shift + 760, FLOOR)], SOFT, 2)
        for d in bounce(soft):
            colour = RED if d in (TOUCH, LEAVE) else INK if d == SQUASH else BLUE
            sheet.oval(shift + d[0], d[1], d[2] * R, d[3] * R, colour, 3, None)

    rows = [("normal: six drawings, then the splat", "normal"), ("stronger: throw away drawing 6", "stronger"),
            ("stronger still: a new drawing 5, twice as long, touching the wall", "stronger still")]
    for row, (name, kind) in enumerate(rows):
        y = 660 + row * 150
        sheet.text((60, y - 66), name, 22, INK, True)
        sheet.line([(WALL + 3, y - 50), (WALL + 3, y + 50)], INK, 6)
        for n, (left, right) in enumerate(flight(kind)):
            colour = RED if right == WALL else INK
            flyer(sheet, left, right, y, colour)
            sheet.text(((left + right) / 2, y + 22), str(n + 1), 18, SOFT, anchor="ma")
    sheet.save("06.contact.and.change.of.shape.jpg")

    # checks
    soft, hard = bounce(True), bounce(False)
    assert [touches(d) for d in soft].count(True) == 3 and [touches(d) for d in hard].count(True) == 1
    assert shape_jump(soft) > shape_jump(hard), "the extra contacts give a bigger change of shape"
    assert len(soft) - len(hard) == 2
    assert hard[hard.index(SQUASH) - 1][1] < soft[soft.index(SQUASH) - 1][1], "the harder hit arrives from further off"
    normal, stronger, still = (flight(k) for _, k in rows)
    assert len(normal) == 6 and len(stronger) == 5 and len(still) == 5
    assert normal[-1][1] == WALL and last_gap(stronger) > 0 and still[-1][1] == WALL
    assert still[-1][1] - still[-1][0] == 2 * LONG, "twice the length"
    steps = [b[0] - a[0] for a, b in zip(normal, normal[1:])]
    assert steps == [300] * 5, "even steps in the normal flight"
    assert len(stronger) >= 5, "at least five positions to cross the screen"
    print("checks passed: wall gaps", last_gap(normal), round(last_gap(stronger)), last_gap(still))


if __name__ == "__main__":
    main()
