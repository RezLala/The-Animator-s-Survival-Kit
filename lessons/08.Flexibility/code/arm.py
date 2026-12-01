"""A jointed chain of straight bones: upper arm, forearm and hand, or the three parts of a finger.

Every bone has its own angle in degrees (0 is to the right, 90 is up), so each can move on its own time.
"""
from kit import FILL, INK, ease, mix, toward

ARM = (118, 104, 52)


def joints(root, angles, lengths=ARM):
    """The screen points of the root and the end of every bone."""
    pts = [root]
    for angle, length in zip(angles, lengths):
        pts.append(toward(*pts[-1], angle, length))
    return pts


def timed(a, b, frame, timing):
    """Angles on a frame when each bone has its own (first frame, last frame)."""
    return tuple(mix(p, q, ease((frame - s) / (e - s))) for p, q, (s, e) in zip(a, b, timing))


def arrival(a, b, timing, frames):
    """The first frame on which each bone has reached its end angle."""
    return [next(f for f in range(frames + 1) if abs(timed(a, b, f, timing)[i] - b[i]) < 1e-9)
            for i in range(len(a))]


def draw(sheet, pts, colour=INK, width=4, thick=(17, 13, 10)):
    """Each bone as a narrow outline with a pin at its joint."""
    for (a, b), t in zip(zip(pts, pts[1:]), thick):
        dx, dy = b[0] - a[0], b[1] - a[1]
        long = max(1e-6, (dx * dx + dy * dy) ** 0.5)
        nx, ny = -dy / long * t / 2, dx / long * t / 2
        sheet.shape([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny),
                     (a[0] - nx, a[1] - ny)], colour, width, FILL)
    for p in pts[:-1]:
        sheet.oval(*p, 6, 6, colour, 2, colour)
