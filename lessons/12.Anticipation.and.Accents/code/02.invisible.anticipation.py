"""Practice for SK12.18 to SK12.20: one or two single frames the wrong way, felt more than seen."""
from kit import BLUE, INK, RED, SOFT, Sheet, ease, head, mix, shade

MOVE = 10                       # drawings of the plain move, one frame each
LOW = (0.0, 1.0)                # rest: height 0, round
HIGH = (150.0, 1.3)             # surprised: raised and stretched
DIPS = ((-26.0, 0.78), (-44.0, 0.66))  # our two anticipation drawings, lower and flatter


def blend(a, b, t):
    return mix(a[0], b[0], t), mix(a[1], b[1], t)


def take(extra=0):
    """One (height, squash, kind) drawing for each frame. extra is how many anticipation frames go in."""
    anticipation = [(*d, "anticipation") for d in DIPS[:extra]]
    start = anticipation[-1][:2] if anticipation else LOW
    rise = [(*blend(start, HIGH, ease(i / MOVE)), "move") for i in range(1, MOVE + 1)]
    return [(*LOW, "rest")] + anticipation + rise


def graph(sheet, x, y, width, height, series):
    top, bottom = HIGH[0] + 10, DIPS[-1][0] - 10
    longest = max(len(values) for values, _, _ in series)

    def level(v):
        return y - (v - bottom) / (top - bottom) * height

    sheet.line([(x, level(0)), (x + width, level(0))], SOFT, 2)
    sheet.text((x + width + 10, level(0)), "rest", 18, SOFT, anchor="lm")
    for i in range(longest):
        sheet.text((x + width * i / (longest - 1), y + 14), str(i + 1), 16, anchor="ma")
    for n, (values, colour, label) in enumerate(series):
        pts = [(x + width * i / (longest - 1), level(v[0])) for i, v in enumerate(values)]
        sheet.line(pts, colour, 4)
        for px, py in pts:
            sheet.oval(px, py, 5, 5, colour, 1, colour)
        sheet.text((x + 380, y - height + 6 + n * 32), label, 21, colour, bold=True)


def row(sheet, y, frames, label):
    sheet.text((60, y - 270), label, 25, bold=True)
    for i, (height, squash, kind) in enumerate(frames):
        x = 110 + i * 142
        colour = RED if kind == "anticipation" else INK
        sheet.line([(x - 55, y + 90), (x + 55, y + 90)], shade(SOFT, 0.5), 2)
        head(sheet, x, y - height, 44, squash, look=height / HIGH[0] * 0.6 - (kind == "anticipation") * 0.5,
             mouth=max(0.0, height / HIGH[0] - 0.4), colour=colour)
        sheet.text((x, y + 100), str(i + 1), 18, colour, anchor="ma")


def main():
    sheet = Sheet("Invisible anticipation",
                  "Our own surprised head, one drawing a frame. Red drawings go the wrong way first.", 1920, 2100)
    row(sheet, 420, take(0), f"PLAIN: {len(take(0))} frames")
    row(sheet, 830, take(1), f"ONE FRAME DOWN FIRST: {len(take(1))} frames")
    row(sheet, 1240, take(2), f"TWO FRAMES DOWN FIRST: {len(take(2))} frames")
    sheet.text((60, 1390), "Height of the head, frame by frame", 26, bold=True)
    graph(sheet, 100, 2000, 1680, 540, (
        (take(0), BLUE, "plain"),
        (take(1), INK, "one frame of anticipation"),
        (take(2), RED, "two frames of anticipation"),
    ))
    sheet.save("02.invisible.anticipation.jpg")

    # checks
    plain = take(0)
    for extra in (1, 2):
        frames = take(extra)
        assert len(frames) == len(plain) + extra, "each anticipation drawing costs exactly one frame"
        dips = frames[1:1 + extra]
        assert all(f[2] == "anticipation" and f[0] < LOW[0] < HIGH[0] for f in dips), "the dip is the opposite way"
        assert all(f[1] < 1 < HIGH[1] for f in dips), "flat first, stretched after"
        rise = [f[0] for f in frames[extra:]]
        assert all(b > a for a, b in zip(rise, rise[1:])), "after the dip it only rises"
        assert frames[-1][:2] == HIGH and frames[0][:2] == LOW, "the two ends do not change"
    first_step = plain[1][0] - plain[0][0]
    assert take(2)[3][0] - take(2)[2][0] > first_step, "leaving the dip is a bigger step than leaving rest"
    print("checks passed: frames", len(take(0)), len(take(1)), len(take(2)))


if __name__ == "__main__":
    main()
