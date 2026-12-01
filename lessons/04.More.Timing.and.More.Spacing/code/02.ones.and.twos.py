"""Practice for SK04 a walker over a panning background: mixing exposures makes the planted foot jitter."""
from kit import BLUE, INK, RED, SOFT, Sheet, graph

SPEED = 14  # pixels the ground travels in one frame
FRAMES = 12  # one step: the same foot stays on the ground
CASES = [("background on ones, walker on twos", 1, 2, RED, "jitters"),
         ("both on twos", 2, 2, BLUE, "holds together, in bigger jumps"),
         ("both on ones", 1, 1, INK, "holds together, smoothly")]


def drawn(frame, every):
    """The frame whose drawing is on screen."""
    return frame - frame % every


def ground(frame, every):
    return -SPEED * drawn(frame, every)


def foot(frame, every):
    """The planted foot is drawn to travel with the ground under it."""
    return -SPEED * drawn(frame, every)


def slip(back, walker):
    """How far the foot is from the spot it stands on, frame by frame."""
    return [foot(f, walker) - ground(f, back) for f in range(FRAMES)]


def jumps(every):
    xs = [ground(f, every) for f in range(FRAMES)]
    return [abs(b - a) for a, b in zip(xs, xs[1:])]


def main():
    sheet = Sheet("Ones and twos over a pan", "The foot should stay on one spot of the floor. The graphs show how far "
                  "it strays from that spot in each of 12 frames.", 1920, 1080)
    for row, (name, back, walker, colour, verdict) in enumerate(CASES):
        y = 230 + row * 290
        sheet.text((60, y - 108), name + ": " + verdict, 26, colour, True)
        for f in range(6):  # six frames in a row: a floor mark (post) and the foot
            x0 = 70 + f * 200
            floor = y + 90
            sheet.line([(x0, floor), (x0 + 180, floor)], SOFT, 2)
            mark = x0 + 140 + ground(f, back)
            boot = x0 + 140 + foot(f, walker)
            sheet.line([(mark, floor - 6), (mark, floor + 26)], INK, 4)
            hip = (x0 + 100, y - 20)
            sheet.line([hip, (boot, floor - 4)], colour, 6)
            sheet.line([(boot, floor - 4), (boot + 28, floor - 4)], colour, 8)
            sheet.oval(hip[0], hip[1] - 14, 16, 16, colour, 4)
            sheet.text((x0 + 90, floor + 36), f"frame {f + 1}", 16, SOFT, anchor="ma")
        sheet.text((1330, y - 30), "stray from the floor mark", 18, SOFT)
        graph(sheet, 1330, y + 10, 520, 90, slip(back, walker), -SPEED * 1.5, SPEED * 1.5, colour,
              numbers=range(1, FRAMES + 1))
    sheet.save("02.ones.and.twos.jpg")

    # checks
    mixed, twos, ones = (slip(b, w) for _, b, w, _, _ in CASES)
    assert max(map(abs, mixed)) == SPEED and mixed[0::2] == [0] * 6, "off the mark on every other frame"
    assert twos == [0] * FRAMES and ones == [0] * FRAMES, "matched exposures never slip"
    assert max(jumps(2)) == 2 * max(jumps(1)), "on twos each jump is twice as far"
    print("checks passed: mixed slip", mixed[:4], "matched slip 0")


if __name__ == "__main__":
    main()
