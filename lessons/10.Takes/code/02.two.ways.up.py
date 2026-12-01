"""Practice for SK10 two ways up: in-between from the squash to the surprise, or pop straight there."""
import head
from kit import BLUE, INK, RED, SOFT, Sheet, graph

SEE = head.pose(stretch=1.0, mouth=0.0)
SQUASH = head.pose(stretch=0.6, y=-32, eyes=0.0)
NOSE_DOWN = head.pose(stretch=0.6, y=-32, eyes=0.0, nose=1.0)
POP = head.pose(stretch=1.7, y=95, mouth=1.0)
SETTLE = head.pose(stretch=1.06, y=8, mouth=0.35)

NAMES = ("down", "up", "settle")
VERSIONS = {
    # the in-betweens carry the head up
    "eased": ("In-betweened up, eased down", (SEE, SQUASH, POP, SETTLE),
              ([0.5], [0.25, 0.5], [0.5, 0.74, 0.88])),
    # nothing between the squash and the top
    "popped": ("Popped: no drawing between the squash and the top, even steps home", (SEE, SQUASH, POP, SETTLE),
               ([0.5, 0.74], [], [0.25, 0.5, 0.75])),
    # the same pop with the nose pushed down, and a slower way home
    "nose": ("Popped with the nose pushed down for more contrast, a little slower home", (SEE, NOSE_DOWN, POP, SETTLE),
             ([0.5, 0.74], [], [0.16, 0.3, 0.6, 0.78, 0.9])),
}


def build(name):
    _, keys, charts = VERSIONS[name]
    return head.chain(list(keys), charts)


def main():
    sheet = Sheet("Two ways up", "The same four keys. What changes is what sits between the squash and the "
                  "surprise.", 1920, 2020)
    for k, (name, (label, _, charts)) in enumerate(VERSIONS.items()):
        top = 130 + k * 620
        drawings, numbers = build(name)
        sheet.text((60, top), label, 28, BLUE, True)
        head.strip(sheet, top + 320, drawings, numbers)
        head.charts_row(sheet, top + 440, numbers, charts, NAMES)
        heights = [d["y"] for d in drawings]
        sheet.text((60, top + 505), "height, drawing by drawing", 18, SOFT)
        graph(sheet, 360, top + 495, 1480, 80, heights, SQUASH["y"], POP["y"], RED if name != "eased" else INK,
              slots=11)
    sheet.save("02.two.ways.up.jpg")

    # checks
    eased, popped, nose = build("eased"), build("popped"), build("nose")
    gap = lambda made: made[1][2] - made[1][1]  # drawings from the squash to the top
    assert gap(eased) == 3, "two in-betweens on the way up"
    assert gap(popped) == gap(nose) == 1, "none: the next drawing is the top"
    for drawings, numbers in (eased, popped, nose):
        for d in drawings:
            rx, ry = head.radii(d)
            assert abs(rx * ry - head.SIZE ** 2) < 1e-6, "same mass"
        top = numbers[2] - 1
        assert drawings[top] == POP and max(d["y"] for d in drawings) == POP["y"]
    jump = lambda made: max(b["y"] - a["y"] for a, b in zip(made[0], made[0][1:]))
    assert jump(popped) > 1.9 * jump(eased), "the pop is one much bigger step"
    drawings, numbers = popped
    home = [d["y"] for d in drawings[numbers[2] - 1:]]
    steps = [a - b for a, b in zip(home, home[1:])]
    assert max(steps) - min(steps) < 1e-9, "even steps home"
    assert len(nose[0]) == 11 and nose[1] == [1, 4, 5, 11]
    assert nose[0][3]["nose"] == 1 and popped[0][3]["nose"] == 0
    print("checks passed: drawings", len(eased[0]), len(popped[0]), len(nose[0]))


if __name__ == "__main__":
    main()
