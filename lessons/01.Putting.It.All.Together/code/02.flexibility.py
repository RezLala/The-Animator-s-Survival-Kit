"""Practice for SK01.09 and SK01.10: flexibility.

Top: an arm slams down stiffly, all joints together, then with the joints breaking one after another.
Bottom: overlapping action, one thing at a time: eyes, then head, then hair.
"""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, chain, ease, mix, shade

N = 9
LENGTHS = [150, 130, 70]


def arm_angles(i, delays):
    """Each joint swings from raised to flat. A delay holds that joint back by that many drawings."""
    out = []
    for joint, delay in enumerate(delays):
        t = ease(max(0.0, min(1.0, (i - delay) / (N - 1 - max(delays)))))
        out.append(mix([-70, -105, -120][joint], [28, 4, -6][joint], t))
    return out


def eyes_head_hair(i):
    part = lambda start, length: ease(max(0.0, min(1.0, (i - start) / length)))
    return part(0, 2), part(1, 5), part(3, 5)


def face(sheet, x, y, eye, head, hair, colour):
    turn = mix(-1, 1, head)
    tail = mix(1, -1, hair)  # the hair hangs on the side the head has come from
    for j in range(3):
        sheet.line([(x - turn * 20, y - 68 + j * 5), (x + tail * (55 + j * 12), y - 78 + j * 16),
                    (x + tail * (88 + j * 14), y - 26 + j * 28)], colour, 3)
    sheet.oval(x, y, 62, 70, colour, 3)  # filled, so it hides the hair behind it
    nose = x + turn * 62
    sheet.line([(nose - turn * 4, y - 12), (nose + turn * 26, y + 12), (nose - turn * 3, y + 20)], colour, 3)
    ex = x + turn * 24 + mix(-9, 9, eye)
    sheet.oval(ex, y - 18, 5, 8, colour, 3, colour)


def main():
    sheet = Sheet("Flexibility: breaking joints and overlapping action",
                  "Nine drawings each. Light = early, dark = late. Red dot = a joint that moves on that drawing.", 1920, 1500)
    for col, (label, delays) in enumerate((("STIFF: all joints move together", [0, 0, 0]),
                                           ("BREAKING JOINTS: shoulder, then elbow, then wrist", [0, 2, 4]))):
        x = 190 + col * 960
        sheet.text((60 + col * 960, 140), label, 26, bold=True)
        root = (x + 60, 540)
        for i in range(N):
            c = shade(INK, 0.82 * (1 - i / (N - 1)))
            pts = chain(root, LENGTHS, arm_angles(i, delays))
            sheet.line(pts, c, 5)
            sheet.oval(*pts[-1], 11, 11, c, 3, None)
            sheet.text((pts[-1][0] + 16, pts[-1][1] - 10), str(i + 1), 18, c)
        sheet.oval(*root, 14, 14, INK, 4)
        # filmstrip of the same drawings, one at a time
        for i in range(N):
            bx = 90 + col * 960 + i * 94
            pts = chain((bx, 800), [l * 0.22 for l in LENGTHS], arm_angles(i, delays))
            sheet.line(pts, INK, 3)
            moving = arm_angles(i, delays)
            before = arm_angles(max(0, i - 1), delays)
            for j in range(3):
                if abs(moving[j] - before[j]) > 0.5:
                    sheet.oval(*pts[j], 5, 5, RED, 2, RED)
            sheet.number(bx + 20, 880, i + 1)

    sheet.text((60, 960), "OVERLAPPING ACTION: the eyes lead, the head turns, the hair arrives last", 26, bold=True)
    for k, i in enumerate((0, 1, 2, 3, 5, 6, 8)):
        eye, head, hair = eyes_head_hair(i)
        face(sheet, 160 + k * 265, 1180, eye, head, hair, INK)
        sheet.number(160 + k * 265, 1300, i + 1)
    for row, name in enumerate(("eyes", "head", "hair")):
        y = 1370 + row * 42
        sheet.text((60, y - 12), name, 20)
        for i in range(9):
            sheet.oval(200 + i * 190, y, 7, 7, BLUE, 2, BLUE if abs(eyes_head_hair(i)[row] - eyes_head_hair(max(0, i - 1))[row]) > 1e-6 else None)
    for i in range(9):
        sheet.text((200 + i * 190, 1475), str(i + 1), 16, SOFT, anchor="ma")
    sheet.save("02.flexibility.jpg")

    # checks
    assert arm_angles(0, [0, 2, 4]) == arm_angles(0, [0, 0, 0]), "both arms start in the same pose"
    assert all(abs(a - b) < 1e-6 for a, b in zip(arm_angles(N - 1, [0, 2, 4]), [28, 4, -6])), "every joint arrives"
    starts = [next(i for i in range(1, 10) if eyes_head_hair(i)[p] > 0) for p in range(3)]
    assert starts == sorted(starts) and len(set(starts)) == 3, "eyes, head and hair must start one after another"
    print("checks passed: same start, all joints arrive, parts start on drawings", [s + 1 for s in starts])


if __name__ == "__main__":
    main()
