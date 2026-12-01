"""Practice for SK09 weight: the same round thing picked up twice. Only the action says what it weighs."""
import figure
from kit import BLUE, INK, RED, SOFT, Sheet, graph, shade

SIZE = 36  # the same drawing of a ball both times
DOWN = (-96, SIZE)  # where it lies


def key(name, ball=DOWN, **pose):
    return dict(name=name, pose=figure.pose(**pose), ball=ball)


LIGHT = (
    key("stand"),
    key("reach", hip=(12, 130), lean=146, bulge=6, nod=160, hand=(-82, 54), far=(16, 0)),
    key("hold it out", (-136, 222), hip=(0, 137), lean=90, bulge=-3, nod=100, hand=(-106, 214)),
)
# (spacing chart of the leg, frames each drawing is held, frames the new key is held)
LIGHT_LEGS = (([0.3, 0.7], 2, 4), ([0.25, 0.6, 0.85], 2, 12))

HEAVY = (
    key("stand"),
    key("size it up", hip=(10, 135), lean=104, bulge=12, nod=138, hand=(14, 148)),
    key("get under it", hip=(4, 74), lean=150, bulge=30, nod=178, hand=(-96, 20),
        near=(-34, 0), far=(26, 0)),
    key("heave", (-62, 110), hip=(-4, 96), lean=92, bulge=-24, nod=112, hand=(-72, 82),
        near=(-34, 0), far=(30, 0)),
    key("hug it up", (-66, 142), hip=(-2, 114), lean=100, bulge=16, nod=130, hand=(-74, 112),
        near=(-34, 0), far=(30, 0)),
    key("got it", (-58, 160), hip=(-10, 126), lean=77, bulge=-16, nod=100, hand=(-62, 128),
        near=(-34, 0), far=(30, 0)),
    key("straighten", (-54, 168), hip=(-6, 134), lean=89, bulge=0, nod=96, hand=(-58, 136),
        near=(-34, 0), far=(30, 0)),
)
HEAVY_LEGS = (
    ([0.1, 0.35, 0.65, 0.9], 2, 24),  # think about it
    ([0.08, 0.24, 0.45, 0.68, 0.86], 2, 18),  # bend, and get as close as possible
    ([0.04, 0.12, 0.26, 0.45, 0.68, 0.86], 2, 6),  # it hardly wants to move
    ([0.25, 0.55, 0.82], 2, 4),
    ([0.3, 0.6, 0.85], 2, 4),
    ([0.4, 0.75], 2, 12),
)


def action(keys, legs):
    """Every drawing with its pose and ball, and the number of the drawing on each frame."""
    drawings, frames, numbers = [keys[0]], [1] * 8, [1]
    for a, b, (chart, hold, rest) in zip(keys, keys[1:], legs):
        for t in chart + [1.0]:
            pose = figure.between(a["pose"], b["pose"], t)
            # the ball only moves while the hands are taking it somewhere
            ball = tuple(p + (q - p) * t for p, q in zip(a["ball"], b["ball"]))
            drawings.append(dict(name=b["name"] if t == 1.0 else "", pose=pose, ball=ball))
            frames += [len(drawings)] * (rest if t == 1.0 else hold)
        numbers.append(len(drawings))
    return drawings, frames, numbers


def row(sheet, floor, keys):
    step = 1800 / len(keys)
    for i, k in enumerate(keys):
        x = 60 + step * (i + 0.5) + 40
        sheet.line([(x - 165, floor), (x + 55, floor)], SOFT, 2)
        figure.draw(sheet, x, floor, k["pose"], ball=k["ball"] + (SIZE,))
        sheet.text((x - 40, floor + 22), f"{i + 1}. {k['name']}", 22, INK, anchor="ma")


def main():
    light, heavy = action(LIGHT, LIGHT_LEGS), action(HEAVY, HEAVY_LEGS)
    sheet = Sheet("How heavy is it?", "The ball is drawn the same both times. What the body does before and during "
                  "the lift tells us the weight. The red line is the back.", 1920, 1620)
    sheet.text((60, 140), "Light: walk through it", 28, BLUE, True)
    row(sheet, 470, LIGHT)
    sheet.text((60, 540), "Heavy: size it up, get low, round the back, hollow it, fight it up, then straighten", 28, BLUE, True)
    row(sheet, 900, HEAVY)
    total = len(heavy[1])
    for label, (drawings, frames, _), colour, top, kind in (
            ("height of the ball, frame by frame: light blue, heavy red", light, BLUE, 1050, 0),
            ("", heavy, RED, 1050, 0),
            ("height of the hips, frame by frame, on the same frames", light, BLUE, 1370, 1),
            ("", heavy, RED, 1370, 1)):
        if label:
            sheet.text((60, top - 55), label, 20, SOFT)
        values = [drawings[n - 1]["ball"][1] if kind == 0 else drawings[n - 1]["pose"]["hip"][1] for n in frames]
        low, high = (20, 240) if kind == 0 else (50, 150)
        graph(sheet, 100, top, 1760, 190, values, low, high, colour, slots=total)
    sheet.text((100, 1590), f"light: {len(light[1])} frames    heavy: {total} frames", 22, INK)
    sheet.save("03.how.heavy.is.it.jpg")

    # checks
    first_move = [next(i for i, n in enumerate(f) if d[n - 1]["ball"] != DOWN) for d, f, _ in (light, heavy)]
    assert len(heavy[1]) > 2 * len(light[1]), "the heavy one takes far longer"
    assert first_move[1] > 3 * first_move[0], "and much of that comes before the ball moves"
    assert min(k["pose"]["hip"][1] for k in HEAVY) < 0.6 * min(k["pose"]["hip"][1] for k in LIGHT), "gets low"
    bends = [k["pose"]["bulge"] for k in HEAVY[1:]]
    assert [b > 0 for b in bends[:-1]] == [True, True, False, True, False], "round, rounder, hollow, round, hollow"
    assert bends[-1] == 0, "and straight at the end"
    assert bends[1] > bends[0], "roundest when getting under it"
    assert all(abs(k["pose"]["bulge"]) <= 6 for k in LIGHT), "the light lift hardly changes the back"
    drawings, frames, numbers = heavy
    lift = [drawings[i]["ball"][1] for i in range(numbers[2] - 1, numbers[3])]
    steps = [b - a for a, b in zip(lift, lift[1:])]
    assert steps[0] < steps[1] < steps[2] < steps[3], "the weight starts slowly"
    print("checks passed: frames", len(light[1]), total, "ball first moves on frames",
          [m + 1 for m in first_move])


if __name__ == "__main__":
    main()
