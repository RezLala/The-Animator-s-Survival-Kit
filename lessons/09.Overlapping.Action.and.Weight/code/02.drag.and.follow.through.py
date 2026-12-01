"""Practice for SK09 drag and follow through: the main action arrives first, loose things arrive late,
keep going, and settle."""
import math

from kit import BLUE, FILL, INK, RED, SOFT, Sheet, ease, graph, mix, shade

FRAMES = 48


def head_path(first=4, last=12, frames=FRAMES):
    """The main action, from 0 to 1, eased at both ends."""
    return [ease((f - first) / (last - first)) for f in range(1, frames + 1)]


def trail(lead, pull, drag):
    """A loose part pulled along by a leading one: a weight on a soft spring.

    pull is how hard it is drawn to the leader, drag how quickly it loses its own movement.
    """
    place, speed, out = lead[0], 0.0, []
    for target in lead:
        speed += pull * (target - place) - drag * speed
        place += speed
        out.append(place)
    return out


HEAD = head_path()
JOWLS = trail(HEAD, 0.14, 0.30)
EARS = trail(HEAD, 0.09, 0.22)
RUN = head_path(1, 14)
COAT = trail(RUN, 0.07, 0.20)


def creature(sheet, x, y, head, jowls, ears, reach=92, colour=INK):
    """Our own long eared creature. head is where the main action is; reach turns it into a distance."""
    look = 2 * min(1.0, max(0.0, head)) - 1
    drag_j, drag_e = (jowls - head) * reach, (ears - head) * reach
    # ears hang from the top of the head; their tips are where the ears have got to
    for side in (-1, 1):
        root = (x + side * 30, y - 38)
        middle = (x + side * 50 + drag_e * 0.5, y - 24 - abs(drag_e) * 0.18)
        tip = (x + side * 58 + drag_e, y + 34 - abs(drag_e) * 0.55)
        sheet.shape([(root[0] - 9, root[1]), (middle[0] - 13, middle[1]), (tip[0] - 8, tip[1]),
                     (tip[0] + 8, tip[1] + 4), (middle[0] + 13, middle[1]), (root[0] + 9, root[1])],
                    colour, 3, shade(colour, 0.6))
    sheet.oval(x, y, 44, 40, colour, 4)
    for side in (-1, 1):
        cx = x + side * 24 + drag_j
        sheet.oval(cx, y + 36 - abs(drag_j) * 0.12, 26 + abs(drag_j) * 0.12, 24 - abs(drag_j) * 0.08, colour, 4)
    face = x + look * 20
    for side in (-1, 1):
        sheet.oval(face + side * 13, y - 13, 6, 9, colour, 3)
        sheet.oval(face + side * 13 + look * 2, y - 12, 2.5, 2.5, colour, 1, colour)
    sheet.oval(x + look * 30, y + 14, 17, 12, colour, 3, shade(colour, 0.35))
    sheet.line([(x - 38, y + 74), (x - 60, y + 108)], colour, 4)
    sheet.line([(x + 38, y + 74), (x + 60, y + 108)], colour, 4)


def runner(sheet, x, floor, body, coat, reach=150, colour=INK):
    """A figure running to a stop in a long coat. The hem is where the coat has got to."""
    going = max(0.0, 1.0 - body)  # how much running is left in the body
    lean = 34 * going
    hips = (x, floor - 78)
    neck = (x + lean, floor - 168)
    swing = (coat - body) * reach  # behind the body while negative, past it when positive
    for side in (-1, 1):
        foot = (x + side * (12 + 44 * going), floor - (22 * going if side < 0 else 0))
        sheet.line([hips, (mix(hips[0], foot[0], 0.5) + 12 * going, floor - 40), foot], colour, 4)
        sheet.line([foot, (foot[0] + 18, foot[1])], colour, 5)
    hem_y = floor - 52 - min(44, abs(swing) * 0.42)
    back, front = (x - 30 + swing * 1.15, hem_y), (x + 28 + swing * 0.75, hem_y + 4)
    sheet.shape([(neck[0] - 14, neck[1]), (neck[0] + 14, neck[1]), (x + 20 + lean * 0.3 + swing * 0.2, floor - 100),
                 front, ((back[0] + front[0]) / 2, hem_y + 10), back, (x - 20 + lean * 0.3 + swing * 0.35, floor - 104)],
                colour, 4, shade(colour, 0.65))
    sheet.line([(neck[0], neck[1] + 12), (neck[0] + 24 + 16 * going, neck[1] + 52 - 20 * going)], colour, 4)
    sheet.oval(neck[0] + 4, neck[1] - 26, 22, 22, colour, 4)
    sheet.oval(neck[0] + 28, neck[1] - 22, 7, 6, colour, 3)
    sheet.oval(neck[0] + 12, neck[1] - 31, 2.5, 2.5, colour, 1, colour)


