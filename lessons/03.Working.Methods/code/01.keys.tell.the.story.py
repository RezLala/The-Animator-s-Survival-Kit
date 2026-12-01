"""Practice for SK03 keys first: three storytelling drawings, then the drawings that have to be there."""
from figure import ANCHORS, EXTREMES, KEYS, draw, scenery, skeleton, LETTER_X, BOX_X
from kit import INK, RED, SOFT, Sheet, shade

SCALE = 0.8
ORIGIN_X = 560


def ring(sheet, x, y, text, colour):
    sheet.oval(x, y, 24, 22, colour, 3, None)
    sheet.text((x, y), text, 20, colour, anchor="mm")


def main():
    sheet = Sheet("Keys tell the story", "Circle only the storytelling drawings. Then add the extremes, "
                  "the drawings that have to be there (mostly contacts).", 1920, 1160)
    top, low = (ORIGIN_X, 550), (ORIGIN_X, 1020)

    sheet.text((60, 140), "1  The keys, as a comic strip would show them", 26, bold=True)
    scenery(sheet, top, SCALE)
    labels = {1: "walks in", 61: "picks up the letter", 97: "posts it"}
    for frame, p in KEYS.items():
        at = draw(sheet, p, top, SCALE)
        x = at["hip"][0]
        ring(sheet, x, 580, str(frame), INK)
        sheet.text((x, 612), labels[frame], 20, SOFT, anchor="ma")

    sheet.text((60, 660), "2  Add the extremes (red, not circled)", 26, bold=True)
    scenery(sheet, low, SCALE, letter=False)
    for p in KEYS.values():
        draw(sheet, p, low, SCALE, shade(INK, 0.45), 3)
    for p in EXTREMES.values():
        draw(sheet, p, low, SCALE, RED, 3)
    last, row = -99, 0
    for frame, p in sorted(ANCHORS.items()):
        x = ORIGIN_X + p["hip"][0] * SCALE
        row = 1 - row if x - last < 52 else 0  # drop crowded numbers onto a second line
        y = 1052 + row * 46
        if frame in KEYS:
            ring(sheet, x, y, str(frame), INK)
        else:
            sheet.text((x, y), str(frame), 20, RED, anchor="mm")
        last = x
    sheet.save("01.keys.tell.the.story.jpg")

    # checks
    assert not set(KEYS) & set(EXTREMES), "a drawing is listed once"
    assert min(ANCHORS) in KEYS and max(ANCHORS) in KEYS, "the story starts and ends on a key"
    assert len(KEYS) == 3 < len(EXTREMES), "few keys, more extremes"
    for f in (1, 13, 25, 37):
        k = skeleton(ANCHORS[f])
        assert k["near_foot"][1] < 0.5 and k["far_foot"][1] < 0.5, "walking extremes are contacts: both feet down"
    pick, post = skeleton(KEYS[61]), skeleton(KEYS[97])
    assert abs(pick["near_hand"][0] - LETTER_X) < 8 and pick["near_hand"][1] < 14, "the hand touches the letter"
    assert abs(post["near_hand"][0] - BOX_X) < 12 and 220 < post["near_hand"][1] < 250, "the hand meets the slot"
    print("checks passed:", len(KEYS), "keys and", len(EXTREMES), "extremes over", max(ANCHORS), "frames")


if __name__ == "__main__":
    main()
