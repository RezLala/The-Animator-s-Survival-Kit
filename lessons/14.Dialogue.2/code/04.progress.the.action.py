"""Practice for SK14.21 to SK14.23 and SK14.25: the same mouth, once staying put and once going somewhere."""
from kit import BLUE, INK, RED, SOFT, Sheet, curve, ease, face, mix, pose, shade

FRAMES = (1, 9, 17, 25, 33, 41)
MOUTH = (0.05, 0.7, 0.2, 0.9, 0.35, 0.6)     # the same openings go into every version
LAST = FRAMES[-1]


def progress(f):
    """0 at the start of the line, 1 at the end, easing out and in."""
    return ease((f - 1) / (LAST - 1))


def place(kind, f):
    """Where the head is: (across, down), in pixels from the start."""
    t = progress(f)
    if kind == "stays":
        return (0.0, 0.0)
    if kind == "leans in":
        return (150 * t, 46 * t)
    return (-110 * t, -58 * t)                # "draws back"


def speaker(sheet, x, ground, across, down, opening, colour=INK, fill=True):
    paper = (255, 253, 248) if fill else None
    hip = (x - 60, ground - 80)
    neck = (x + across, ground - 190 + down)
    head_at = (neck[0] + 8, neck[1] - 44)
    sheet.line(curve(hip, neck, -18), colour, 6)
    sheet.line([(hip[0] - 22, ground), hip, (hip[0] + 30, ground)], colour, 6)
    sheet.line(curve((neck[0] - 6, neck[1] + 18), (neck[0] + 62, neck[1] + 20 + down * 0.3), 22), colour, 4)
    look = pose(turn=0.55, open=opening, brow_l=0.3, brow_r=0.3, lid=0.15)
    face(sheet, head_at[0], head_at[1], 40, look, colour, 3, paper)


def main():
    sheet = Sheet("Progress the action", "Our own character. Every row has exactly the same mouth, drawing for drawing.",
                  1920, 1880)
    rows = (("stays", "STAYS PUT: only the mouth changes", 540),
            ("leans in", "PROGRESSED: leaning in over the whole line", 940),
            ("draws back", "PROGRESSED THE OTHER WAY: drawing up and back", 1340))
    for kind, title, ground in rows:
        sheet.text((60, ground - 345), title, 26, bold=True)
        sheet.line([(60, ground), (1860, ground)], shade(SOFT, 0.4), 2)
        for i, (f, opening) in enumerate(zip(FRAMES, MOUTH)):
            x = 230 + i * 290
            sheet.line([(x + 8, ground), (x + 8, ground - 9)], SOFT, 3)     # the same mark in every box
            speaker(sheet, x, ground, *place(kind, f), opening)
            sheet.text((x, ground + 10), f"frame {f}", 18, SOFT, anchor="ma")

    sheet.text((60, 1405), "PATH OF THE HEAD, all drawings of one version on top of each other", 26, bold=True)
    for col, (kind, _, _) in enumerate(rows):
        x, ground = 300 + col * 650, 1800
        for i, (f, opening) in enumerate(zip(FRAMES, MOUTH)):
            tone = shade(INK, 0.8 - 0.8 * i / (len(FRAMES) - 1))
            speaker(sheet, x, ground, *place(kind, f), opening, tone, i == len(FRAMES) - 1)
        path = []
        for f in range(1, LAST + 1):
            across, down = place(kind, f)
            path.append((x + across + 8, ground - 234 + down - 62))
        sheet.line(path, RED, 3)
        for p in path[::4]:
            sheet.oval(*p, 4, 4, RED, 1, RED)
        sheet.text((x, ground + 24), kind, 24, BLUE, True, anchor="ma")
    sheet.save("04.progress.the.action.jpg")

    # checks
    travel = {kind: abs(complex(*place(kind, LAST)) - complex(*place(kind, 1))) for kind, _, _ in rows}
    assert travel["stays"] == 0 and travel["leans in"] > 100 and travel["draws back"] > 100
    for kind, sign in (("leans in", 1), ("draws back", -1)):
        xs = [place(kind, f)[0] for f in range(1, LAST + 1)]
        assert all(sign * (b - a) >= 0 for a, b in zip(xs, xs[1:])), "it keeps going one way"
    assert len(MOUTH) == len(FRAMES)
    print("checks passed: head travel in pixels", {k: round(v) for k, v in travel.items()})


if __name__ == "__main__":
    main()