def first_reach(path, goal=0.999):
    """The first frame on which a path has arrived."""
    return next(i for i, v in enumerate(path) if v >= goal) + 1


def settled(path, within=0.02):
    """The first frame after which a path stays within a small distance of the end."""
    late = [i for i, v in enumerate(path) if abs(v - 1) > within]
    return late[-1] + 2 if late else 1


def main():
    sheet = Sheet("Drag and follow through", "The main action arrives first. Whatever is loose arrives late, "
                  "carries on past, and settles.", 1920, 1560)
    sheet.text((60, 140), "A quick turn from left to right: the head arrives, then the cheeks, then the ears", 28, BLUE, True)
    shown = (1, 5, 7, 9, 10, 12, 15, 18, 22, 28, 40)
    for i, f in enumerate(shown):
        x = 130 + i * 166
        creature(sheet, x, 300, HEAD[f - 1], JOWLS[f - 1], EARS[f - 1])
        sheet.text((x, 430), f"frame {f}", 18, RED if f == first_reach(HEAD) else INK, anchor="ma")
    sheet.text((60, 475), "Drawings are centred on the head. Graph: head dark, cheeks blue, ears red; the grey line is the new place.",
               20, SOFT)
    low, high = -0.05, 1.4
    for path, colour in ((HEAD, INK), (JOWLS, BLUE), (EARS, RED)):
        graph(sheet, 130, 515, 1710, 200, path, low, high, colour)
    level = 515 + 200 * (high - 1) / (high - low)
    sheet.line([(130, level), (1840, level)], SOFT, 1)

    sheet.text((60, 790), "Coming to a stop: the body stops, the coat keeps going, swings back and settles", 28, BLUE, True)
    stops = (1, 5, 9, 12, 14, 17, 20, 23, 27, 34, 46)
    for i, f in enumerate(stops):
        x = 130 + i * 164
        runner(sheet, x, 1080, RUN[f - 1], COAT[f - 1])
        sheet.line([(x - 66, 1083), (x + 66, 1083)], SOFT, 2)
        sheet.text((x, 1100), f"frame {f}", 18, RED if f == first_reach(RUN) else INK, anchor="ma")
    sheet.text((60, 1150), "body dark, coat hem blue", 20, SOFT)
    for path, colour in ((RUN, INK), (COAT, BLUE)):
        graph(sheet, 130, 1190, 1710, 280, path, low, high, colour)
    level = 1190 + 280 * (high - 1) / (high - low)
    sheet.line([(130, level), (1840, level)], SOFT, 1)
    sheet.text((130, 1500), f"{FRAMES} frames in each graph, one dot a frame", 20, SOFT)
    sheet.save("02.drag.and.follow.through.jpg")

    # checks
    for lead, loose_parts in ((HEAD, (JOWLS, EARS)), (RUN, (COAT,))):
        arrive = first_reach(lead)
        for part in loose_parts:
            assert all(p <= h + 1e-9 for p, h in zip(part[:arrive - 1], lead[:arrive - 1])), "drags during the move"
            assert first_reach(part) > arrive, "arrives late"
            assert max(part) > 1.05, "keeps going past"
            assert settled(part) <= FRAMES - 3, "and settles"
    assert first_reach(HEAD) < first_reach(JOWLS) < first_reach(EARS), "head, then cheeks, then ears"
    print("checks passed: arrive on", first_reach(HEAD), first_reach(JOWLS), first_reach(EARS),
          "settle on", settled(JOWLS), settled(EARS), settled(COAT))


if __name__ == "__main__":
    main()
