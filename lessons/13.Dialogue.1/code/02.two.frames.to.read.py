"""Practice for SK13.13 to SK13.17 and SK13.19: a closed consonant needs two frames; take them from the sound before."""
from kit import BLUE, INK, RED, SOFT, Sheet, front_mouth, shade

CLOSED = "BMPF"
LEAST = 2
# Our own line, "A big map", as read off a track: sound, frames
TRACK = (("A", 4), ("B", 1), ("I", 5), ("G", 3), ("M", 1), ("A", 6), ("P", 1))
# A second case: the track opens on a one frame consonant
OPENING = (("B", 1), ("OY", 7))
SHAPES = {"A": (0.75, 0.0, False), "B": (0.0, 0.0, False), "I": (0.4, 0.0, False), "G": (0.25, 0.0, False),
          "M": (0.0, 0.0, False), "P": (0.0, 0.0, False), "F": (0.0, 0.0, True), "OY": (0.7, 0.5, False)}


def spans(track):
    """(sound, first frame, frame after the last) with the first frame numbered 1."""
    out, at = [], 1
    for sound, length in track:
        out.append((sound, at, at + length))
        at += length
    return out


def make_readable(track):
    """Start short consonants earlier. Vowels do not move; the sound before gives up the frames."""
    read = [list(s) for s in spans(track)]
    for i, (sound, start, end) in enumerate(read):
        if sound in CLOSED and end - start < LEAST:
            read[i][1] = end - LEAST
            if i:
                read[i - 1][2] = read[i][1]
                assert read[i - 1][2] > read[i - 1][1], f"no frame left to steal before {sound}"
    return [tuple(s) for s in read]


def column(sheet, x, y, row, parts, title, colour, first=0, last=21):
    sheet.text((x, y - 44), title, 24, colour, bold=True)
    for n, frame in enumerate(range(first, last + 1)):
        top = y + n * row
        sheet.text((x - 12, top + row / 2), str(frame), 17, anchor="rm")
        sheet.line([(x, top), (x + 150, top)], shade(SOFT, 0.5), 1)
    for sound, start, end in parts:
        top, bottom = y + (start - first) * row, y + (end - first) * row
        shut = sound in CLOSED
        sheet.shape([(x + 6, top + 3), (x + 144, top + 3), (x + 144, bottom - 3), (x + 6, bottom - 3)],
                    colour if shut else INK, 2, shade(colour, 0.75) if shut else (255, 253, 248))
        sheet.text((x + 75, (top + bottom) / 2), f"{sound}  {end - start}f", 20, bold=True, anchor="mm")


def main():
    sheet = Sheet("Two frames to read", "Our own line, \"A big map\". Closed mouth consonants are shaded.", 1920, 1320)
    before, after = spans(TRACK), make_readable(TRACK)
    column(sheet, 130, 220, 40, before, "on the track", RED)
    column(sheet, 440, 220, 40, after, "drawn", BLUE)
    for sound, start, end in after:
        if sound not in CLOSED:
            y = 220 + start * 40 + 20
            sheet.line([(620, y - 9), (638, y + 9)], BLUE, 3)
            sheet.line([(620, y + 9), (638, y - 9)], BLUE, 3)
    sheet.text((440, 1110), "x marks a vowel or other sound", 18, SOFT)
    sheet.text((440, 1135), "start that has not moved", 18, SOFT)

    sheet.text((760, 190), "THE DRAWN SHAPES, IN ORDER", 28, bold=True)
    for i, (sound, start, end) in enumerate(after):
        x, y = 860 + (i % 4) * 270, 330 + (i // 4) * 220
        front_mouth(sheet, x, y, 150, *SHAPES[sound])
        sheet.text((x, y + 85), f"{sound}: frames {start} to {end - 1}", 20, anchor="ma")

    sheet.text((760, 720), "THE TRACK OPENS ON THE CONSONANT", 28, bold=True)
    column(sheet, 860, 820, 40, spans(OPENING), "on the track", RED, 0, 8)
    column(sheet, 1170, 820, 40, make_readable(OPENING), "drawn", BLUE, 0, 8)
    sheet.text((1370, 830), "The B starts a frame early", 22)
    sheet.text((1370, 864), "(frame 0), before the sound.", 22)
    sheet.text((1370, 920), "The vowel stays on frame 2.", 22)

    for i, note in enumerate((
            "Rule from the lesson: B, M, P and F need at least two frames to be seen.",
            "Never steal from the vowel: it has to be hit on its own frame.")):
        sheet.text((60, 1210 + i * 46), note, 24)
    sheet.save("02.two.frames.to.read.jpg")

    # checks
    for track in (TRACK, OPENING):
        was, now = spans(track), make_readable(track)
        assert all(e - s >= LEAST for n, s, e in now if n in CLOSED), "every closed consonant reads"
        assert all(a[1] == b[1] for a, b in zip(was, now) if a[0] not in CLOSED), "other sounds start on time"
        assert now[-1][2] == was[-1][2], "the line ends on the same frame"
        assert all(e > s for _, s, e in now), "no sound is lost"
        assert all(a[2] == b[1] for a, b in zip(now, now[1:])), "no gaps or overlaps"
    print("checks passed:", [(n, e - s) for n, s, e in after])


if __name__ == "__main__":
    main()
