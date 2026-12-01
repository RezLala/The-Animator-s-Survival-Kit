"""SK06.46 to 53: the weight goes over each foot in turn, soft shapes go against the body, or lead it."""
import math

from kit import BLUE, FILL, INK, RED, SOFT, Sheet, graph, oval_points, smooth
from walk import front


def weight(frame):
    """32 frames, two steps: contacts on 0 and 16, passing positions on 8 and 24. Returns the shift across."""
    return -20 * math.sin(math.tau * frame / 32)


def body(frame):
    return math.sin(math.tau * frame / 12)  # up and down, one 12 frame step


def counter(frame):
    return -body(frame)


def leading(frame):
    return body(frame + 4)  # four frames early


def check():
    assert weight(0) == 0 and weight(8) == -20 and abs(weight(24) - 20) < 1e-9
    assert all(body(f) * counter(f) <= 0 for f in range(24))
    assert all(abs(leading(f) - body(f + 4)) < 1e-12 for f in range(24))


def walker(sheet, x, ground, frame):
    up, soft = 14 * body(frame), 22 * counter(frame)
    hip_y, top = ground - 120 - up, ground - 232 - up
    for dx, c in ((-30, SOFT), (30, INK)):
        step = dx * math.cos(math.tau * frame / 24)
        sheet.line([(x, hip_y), (x + step * 1.4, ground)], c, 4)
    sag = hip_y - 22 - soft
    sheet.shape(smooth([(x - 20, top + 24), (x + 20, top + 30), (x + 62, sag), (x + 22, hip_y + 8),
                        (x - 24, hip_y - 4), (x - 30, top + 60), (x - 20, top + 24)]), INK, 3, FILL)
    sheet.oval(x + 4, top, 24, 24, INK, 3)
    brim = 15 * counter(frame)
    sheet.line(smooth([(x - 44, top - 18 - brim), (x + 4, top - 22), (x + 52, top - 18 - brim)]), RED, 5)
    sheet.oval(x + 4, top - 30, 18, 12, RED, 3)


def main():
    check()
    sheet = Sheet("Weight and counteraction", "Top: the whole weight crosses on every step (front view, 32 frames). "
                  "Below: soft belly and hat brim against the body.")
    for i, (f, name) in enumerate([(0, "contact"), (8, "weight over one foot"), (16, "contact"),
                                   (24, "over the other"), (32, "contact")]):
        x = 200 + i * 380
        passing = f % 16 == 8
        lift = (1 if f == 8 else -1) if passing else 0
        sheet.line([(x, 150), (x, 420)], SOFT, 1)
        shift = weight(f) * 1.0
        front(sheet, x, 420, {"shift": shift, "rise": 12 if passing else 0, "lift": lift,
                              "hips": 12 * weight(f) / 20, "shoulders": -8 * weight(f) / 20, "bend": weight(f) * 0.4},
              RED if passing else INK)
        sheet.oval(x + shift, 292 - (12 if passing else 0), 42, 36, RED if passing else INK, 2, None)
        sheet.text((x, 440), name, 18, SOFT, anchor="ma")
    sheet.line([(60, 803), (1180, 803)], INK, 2)
    for i, f in enumerate([0, 3, 6, 9, 12]):
        x = 150 + i * 232
        walker(sheet, x, 800, f)
        word = {1: "body up", -1: "body down", 0: "level"}[round(body(f))]
        sheet.text((x, 822), word, 20, SOFT, anchor="ma")
    sheet.text((1270, 490), "One part against, one part early", 24, bold=True)
    frames = range(0, 25)
    for fn, colour, y, label in ((body, INK, 540, "body"), (counter, RED, 700, "against: belly, brim"),
                                 (leading, BLUE, 860, "leads by 4 frames")):
        sheet.text((1270, y), label, 20, colour)
        graph(sheet, 1270, y + 34, 590, 80, [fn(f) for f in frames], -1.15, 1.15, colour)
    sheet.save("05.weight.and.counter.jpg")


main()
