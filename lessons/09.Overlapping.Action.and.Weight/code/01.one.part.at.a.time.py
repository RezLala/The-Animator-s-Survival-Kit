"""Practice for SK09 overlapping action: a dull turn, and a face, moved one part after another."""
import math

from kit import BLUE, FILL, INK, RED, SOFT, Sheet, ease, mix, shade

NAMES = ("shoulders", "head", "left foot", "hips", "right foot")
KEYS = ("shoulders", "head", "left", "hips", "right")
# (first drawing, last drawing) of each part's move
TOGETHER = {k: (1, 10) for k in KEYS}
IN_PARTS = {"shoulders": (1, 7), "head": (4, 10), "left": (7, 13), "hips": (10, 16), "right": (13, 19)}
BLINK = (7, 8)  # the eyes shut in the middle of the head's turn

# the face: how far each part has gone from the quiet face (0) to the surprised one (1)
FACE = ("eye", "nose", "mouth", "hair")
FACE_AT_ONCE = {k: (1, 8) for k in FACE}
EYE_FIRST = {"eye": (1, 5), "nose": (3, 7), "mouth": (5, 9), "hair": (7, 11)}
MOUTH_FIRST = {"mouth": (1, 5), "nose": (3, 7), "eye": (5, 9), "hair": (7, 11)}


def amount(span, drawing):
    first, last = span
    return ease((drawing - first) / (last - first))


def run(plan, count):
    return [{part: amount(span, d) for part, span in plan.items()} for d in range(1, count + 1)]


def person(sheet, x, floor, v, shut=False, colour=INK, scale=1.0):
    """Every part turns on its own, from side on (0) to facing us (1)."""
    s = scale

    def at(u, up):
        return (x + u * s, floor - up * s)

    head, chest, hips = v["head"], v["shoulders"], v["hips"]
    top, bottom = mix(11, 34, chest), mix(10, 20, hips)
    lean = mix(-7, 0, chest)
    for side, key, side_x, front_x in ((-1, "left", -5, -27), (1, "right", 13, 27)):
        f = v[key]
        lift = 14 * math.sin(math.pi * f) if 0 < f < 1 else 0.0
        foot = at(mix(side_x, front_x, f), lift)
        sheet.line([at(side * bottom * 0.7, 118), at(mix(side_x, front_x, f) * 0.8, 60 + lift), foot], colour, 4)
        toe = mix(-30, side * 26, f)
        sheet.line([foot, (foot[0] + toe * s, foot[1])], colour, 5)
    sheet.shape([at(lean - top, 214), at(lean + top, 214), at(bottom, 114), at(-bottom, 114)], colour, 4, FILL)
    for side in (-1, 1):
        hand = at(mix(side * 5, side * (top + 12), chest), 112)
        sheet.line([at(lean + side * top, 208), at(mix(side * 9, side * (top + 14), chest), 160), hand], colour, 3)
    cx, cy = at(lean * 0.4, 250)
    sheet.line([at(lean, 214), (cx, cy)], colour, 4)
    sheet.oval(cx, cy, 26 * s, 30 * s, colour, 4)
    turn = 1 - head
    for side in (-1, 1):
        ex = cx + (side * mix(3, 10, head) - 13 * turn) * s
        if shut:
            sheet.line([(ex - 5 * s, cy - 7 * s), (ex + 5 * s, cy - 6 * s)], colour, 3)
        else:
            sheet.oval(ex, cy - 7 * s, 2.5 * s, 3.5 * s, colour, 1, colour)
    sheet.oval(cx - 29 * turn * s, cy + 4 * s, 9 * s, 7 * s, colour, 3)
    sheet.line([(cx + (-10 - 8 * turn) * s, cy + 16 * s), (cx + (-17 * turn) * s, cy + 20 * s),
                (cx + (10 - 17 * turn) * s, cy + 16 * s)], colour, 3)
    cap = [(cx + 27 * s * math.cos(math.radians(d)), cy - 31 * s * math.sin(math.radians(d))) for d in range(38, 143, 8)]
    sheet.shape(cap, colour, 3, shade(colour, 0.55))
    sheet.line([cap[-1], (cap[-1][0] - 20 * turn * s, cap[-1][1] + 3 * s)], colour, 4)


