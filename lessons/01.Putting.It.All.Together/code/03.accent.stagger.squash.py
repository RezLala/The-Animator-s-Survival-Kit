"""Practice for SK01.08 and SK01.11 to SK01.13: weight, accents, stagger exposures, squash and stretch."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, ease, hopper, mix, shade

BEAT = 13        # the frame the sound lands on
EARLY = 3        # how many frames the picture arrives before it (our choice)
# a vibration that creeps from drawing 1 to drawing 8: two steps on, one step back
STAGGER = [1, 3, 2, 4, 3, 5, 4, 6, 5, 7, 6, 8, 7, 8, 8]


def hand_height(frame, arrive):
    """0 = high, 1 = on the table. Lifts first (anticipation), then hits and stays."""
    if frame >= arrive:
        return 1.0
    if frame <= arrive - 4:
        return mix(0.35, 0.0, ease(max(0, frame - 1) / (arrive - 5)))
    return ((frame - (arrive - 4)) / 4) ** 2


def ball(sheet, x, ground, stretch, radius=44, colour=INK, lift=0.0):
    """A ball that keeps its area: what it gains in height it loses in width."""
    ry, rx = radius * stretch, radius / stretch
    sheet.oval(x, ground - ry - lift, rx, ry, colour, 4)
    return math.pi * rx * ry


def main():
    sheet = Sheet("Weight, accents, stagger, squash and stretch", "Same character, same kit. Frames at 24 per second.", 1920, 1700)

    sheet.text((60, 140), "WEIGHT: the heavy lift dips lower first and takes longer", 26, bold=True)
    for col, (name, dip, frames, size) in enumerate((("light", 0.90, 8, 24), ("heavy", 0.62, 16, 44))):
        ground = 420
        left = 80 + col * 960
        sheet.line([(left, ground), (left + 820, ground)], SOFT, 2)
        for k, (squash, arm, high) in enumerate(((1.0, 70, 0), (dip, 40 if dip > 0.8 else 20, 0),
                                                  (mix(dip, 1, 0.5), 30, 0.35), (1.06, -20 if col == 0 else 15, 1))):
            x = left + 90 + k * 205
            parts = hopper(sheet, {"x": x, "lift": 0, "squash": squash, "lean": (1 - squash) * 60 if k < 3 else (-4 if col == 0 else -18),
                                   "arm": arm, "elbow": 20, "nod": 0}, ground)
            hx, hy = parts["hand"]
            sheet.oval(hx + 14, min(ground - size / 2, hy - high * 10), size / 2, size / 2, BLUE, 4)
        sheet.text((left, ground + 18), f"{name}: {frames} frames from the dip to the top", 20)

    sheet.text((60, 500), f"ACCENT: get there early. The sound lands on frame {BEAT}.", 26, bold=True)
    for row, (name, arrive) in enumerate((("arrives on the sound", BEAT), (f"arrives {EARLY} frames early", BEAT - EARLY))):
        base = 680 + row * 190
        sheet.text((60, base - 130), name, 20)
        sheet.line([(60, base), (1860, base)], SOFT, 2)
        for f in range(1, 17):
            x = 110 + (f - 1) * 112
            y = base - 14 - (1 - hand_height(f, arrive)) * 85
            colour = RED if f == arrive else INK
            sheet.line([(x - 42, y - 30), (x - 10, y - 8)], colour, 4)
            sheet.oval(x, y, 16, 13, colour, 4)
            sheet.text((x, base + 8), str(f), 17, RED if f == BEAT else INK, f == BEAT, "ma")
        bx = 110 + (BEAT - 1) * 112
        sheet.line([(bx + 52, base - 110), (bx + 52, base - 20)], RED, 2)
        sheet.text((bx + 62, base - 112), "sound is on 13", 17, RED)

    sheet.text((60, 920), "STAGGER EXPOSURES: shoot the drawings out of order, one frame each", 26, bold=True)
    ox, oy, step, tall = 150, 1180, 76, 190
    for n in range(1, 9):
        y = oy - (n - 1) / 7 * tall
        sheet.line([(ox, y), (ox + 14 * step, y)], shade(SOFT, 0.55), 1)
        sheet.text((ox - 30, y), str(n), 17, anchor="mm")
    pts = [(ox + i * step, oy - (n - 1) / 7 * tall) for i, n in enumerate(STAGGER)]
    sheet.line(pts, RED, 4)
    for i, (x, y) in enumerate(pts):
        sheet.oval(x, y, 8, 8, RED, 3)
        sheet.text((x, oy + 18), str(i + 1), 16, anchor="ma")
    sheet.text((ox, oy + 46), "frame across, drawing up. Order: " + " ".join(map(str, STAGGER)), 20)
    for n in range(1, 9):
        a = math.radians(mix(-8, -62, (n - 1) / 7))
        root = (1420, 1215)
        sheet.line([root, (root[0] + 250 * math.cos(a), root[1] + 250 * math.sin(a))], shade(INK, 0.8 - n * 0.1), 4)
        sheet.text((root[0] + 275 * math.cos(a), root[1] + 275 * math.sin(a)), str(n), 17, anchor="mm")

    sheet.text((60, 1280), "SQUASH AND STRETCH: broad above, subtle below. The ball keeps its area.", 26, bold=True)
    areas = []
    for row, strength in enumerate((1.0, 0.3)):
        ground = 1470 + row * 180
        sheet.line([(60, ground), (1860, ground)], SOFT, 2)
        path = [(1.00, 105), (1.16, 70), (1.34, 20), (0.58, 0), (1.30, 22), (1.10, 72), (1.00, 105)]
        for k, (stretch, lift) in enumerate(path):
            s = 1 + (stretch - 1) * strength
            areas.append(ball(sheet, 200 + k * 250, ground, s, 34, lift=lift * 0.5))
            sheet.text((200 + k * 250 + 66, ground - 22), str(k + 1), 17, SOFT)
    sheet.save("03.accent.stagger.squash.jpg")

    # checks
    assert max(areas) - min(areas) < 1e-6, "area must stay the same"
    assert hand_height(BEAT - EARLY, BEAT - EARLY) == 1.0 and hand_height(BEAT - EARLY - 1, BEAT - EARLY) < 1.0
    assert set(STAGGER) == set(range(1, 9)) and STAGGER[0] == 1 and STAGGER[-1] == 8
    print(f"checks passed: constant area, hit on frame {BEAT - EARLY}, stagger starts on 1 and settles on 8")


if __name__ == "__main__":
    main()
