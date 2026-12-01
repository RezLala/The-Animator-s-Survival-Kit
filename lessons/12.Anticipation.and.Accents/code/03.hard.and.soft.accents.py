"""Practice for SK12.29 to SK12.32: a hard accent rebounds, a soft one keeps going."""
from kit import BLUE, INK, RED, SOFT, Sheet, mix, pointing_arm, shade, toward

UP, OUT = (76.0, 96.0), (-14.0, -4.0)  # arm angles: drawing 1, and the place where the move ends

# how far along each drawing is (0 is drawing 1, 1 is where the move ends), one drawing a frame
HARD = (0, .05, .14, .30, .62, 1.22, 1.10, 1.04, 1.01, 1.0)
SOFTLY = (0, .029, .080, .172, .44, .70, .83, .92, .97, 1.0)
SOFTER = (0, .01, .03, .06, .11, .19, .31, .48, .66, .79, .88, .93, .96, .98, .993, 1.0)
WOBBLE = (0, .05, .14, .30, .62, 1.22, .86, 1.12, .91, 1.07, .95, 1.03, 1.0)

HAMMER = (80, 86, 74, 44, 0, 38, 56, 62, 64)  # hammer arm angle by frame; 0 is touching the bench
HAMMER_SOUND = HAMMER.index(0) + 2            # frame numbers count from 1: the frame after the contact


def fan(sheet, x, y, values, key, label, colour):
    """All the drawings of one version on top of each other, the key ones dark."""
    sheet.text((x - 40, y - 460), label, 26, colour, bold=True)
    for i, p in enumerate(values):
        strong = i + 1 in key
        a1, a2 = mix(UP[0], OUT[0], p), mix(UP[1], OUT[1], p)
        _, _, tip = pointing_arm(sheet, x, y, 130, 150, a1, a2,
                                 colour if strong else shade(colour, 0.68), 5 if strong else 3)
        if strong:
            sheet.text((tip[0] + 14, tip[1]), str(i + 1), 22, colour, bold=True, anchor="lm")
    names = [i + 1 if i + 1 in key else "" for i in range(len(values))]
    sheet.chart(x - 20, y + 250, 330, list(values), "spacing", names)


def hammer(sheet, x, y):
    sheet.text((60, y - 210), "THE HAMMER: the sound goes on the frame after the contact, and the eye reads the rebound",
               26, bold=True)
    for i, angle in enumerate(HAMMER):
        px = x + i * 200
        colour = RED if i + 1 == HAMMER_SOUND else INK
        sheet.line([(px - 20, y + 24), (px + 170, y + 24)], SOFT, 3)
        elbow = toward(px, y, angle * 0.35, 50)
        wrist = toward(*elbow, angle, 52)
        end = toward(*wrist, angle, 52)
        sheet.line([(px, y), elbow, wrist, end], colour, 5)
        sheet.oval(*wrist, 10, 10, colour, 3)
        face = toward(*end, angle - 90, 16)  # the striking face is under the handle
        claw = toward(*end, angle + 90, 18)
        sheet.line([claw, face], colour, 16)
        note = "contact" if angle == 0 else "sound" if i + 1 == HAMMER_SOUND else ""
        sheet.text((px + 70, y + 42), f"{i + 1}  {note}", 20, colour, anchor="ma")


def main():
    sheet = Sheet("Hard and soft accents", "Our own pointing arm, one drawing a frame.", 1920, 2040)
    fan(sheet, 120, 620, HARD, (1, 6, 10), "HARD: past it, bounce back", RED)
    fan(sheet, 580, 620, SOFTLY, (1, 6, 10), "SOFT: keep going", BLUE)
    fan(sheet, 1040, 620, SOFTER, (1, 9, 16), "SOFTER: extra at each end", INK)
    fan(sheet, 1495, 620, WOBBLE, (1, 6, 13), "HARD, with a wobble", RED)

    sheet.text((60, 970), "How far along, frame by frame", 26, bold=True)
    x, y, width, height = 100, 1540, 1700, 460
    for value, label in ((0, "start"), (1, "end")):
        level = y - value / 1.3 * height
        sheet.line([(x, level), (x + width, level)], shade(SOFT, 0.4), 2)
        sheet.text((x + width + 12, level), label, 18, SOFT, anchor="lm")
    longest = len(SOFTER)
    for i in range(longest):
        sheet.text((x + width * i / (longest - 1), y + 12), str(i + 1), 16, anchor="ma")
    series = ((HARD, RED, "hard"), (SOFTLY, BLUE, "soft"), (SOFTER, INK, "softer"),
              (WOBBLE, shade(RED, 0.5), "hard with a wobble"))
    for n, (values, colour, label) in enumerate(series):
        pts = [(x + width * i / (longest - 1), y - v / 1.3 * height) for i, v in enumerate(values)]
        sheet.line(pts, colour, 4)
        for px, py in pts:
            sheet.oval(px, py, 4, 4, colour, 1, colour)
        sheet.text((x + width - 330, y - 200 + n * 32), label, 21, colour, bold=True)

    hammer(sheet, 100, 1880)
    sheet.save("03.hard.and.soft.accents.jpg")

    # checks
    def steps(values):
        return [b - a for a, b in zip(values, values[1:])]

    assert HARD.index(max(HARD)) == 5 and HARD[5] > 1 and HARD[-1] == 1, "hard: furthest on 6, back to the end"
    assert all(s < 0 for s in steps(HARD)[5:]), "and it only comes back after 6"
    assert len(HARD) == len(SOFTLY)
    assert all(abs(HARD[i] / HARD[5] - SOFTLY[i] / SOFTLY[5]) < 0.005 for i in range(4)), "same chart to drawing 4"
    assert SOFTLY[4] / SOFTLY[5] > HARD[4] / HARD[5], "soft: drawing 5 sits nearer to 6"
    for values in (SOFTLY, SOFTER):
        assert all(s > 0 for s in steps(values)) and max(values) == 1, "soft never comes back"
    assert max(steps(SOFTER)) < max(steps(SOFTLY)) < max(steps(HARD)), "softer means no big jump"
    assert steps(SOFTER)[0] < steps(SOFTLY)[0] and steps(SOFTER)[-1] < steps(SOFTLY)[-1], "closer at each end"
    swings = [v - 1 for v in WOBBLE[5:]]
    assert all(a * b < 0 for a, b in zip(swings[:-1], swings[1:-1])), "the wobble changes side each frame"
    assert all(abs(b) < abs(a) for a, b in zip(swings, swings[1:])), "and dies down"
    assert HAMMER_SOUND == HAMMER.index(0) + 2 and HAMMER[HAMMER_SOUND - 1] > 0, "sound on the first rebound frame"
    print("checks passed: largest steps", round(max(steps(HARD)), 2), round(max(steps(SOFTLY)), 2),
          round(max(steps(SOFTER)), 2))


if __name__ == "__main__":
    main()
