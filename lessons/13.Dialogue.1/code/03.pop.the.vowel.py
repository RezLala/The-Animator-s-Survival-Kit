"""Practice for SK13.20, SK13.23 to SK13.25 and SK13.33: pop open on the vowel, cushion back, snap the tongue."""
from kit import BLUE, INK, RED, SOFT, Sheet, ease, mix, profile, shade

SHUT = 4          # frames closed on the consonant
EASE = 16         # frames easing back after the pop
REST = 0.4        # how open the mouth settles


def popped():
    """Closed, then the widest drawing at once, then ease back."""
    return [0.0] * SHUT + [mix(1.0, REST, ease(i / EASE)) for i in range(EASE + 1)]


def cushioned_down():
    """Pop nearly all the way, let the next drawing be the extreme, then ease back."""
    return [0.0] * SHUT + [0.85, 1.0] + [mix(1.0, REST, ease(i / (EASE - 1))) for i in range(1, EASE)]


def soft():
    """For comparison: the in-betweened opening that loses the snap."""
    rise = [ease(i / 5) for i in range(1, 6)]
    return [0.0] * SHUT + rise + [mix(1.0, REST, ease(i / (EASE - 4))) for i in range(1, EASE - 3)]


# our own word, "lolly": the tongue is up for L and down for the vowels
TONGUE = ("up",) * 3 + ("down",) * 4 + ("up",) * 3 + ("down",) * 4
GAPE = (0.65,) * 3 + (0.9,) * 4 + (0.65,) * 3 + (0.75,) * 4


def graph(sheet, x, y, width, height, series):
    sheet.line([(x, y), (x + width, y)], SOFT, 2)
    sheet.line([(x, y), (x, y - height)], SOFT, 2)
    count = len(series[0][0])
    for i in range(count):
        sheet.text((x + width * i / (count - 1), y + 10), str(i + 1), 15, anchor="ma")
    for n, (values, colour, label) in enumerate(series):
        pts = [(x + width * i / (count - 1), y - v * height) for i, v in enumerate(values)]
        sheet.line(pts, colour, 4)
        for px, py in pts:
            sheet.oval(px, py, 4, 4, colour, 1, colour)
        sheet.text((x + width - 430, y - height + n * 32), label, 20, colour, bold=True)


def row(sheet, y, values, frames, label, colour):
    sheet.text((60, y - 130), label, 26, colour, bold=True)
    for i, frame in enumerate(frames):
        x = 180 + i * 260
        profile(sheet, x, y, 70, values[frame - 1], colour=INK)
        sheet.text((x, y + 160), f"frame {frame}", 20, anchor="ma")


def main():
    sheet = Sheet("Pop the vowel", "Our own profile. Closed on the consonant, wide on the very next drawing.",
                  1920, 1900)
    frames = (1, 4, 5, 7, 10, 14, 21)
    row(sheet, 290, popped(), frames, "POPPED: nothing between frame 4 and frame 5", BLUE)
    row(sheet, 630, soft(), frames, "IN-BETWEENED: the snap is gone", RED)

    sheet.text((60, 870), "How open the mouth is, frame by frame", 26, bold=True)
    graph(sheet, 100, 1220, 1740, 300, (
        (popped(), BLUE, "popped, then eased back"),
        (cushioned_down(), INK, "cushioned a little further down"),
        (soft(), RED, "in-betweened: not wanted"),
    ))

    sheet.text((60, 1300), "THE TONGUE, our word \"lolly\": up or down, never half way", 26, bold=True)
    for i, frame in enumerate((1, 3, 4, 7, 8, 10, 11)):
        x = 180 + i * 260
        profile(sheet, x, 1480, 80, GAPE[frame - 1], TONGUE[frame - 1])
        sheet.text((x, 1660), f"frame {frame}: {TONGUE[frame - 1]}", 20, anchor="ma")
    sheet.line([(60, 1730), (1860, 1730)], shade(SOFT, 0.4), 1)
    sheet.text((60, 1760), "Closing can pop as well, but that is a choice. The vowel pop is the one to keep.", 24)
    sheet.save("03.pop.the.vowel.jpg")

    # checks
    for values in (popped(), cushioned_down()):
        assert len(values) == SHUT + EASE + 1
        assert max(values[:SHUT]) == 0 and values[SHUT] >= 0.8, "no drawing between closed and open"
        peak = values.index(max(values))
        assert peak - SHUT <= 1, "widest on the first or second open drawing"
        tail = values[peak:]
        assert all(b <= a for a, b in zip(tail, tail[1:])), "after the widest the mouth only eases"
        assert abs(values[-1] - REST) < 1e-9
    assert 0 < soft()[SHUT] < 0.5, "the comparison really is in-betweened"
    assert set(TONGUE) == {"up", "down"} and len(TONGUE) == len(GAPE), "the tongue has two places only"
    print("checks passed: first open drawing", popped()[SHUT], "against", round(soft()[SHUT], 2), "in-betweened")


if __name__ == "__main__":
    main()
