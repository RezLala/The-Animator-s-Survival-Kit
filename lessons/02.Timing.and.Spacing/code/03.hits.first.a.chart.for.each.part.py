"""Practice for SK02 timing the hits first, then giving each part its own spacing chart.

Top: a drummer's two hits marked on a frame strip. Below: head, hand and tail share
the same thirteen drawings and each follows a different chart.
"""
from kit import BLUE, INK, RED, SOFT, Sheet, ease, mix, shade, toward

DRAWINGS = 13
HITS = (1, 13)  # the frames the stick lands, decided before anything is drawn

CHARTS = {
    "head": [(i / 12) ** 2 for i in range(DRAWINGS)],            # slow away, quick home
    "hand": [ease(ease(i / 12) * 0.5 + i / 24) for i in range(DRAWINGS)],  # eases out and in
    "tail": [i / 12 for i in range(DRAWINGS)],                   # even
}
COLOURS = {"head": RED, "hand": BLUE, "tail": INK}


def pose(index):
    """Where each part is on drawing index (0 to 12)."""
    return {
        "head": mix(100, 62, CHARTS["head"][index]),   # degrees round the neck
        "hand": mix(62, -28, CHARTS["hand"][index]),   # degrees round the shoulder
        "tail": mix(138, 218, CHARTS["tail"][index]),  # degrees round the hip
    }


def creature(sheet, x, y, p, colours, width, k=1.3):
    sheet.oval(x, y, 78 * k, 104 * k, shade(INK, 0.5), 3, None)
    hip, shoulder, neck = (x - 62 * k, y + 60 * k), (x + 52 * k, y - 28 * k), (x, y - 96 * k)
    tail_mid = toward(*hip, p["tail"], 105 * k)
    sheet.line([hip, tail_mid, toward(*tail_mid, p["tail"] - 28, 95 * k)], colours["tail"], width)
    hand = toward(*shoulder, p["hand"], 190 * k)
    sheet.line([shoulder, hand], colours["hand"], width)
    sheet.oval(*hand, 18 * k, 18 * k, colours["hand"], width, None)
    head = toward(*neck, p["head"], 92 * k)
    sheet.oval(*head, 56 * k, 50 * k, colours["head"], width, None)
    sheet.oval(*toward(*head, p["head"] - 70, 64 * k), 11 * k, 11 * k, colours["head"], width, colours["head"])


def main():
    sheet = Sheet("Hits first, then a chart for each part", "The same thirteen drawings. The hand, the head and the tail move through them at different rates.")
    # the frame strip
    sheet.text((100, 150), "1. Time the hits", 28, bold=True)
    for f in range(1, 25):
        x = 100 + (f - 1) * 47
        hit = f in HITS
        sheet.shape([(x, 205), (x + 47, 205), (x + 47, 255), (x, 255)], INK, 2, RED if hit else None)
        sheet.text((x + 23, 230), str(f), 20, (255, 255, 255) if hit else SOFT, hit, "mm")
    sheet.text((1260, 217), "the strip says when; nothing says how yet", 22, SOFT)
    # drawings
    sheet.text((100, 320), "2. Space each part", 28, bold=True)
    x, y = 480, 720
    for i in range(DRAWINGS):
        end = i in (0, DRAWINGS - 1)
        if not end and i % 3:
            continue
        colours = {k: (c if end else shade(c, 0.45)) for k, c in COLOURS.items()}
        creature(sheet, x, y, pose(i), colours, 5 if end else 2)
    for k, (name, chart) in enumerate(CHARTS.items()):
        top = 450 + k * 180
        sheet.chart(1080, top, 740, chart, name + " chart")
        sheet.line([(1080, top - 44), (1160, top - 44)], COLOURS[name], 6)
    sheet.text((100, 1020), "Solid: drawings 1 and 13. Faint: 4, 7 and 10.", 22, SOFT)
    sheet.save("03.hits.first.a.chart.for.each.part.jpg")

    # checks
    for name, chart in CHARTS.items():
        assert len(chart) == DRAWINGS, "every part uses the same drawings"
        assert abs(chart[0]) < 1e-9 and abs(chart[-1] - 1) < 1e-9, name + " starts and arrives together"
        assert all(b > a for a, b in zip(chart, chart[1:])), name + " never goes back"
    charts = list(CHARTS.values())
    apart = [max(abs(a - b) for a, b in zip(c, d)) for i, c in enumerate(charts) for d in charts[i + 1:]]
    assert min(apart) > 0.1, "each pair of parts is clearly apart somewhere on the way"
    hand = [b - a for a, b in zip(CHARTS["hand"], CHARTS["hand"][1:])]
    assert hand[0] < hand[5] > hand[-1], "the hand eases at both ends"
    tail = [b - a for a, b in zip(CHARTS["tail"], CHARTS["tail"][1:])]
    assert max(tail) - min(tail) < 1e-9, "the tail is even"
    assert HITS[1] - HITS[0] + 1 == DRAWINGS, "the drawings fill the time between the hits"
    print("checks passed: widest gaps between parts", [round(v, 2) for v in apart])


if __name__ == "__main__":
    main()
