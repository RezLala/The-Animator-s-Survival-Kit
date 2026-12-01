"""Practice for SK10 delaying a part: the round middle does not go when the rest of the body goes."""
import body
import head
from kit import BLUE, INK, RED, SOFT, Sheet, graph, shade

CALM = head.pose(stretch=1.0)
SHUT = head.pose(stretch=0.65, eyes=0.0)
WIDE = head.pose(stretch=1.6, mouth=1.0)
AFTER = head.pose(stretch=1.05, mouth=0.35)
OUT = (215, 235, 325, 305)
FLUNG = (150, 120, 390, 420)
ON_HIPS = (232, 318, 308, 222)

# 1. the middle is pushed the wrong way: up to the neck on the way down, below the hips on the way up
PUSHED = body.chain(
    [body.pose(top=190, hip=90, belly=108, face=CALM),
     body.pose(top=138, hip=62, belly=128, knees=1.0, face=SHUT, arms=OUT),
     body.pose(top=250, hip=124, belly=76, face=WIDE, arms=OUT),
     body.pose(top=192, hip=90, belly=108, face=AFTER, arms=ON_HIPS)],
    ([0.25, 0.5], [0.12, 0.25, 0.5], [0.5, 0.74, 0.88]))

# 2. the middle stays put, drops as the body accents up, then catches up while the feet pedal
LATE = body.chain(
    [body.pose(top=190, hip=90, belly=108, face=CALM),
     body.pose(top=142, hip=66, belly=108, knees=1.0, face=SHUT, arms=OUT),
     body.pose(top=246, hip=118, belly=82, face=WIDE, arms=FLUNG),
     body.pose(top=240, hip=122, belly=168, knees=0.9, lift=46, feet=(34, 0), face=WIDE, arms=FLUNG),
     body.pose(top=232, hip=116, belly=150, knees=0.9, lift=46, feet=(0, 34), face=WIDE, arms=OUT),
     body.pose(top=160, hip=70, belly=100, knees=0.8, face=AFTER, arms=OUT),
     body.pose(top=192, hip=90, belly=108, face=AFTER, arms=ON_HIPS)],
    ([0.5], [0.4], [0.55], [], [0.5], [0.55, 0.82]))


def row(sheet, floor, title, made):
    drawings, keys = made
    sheet.text((60, floor - 450), title, 28, BLUE, True)
    step = 1800 / len(drawings)
    for i, p in enumerate(drawings):
        key = i + 1 in keys
        x = 60 + step * (i + 0.5)
        body.draw(sheet, x, floor, p, INK if key else shade(INK, 0.3), 4 if key else 3,
                  scale=min(1.0, step / 165), mass=RED)
        sheet.text((x, floor + 24), str(i + 1), 26 if key else 20, RED if key else INK, key, "ma")
    sheet.line([(60, floor + 3), (1860, floor + 3)], shade(SOFT, 0.4), 2)
    sheet.text((60, floor + 78), "height drawing by drawing: black shoulders, red middle", 20, SOFT)
    tops = [d["top"] + d["lift"] for d in drawings]
    middles = [d["belly"] + d["lift"] for d in drawings]
    graph(sheet, 130, floor + 120, 1710, 220, tops, 50, 300, INK, numbers=list(range(1, len(drawings) + 1)))
    graph(sheet, 130, floor + 120, 1710, 220, middles, 50, 300, RED)


def main():
    sheet = Sheet("Delay the middle", "Our own figure. Animate the take, then make one part arrive at its own time.",
                  1920, 1850)
    row(sheet, 580, "The middle pushed against the body: up on the way down, down on the way up", PUSHED)
    row(sheet, 1470, "The middle left behind: stays, drops, catches up while the feet pedal, then lands", LATE)
    sheet.save("04.delay.the.middle.jpg")

    # checks
    drawings, keys = PUSHED
    assert keys == [1, 4, 8, 12], "the numbering of the example in the lesson"
    gap = [d["top"] - d["belly"] for d in drawings]
    assert gap[3] < gap[0] / 4, "at the squash the middle is up by the neck"
    assert gap[7] > gap[0] * 2 and drawings[7]["belly"] < drawings[7]["hip"], "at the top it is below the hips"
    assert abs(gap[-1] - gap[0]) < 3, "and it settles where it began"
    assert drawings[3]["belly"] > drawings[0]["belly"] > drawings[7]["belly"], "the opposite way to the shoulders"
    late, at = LATE
    squash, up, air = at[1] - 1, at[2] - 1, at[3] - 1
    assert all(d["belly"] == late[0]["belly"] for d in late[:squash + 1]), "stays put on the anticipation"
    assert late[up]["top"] > late[squash]["top"] and late[up]["belly"] < late[squash]["belly"], "drops on the accent"
    assert late[air]["belly"] > late[up]["belly"] + 60, "catches up"
    assert late[air]["feet"][0] > late[air]["feet"][1] and late[at[4] - 1]["feet"][1] > late[at[4] - 1]["feet"][0]
    assert late[-1]["lift"] == 0 and late[-1]["belly"] == late[0]["belly"]
    print("checks passed: drawings", len(drawings), len(late))


if __name__ == "__main__":
    main()
