"""Practice for SK12.23, SK12.25, SK12.26, SK12.34 and SK12.35: head accents go up, and each accent needs at least six frames to read."""
from kit import BLUE, INK, RED, SOFT, Sheet, ease, head, mix, pointing_arm, shade

FPS = 24
MINIMUM = 6  # frames an accented position stays, so that it reads

# our own line, "Maybe you should GO": word, strength of its accent (0 none, 0.4 soft, 1 hard), frames held
LINE = (("rest", 0.0, 12), ("MAYbe", 0.4, 8), ("you", 0.0, 6), ("SHOULD", 0.4, 8), ("...", 0.0, 8),
        ("GO!", 1.0, 12))
INTO = {0.0: 6, 0.4: 6, 1.0: 4}  # frames to travel into a position


def track():
    """Accent strength on every frame, and where each position starts and ends."""
    values, spans = [], []
    now = 0.0
    for word, strength, held in LINE:
        if spans:
            n = INTO[strength]
            if strength == 1.0:  # hard: drive past, then come back
                values += [mix(now, 1.18, ease(i / n)) for i in range(1, n + 1)]
                values += [1.07, 1.02]
            else:
                values += [mix(now, strength, ease(i / n)) for i in range(1, n + 1)]
        start = len(values)
        values += [strength] * held
        spans.append((word, strength, start, held))
        now = strength
    return values, spans


def pose(sheet, x, y, strength, label, colour):
    lift = 74 * strength
    sheet.line([(x, y + 190), (x - 6, y + 60), (x, y - lift + 48)], colour, 7)
    pointing_arm(sheet, x, y + 62 - lift * 0.4, 70, 74, mix(-70, -8, strength), mix(-20, 18, strength), colour, 5)
    head(sheet, x, y - lift, 46, 1.0 + 0.12 * strength, look=strength * 0.7,
         mouth=max(0.0, strength - 0.2), colour=colour)
    sheet.text((x, y + 215), label, 24, colour, bold=True, anchor="ma")


def main():
    sheet = Sheet("Six frames to read", "Our own speaker and line. The head goes up on an accent.", 1920, 1900)
    values, spans = track()
    for i, (word, strength, start, held) in enumerate(spans):
        colour = RED if strength == 1 else BLUE if strength else INK
        pose(sheet, 150 + i * 305, 330, strength, word, colour)
        sheet.text((150 + i * 305, 585), f"held {held} frames", 19, SOFT, anchor="ma")
    sheet.text((60, 650), "Blue is a soft accent. Red is the hard one.", 22)

    sheet.text((60, 730), "Height of the head, frame by frame", 26, bold=True)
    x, y, width, height = 100, 1120, 1740, 300
    step = width / len(values)
    for word, strength, start, held in spans:
        if strength:
            colour = RED if strength == 1 else BLUE
            sheet.shape([(x + start * step, y), (x + (start + held) * step, y), (x + (start + held) * step, y + 20),
                         (x + start * step, y + 20)], colour, 0, shade(colour, 0.5))
            sheet.text((x + (start + held / 2) * step, y + 30), f"{word}  {held}f", 19, colour, bold=True,
                       anchor="ma")
    sheet.line([(x, y), (x + width, y)], SOFT, 2)
    sheet.line([(x + i * step, y - v / 1.2 * height) for i, v in enumerate(values)], INK, 4)
    for second in range(len(values) // FPS + 1):
        px = x + second * FPS * step
        sheet.line([(px, y - height), (px, y)], shade(SOFT, 0.6), 1)
        sheet.text((px + 6, y - height), f"{second} s", 17, SOFT)

    sheet.text((60, 1240), "ONE SECOND OF ACCENTS: how long does each one stay?", 26, bold=True)
    for n, per_hit in enumerate((4, 5, 6)):
        top = 1320 + n * 150
        good = per_hit >= MINIMUM
        colour = BLUE if good else SOFT
        for f in range(FPS * 2):
            px = 100 + f * 34
            on = (f // per_hit) % 2 == 0
            sheet.shape([(px, top), (px + 30, top), (px + 30, top + 60), (px, top + 60)], INK, 2,
                        shade(colour, 0.35) if on else (255, 253, 248))
            if f % FPS == 0:
                sheet.line([(px - 3, top - 16), (px - 3, top + 76)], INK, 4)
        verdict = "reads" if good else "under the lesson's minimum"
        sheet.text((100, top + 74), f"{per_hit} frames each: {verdict}", 22, INK if good else RED, bold=good)
    sheet.text((100, 1790), "Each box is a frame at 24 a second. The lesson says Tex Avery preferred five, and votes for six.",
               22, SOFT)
    sheet.save("04.six.frames.to.read.jpg")

    # checks
    assert all(held >= MINIMUM for _, strength, _, held in spans if strength), "every accent stays six frames or more"
    soft = [values[s] for _, k, s, _ in spans if k == 0.4]
    hard = [values[s] for _, k, s, _ in spans if k == 1.0]
    assert max(soft) < min(hard), "the head goes highest on the hard accent"
    assert max(values) > 1 and values[-1] == 1, "the hard accent passes its place and comes back"
    for _, strength, start, held in spans:
        assert values[start:start + held] == [strength] * held, "a position is still while it is held"
    assert FPS % MINIMUM == 0 and FPS // MINIMUM == 4, "four accents of the shortest kind fill a second"
    print("checks passed:", len(values), "frames, holds", [s[3] for s in spans])


if __name__ == "__main__":
    main()
