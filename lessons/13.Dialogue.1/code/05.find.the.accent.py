"""Practice for SK13.34 to SK13.37: find the main accent in a reading and hit it with the head, on the vowel."""
from kit import BLUE, INK, RED, SOFT, Sheet, ease, profile, shade

# Our own line. Each word with the frame where its vowel starts
WORDS = (("I", 4), ("never", 12), ("said", 24), ("you", 34), ("took", 44), ("it", 56))
LENGTH = 66
BIG, SMALL = 1.0, 0.4
RISE, FALL = 4, 10
# Three readings of the same words: word -> how hard
READINGS = (("the main hit on \"never\"", {"never": BIG}),
            ("the main hit on \"you\"", {"you": BIG}),
            ("a big one on \"never\", a small one on \"took\"", {"never": BIG, "took": SMALL}))


def head_height(accents, gain=1.0):
    """Head height for each frame: up to the accent on its vowel, then easing back down."""
    vowel = dict(WORDS)
    out = []
    for frame in range(1, LENGTH + 1):
        h = 0.0
        for word, size in accents.items():
            d = frame - vowel[word]
            if -RISE <= d <= 0:
                h = max(h, size * ease(1 + d / RISE))
            elif 0 < d <= FALL:
                h = max(h, size * ease(1 - d / FALL))
        out.append(h * gain)
    return out


def panel(sheet, y, title, accents):
    sheet.text((60, y - 210), title, 26, bold=True)
    x0, width = 100, 1180
    sheet.line([(x0, y), (x0 + width, y)], SOFT, 2)

    def px(frame):
        return x0 + width * (frame - 1) / (LENGTH - 1)

    for word, frame in WORDS:
        hit = word in accents
        sheet.line([(px(frame), y - 8), (px(frame), y + 8)], BLUE if hit else INK, 3)
        sheet.text((px(frame), y + 18), word, 22, BLUE if hit else INK, bold=hit, anchor="ma")
        sheet.text((px(frame), y + 48), f"f{frame}", 16, SOFT, anchor="ma")
    for gain, colour, w in ((4 / 3, shade(RED, 0.3), 2), (1.0, BLUE, 4)):
        values = head_height(accents, gain)
        sheet.line([(px(i + 1), y - v * 110) for i, v in enumerate(values)], colour, w)

    main_word = max(accents, key=accents.get)
    peak = dict(WORDS)[main_word]
    for i, (frame, label) in enumerate(((peak - RISE, "before"), (peak, "on the vowel"))):
        x = 1450 + i * 270
        h = head_height(accents)[frame - 1]
        profile(sheet, x, y - 60 - h * 60, 56, 0.2 + 0.6 * h)
        sheet.text((x, y + 55), label, 18, anchor="ma")


def main():
    sheet = Sheet("Find the accent", "Our own line: \"I never said you took it\". Blue is head height, red is a third harder.",
                  1920, 1260)
    for i, (title, accents) in enumerate(READINGS):
        panel(sheet, 400 + i * 310, title, accents)
    sheet.text((60, 1150), "Listen until you know which word is hit. There is usually one main accent.", 24)
    sheet.text((60, 1196), "How early the head should arrive is the subject of Dialogue 2.", 24, SOFT)
    sheet.save("05.find.the.accent.jpg")

    # checks
    vowel = dict(WORDS)
    for _, accents in READINGS:
        main_words = [w for w, size in accents.items() if size == BIG]
        assert len(main_words) == 1, "one main accent a reading"
        values = head_height(accents)
        assert values.index(max(values)) + 1 == vowel[main_words[0]], "highest on the vowel of the main accent"
        for word, size in accents.items():
            assert abs(values[vowel[word] - 1] - size) < 1e-9, "each accent reaches its own size"
        hard = head_height(accents, 4 / 3)
        assert abs(max(hard) / max(values) - 4 / 3) < 1e-9, "a third harder"
    print("checks passed:", len(READINGS), "readings")


if __name__ == "__main__":
    main()
