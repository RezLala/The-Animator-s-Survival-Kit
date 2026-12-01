"""Practice for SK10 getting off the formula: prepare for the preparation, or give no preparation at all."""
import head
from kit import BLUE, INK, RED, SOFT, Sheet, graph

CALM = head.pose(stretch=1.0)

# anticipate the anticipation: a little up, then down, side to side on the way, and up
LIFT = head.pose(stretch=1.18, y=24)
LOW = head.pose(stretch=0.58, y=-34, eyes=0.0)
LEFT = head.pose(stretch=0.78, y=-6, eyes=0.0, x=-14, tilt=-20)
RIGHT = head.pose(stretch=0.9, y=24, eyes=0.0, x=14, tilt=20)
POP = head.pose(stretch=1.75, y=100, mouth=1.0)
HOME = head.pose(stretch=1.06, y=8, mouth=0.35)
TWICE = head.chain([CALM, LIFT, LOW, LEFT, RIGHT, POP, HOME],
                   ([0.55], [0.3, 0.65], [], [], [], [0.5, 0.74, 0.88]))

# no anticipation: straight up, the face unchanged until it is on its way, a small top, a short cushion
LOOKING = head.pose(stretch=1.0, y=0, eyes=0.45, mouth=0.0, tilt=-14)
SHOCK = head.pose(stretch=1.16, y=40, eyes=1.0, mouth=0.4, x=10, tilt=2)
RELAXED = head.pose(stretch=1.04, y=24, eyes=0.85, mouth=0.15, x=8, tilt=0)


def direct():
    drawings, keys = head.chain([LOOKING, SHOCK, RELAXED], ([0.34, 0.67], [0.5, 0.78, 0.92]))
    for d in drawings[:keys[1] - 2]:  # the expression holds while the head starts to travel
        d["eyes"], d["mouth"] = LOOKING["eyes"], LOOKING["mouth"]
    return drawings, keys


def block(sheet, top, title, made, lo, hi):
    drawings, keys = made
    sheet.text((60, top), title, 28, BLUE, True)
    head.strip(sheet, top + 330, drawings, keys)
    sheet.text((60, top + 400), "height, drawing by drawing", 20, SOFT)
    graph(sheet, 130, top + 440, 1710, 150, [d["y"] for d in drawings], lo, hi, RED,
          numbers=list(range(1, len(drawings) + 1)))


def main():
    sheet = Sheet("Ready twice, or not at all", "Two ways off the formula, with our own character.", 1920, 1500)
    block(sheet, 140, "Anticipate the anticipation: up a little, down, side to side, then the pop", TWICE, -34, 100)
    block(sheet, 830, "No anticipation: two in-betweens straight up, then a short cushion back", direct(), -34, 100)
    sheet.save("05.twice.ready.or.not.at.all.jpg")

    # checks
    drawings, keys = TWICE
    y = [d["y"] for d in drawings]
    lift, low = keys[1] - 1, keys[2] - 1
    assert y[lift] > y[0] and y[low] < y[0] and max(y) == POP["y"], "up first, then down, then the top"
    assert drawings[keys[3] - 1]["x"] < 0 < drawings[keys[4] - 1]["x"], "side to side on the way up"
    quiet, at = direct()
    heights = [d["y"] for d in quiet]
    top = at[1] - 1
    assert top == 3, "two in-betweens up"
    assert min(heights) == heights[0], "nothing moves the other way first"
    assert quiet[1]["eyes"] == quiet[0]["eyes"] and quiet[1]["mouth"] == quiet[0]["mouth"]
    assert quiet[top]["eyes"] > quiet[0]["eyes"], "the eyes change on the way up"
    assert 3 <= len(quiet) - 1 - top <= 4, "cushions back in three or four drawings"
    assert heights[top] - heights[0] < (max(y) - y[0]) / 2, "a much smaller move than the cartoon pop"
    for d in drawings + quiet:
        rx, ry = head.radii(d)
        assert abs(rx * ry - head.SIZE ** 2) < 1e-6
    print("checks passed: drawings", len(drawings), len(quiet))


if __name__ == "__main__":
    main()
