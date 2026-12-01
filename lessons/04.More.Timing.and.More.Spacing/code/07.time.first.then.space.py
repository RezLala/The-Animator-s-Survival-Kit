"""Practice for SK04 time the action first, then choose the drawings and their spacing. Our own yawn."""
from kit import BLUE, INK, RED, SOFT, Sheet, ease, graph, mix, smooth

# the keys: (frame, how open the yawn is from 0 to 1, name)
KEYS = [(1, 0.0, "sleepy"), (25, 0.35, "it starts"), (49, 1.0, "wide"), (67, 0.92, "held"), (85, 0.15, "closing"),
        (97, 0.0, "settled")]
# spacing for each stretch between two keys
SPACING = ["slow out", "slow in", "even", "slow out", "slow in"]
ALL_AT_ONCE = 12  # the whole thing crammed into half a second


def numbers(a, b):
    """The drawings between two keys on twos, numbered by frame."""
    return list(range(a, b + 1, 2))


def place(t, kind):
    if kind == "slow out":
        return t ** 2
    if kind == "slow in":
        return 1 - (1 - t) ** 2
    return t


def chart(i):
    """Where each drawing of stretch i sits between its keys, 0 to 1."""
    frames = numbers(KEYS[i][0], KEYS[i + 1][0])
    return [place((f - frames[0]) / (frames[-1] - frames[0]), SPACING[i]) for f in frames]


def timed():
    """How open the yawn is on every frame, shot on twos."""
    out = {}
    for i in range(len(KEYS) - 1):
        for f, p in zip(numbers(KEYS[i][0], KEYS[i + 1][0]), chart(i)):
            out[f] = mix(KEYS[i][1], KEYS[i + 1][1], p)
    last = KEYS[-1][0]
    return [out[f - (1 - f % 2)] for f in range(1, last + 1)]


def crammed(hold):
    """Twelve drawings straight through, each held for the given number of frames."""
    half = ALL_AT_ONCE // 2
    values = [ease(i / (half - 1)) for i in range(half)]
    values += values[::-1]
    return [v for v in values for _ in range(hold)]


def face(sheet, x, y, o):
    """A head that tips back and a mouth that opens with the yawn."""
    cy = y - 34 * o
    sheet.line(smooth([(x - 75, y + 150), (x - 55, cy + 70), (x, cy + 56), (x + 55, cy + 70), (x + 75, y + 150)]), INK, 3)
    sheet.oval(x, cy, 52, 58 + 12 * o, INK, 3)
    for side in (-18, 18):
        if o > 0.5:
            sheet.line([(x + side - 9, cy - 20), (x + side + 9, cy - 20)], INK, 3)
        else:
            sheet.oval(x + side, cy - 18, 4, 5 - 3 * o, INK, 2, INK)
    sheet.oval(x, cy + 24, 14 + 12 * o, 3 + 32 * o, INK, 3, (60, 54, 54))
    for side in (-1, 1):
        shoulder = (x + side * 52, cy + 76)
        elbow = (x + side * mix(74, 120, o), mix(y + 118, cy + 62, o))
        hand = (x + side * mix(62, 96, o), mix(y + 150, cy - 22, o))
        sheet.line(smooth([shoulder, elbow, hand]), INK, 4)
        sheet.oval(hand[0], hand[1], 9, 9, INK, 3)


def spaced_labels(frames, positions, width, room=26):
    """Name a drawing only where there is room for its number. The two keys are always named."""
    out, last = [], -room
    for n, (f, p) in enumerate(zip(frames, positions)):
        keep = n in (0, len(frames) - 1) or (p * width - last >= room and (1 - p) * width >= room)
        out.append(str(f) if keep else "")
        if keep:
            last = p * width
    return out


def main():
    sheet = Sheet("Time first, then space", "How long does it take? Settle that, place the keys on their frames, then "
                  "write a spacing chart for each stretch.", 1920, 1080)
    for i, (frame, o, name) in enumerate(KEYS):
        x = 200 + i * 304
        face(sheet, x, 270, o)
        sheet.text((x, 440), f"{frame}  {name}", 22, INK, True, "ma")
    for i in range(len(KEYS) - 1):
        frames = numbers(KEYS[i][0], KEYS[i + 1][0])
        x = 100 + i * 366
        positions = chart(i)
        sheet.chart(x, 560, 300, positions, SPACING[i], spaced_labels(frames, positions, 300))

    total = KEYS[-1][0]
    rows = [(f"12 drawings on ones: {ALL_AT_ONCE} frames, gone before it is read", crammed(1), RED),
            (f"the same 12 on twos: {ALL_AT_ONCE * 2} frames, twice as long, still rushed", crammed(2), BLUE),
            (f"timed first: {total} frames, about {total / 24:.0f} seconds", timed(), INK)]
    for row, (name, values, colour) in enumerate(rows):
        y = 660 + row * 135
        sheet.text((100, y - 34), name, 20, colour, True)
        graph(sheet, 100, y, 1720, 80, values, 0, 1, colour, slots=total)
    sheet.save("07.time.first.then.space.jpg")

    # checks
    assert len(crammed(1)) == 12 and len(crammed(2)) == 24 and len(timed()) == total >= 48
    assert all(f % 2 for k in KEYS for f in [k[0]]), "keys on odd frames, so twos fit"
    for i, kind in enumerate(SPACING):
        c = chart(i)
        gaps = [b - a for a, b in zip(c, c[1:])]
        assert c[0] == 0 and abs(c[-1] - 1) < 1e-9
        if kind == "slow out":
            assert gaps == sorted(gaps)
        elif kind == "slow in":
            assert gaps == sorted(gaps, reverse=True)
        else:
            assert max(gaps) - min(gaps) < 1e-9
    seen = timed()
    for frame, o, _ in KEYS:
        assert abs(seen[frame - 1] - o) < 1e-9, "every key lands on its frame"
    print("checks passed:", total, "frames")


if __name__ == "__main__":
    main()
