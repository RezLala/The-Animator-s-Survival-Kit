"""Practice for SK04 numbering drawings by their frame, so that ones can be dropped into twos."""
from kit import BLUE, INK, RED, SOFT, Sheet

FRAMES = 24
ONES = range(11, 17)  # the quick part of our made up action
HELD = range(1, 11)  # a second level holds one drawing up to here, then moves


def exposed(ones=()):
    """The frames where a new drawing starts: every odd frame on twos, every frame inside the ones."""
    return [f for f in range(1, FRAMES + 1) if f % 2 or f in ones]


def by_frame(ones=()):
    """The frame system: a drawing is called by the first frame it is seen on."""
    return {f: str(f) for f in exposed(ones)}


def in_sequence(ones=()):
    """One, two, three: made for twos first, so drawings added later need letters."""
    names, count = {}, 0
    for f in exposed(ones):
        if f % 2:
            count += 1
            names[f] = str(count)
        else:
            names[f] = f"{count}a"
    return names


def second_level():
    """A level that holds one drawing, then comes in on twos under the same frame numbers."""
    first = HELD.stop
    return {1: "1B", **{f: f"{f}B" for f in range(first, FRAMES + 1, 2)}}


def column(sheet, x, title, names, colour_of, circle=()):
    top, step, width = 210, 30, 150
    sheet.text((x + width / 2, top - 44), title, 22, INK, True, "ma")
    for f in range(1, FRAMES + 2):
        y = top + (f - 1) * step
        sheet.line([(x, y), (x + width, y)], INK if f % 8 == 1 else (206, 200, 188), 2 if f % 8 == 1 else 1)
    for side in (x, x + width):
        sheet.line([(side, top), (side, top + FRAMES * step)], (206, 200, 188), 1)
    for f, name in names.items():
        y = top + (f - 1) * step + step / 2
        sheet.text((x + width / 2, y), name, 20, colour_of(f), anchor="mm")
        if f in circle:
            sheet.oval(x + width / 2, y, 22, 13, RED, 2, None)


def main():
    sheet = Sheet("Number by the frame", "Our action runs on twos and needs ones from frame 11 to 16. "
                  "With frame numbers nothing already drawn changes its name.", 1920, 1080)
    for f in range(1, FRAMES + 1):
        sheet.text((150, 210 + (f - 1) * 30 + 15), str(f), 18, SOFT, anchor="rm")
    sheet.text((150, 166), "frame", 20, SOFT, anchor="ra")
    column(sheet, 200, "1, 2, 3: twos", in_sequence(), lambda f: INK)
    column(sheet, 390, "ones added", in_sequence(ONES), lambda f: RED if f % 2 == 0 else INK)
    column(sheet, 690, "by frame: twos", by_frame(), lambda f: INK)
    column(sheet, 880, "ones added", by_frame(ONES), lambda f: RED if f % 2 == 0 else INK)
    column(sheet, 1070, "level B", second_level(), lambda f: BLUE)
    sheet.line([(1145, 245), (1145, 210 + 10 * 30 - 4)], BLUE, 3)
    cycle = by_frame()
    cycle[17], cycle[19], cycle[21], cycle[23] = "1", "3", "5", "7"  # a repeat of the first eight frames
    column(sheet, 1370, "a reused cycle", cycle, lambda f: RED if f >= 17 else INK, circle=(17,))
    for y, words in enumerate(["Odd numbers on the desk: twos.", "Even numbers: some ones.",
                               "Level B holds, then joins at", "the frame it moves on.",
                               "A circled number says the", "camera goes back to an old", "drawing."]):
        sheet.text((1580, 260 + y * 34), words, 20, INK)
    sheet.save("01.number.the.sheet.jpg")

    # checks
    twos, mixed = by_frame(), by_frame(ONES)
    assert all(name == str(f) for f, name in mixed.items()), "a name is its first frame"
    assert all(mixed[f] == name for f, name in twos.items()), "adding ones renames nothing"
    assert all(int(n) % 2 for n in twos.values()), "twos give odd numbers only"
    even = [f for f in mixed if f % 2 == 0]
    assert even and all(f in ONES for f in even), "even numbers only inside the ones"
    letters = [n for n in in_sequence(ONES).values() if n.endswith("a")]
    assert len(letters) == len(even), "the sequence system needs a letter for every added drawing"
    assert all(n == f"{f}B" for f, n in second_level().items()), "level B follows the same frames"
    print("checks passed:", len(twos), "drawings on twos,", len(even), "ones added")


if __name__ == "__main__":
    main()
