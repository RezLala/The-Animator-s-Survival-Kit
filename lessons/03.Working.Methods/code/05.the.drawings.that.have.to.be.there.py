"""Practice for SK03 contact drawings: a palm meets a crate, then pushes it."""
from kit import BLUE, INK, RED, SOFT, Sheet, mix, shade

START_HAND, START_FACE = 40.0, 150.0  # the hand and the near face of the crate
PUSHED = 250.0  # where both end
TOUCH, END = 9, 17
FRAMES = list(range(1, END + 1, 2))


def with_contact(frame):
    """Three placed drawings: ready, first touch, end of the push. Returns (hand, crate face)."""
    if frame <= TOUCH:
        t = (frame - 1) / (TOUCH - 1)
        return mix(START_HAND, START_FACE, t), START_FACE
    t = (frame - TOUCH) / (END - TOUCH)
    at = mix(START_FACE, PUSHED, t * t)  # the push gathers speed
    return at, at


def without_contact(frame):
    """Only the two ends are placed, and everything is halved between them."""
    t = (frame - 1) / (END - 1)
    return mix(START_HAND, PUSHED, t), mix(START_FACE, PUSHED, t)


def drawing(sheet, x, y, frame, hand, face, colour):
    sheet.line([(x, y), (x + 195, y)], SOFT, 2)
    sheet.line([(x + START_FACE * 0.55, y + 8), (x + START_FACE * 0.55, y + 22)], RED, 2)
    left = x + face * 0.55
    sheet.shape([(left, y), (left + 52, y), (left + 52, y - 92), (left, y - 92)], colour, 3)
    hx, hy = x + hand * 0.55, y - 58
    sheet.line([(x - 6, hy - 40), (hx - 34, hy + 14), (hx - 8, hy + 2)], colour, 5)
    sheet.shape([(hx - 10, hy - 18), (hx, hy - 20), (hx, hy + 16), (hx - 10, hy + 12)], colour, 3)
    sheet.text((x + 80, y + 34), str(frame), 20, colour, anchor="ma")


def main():
    sheet = Sheet("The drawings that have to be there", "The first touch is drawn before anything else "
                  "between the two ends. The red tick marks where the crate began.")
    rows = [("1  Ends only, halved: the crate creeps away before the hand arrives", without_contact, 470, None),
            ("2  Contact placed first: nothing moves until the palm touches, then it pushes", with_contact, 860,
             TOUCH)]
    for name, move, y, key in rows:
        sheet.text((60, y - 215), name, 26, bold=True)
        for i, f in enumerate(FRAMES):
            colour = INK if f in (1, END) else (RED if f == key else shade(BLUE, 0.1))
            drawing(sheet, 70 + i * 205, y, f, *move(f), colour)
    sheet.save("05.the.drawings.that.have.to.be.there.jpg")

    # checks
    for f in range(1, END + 1):
        hand, face = with_contact(f)
        assert hand <= face + 1e-9, "the hand never passes into the crate"
        if f <= TOUCH:
            assert face == START_FACE, "nothing moves before the touch"
    assert with_contact(TOUCH) == (START_FACE, START_FACE), "one drawing is the exact touch"
    early = [f for f in range(1, END) if without_contact(f)[1] > START_FACE and
             without_contact(f)[0] < without_contact(f)[1] - 1]
    assert early, "halving alone moves the crate before the touch"
    assert without_contact(END) == with_contact(END) == (PUSHED, PUSHED)
    print("checks passed: halved ends move the crate early on frames", early[0], "to", early[-1])


if __name__ == "__main__":
    main()
