"""Practice for SK02.14 and SK02.24 to SK02.26: hook-ups across a cut, a bar sheet, one beat for different walkers."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, curve, mix, shade

BEAT = 12                       # frames between two footfalls: our choice
CYCLE = 2 * BEAT
LAST = 144
# Two shots each: arm angle in degrees on the last frame of shot A and the first frame of shot B,
# and how large the character is drawn in each shot.
CUTS = (
    {"name": "BAD: much the same framing, and the arms have jumped", "a": (-20, 1.0), "b": (55, 1.15)},
    {"name": "GOOD: clearly closer, and the action carries straight on", "a": (-20, 1.0), "b": (-23, 1.9)},
)
# name, height of hip, width of body, head size, first frame of the entrance
WALKERS = (("Reed", 120, 22, 17, 0), ("Brick", 66, 52, 22, 24), ("Pea", 34, 30, 17, 48), ("Heron", 96, 26, 13, 72))
SOUNDS = {0: "tap", 24: "tap", 48: "thud", 72: "tap", 96: "bump", 120: "BANG"}
WORDS = ((6, "open"), (30, "the"), (42, "door"), (78, "a-"), (90, "gain"))


def bouncer(sheet, x, ground, arm, scale):
    hip = ground - 62 * scale
    sheet.line([(x - 18 * scale, ground), (x, hip), (x + 18 * scale, ground)], INK, 4)
    sheet.oval(x, hip - 38 * scale, 26 * scale, 42 * scale)
    sheet.oval(x, hip - 100 * scale, 22 * scale, 22 * scale)
    for side in (-1, 1):
        a = math.radians(arm if side > 0 else 180 - arm)
        start = (x + side * 20 * scale, hip - 55 * scale)
        end = (start[0] + 52 * scale * math.cos(a), start[1] + 52 * scale * math.sin(a))
        sheet.line([start, end], INK, 4)
        sheet.oval(*end, 8 * scale, 8 * scale, INK, 3)


def frame_box(sheet, x, y, w, h):
    sheet.shape([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], INK, 3)


def walker(sheet, x, ground, spec, frame):
    """One walker at a frame. Legs are widest on the beat and pass each other half way between."""
    name, hip, width, head, _ = spec
    phase = (frame % CYCLE) / CYCLE
    spread = math.cos(math.tau * phase)                 # 1 or -1 on a contact, 0 when passing
    rise = (1 - abs(spread)) * 8
    top = ground - hip - rise
    for side, colour in ((-1, shade(INK, 0.5)), (1, INK)):
        foot_x = x + side * spread * hip * 0.34
        lifting = max(0.0, side * math.sin(math.tau * phase))
        foot = (foot_x, ground - lifting * hip * 0.16)
        knee = ((x + foot_x) / 2 + 6 + lifting * 10, mix(top, foot[1], 0.55))
        sheet.line([(x, top), knee, foot, (foot[0] + 12, foot[1])], colour, 4)
    sheet.oval(x, top - width * 0.8, width / 1.6, width)
    sheet.oval(x + 4, top - width * 1.8 - head * 0.8, head, head)


def contact_frames(start):
    return [f for f in range(start, LAST + 1) if f % BEAT == 0]


def main():
    sheet = Sheet("Hook-ups, one beat and a bar sheet", "Our own characters. Frames at 24 per second.", 1920, 1700)
    sheet.text((60, 140), "HOOK-UP: compare the last drawing of one shot with the first of the next", 28, bold=True)
    for col, cut in enumerate(CUTS):
        left = 60 + col * 930
        sheet.text((left, 195), cut["name"], 20, RED if col == 0 else INK, True)
        for i, (key, label) in enumerate((("a", "last frame of shot A"), ("b", "first frame of shot B"))):
            arm, scale = cut[key]
            x = left + i * 430
            frame_box(sheet, x, 230, 400, 300)
            ground = 510 if scale < 1.5 else 650
            if scale < 1.5:
                bouncer(sheet, x + 200, ground, arm, scale)
            else:
                bouncer(sheet, x + 200, ground, arm, 1.6)
                sheet.shape([(x, 532), (x + 400, 532), (x + 400, 670), (x, 670)], SOFT, 0, (247, 244, 236))
                sheet.line([(x, 530), (x + 400, 530)], INK, 3)
            sheet.text((x + 200, 545), f"{label}: arm at {arm} degrees", 18, SOFT, anchor="ma")

    sheet.text((60, 610), "ONE BEAT: different shapes, different heights, every footfall on the same frames", 28, bold=True)
    for col, f in enumerate((72, 78, 84, 90)):
        left, ground = 60 + col * 465, 940
        sheet.line([(left, ground), (left + 430, ground)], SOFT, 2)
        for i, spec in enumerate(WALKERS):
            walker(sheet, left + 55 + i * 108, ground, spec, f)
        sheet.text((left + 215, ground + 14), f"frame {f}: " + ("contact" if f % BEAT == 0 else "passing"), 19, anchor="ma")

    sheet.text((60, 1030), "BAR SHEET: action, dialogue, beat and entrances against the same frame count", 28, bold=True)
    x0, step = 240, 11.2

    def at(f):
        return x0 + f * step

    for f in range(LAST + 1):
        tall = 22 if f % CYCLE == 0 else 14 if f % BEAT == 0 else 6
        sheet.line([(at(f), 1120 - tall), (at(f), 1120)], INK, 2 if f % BEAT == 0 else 1)
    for second in range(LAST // 24 + 1):
        sheet.text((at(second * 24), 1082), str(second), 20, bold=True, anchor="ms")
    rows = ["action", "dialogue", "music beat"] + [w[0] for w in WALKERS]
    for i, name in enumerate(rows):
        y = 1150 + i * 62
        sheet.text((60, y - 11), name, 20)
        sheet.line([(at(0), y + 16), (at(LAST), y + 16)], shade(SOFT, 0.4), 1)
    for f in range(0, LAST + 1, CYCLE):
        sheet.line([(at(f), 1120), (at(f), 1560)], shade(SOFT, 0.4), 1)
    for f, word in SOUNDS.items():
        sheet.line([(at(f) - 7, 1143), (at(f) + 7, 1157)], RED, 3)
        sheet.line([(at(f) - 7, 1157), (at(f) + 7, 1143)], RED, 3)
        sheet.text((at(f) + 14, 1140), word, 18, RED)
    for f, word in WORDS:
        sheet.text((at(f), 1201), word, 20)
    for f in range(0, LAST + 1, BEAT):
        sheet.oval(at(f), 1274, 7, 7, INK, 2, INK if f % CYCLE == 0 else None)
    for i, spec in enumerate(WALKERS):
        y = 1336 + i * 62
        start = spec[4]
        sheet.shape([(at(start), y - 14), (at(start + CYCLE), y - 14), (at(start + CYCLE), y + 14), (at(start), y + 14)],
                    INK, 1, shade(BLUE, 0.35))
        sheet.text((at(start + BEAT), y - 10), "entrance", 17, anchor="ma")
        for f in contact_frames(start + CYCLE):
            sheet.oval(at(f), y, 7, 7, INK, 2, INK)
    sheet.text((60, 1600), "Blue: a walker is arriving, one at a time. After that it joins the repeating "
               f"{CYCLE} frame cycle, a footfall every {BEAT} frames.", 19, SOFT)
    sheet.save("05.hookups.and.timing.jpg")

    # checks
    bad, good = CUTS
    jump = [abs(c["b"][0] - c["a"][0]) for c in CUTS]
    closer = [c["b"][1] / c["a"][1] for c in CUTS]
    assert jump[0] > 40 and jump[1] <= 5, "the good cut must carry the arm on"
    assert closer[0] < 1.3 and closer[1] >= 1.6, "the good cut must change the framing clearly"
    assert all(f % BEAT == 0 for spec in WALKERS for f in contact_frames(spec[4]))
    starts = [spec[4] for spec in WALKERS]
    assert all(b - a >= CYCLE for a, b in zip(starts, starts[1:])), "one entrance at a time"
    assert all(f % BEAT == 0 for f in SOUNDS), "accents sit on the beat"
    print(f"checks passed: cut jumps {jump[0]} then {jump[1]} degrees, {len(WALKERS)} walkers on a {BEAT} frame beat")


if __name__ == "__main__":
    main()
