"""Practice for SK02.05, SK02.06 and SK02.10 to SK02.12: contrasting shapes, clear silhouettes, clear colour."""
from PIL import Image, ImageDraw

from kit import BLUE, INK, RED, SOFT, Sheet, curve, oval_points

BLACK = (20, 20, 24)


def move(pts, x, y):
    return [(x + px, y + py) for px, py in pts]


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# Three characters of our own, drawn from parts. Feet are at 0, up is negative.
CAST = {
    "Reed: tall, thin, small head": [
        curve((-16, -60), (-5, -250), 0) + curve((5, -250), (16, -60), 0), oval_points(0, -272, 22, 28),
        box(-14, -62, -6, 0), box(6, -62, 14, 0), box(-22, -6, -6, 0), box(6, -6, 26, 0)],
    "Brick: wide, square, no neck": [
        [(-105, -150), (105, -150), (88, -34), (-88, -34)], box(-38, -190, 38, -148),
        box(-70, -36, -34, 0), box(34, -36, 70, 0), box(-136, -144, -90, -122), box(90, -144, 136, -122),
        box(-140, -144, -116, -46), box(116, -144, 140, -46)],
    "Pea: small and round": [
        oval_points(0, -42, 44, 40), oval_points(0, -102, 30, 28), box(-30, -8, -6, 0), box(6, -8, 30, 0)],
}


def mask(parts, size=(400, 400), at=(200, 380)):
    im = Image.new("1", size, 0)
    d = ImageDraw.Draw(im)
    for part in parts:
        d.polygon(move(part, *at), fill=1)
    return im


def pixels(im):
    return {(x, y) for y in range(im.height) for x in range(im.width) if im.getpixel((x, y))}


def figure(sheet, parts, x, ground, solid):
    if solid:
        for part in parts:
            sheet.shape(move(part, x, ground), BLACK, 0, BLACK)
        return
    for part in parts:                      # outlines first, then fills, so the parts join up
        sheet.shape(move(part, x, ground), INK, 6)
    for part in parts:
        sheet.shape(move(part, x, ground), INK, 0)


TORSO = [curve((-58, 0), (-34, -170), -30) + curve((34, -170), (58, 0), -30), oval_points(0, -204, 34, 38)]


def holder(clear):
    """The same character holding a cup: across the body, or out where it can be seen."""
    if clear:
        arm = [(22, -128), (118, -150), (124, -134), (26, -104)]
        cup = box(116, -182, 150, -136)
    else:
        arm = [(28, -132), (-6, -92), (2, -80), (34, -112)]
        cup = box(-20, -112, 14, -70)
    return arm, cup


def outside_share(clear):
    arm, cup = holder(clear)
    body, thing = pixels(mask(TORSO)), pixels(mask([cup]))
    return len(thing - body) / len(thing)


def lightness(rgb):
    def linear(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    high, low = sorted((lightness(a), lightness(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


MUDDY = ((120, 92, 70), (92, 96, 78))        # purse, coat
CLEAR = ((247, 196, 48), (38, 70, 138))


def front_view(sheet, x, ground, purse, coat):
    """Facing us, so no profile silhouette: colour has to do the reading."""
    sheet.shape(move(curve((-80, 0), (-46, -165), -34) + curve((46, -165), (80, 0), -34), x, ground), INK, 4, coat)
    sheet.oval(x, ground - 200, 34, 38)
    sheet.shape(move(box(-32, -96, 32, -52), x, ground), INK, 3, purse)
    sheet.line(curve((x - 24, ground - 96), (x + 24, ground - 96), -22), INK, 4)
    for side in (-1, 1):
        sheet.oval(x + side * 34, ground - 76, 13, 11, INK, 3)


def main():
    sheet = Sheet("Contrast and a clear silhouette", "Our own characters. If the black shape reads, the drawing reads.", 1920, 1560)

    sheet.text((60, 140), "CONTRAST OF SHAPE: nobody can be mistaken for anybody else", 28, bold=True)
    for solid, ground in ((False, 490), (True, 840)):
        sheet.line([(60, ground), (1860, ground)], SOFT, 2)
        for i, (name, parts) in enumerate(CAST.items()):
            x = 360 + i * 600
            figure(sheet, parts, x, ground, solid)
            if not solid:
                sheet.text((x, ground + 14), name, 20, anchor="ma")

    sheet.text((60, 900), "DISPLAY THE ACTION: the cup across the body is lost in the black shape", 28, bold=True)
    for col, (clear, label) in enumerate(((False, "across the body"), (True, "out to the side"))):
        left, ground = 180 + col * 480, 1250
        arm, cup = holder(clear)
        for solid, dx in ((False, 0), (True, 240)):
            figure(sheet, TORSO + [arm, cup], left + dx, ground, solid)
            if not solid:
                sheet.shape(move(cup, left, ground), INK, 4, BLUE)
        sheet.text((left + 120, ground + 14), f"{label}: {outside_share(clear):.0%} of the cup outside the body", 20,
                   RED if not clear else INK, anchor="ma")

    sheet.text((1160, 900), "FACING US: let the colour read", 28, bold=True)
    for i, ((purse, coat), label) in enumerate(((MUDDY, "muddy"), (CLEAR, "clear"))):
        x = 1290 + i * 380
        front_view(sheet, x, 1250, purse, coat)
        sheet.text((x, 1264), f"{label}: lightness contrast {contrast(purse, coat):.1f} to 1", 20,
                   RED if label == "muddy" else INK, anchor="ma")

    sheet.text((60, 1340), "CONTRAST OF SPEED: the same distance, a different number of frames", 28, bold=True)
    for i, (name, frames) in enumerate((("Reed", 24), ("Brick", 36), ("Pea", 12))):
        y = 1420 + i * 46
        sheet.text((60, y - 12), f"{name}, {frames} frames", 20)
        sheet.line([(300, y), (1860, y)], SOFT, 2)
        for f in range(0, frames + 1, 2):
            sheet.oval(300 + 1560 * f / frames, y, 6, 6, INK, 2)
    sheet.save("01.contrast.and.silhouette.jpg")

    # checks
    masks = {name: pixels(mask(parts)) for name, parts in CAST.items()}
    names = list(masks)
    worst = max(len(masks[a] & masks[b]) / len(masks[a] | masks[b]) for i, a in enumerate(names) for b in names[i + 1:])
    assert worst < 0.45, f"two silhouettes are too alike: {worst:.2f}"
    shapes = []
    for m in masks.values():
        xs, ys = [p[0] for p in m], [p[1] for p in m]
        shapes.append((max(ys) - min(ys)) / (max(xs) - min(xs)))
    assert max(shapes) / min(shapes) > 2, "heights against widths are too alike"
    assert outside_share(False) < 0.1 < 0.9 < outside_share(True)
    assert contrast(*MUDDY) < 1.5 < 3 < contrast(*CLEAR)
    print(f"checks passed: closest two silhouettes share {worst:.0%}, cup outside {outside_share(False):.0%} "
          f"then {outside_share(True):.0%}, colour contrast {contrast(*MUDDY):.1f} then {contrast(*CLEAR):.1f}")


if __name__ == "__main__":
    main()
