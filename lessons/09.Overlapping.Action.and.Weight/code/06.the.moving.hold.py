"""Practice for SK09 the moving hold: take each extreme of a golf swing, push it further,
and cushion into the pushed version instead of stopping dead."""
from kit import BLUE, FILL, INK, RED, SOFT, Sheet, ease, graph, mix, shade, toward

ORDER = ("address", "top of the swing", "hit", "finish")


def pose(hip, chest, hips_up, hands, club):
    """hip and chest: how far across. hips_up: height of the hips. hands: (across, up).
    club: the angle of the club in degrees, 0 to the right, 90 up."""
    return dict(hip=hip, chest=chest, hips_up=hips_up, hands=hands, club=club)


# the four extremes, then the same four pushed further the way each one was going
EXTREMES = (
    pose(0, 0, 130, (0, 130), -90),
    pose(-8, -18, 132, (-74, 240), -342),
    pose(18, 6, 128, (20, 132), -100),
    pose(28, 24, 136, (80, 240), 160),
)
PUSHED = (
    pose(0, 4, 120, (3, 118), -90),
    pose(-12, -30, 135, (-90, 250), -380),
    pose(28, 8, 124, (44, 138), -68),
    pose(38, 40, 140, (98, 250), 198),
)
HELD = {0: 14, 1: 16, 3: 24}  # frames spent at an extreme; the hit is passed straight through
SWINGS = ([0.1, 0.28, 0.5, 0.72, 0.88], [0.08, 0.3, 0.7], [0.4, 0.75])  # spacing between extremes


def between(a, b, t):
    out = {}
    for key, value in a.items():
        if isinstance(value, tuple):
            out[key] = tuple(mix(p, q, t) for p, q in zip(value, b[key]))
        else:
            out[key] = mix(value, b[key], t)
    return out


def swing(moving):
    """One pose a frame, and for each held extreme the frames it covers."""
    frames, holds = [], {}
    for k in range(4):
        if k in HELD:
            count, first = HELD[k], len(frames)
            for i in range(count):
                t = i / (count - 1)
                eased = 1 - (1 - t) ** 2  # cushion: big steps first, tiny ones at the end
                frames.append(between(EXTREMES[k], PUSHED[k], eased) if moving else EXTREMES[k])
            holds[k] = (first, len(frames))
        if k < 3:
            leave = PUSHED[k] if moving else EXTREMES[k]
            arrive = PUSHED[2] if (moving and k + 1 == 2) else EXTREMES[k + 1]
            frames += [between(leave, arrive, t) for t in SWINGS[k]]
            if k + 1 == 2:
                frames.append(arrive)
    return frames, holds


def golfer(sheet, x, floor, p, colour=INK, width=4, fill=FILL):
    def at(u, up):
        return (x + u, floor - up)

    hip = at(p["hip"], p["hips_up"])
    neck = at(p["chest"], p["hips_up"] + 86)
    for side, foot in ((-1, -40), (1, 40)):
        sheet.line([hip, at((foot + p["hip"]) / 2 + side * 6, p["hips_up"] * 0.5), at(foot, 0)], colour, width)
        sheet.line([at(foot, 0), at(foot + side * 20, 0)], colour, width + 1)
    sheet.shape([(neck[0] - 24, neck[1]), (neck[0] + 24, neck[1]), (hip[0] + 15, hip[1]), (hip[0] - 15, hip[1])],
                colour, width, fill)
    head = at(p["chest"] * 1.25, p["hips_up"] + 122)

    def skull():
        sheet.line([neck, head], colour, width)
        sheet.oval(*head, 22, 24, colour, width, fill)

    behind = p["hands"][1] > 200  # high hands carry the club behind the head
    if not behind:
        skull()
    hands = at(*p["hands"])
    for side in (-1, 1):
        shoulder = (neck[0] + side * 22, neck[1] + 6)
        elbow = ((shoulder[0] + hands[0]) / 2 + side * 14, (shoulder[1] + hands[1]) / 2 + 6)
        sheet.line([shoulder, elbow, hands], colour, 3)
    end = toward(*hands, p["club"], 112)
    sheet.line([hands, end], colour, 3)
    sheet.oval(*end, 9, 6, colour, 3, fill and colour)
    sheet.oval(*hands, 7, 7, colour, 3, fill)
    if behind:
        skull()


def main():
    frozen, moving = swing(False), swing(True)
    sheet = Sheet("The moving hold", "Dark: the extreme. Red: the same pose pushed further. Arrive on the dark one "
                  "and cushion on into the red one, so the pose stays alive.", 1920, 1560)
    for k, name in enumerate(ORDER):
        x = 260 + k * 466
        sheet.line([(x - 190, 560), (x + 190, 560)], SOFT, 2)
        sheet.oval(x + 8, 552, 8, 8, SOFT, 2)
        golfer(sheet, x, 560, PUSHED[k], shade(RED, 0.25), 3, None)
        golfer(sheet, x, 560, EXTREMES[k])
        sheet.text((x, 140), f"{k + 1}. {name}", 28, BLUE, True, "ma")
    sheet.text((60, 610), "The last extreme frame by frame (every 3rd frame): it keeps creeping, in smaller and "
               "smaller steps", 28, BLUE, True)
    first, last = moving[1][3]
    shown = list(range(first, last, 3))
    if shown[-1] != last - 1:
        shown.append(last - 1)
    for i, f in enumerate(shown):
        x = 160 + i * 200
        golfer(sheet, x, 990, EXTREMES[3], shade(INK, 0.82), 2, None)
        golfer(sheet, x, 990, moving[0][f])
        sheet.text((x, 1010), f"frame {f - first + 1}", 18, INK, anchor="ma")
    sheet.text((60, 1060), "angle of the club, frame by frame: stopping dead blue, moving hold red", 20, SOFT)
    for frames, colour in ((frozen[0], BLUE), (moving[0], RED)):
        graph(sheet, 100, 1100, 1760, 400, [p["club"] for p in frames], -400, 220, colour)
    sheet.text((100, 1525), f"{len(moving[0])} frames; the holds are {', '.join(str(n) for n in HELD.values())} frames",
               20, INK)
    sheet.save("06.the.moving.hold.jpg")

    # checks
    assert len(frozen[0]) == len(moving[0]), "same timing"
    for k, (first, last) in moving[1].items():
        stop = frozen[0][first:last]
        assert all(p == stop[0] for p in stop), "stopping dead: the same picture again and again"
        path = [p["hands"] for p in moving[0][first:last]]
        steps = [((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(path, path[1:])]
        assert all(s > 0 for s in steps), "no two frames alike"
        assert all(b < a for a, b in zip(steps, steps[1:])), "cushions: every step smaller"
        assert moving[0][first] == EXTREMES[k] and moving[0][last - 1] == PUSHED[k], "from extreme to pushed"
    for k in (1, 2, 3):
        came = PUSHED[k]["club"] - EXTREMES[k]["club"]
        travelled = EXTREMES[k]["club"] - EXTREMES[k - 1]["club"]
        assert came * travelled > 0, "pushed further the way it was going"
    print("checks passed: frames", len(moving[0]))


if __name__ == "__main__":
    main()
