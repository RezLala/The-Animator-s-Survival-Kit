"""Practice for SK05 set the tempo: how many frames each step takes."""
from kit import BLUE, INK, RED, SOFT, Sheet
from walk import STRIDE

FILM = 24  # frames a second
TEMPOS = ((4, "cartoon run"), (6, "run, or a very fast cartoon walk"), (8, "ordinary run"),
          (12, "brisk walk, march time"), (16, "stroll"), (20, "tired or elderly"), (24, "very slow step"))
SPAN = 48  # two seconds on the sheet


def footfalls(frames):
    return list(range(1, SPAN + 2, frames))


def jump(frames):
    """How far the swinging foot travels between two frames, on average."""
    return 2 * STRIDE / frames


def main():
    sheet = Sheet("Set the tempo", "Two seconds of footfalls at each tempo. Black and blue are the two feet. "
                  "The red bar is how far the swinging foot moves each frame.", 1920, 1180)
    left, width = 600, 900

    def at(f):
        return left + width * (f - 1) / SPAN

    for f in (1, 13, 25, 37, 49):
        sheet.line([(at(f), 150), (at(f), 1070)], (214, 208, 196), 2)
        sheet.text((at(f), 1085), f"frame {f}", 18, SOFT, anchor="ma")
    sheet.text((1600, 135), "a second", 20, SOFT)
    sheet.text((1740, 135), "per frame", 20, SOFT)
    for k, (frames, name) in enumerate(TEMPOS):
        y = 220 + k * 130
        sheet.text((60, y - 30), f"on {frames}s", 34, RED, True)
        sheet.text((60, y + 16), name, 22, SOFT)
        sheet.line([(left, y), (left + width, y)], INK, 2)
        for i, f in enumerate(footfalls(frames)):
            colour = INK if i % 2 == 0 else BLUE
            dot = y - 16 if i % 2 == 0 else y + 16
            sheet.oval(at(f), dot, 11, 11, colour, 2, colour)
            sheet.text((at(f), y - 56 if i % 2 == 0 else y + 34), str(f), 16, colour, anchor="ma")
        sheet.text((1620, y - 20), f"{FILM / frames:g}", 34, INK, True)
        sheet.line([(1720, y), (1720 + jump(frames) * 2.6, y)], RED, 12)
    sheet.save("03.set.the.tempo.jpg")

    # checks
    assert [FILM / n for n, _ in TEMPOS] == [6, 4, 3, 2, 1.5, 1.2, 1], "steps a second"
    for frames, _ in TEMPOS:
        falls = footfalls(frames)
        assert {b - a for a, b in zip(falls, falls[1:])} == {frames}, "evenly spaced footfalls"
    jumps = [jump(n) for n, _ in TEMPOS]
    assert jumps == sorted(jumps, reverse=True), "the fewer the frames, the bigger the jump"
    print("checks passed:", ", ".join(f"{n}={FILM / n:g}/s" for n, _ in TEMPOS))


if __name__ == "__main__":
    main()
