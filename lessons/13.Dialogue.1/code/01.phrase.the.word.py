"""Practice for SK13.05 to SK13.09: phrase a line through its main mouth positions, and do not open twice."""
from kit import BLUE, INK, RED, SOFT, Sheet, ease, front_face, mix, shade

# Our own line, "No more soup", sound by sound: label, how open, how rounded
EVERY_SOUND = (("N", 0.25, 0.0), ("OH", 0.65, 0.7), ("M", 0.0, 0.0), ("AW", 0.9, 0.35),
               ("R", 0.35, 0.55), ("S", 0.12, 0.0), ("OO", 0.3, 1.0), ("P", 0.0, 0.0))
PHRASED = (("NOH", 0.65, 0.7), ("MAW", 0.9, 0.35), ("SOOP", 0.3, 1.0))

# Our own two part word, "garden": two main positions and nothing hit between them
FIRST, SECOND = 0.9, 0.2
FRAMES = 13


def one_opening():
    """From the first main position to the second, one way only."""
    return [mix(FIRST, SECOND, ease(i / (FRAMES - 1))) for i in range(FRAMES)]


def opened_twice():
    """The mistake: shut on the middle consonant, then open again."""
    middle = FRAMES // 2
    down = [mix(FIRST, 0.0, ease(i / middle)) for i in range(middle + 1)]
    up = [mix(0.0, 0.55, ease(i / 3)) for i in range(1, 4)]
    back = [mix(0.55, SECOND, ease(i / (FRAMES - middle - 4))) for i in range(1, FRAMES - middle - 3)]
    return down + up + back


def turns(values):
    """How many times the mouth changes direction."""
    steps = [b - a for a, b in zip(values, values[1:]) if abs(b - a) > 1e-9]
    return sum((a > 0) != (b > 0) for a, b in zip(steps, steps[1:]))


def graph(sheet, x, y, width, height, values, colour, label):
    sheet.text((x, y - height - 40), label, 22, colour, bold=True)
    sheet.line([(x, y), (x + width, y)], SOFT, 2)
    sheet.line([(x, y), (x, y - height)], SOFT, 2)
    pts = [(x + width * i / (len(values) - 1), y - v * height) for i, v in enumerate(values)]
    sheet.line(pts, colour, 4)
    for i, (px, py) in enumerate(pts):
        sheet.oval(px, py, 5, 5, colour, 1, colour)
        sheet.text((px, y + 10), str(i + 1), 15, anchor="ma")


def main():
    sheet = Sheet("Phrase the word", "Our own lines. Draw the main shapes and travel between them.", 1920, 1520)
    sheet.text((60, 150), "TOO MUCH: a mouth for every sound of \"No more soup\"", 28, RED, bold=True)
    for i, (label, gape, pucker) in enumerate(EVERY_SOUND):
        x = 170 + i * 225
        front_face(sheet, x, 320, 82, gape, pucker)
        sheet.text((x, 435), label, 24, bold=True, anchor="ma")

    sheet.text((60, 500), "PHRASED: three main positions", 28, BLUE, bold=True)
    for i, (label, gape, pucker) in enumerate(PHRASED):
        x = 330 + i * 630
        front_face(sheet, x, 690, 100, gape, pucker)
        sheet.text((x, 825), label, 28, bold=True, anchor="ma")
        if i < 2:
            sheet.line([(x + 180, 690), (x + 450, 690)], shade(BLUE, 0.3), 3)
            sheet.line([(x + 425, 675), (x + 450, 690), (x + 425, 705)], shade(BLUE, 0.3), 3)

    sheet.text((60, 890), "\"GARDEN\": how open the mouth is, frame by frame", 28, bold=True)
    graph(sheet, 100, 1230, 760, 220, one_opening(), BLUE, "one way, from GAR to DEN")
    graph(sheet, 1060, 1230, 760, 220, opened_twice(), RED, "opened twice: do not do this")

    for i, note in enumerate((
            "Write the word the way it is said, then pick its main positions.",
            "Pass through the sounds between them. A middle consonant the voice does not stress needs no stop.",
            "A stressed sound is different: show it.")):
        sheet.text((60, 1320 + i * 46), note, 24)
    sheet.save("01.phrase.the.word.jpg")

    # checks
    assert len(PHRASED) < len(EVERY_SOUND), "phrasing uses fewer positions than there are sounds"
    right, wrong = one_opening(), opened_twice()
    assert len(right) == len(wrong) == FRAMES
    assert right[0] == FIRST and abs(right[-1] - SECOND) < 1e-9, "it starts and ends on the main positions"
    assert turns(right) == 0, "between two main positions the mouth moves one way only"
    assert turns(wrong) >= 2, "the mistake closes and opens again"
    print("checks passed: direction changes", turns(right), "phrased,", turns(wrong), "opened twice")


if __name__ == "__main__":
    main()
