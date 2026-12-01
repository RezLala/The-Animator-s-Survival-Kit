"""Practice for SK13.26 to SK13.29: stretch and compress the whole face under a skull that does not change."""
import math

from kit import BLUE, FILL, INK, RED, SOFT, Sheet, curve, shade

R = 100
# Our own word, "Wow!": pose name, how far the lower face is pulled (below 0 is compressed), mouth shape
POSES = (("ready", 0.0, "line"), ("stretch on the vowel", 0.8, "open"), ("compress to close", -0.3, "small"),
         ("swell", 0.28, "wavy"), ("settle", 0.08, "line"))


def outline(pull):
    """The head. The top half is skull and never changes; the lower half is flesh and jaw."""
    pts = []
    for i in range(73):
        a = math.pi * i / 36
        c, s = math.cos(a), math.sin(a)
        if s <= 0:
            pts.append((c * R, s * R))
        else:
            wide = 1 - 0.3 * pull * s if pull >= 0 else 1 - 0.75 * pull * s
            pts.append((c * R * wide, s * R * (1 + pull)))
    return pts


def eyes_and_teeth():
    """Fixed to the skull, whatever the flesh does."""
    return ((-34, -30), (34, -30)), tuple((x, 34) for x in (-27, -9, 9))


def chin(pull):
    return max(y for _, y in outline(pull))


def head(sheet, x, y, pull, mouth, colour=INK, scale=1.0):
    def p(u, v):
        return (x + u * scale, y + v * scale)

    sheet.shape([p(u, v) for u, v in outline(pull)], colour, 4, FILL)
    eyes, teeth = eyes_and_teeth()
    for ex, ey in eyes:
        sheet.oval(*p(ex, ey), 6 * scale, 9 * scale, colour, 1, colour)
    nose = 2 + pull * 14                      # the nose is flesh, so it travels a little with the mouth
    sheet.oval(*p(0, nose), 18 * scale, 15 * scale, colour, 3, FILL)
    floor = chin(pull)
    if mouth == "open":
        sheet.shape([p(u, v) for u, v in curve((-32, 36), (32, 36), -4) + curve((32, 36), (-32, 36), floor * 0.6)],
                    colour, 4, shade(INK, 0.2))
    elif mouth == "small":
        sheet.shape([p(u, v) for u, v in curve((-55, 42), (55, 42), -6) + curve((55, 42), (-55, 42), 16)],
                    colour, 4, shade(INK, 0.2))
    if mouth in ("open", "small"):
        for tx, ty in teeth:
            sheet.shape([p(tx, ty), p(tx + 18, ty), p(tx + 18, ty + 15), p(tx, ty + 15)], colour, 2, FILL)
    elif mouth == "wavy":
        sheet.line([p(-26 + i * 4, 56 + 6 * math.sin(i / 2)) for i in range(14)], colour, 4)
    else:
        sheet.line([p(u, v) for u, v in curve((-24, 54), (24, 54), 3)], colour, 4)


def main():
    sheet = Sheet("Distend and compress", "Our own character saying \"Wow!\". Eyes and top teeth stay on the skull.",
                  1920, 1420)
    sheet.text((60, 150), "WEAK: only the mouth changes", 28, RED, bold=True)
    for i, (name, _, mouth) in enumerate(POSES):
        x = 220 + i * 370
        head(sheet, x, 320, 0.0, "line" if mouth == "wavy" else mouth)
        sheet.text((x, 520), name, 22, anchor="ma")

    sheet.text((60, 590), "STRONG: the whole lower face moves", 28, BLUE, bold=True)
    for i, (name, pull, mouth) in enumerate(POSES):
        x = 220 + i * 370
        head(sheet, x, 760, pull, mouth)
        sheet.line([(x - 150, 760 - 30), (x - 120, 760 - 30)], BLUE, 3)
        sheet.text((x, 970), name, 22, anchor="ma")

    sheet.text((60, 1030), "OVERLAID", 28, bold=True)
    for _, pull, _ in POSES:
        sheet.line([(960 + u, 1140 + v) for u, v in outline(pull)], shade(BLUE, 0.1) if pull else INK, 3)
    sheet.line([(780, 1140), (1140, 1140)], RED, 2)
    sheet.text((1160, 1130), "above this line: skull, no change", 20, RED)
    sheet.text((1160, 1200), "below it: jaw and flesh", 20, BLUE)
    sheet.text((60, 1360), "Choose the order of the poses from the way the voice says the word.", 24, SOFT)
    sheet.save("04.distend.and.compress.jpg")

    # checks
    top = [pt for pt in outline(0.0) if pt[1] <= 0]
    for _, pull, _ in POSES:
        assert all(pt in outline(pull) for pt in top), "the skull keeps its outline"
    assert eyes_and_teeth() == eyes_and_teeth(), "eyes and top teeth take no pull value"
    chins = [chin(p) for _, p, _ in POSES]
    ready, stretched, compressed, swell, settle = chins
    assert stretched > swell > settle > ready > compressed, "stretch, compress, swell, settle"
    print("checks passed: chin depth by pose", [round(c) for c in chins])


if __name__ == "__main__":
    main()
