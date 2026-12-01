"""Practice for SK05 the normal walk: contacts first, then the passing position, the down and the up."""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, graph
from walk import ARMS, KEYS, LEG, STRIDE, figure, normal_walk

GREEN = (62, 142, 82)
LOOK = {1: (INK, "contact"), 4: (BLUE, "down"), 7: (RED, "passing"), 10: (GREEN, "up"), 13: (INK, "next contact")}


def main():
    walk = normal_walk()
    sheet = Sheet("The normal walk on 12s", "Contacts first, then the passing position, then the down and the up, "
                  "then the in-betweens.", 1920, 1560)
    for k, n in enumerate(KEYS):
        p, (colour, name) = walk[n - 1], LOOK[n]
        figure(sheet, 220 + k * 370 - p["x"], 490, p, colour)
        sheet.text((220 + k * 370, 515), f"{n}  {name}", 24, colour, True, "ma")
    sheet.line([(70, 494), (1850, 494)], SOFT, 2)
    sheet.text((60, 575), "all thirteen, pulled apart: the heads draw a wave", 22, SOFT)
    heads = []
    for i, p in enumerate(walk):
        colour = LOOK.get(i + 1, (SOFT,))[0]
        head, _ = figure(sheet, 130 + i * 138 - p["x"], 920, p, colour, 0.82)
        heads.append((head[0], head[1] - 34))
        sheet.text((130 + i * 138, 940), str(i + 1), 18, colour, anchor="ma")
    sheet.line([(70, 924), (1850, 924)], SOFT, 2)
    sheet.line(heads, RED, 3)
    heights = [p["height"] for p in walk]
    sheet.text((60, 1000), "hip height on each drawing: lowest on the down, highest on the up", 22, SOFT)
    graph(sheet, 100, 1050, 800, 360, heights, 118, 152, INK, numbers=range(1, 14))
    sheet.text((1020, 1000), "the near arm (black) and the far arm (blue): forward above, back below", 22, SOFT)
    sheet.line([(1020, 1230), (1840, 1230)], SOFT, 1)
    graph(sheet, 1040, 1050, 800, 360, [p["arm"] for p in walk], -45, 45, INK, numbers=range(1, 14))
    graph(sheet, 1040, 1050, 800, 360, [p["other"] for p in walk], -45, 45, BLUE)
    sheet.save("01.normal.walk.jpg")

    # checks
    h = {n: heights[n - 1] for n in KEYS}
    assert h[4] < h[1] < h[7] < h[10], "down, contact, passing, up: lowest to highest"
    assert heights.index(min(heights)) == 3 and heights.index(max(heights)) == 9, "the extremes fall on 4 and 10"
    assert abs(h[1] - h[13]) < 1e-9, "the next contact repeats the first"
    assert all(p["far"] == (STRIDE, 0, 0) for p in walk), "the planted foot stays put"
    for p in walk:
        assert math.hypot(p["x"] - STRIDE, p["height"]) <= LEG + 1e-6, "the leg is never stretched"
    for n, foot in ((1, "far"), (10, "far"), (13, "far")):
        p = walk[n - 1]
        assert math.hypot(p["x"] - p[foot][0], p["height"]) > LEG - 0.3, f"straight leg on {n}"
    for n in (1, 13):
        p = walk[n - 1]
        near_ahead = p["near"][0] - p["far"][0]
        assert near_ahead * p["arm"] < 0, "the arms oppose the legs on the contacts"
    arms = [abs(walk[n - 1]["arm"]) for n in KEYS]
    assert max(arms) == arms[1] and arms[2] < 1e-9 and arms[3] < arms[4], "widest on the down, middle at passing"
    assert walk[6]["near"][0] > STRIDE * 0.8 and walk[6]["near"][1] > 0, "the swinging foot passes on 7"
    print("checks passed: 13 drawings, keys", KEYS, "arms", ARMS)


if __name__ == "__main__":
    main()
