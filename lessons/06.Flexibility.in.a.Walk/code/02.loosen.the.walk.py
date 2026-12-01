"""SK06.12 to 17 and 23: a front view walk loosened one change at a time. Main things first, lesser things later."""
from kit import INK, RED, SOFT, Sheet
from walk import front

STAGES = ["1  Plain", "2  Shoulders against hips", "3  Bend on the contacts", "4  Break the knee",
          "5  Tilt the head", "6  Delay the head"]


def drawings(stage):
    """Contact, passing, contact. Stage 6 shows five, so that the delay can be seen."""
    sides = [1, 0, -1] if stage < 6 else [1, 0, -1, 0, 1]
    out, last = [], 0
    for i, side in enumerate(sides):
        passing = side == 0
        p = {"rise": 12 if passing else 0, "lift": (1 if i == 1 else -1) if passing else 0, "front": side or 9}
        if stage >= 2:
            p.update(shoulders=13 * side, hips=-13 * side)
        if stage >= 3:
            p["bend"] = 20 * side
        if stage >= 4 and not passing:
            p["knee"] = 22 * side
        if stage >= 5:
            tilt = 18 * side
            p["head"] = last if (stage == 6 and passing) else tilt
            last = p["head"]
        out.append(p)
    return out


def check():
    for stage in range(2, 7):
        a, mid, b = drawings(stage)[:3]
        assert a["hips"] * a["shoulders"] < 0 and b["hips"] * b["shoulders"] < 0
        if stage >= 3:
            assert a["bend"] * b["bend"] < 0 and mid["bend"] == 0
        if stage >= 4:
            assert a["knee"] and b["knee"] and "knee" not in mid
    plain, late = drawings(5), drawings(6)
    assert plain[1]["head"] == 0
    assert late[1]["head"] == late[0]["head"] and late[3]["head"] == late[2]["head"]


def main():
    check()
    sheet = Sheet("Loosen the walk one change at a time", "Each panel keeps the changes before it. Red: passing positions.")
    places = [(60, 460), (680, 460), (1300, 460), (60, 920), (680, 920), (1150, 920)]
    for n, (left, ground) in enumerate(places, 1):
        gap = 170 if n < 5 else 150
        sheet.text((left, ground - 300), STAGES[n - 1], 28, bold=True)
        sheet.line([(left, ground + 12), (left + {5: 440, 6: 730}.get(n, 500), ground + 12)], SOFT, 2)
        for i, p in enumerate(drawings(n)):
            x = left + 70 + i * gap
            front(sheet, x, ground, p, RED if p["lift"] else INK)
            sheet.text((x, ground + 30), "pass" if p["lift"] else "contact", 18, SOFT, anchor="ma")
    sheet.save("02.loosen.the.walk.jpg")


main()
