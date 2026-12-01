"""Practice for SK02 weight from timing and spacing: one circle, six different things.

Every panel shows all the drawings of one fall on top of each other, one drawing a frame.
"""
import math

from kit import BLUE, INK, RED, SOFT, Sheet, shade

DROP = 190  # starting height above the floor, the same for every ball


def fall(gravity, keep, speed_x, frames, limit=None):
    """Frame by frame (x, height, upward speed, touching). keep is the share of speed that survives a hit.

    limit caps the falling speed, for something the air holds up.
    """
    x, h, v, out = 0.0, float(DROP), 0.0, []
    for _ in range(frames):
        out.append((x, h, v, h == 0.0))
        v -= gravity
        if limit:
            v = max(v, -limit)
        h += v
        x += speed_x
        if h <= 0:
            h = 0.0
            v = -v * keep if -v * keep > gravity else 0.0
    return out


BALLS = {
    "Small hard ball": dict(run=fall(2.6, 0.80, 13.0, 56), r=15, squash=0.0),
    "Soft cartoon ball": dict(run=fall(2.2, 0.76, 13.0, 56), r=24, squash=0.45),
    "Heavy bowling ball": dict(run=fall(3.4, 0.16, 9.0, 40), r=38, squash=0.04),
    "Light ping pong ball": dict(run=fall(2.4, 0.72, 8.0, 90), r=12, squash=0.0),
    "Bubble": dict(run=fall(0.12, 0.0, 6.0, 120, limit=2.0), r=36, squash=0.06),
}


def shape_at(frame, r, squash):
    """Width and height of the ball. Flat on a hit, long when fast, the area kept."""
    _, _, v, touching = frame
    stretch = 1 - squash if touching else 1 + squash * min(1.0, abs(v) / 24)
    return r / stretch, r * stretch


def panel(sheet, x, y, name, run, r, squash, note, step=1):
    floor = y + 282
    sheet.text((x, y), name, 26, bold=True)
    sheet.text((x + 840, y + 4), note, 20, SOFT, anchor="ra")
    sheet.line([(x, floor), (x + 840, floor)], INK, 3)
    scale = min(1.0, 780 / max(1.0, run[-1][0]))
    for i, frame in enumerate(run):
        rx, ry = shape_at(frame, r, squash)
        px = x + 40 + frame[0] * scale + (14 * math.sin(i * step / 7) if name.startswith("Bubble") and not frame[3] else 0)
        colour = RED if frame[3] else (BLUE if i % 5 == 0 else shade(BLUE, 0.6))
        sheet.oval(px, floor - frame[1] * 0.82 - ry, rx, ry, colour, 2, None)


def bounce_height(run):
    """Highest point after the first hit."""
    first = next(i for i, f in enumerate(run) if f[3])
    return max(f[1] for f in run[first:])


def main():
    sheet = Sheet("Weight comes from timing and spacing", "One circle and one drop height. Red marks the frames on the floor.")
    halved = dict(BALLS["Bubble"], run=BALLS["Bubble"]["run"][::2])
    panels = list(BALLS.items()) + [("Bubble, every other drawing out", halved)]
    for k, (name, b) in enumerate(panels):
        x, y = 60 + (k % 2) * 960, 150 + (k // 2) * 305
        panel(sheet, x, y, name, b["run"], b["r"], b["squash"], f"{len(b['run'])} frames", 2 if "every other" in name else 1)
    sheet.save("02.weight.from.spacing.jpg")

    # checks
    hard, soft, bowl, bubble = (BALLS[n]["run"] for n in ("Small hard ball", "Soft cartoon ball", "Heavy bowling ball", "Bubble"))
    assert bounce_height(hard) > 0.5 * DROP, "the hard ball comes well back up"
    assert bounce_height(bowl) < 0.1 * DROP, "the bowling ball barely leaves the floor"
    landing = lambda run: next(i for i, f in enumerate(run) if f[3])
    assert landing(bubble) > 5 * landing(bowl), "the bubble takes far longer to come down"
    for frame in soft:
        rx, ry = shape_at(frame, 24, 0.45)
        assert abs(rx * ry - 24 * 24) < 1e-6, "squash and stretch keep the area"
    assert len(halved["run"]) * 2 == len(bubble), "half the drawings is half the time"
    assert halved["run"][-1] == bubble[-2] and halved["run"][5] == bubble[10], "the path is unchanged"
    print("checks passed: frames to land", {n: landing(b["run"]) for n, b in BALLS.items()})


if __name__ == "__main__":
    main()
