"""Practice for SK14.14: landing a foot ahead of the beat, by two frames or by a third of the beat."""
from kit import BLUE, INK, RED, SOFT, Sheet, curve, ease, mix, shade

BEATS = (8, 12, 18)              # frames from one drum beat to the next: our examples
BARS = 4


def dance_lead(beat):
    """The animators' rule: two frames early, whatever the beat."""
    return 2


def third_lead(beat):
    """The editors' rule: split the beat in three and hit one part early."""
    return round(beat / 3)


def drums(beat):
    return [1 + beat * i for i in range(1, BARS + 1)]


def hits(beat, rule):
    return [d - rule(beat) for d in drums(beat)]


def foot_height(beat, contact, f):
    """0 is on the floor. The foot lifts over the beat and strikes at `contact`, then stays down briefly."""
    since = (f - contact) % beat
    hold = third_lead(beat) + 1     # the foot stays down until the drum has sounded
    if since <= hold:
        return 0.0
    t = (since - hold) / (beat - hold)
    if t < 0.7:
        return ease(t / 0.7)
    return 1.0 - ((t - 0.7) / 0.3) ** 2      # fast on the way down


def dancer(sheet, x, ground, lift):
    hip = (x, ground - 130)
    sheet.line([hip, (x - 26, ground - 68), (x - 30, ground)], shade(INK, 0.45), 5)
    foot = (x + 44, ground - lift * 58)
    knee = (x + 50 + lift * 14, mix(hip[1], foot[1], 0.5) - lift * 8)
    sheet.line([hip, knee, foot, (foot[0] + 22, foot[1])], INK, 5)
    sheet.oval(x - 4, hip[1] - 48 + lift * 6, 24, 50)
    sheet.oval(x, hip[1] - 120 + lift * 6, 24, 24)
    sheet.line(curve((x - 22, hip[1] - 70), (x + 52, hip[1] - 52 - lift * 40), 16), INK, 4)


def main():
    sheet = Sheet("Hit the beat early", "Our own dancer. Frames at 24 per second.", 1920, 1600)
    y = 190
    for beat in BEATS:
        x0, step = 470, 19
        last = 1 + beat * BARS

        def at(f):
            return x0 + (f - 1) * step

        sheet.text((60, y - 40), f"A BEAT EVERY {beat} FRAMES", 26, bold=True)
        sheet.line([(at(1), y), (at(last), y)], INK, 2)
        for f in range(1, last + 1):
            sheet.line([(at(f), y), (at(f), y + 8)], INK, 1)
        for d in [1] + drums(beat):
            sheet.line([(at(d), y - 26), (at(d), y + 104)], shade(RED, 0.35), 3)
            sheet.text((at(d), y - 52), str(d), 17, RED, anchor="ma")
        for row, (label, rule, colour) in enumerate((("two frames early", dance_lead, INK),
                                                     ("a third early", third_lead, BLUE))):
            ry = y + 34 + row * 46
            sheet.text((60, ry - 12), f"{label}: {rule(beat)} frames ahead", 20, colour)
            for h in hits(beat, rule):
                sheet.oval(at(h), ry, 9, 9, colour, 2, colour)
                sheet.text((at(h) - 16, ry - 12), str(h), 18, colour, anchor="ra")
        y += 220

    beat = 12
    drum = drums(beat)[1]
    contact = drum - third_lead(beat)
    sheet.text((60, 860), f"ONE STRIKE, beat of {beat}: the foot is down on frame {contact}, "
               f"the drum sounds on frame {drum}", 28, bold=True)
    show = (drum - 10, drum - 7, drum - 5, contact, drum - 2, drum, drum + 3)
    for i, f in enumerate(show):
        x, ground = 150 + i * 265, 1330
        sheet.line([(x - 100, ground), (x + 110, ground)], SOFT, 3)
        lift = foot_height(beat, contact, f)
        dancer(sheet, x, ground, lift)
        sheet.text((x, ground + 24), f"frame {f}", 22, RED if f == drum else INK, True, anchor="ma")
        word = "contact" if f == contact else "drum" if f == drum else ""
        sheet.text((x, ground + 56), word, 20, BLUE if f == contact else RED, anchor="ma")
    sheet.text((60, 1450), "Red lines: the drum. Black and blue dots: the frame the foot touches the floor under "
               "each rule.", 22, SOFT)
    sheet.text((60, 1486), "At a beat of 8 the two rules are one frame apart; at 18 they are four frames apart. "
               "Test both against the real track.", 22, SOFT)
    sheet.save("02.hit.the.beat.early.jpg")

    # checks
    assert third_lead(12) == 4, "a 12 frame beat is hit four frames early"
    for b in BEATS:
        for rule in (dance_lead, third_lead):
            assert all(d - h == rule(b) for d, h in zip(drums(b), hits(b, rule)))
    assert foot_height(beat, contact, contact) == 0 and foot_height(beat, contact, contact - 1) > 0, "strike frame"
    assert foot_height(beat, contact, drum - 7) > 0.3 and foot_height(beat, contact, drum) == 0
    print("checks passed:", {b: (dance_lead(b), third_lead(b)) for b in BEATS})


if __name__ == "__main__":
    main()
