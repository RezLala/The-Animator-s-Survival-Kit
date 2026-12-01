"""Practice for SK11 laying a vibration over an ordinary action: a skid, and a stretch that trembles at the top."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, ease, graph, mix, shade, toward

SKID_LAST = 5
RISE, TOP_FRAMES, FALL = 12, 24, 8  # drawings up (twos), frames trembling (ones), drawings down (twos)
SHAKE = (0.0, 0.015, 0.03, 0.045, 0.06)  # five close drawings under the top of the stretch
ORDER = (4, 2, 3, 1, 4, 2, 3, 0, 4, 1, 3, 2, 4, 0, 3, 1, 4, 2, 3, 0, 4, 1, 3, 2)  # which one on each frame


def skid():
    """1, 1A, 2, 2A ... as (name, travel 0 to 1, side)."""
    out = []
    for n in range(1, SKID_LAST + 1):
        t = (n - 1) / (SKID_LAST - 1)
        out.append((str(n), t, -1))
        if n < SKID_LAST:
            out.append((f"{n}A", t + 0.5 / (SKID_LAST - 1), 1))
    return out


# the two skid poses, measured from the point on the floor under the hips: path -1 and path +1
POSES = {
    -1: {"body": ((-62, -236), (-30, -150)), "front": ((-30, -150), (58, -96), (130, 0), (156, -34)),
         "back": ((-30, -150), (-82, -74), (-14, 0))},
    1: {"body": ((-40, -220), (-20, -136)), "front": ((-20, -136), (80, -72), (162, 0), (176, -42)),
        "back": ((-20, -136), (-98, -92), (-52, 0))},
}


def legs(sheet, x, floor, side, colour=INK, width=5):
    """Hips, a braced leg out in front and a back leg. side picks one of the two paths."""
    for points in POSES[side].values():
        sheet.line([(x + px, floor + py) for px, py in points], colour, width)


def stretch():
    """(amount stretched, frames held) for the whole action."""
    top = 1.0 - max(SHAKE)
    up = [(top * ease(i / (RISE - 1)), 2) for i in range(RISE)]
    shake = [(top + SHAKE[i], 1) for i in ORDER]
    down = [(top * (1 - ease((i + 1) / FALL)), 2) for i in range(FALL)]
    return up + shake + down


def stretcher(sheet, x, y, p, colour=INK, width=5):
    """A sitting up figure stretching: p from 0 (slumped) to 1 (arms high, head back)."""
    neck = (x, y - mix(150, 190, p))
    sheet.line([(x, y), neck], colour, width)
    for side, upper, fore in ((-1, (232, 168), (290, 108)), (1, (-52, 12), (-110, 72))):
        shoulder = (x, neck[1] + 14)
        elbow = toward(*shoulder, mix(*upper, p), 74)
        hand = toward(*elbow, mix(*fore, p), 70)
        sheet.line([shoulder, elbow, hand], colour, width)
        sheet.oval(*hand, 11, 11, colour, 4)
    head = (x - 8 * p, neck[1] - mix(40, 34, p))
    sheet.oval(*head, 34, mix(34, 40, p), colour, width)
    sheet.oval(head[0] - 6, head[1] + 10, 7, mix(2, 20, p), colour, 3, shade(colour, 0.4))


def main():
    sheet = Sheet("Vibration over an action", "Our own figures: the ordinary action carries on, and the shake rides "
                  "on top of it.", 1920, 1980)
    sheet.text((60, 140), "A skid: two paths interleaved while the legs travel", 26, bold=True)
    order = skid()
    for name, t, side in order:
        x = 230 + t * 1380
        colour = INK if side < 0 else RED
        legs(sheet, x, 486, side, colour if side < 0 else shade(colour, 0.45), 4)
        sheet.text((x + 140, 506 + (26 if side > 0 else 0)), name, 20, colour, True, "ma")
    sheet.line([(100, 488), (1860, 488)], SOFT, 3)
    sheet.text((60, 600), "which path, frame by frame (black below, red above)", 20, SOFT)
    graph(sheet, 130, 640, 1710, 90, [s for _, _, s in order], -1.2, 1.2, BLUE,
          numbers=[n for n, _, _ in order])

    sheet.text((60, 830), "A stretch: up on twos, tremble on ones at the top, down on twos", 26, bold=True)
    for i, (p, label) in enumerate(((0.0, "start"), (0.45, "going up"), (1.0 - max(SHAKE), "tremble, low"),
                                    (1.0, "tremble, high"), (0.3, "coming down"))):
        x = 240 + i * 360
        stretcher(sheet, x, 1330, p)
        sheet.text((x, 1360), label, 22, anchor="ma")
    action = stretch()
    track = [p for p, hold in action for _ in range(hold)]
    sheet.text((60, 1450), f"how stretched, frame by frame ({len(track)} frames)", 20, SOFT)
    for value, name in ((1, "full"), (0, "rest")):
        level = 1490 + (1 - value) * 420
        sheet.line([(110, level), (1860, level)], shade(SOFT, 0.5), 2)
        sheet.text((90, level), name, 18, SOFT, anchor="rm")
    graph(sheet, 130, 1490, 1710, 420, track, 0, 1, INK)
    start = 2 * RISE
    sheet.text((130 + 1710 * (start + TOP_FRAMES / 2) / (len(track) - 1), 1620),
               f"{TOP_FRAMES} frames on ones", 20, RED, True, "ma")
    sheet.save("06.vibrate.over.an.action.jpg")

    # checks
    travel = [t for _, t, _ in order]
    assert all(b > a for a, b in zip(travel, travel[1:])), "the skid never stops travelling"
    assert all(a[2] != b[2] for a, b in zip(order, order[1:])), "and changes path every frame"
    holds = [h for _, h in action]
    assert holds == [2] * RISE + [1] * TOP_FRAMES + [2] * FALL
    top = [p for p, h in action if h == 1]
    assert max(top) - min(top) < 0.07, "the shake is small beside the action"
    steps = [b - a for a, b in zip(top, top[1:])]
    assert all(a * b < 0 for a, b in zip(steps, steps[1:])), "it changes direction on every frame"
    assert set(ORDER) == set(range(len(SHAKE))), "all five close drawings are used"
    assert abs(track[-1]) < 1e-9 and track[0] == 0
    print("checks passed: skid", len(order), "stretch", len(track))


if __name__ == "__main__":
    main()
