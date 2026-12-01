"""Practice for SK02.07 and SK02.08: put the change of expression where the audience can see it."""
from kit import BLUE, INK, RED, SOFT, Sheet, blend, curve, ease, face, mix, pose, shade

LAST = 36
CALM = pose(lid=0.55, pupil=(0.0, 0.5), smile=0.2)
STARTLED = pose(lid=0.0, brow_l=1.0, brow_r=1.0, open=0.8, smile=-0.5)

# Frame numbers (24 a second) are our own choices. "move" is the broad turn, "change" the new expression.
VERSIONS = (
    {"name": "Change during the move: it gets lost", "move": (5, 22), "change": (11, 16), "antic": None},
    {"name": "Change before the move, held, then the turn", "move": (19, 31), "change": (5, 9), "antic": None},
    {"name": "Opposite first, the turn, then the change at the end", "move": (13, 27), "change": (31, 35), "antic": (3, 12)},
)


def span(frame, window):
    a, b = window
    return ease((frame - a) / (b - a))


def body(version, frame):
    """Where the head is: turn (0 front, 1 round to the right) and dip (how far it sinks)."""
    turn, dip = span(frame, version["move"]), 0.0
    if version["antic"]:
        down = span(frame, version["antic"])
        up = span(frame, version["move"])
        turn = mix(-0.35 * down, 1.0, up)      # first the other way, then to the noise
        dip = mix(down, -0.25, up)
    return turn, dip


def drawing(version, frame):
    turn, dip = body(version, frame)
    p = blend(CALM, STARTLED, span(frame, version["change"]))
    p["turn"] = turn
    return p, turn, dip


def figure(sheet, x, ground, p, turn, dip):
    """Head and shoulders at a counter, holding a mug."""
    hx = x + turn * 26
    hy = ground - 122 + dip * 30
    sheet.line(curve((x - 62, ground), (hx - 12, hy + 46), -26), INK, 4)
    sheet.line(curve((hx + 12, hy + 46), (x + 62, ground), -26), INK, 4)
    face(sheet, hx, hy, 44, p, width=3)
    mx = x - 18 - turn * 12
    sheet.shape([(mx - 18, ground - 40), (mx + 18, ground - 40), (mx + 13, ground - 6), (mx - 13, ground - 6)],
                INK, 3, BLUE)
    sheet.line([(mx + 17, ground - 34), (mx + 28, ground - 31), (mx + 29, ground - 22), (mx + 15, ground - 16)], INK, 3)


def moving(version, frame):
    """Is the head travelling between this frame and the one before?"""
    a, b = body(version, frame - 1), body(version, frame)
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) > 1e-9


def changing(version, frame):
    a, b = span(frame - 1, version["change"]), span(frame, version["change"])
    return abs(a - b) > 1e-9


def main():
    sheet = Sheet("Put the change where we can see it", "A noise off to the right. Same two expressions, three timings. Frames at 24 per second.",
                  1920, 1500)
    for row, version in enumerate(VERSIONS):
        top = 140 + row * 450
        sheet.text((60, top), version["name"], 28, RED if row == 0 else INK, True)
        a, b = version["change"]
        first = version["antic"][0] if version["antic"] else min(version["move"][0], a)
        end = max(version["move"][1], b)
        picks = [round(mix(first, end, i / 7)) for i in range(8)]
        picks[0] = 1
        ground = top + 250
        sheet.line([(60, ground), (1860, ground)], shade(SOFT, 0.4), 2)
        for i, f in enumerate(picks):
            x = 170 + i * 225
            figure(sheet, x, ground, *drawing(version, f))
            sheet.text((x, ground + 14), f"frame {f}", 18, anchor="ma")
        # timeline: one box a frame
        y = ground + 70
        for label, test, colour, dy in (("head moves", moving, BLUE, 0), ("face changes", changing, RED, 34)):
            sheet.text((60, y + dy + 2), label, 18)
            for f in range(1, LAST + 1):
                x = 240 + (f - 1) * 44
                on = test(version, f)
                sheet.shape([(x, y + dy), (x + 38, y + dy), (x + 38, y + dy + 24), (x, y + dy + 24)],
                            shade(SOFT, 0.3), 1, colour if on else None)
        for f in (1, 6, 12, 18, 24, 30, 36):
            sheet.text((240 + (f - 1) * 44 + 19, y + 66), str(f), 16, anchor="ma")
    sheet.save("02.change.you.can.see.jpg")

    # checks
    overlap = [[f for f in range(2, LAST + 1) if moving(v, f) and changing(v, f)] for v in VERSIONS]
    assert overlap[0], "the first version is meant to change during the move"
    assert not overlap[1] and not overlap[2], "the good versions must not change while the head travels"
    hold = VERSIONS[1]["move"][0] - VERSIONS[1]["change"][1]
    assert hold >= 8, "the new face must be held long enough to read"
    assert body(VERSIONS[2], VERSIONS[2]["antic"][1])[0] < 0 < body(VERSIONS[2], LAST)[0], "the antic goes the other way"
    print(f"checks passed: {len(overlap[0])} muddled frames in version 1, none in 2 and 3, new face held {hold} frames")


if __name__ == "__main__":
    main()
