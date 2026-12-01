"""Practice for SK14.07 to SK14.12 and SK14.15: the head accent arrives before the voice, the mouth stays on it."""
from kit import BLUE, INK, RED, SOFT, Sheet, blend, ease, face, mix, pose, shade

LAST = 48
VOWEL_ONES = 25                  # frame where the stressed vowel starts: our own line, our own count
VOWEL_TWOS = 24                  # the same line when the vowel falls between two drawings
EDIT_SLIDE = 2                   # frames the finished picture is moved earlier in the edit
LINE = ((3, "oh,"), (13, "there"), (VOWEL_ONES, "YOU"), (37, "are"))

REST = pose(lid=0.2)
DOWN = pose(lid=0.45, brow_l=-0.4, brow_r=-0.4)
UP = pose(lid=0.0, brow_l=0.8, brow_r=0.8)
SHOUT = pose(lid=0.0, brow_l=0.8, brow_r=0.8, open=1.0, smile=0.4)
SETTLE = pose(lid=0.2, smile=0.5, open=0.25)


def head_frame(vowel, step):
    """The latest drawing at least three frames before the vowel. step 1 is ones, 2 is twos."""
    if step == 1:
        return vowel - 4         # on ones we take the fuller four frames
    f = vowel - 3
    while (f - 1) % step:        # drawings on twos are numbered 1, 3, 5 and so on
        f -= 1
    return f


def between(keys, f):
    """Read a value from (frame, value) keys, easing from one key to the next."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if f <= b:
            return mix(va, vb, ease((f - a) / (b - a)))
    return keys[-1][1]


def height(top, f):
    """Head height: rest, a dip the opposite way, up to the accent at frame `top`, then a cushion."""
    return between(((1, 0), (top - 9, 0), (top - 4, -0.45), (top, 1.0), (top + 5, 0.72), (top + 9, 0.8), (LAST, 0.25)), f)


def mouth(vowel, f):
    """Mouth opening: nearly shut until the vowel, then it pops open there."""
    return between(((1, 0.0), (vowel - 1, 0.08), (vowel, 0.7), (vowel + 2, 1.0), (vowel + 9, 0.4), (LAST, 0.25)), f)


def main():
    sheet = Sheet("The head arrives first, the mouth waits for the voice",
                  "Our own line and character. Frames at 24 per second.", 1920, 1500)
    top = head_frame(VOWEL_ONES, 1)
    x0, step = 330, 32

    def at(f):
        return x0 + (f - 1) * step

    sheet.text((60, 150), "FRAME CHART on ones", 28, bold=True)
    for f in range(1, LAST + 1):
        sheet.line([(at(f), 218), (at(f), 232 if f % 2 else 226)], INK, 1)
        if f % 4 == 1:
            sheet.text((at(f), 194), str(f), 17, anchor="ma")
    sheet.text((60, 244), "voice", 22)
    for f, word in LINE:
        sheet.text((at(f), 244), word, 22, RED if f == VOWEL_ONES else INK, f == VOWEL_ONES)
    for column in (top, VOWEL_ONES):
        sheet.line([(at(column), 232), (at(column), 760)], shade(RED, 0.5), 2)

    curves = (("head, on the voice (level)", VOWEL_ONES, SOFT, 330), ("head, four frames early", top, BLUE, 480))
    for label, peak, colour, y in curves:
        sheet.text((60, y + 20), label, 20)
        sheet.line([(at(f), y + 50 - height(peak, f) * 60) for f in range(1, LAST + 1)], colour, 5)
        sheet.oval(at(peak), y + 50 - 60, 8, 8, colour, 2, colour)
    sheet.text((60, 640), "mouth, on the voice", 20)
    sheet.line([(at(f), 720 - mouth(VOWEL_ONES, f) * 70) for f in range(1, LAST + 1)], INK, 5)
    sheet.text((at(top) - 10, 764), f"head top: frame {top}", 19, RED, anchor="ra")
    sheet.text((at(VOWEL_ONES) + 10, 764), f"vowel: frame {VOWEL_ONES}", 19, RED)

    sheet.text((60, 815), "THE EARLY VERSION, drawing by drawing", 28, bold=True)
    drawings = ((13, "rest", REST), (top - 4, "dip the other way", DOWN), (top, "head is up", UP),
                (VOWEL_ONES, "mouth pops open", SHOUT), (top + 5, "cushion", SHOUT), (LAST, "settle", SETTLE))
    drawings = tuple(sorted(drawings, key=lambda d: d[0]))
    for i, (f, label, look) in enumerate(drawings):
        x = 190 + i * 308
        sheet.line([(x - 120, 1010), (x + 120, 1010)], shade(SOFT, 0.4), 1)
        shown = blend(look, look, 0)
        shown["open"] = mouth(VOWEL_ONES, f)
        face(sheet, x, 1030 - height(top, f) * 65, 72, shown)
        sheet.text((x, 1170), f"frame {f}", 22, bold=True, anchor="ma")
        sheet.text((x, 1200), label, 19, SOFT, anchor="ma")

    sheet.text((60, 1265), "ON TWOS, AND IN THE EDIT", 28, bold=True)
    top_twos = head_frame(VOWEL_TWOS, 2)
    rows = (
        (f"On twos, vowel on frame {VOWEL_TWOS}: the head is up on drawing {top_twos}, "
         f"{VOWEL_TWOS - top_twos} frames early."),
        "Animate the mouth level with the sound: on the vowel, not before it.",
        f"Only afterwards, in the edit, try the whole picture {EDIT_SLIDE} frames early: the mouth then opens on "
        f"frame {VOWEL_ONES - EDIT_SLIDE} and the head tops out on frame {top - EDIT_SLIDE}.",
    )
    for i, row in enumerate(rows):
        sheet.text((60, 1320 + i * 44), row, 23)
    sheet.save("01.head.before.voice.jpg")

    # checks
    frames = range(1, LAST + 1)
    assert max(frames, key=lambda f: height(top, f)) == VOWEL_ONES - 4, "the early head tops out four frames ahead"
    assert max(frames, key=lambda f: height(VOWEL_ONES, f)) == VOWEL_ONES
    assert min(frames, key=lambda f: height(top, f)) < top and min(height(top, f) for f in frames) < 0, "dip first"
    assert next(f for f in frames if mouth(VOWEL_ONES, f) > 0.5) == VOWEL_ONES, "the mouth waits for the vowel"
    for vowel in range(12, 40):
        assert vowel - head_frame(vowel, 2) in (3, 4) and head_frame(vowel, 2) % 2 == 1
    print(f"checks passed: head {top}, vowel {VOWEL_ONES}; on twos head {top_twos}, vowel {VOWEL_TWOS}")


if __name__ == "__main__":
    main()
