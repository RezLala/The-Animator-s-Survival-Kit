"""Practice for SK02.19 to SK02.23: the eyes lead, a seven drawing blink, pupil with the lid, out of phase blinks."""
from kit import BLUE, INK, RED, SOFT, Sheet, eye, shade

# The seven drawings: two small steps and one big one going down, the same coming up.
# 0 is open, 1 is shut.
DOWN = [0.0, 0.25, 0.5, 1.0]
BLINK = DOWN + [0.75, 0.5, 0.0]


def pupil_for(lid):
    """The lid pushes the pupil down as it comes."""
    return (0.0, 0.9 * lid)


def exposure(hold):
    """Which drawing is on each frame when every drawing is held for 'hold' frames."""
    return [i + 1 for i in range(len(BLINK)) for _ in range(hold)]


def lid_on(frame, start, length=14):
    """Lid on a frame for a blink on twos that starts at 'start' and repeats every 'length' + 10 frames."""
    t = (frame - start) % (length + 10)
    return BLINK[t // 2] if t < length else 0.0


def pair(sheet, x, y, r, left, right):
    eye(sheet, x - r * 1.15, y, r, left, pupil_for(left))
    eye(sheet, x + r * 1.15, y, r, right, pupil_for(right))


def main():
    sheet = Sheet("Eyes and blinks", "Frames at 24 per second.", 1920, 1620)

    sheet.text((60, 140), "BLINK: seven drawings, the pupil goes down with the lid", 28, bold=True)
    for i, lid in enumerate(BLINK):
        x = 170 + i * 262
        eye(sheet, x, 275, 72, lid, pupil_for(lid), width=4)
        sheet.text((x, 365), str(i + 1), 22, RED if i == 3 else INK, True, "ma")
    sheet.chart(90, 460, 760, DOWN, "going down: lid position of drawings 1 to 4")
    sheet.chart(1040, 460, 760, [1 - v for v in BLINK[3:]], "coming up: drawings 4 to 7", [4, 5, 6, 7])
    for row, (name, hold) in enumerate((("on twos", 2), ("on ones", 1))):
        y = 540 + row * 54
        sheet.text((60, y + 4), name, 20)
        for f, n in enumerate(exposure(hold)):
            x = 200 + f * 82
            sheet.shape([(x, y), (x + 74, y), (x + 74, y + 34), (x, y + 34)], INK, 2, BLUE if n == 4 else None)
            sheet.text((x + 37, y + 6), str(n), 18, anchor="ma")
        sheet.text((200 + len(exposure(hold)) * 82 + 16, y + 6), f"{len(exposure(hold))} frames", 18, SOFT)

    sheet.text((60, 690), "LOOKING ACROSS: the pupil narrows toward the side, which shows the ball is round", 28, bold=True)
    for i, across in enumerate((-1.0, -0.66, -0.33, 0.0, 0.33, 0.66, 1.0)):
        eye(sheet, 170 + i * 262, 820, 72, 0.0, (across, 0.0), width=4)

    for row, (name, offset) in enumerate((("IN PHASE: both lids together", 0), ("OUT OF PHASE: reads as drunk or slow", 7))):
        top = 950 + row * 330
        sheet.text((60, top), name, 28, bold=True)
        for k, f in enumerate(range(1, 24, 2)):
            x = 130 + (k % 12) * 152
            pair(sheet, x, top + 110, 30, lid_on(f, 5), lid_on(f, 5 + offset))
            sheet.text((x, top + 160), f"frame {f}", 16, SOFT, anchor="ma")
        for side, start, colour in (("left", 5, BLUE), ("right", 5 + offset, RED)):
            y = top + 210 + (0 if side == "left" else 30)
            sheet.text((60, y), f"{side} lid shut", 16)
            for f in range(1, 25):
                x = 220 + (f - 1) * 66
                sheet.shape([(x, y), (x + 58, y), (x + 58, y + 20), (x, y + 20)], shade(SOFT, 0.3), 1,
                            shade(colour, 1 - lid_on(f, start)) if lid_on(f, start) else None)
    sheet.save("04.eyes.and.blinks.jpg")

    # checks
    assert len(BLINK) == 7 and BLINK[3] == 1.0 and BLINK[0] == BLINK[-1] == 0.0, "drawing 4 is the shut one"
    assert all(a < b for a, b in zip(BLINK[:4], BLINK[1:4])) and all(a > b for a, b in zip(BLINK[3:], BLINK[4:]))
    steps = [b - a for a, b in zip(DOWN, DOWN[1:])]
    assert steps[-1] > max(steps[:-1]), "the last step down is the big one"
    assert all(pupil_for(a)[1] < pupil_for(b)[1] for a, b in zip(DOWN, DOWN[1:])), "the pupil must go down too"
    assert len(exposure(2)) == 14 and len(exposure(1)) == 7
    apart = sum(lid_on(f, 5) != lid_on(f, 12) for f in range(1, 25))
    assert apart > 10, "the out of phase pair should differ on many frames"
    print(f"checks passed: 7 drawings, 14 frames on twos and 7 on ones, lids differ on {apart} frames out of phase")


if __name__ == "__main__":
    main()