def face(sheet, x, y, v, colour=INK, scale=1.0):
    """A profile looking right."""
    s = scale

    def at(u, w):
        return (x + u * s, y + w * s)

    eye, nose, mouth, hair = v["eye"], v["nose"], v["mouth"], v["hair"]
    tip = mix(34, 44, nose)
    brow = mix(0, -9, eye)
    sheet.line([at(4, -44), at(16, -26 + brow * 0.4), at(18, -8), at(tip, mix(8, 0, nose)),
                at(18, mix(16, 12, nose))], colour, 4)
    lip, jaw = mix(24, 20, mouth), mix(30, 62, mouth)
    sheet.line([at(18, mix(16, 12, nose)), at(20, 22), at(8, 24)], colour, 4)
    sheet.line([at(8, 25), at(lip, 27 + 26 * mouth), at(lip - 3, jaw + 6), at(-8, jaw + 8), at(-22, 22)], colour, 4)
    sheet.line([at(-6, 24), at(4, 25)], colour, 3)
    h = mix(3, 13, eye)
    ring = [at(2 + 7 * math.cos(math.tau * i / 30), -14 + brow * 0.5 + h * math.sin(math.tau * i / 30)) for i in range(30)]
    sheet.shape(ring, colour, 3, FILL)
    sheet.oval(*at(4, -14 + brow * 0.5), 3 * s, min(3.0, h) * s, colour, 1, colour)
    sheet.line([at(-8, -26 + brow), at(2, -31 + brow * 1.4), at(13, -27 + brow)], colour, 4)
    for i in range(5):
        base = at(-26 + i * 8, -42 - 3 * (i < 3))
        end = (base[0] + mix(-16, 1 + i, hair) * s, base[1] + mix(-5 + i, -34, hair) * s)
        sheet.line([base, end], colour, 3)


def bars(sheet, y, plan, names, keys, count, left, width):
    """When each part is moving, under the drawing it moves on."""
    step = width / count
    for i, (key, name) in enumerate(zip(keys, names)):
        first, last = plan[key]
        row = y + i * 24
        sheet.text((60, row - 10), name, 18)
        sheet.line([(left + step * (first - 0.5), row), (left + step * (last - 0.5), row)], BLUE, 9)


def main():
    sheet = Sheet("One part at a time", "Our own character turns to the front, then reacts with the face. "
                  "Not everything happens at once.", 1920, 2000)
    versions = (("Everything at once: correct, and dull", TOGETHER, 10, 140),
                ("In parts, overlapping: shoulders lead, then head (with a blink), a foot, the hips, the other foot",
                 IN_PARTS, 19, 570))
    for label, plan, count, top in versions:
        sheet.text((60, top), label, 28, BLUE, True)
        step = 1630 / count
        for i, v in enumerate(run(plan, count)):
            x = 230 + step * (i + 0.5)
            shut = plan is IN_PARTS and (i + 1) in BLINK
            person(sheet, x, top + 340, v, shut, scale=min(0.85, step / 105))
            sheet.text((x, top + 360), str(i + 1), 20, RED if shut else INK, shut, "ma")
        if plan is IN_PARTS:
            bars(sheet, top + 405, plan, NAMES, KEYS, count, 230, 1630)
    faces = (("The face from quiet to surprised, all together", FACE_AT_ONCE, 8, 1135),
             ("One thing follows another: eye, nose, mouth, hair", EYE_FIRST, 11, 1420),
             ("Another order: mouth, nose, eye, hair", MOUTH_FIRST, 11, 1705))
    for label, plan, count, top in faces:
        sheet.text((60, top), label, 28, BLUE, True)
        step = 1800 / 11
        for i, v in enumerate(run(plan, count)):
            x = 60 + step * (i + 0.5)
            face(sheet, x, top + 135, v)
            sheet.text((x, top + 225), str(i + 1), 18, INK, anchor="ma")
    sheet.save("01.one.part.at.a.time.jpg")

    # checks
    dull, parts = run(TOGETHER, 10), run(IN_PARTS, 19)
    assert all(len(set(v.values())) == 1 for v in dull), "at once: every part is at the same place on every drawing"
    assert dull[0] == parts[0] and dull[-1] == parts[-1], "both versions start and end alike"
    spans = [IN_PARTS[k] for k in KEYS]
    for a, b in zip(spans, spans[1:]):
        assert a[0] < b[0] < a[1] < b[1], "each part starts after the one before, and before that one has finished"
    assert IN_PARTS["head"][0] < BLINK[0] and BLINK[-1] < IN_PARTS["head"][1], "the blink is inside the head turn"
    for plan, order in ((EYE_FIRST, FACE), (MOUTH_FIRST, ("mouth", "nose", "eye", "hair"))):
        drawings = run(plan, 11)
        started = [next(i for i, v in enumerate(drawings) if v[part] > 0) for part in order]
        assert started == sorted(started) and len(set(started)) == 4, "the parts start in the named order"
        assert drawings[0] == run(FACE_AT_ONCE, 8)[0] and drawings[-1] == run(FACE_AT_ONCE, 8)[-1], "same two faces"
    print("checks passed: drawings", len(dull), len(parts))


if __name__ == "__main__":
    main()
