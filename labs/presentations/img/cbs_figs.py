#!/usr/bin/env python3
"""Figures for the week-10 deck (10_deadline_isolation.md).

    python3 cbs_figs.py       # writes cbs_*.svg here

One CPU, a 10 ms pump loop needing 1.1 ms per period, and a busy-looping hog that
starts at 3 ms. SCHED_DEADLINE tasks run before any SCHED_FIFO task (Linux
scheduling classes); the reservation is 2 ms every 10 ms.
"""
from pathlib import Path

from figlib import C, GRID, INK, MUTED, PANEL, T, line, poly, rect, save, svg, text

HERE = Path(__file__).resolve().parent

PERIOD, C_LOOP, RUNTIME, HOG_START, HORIZON = 10.0, 1.1, 2.0, 3.0, 40.0
X0, SCALE = 280, 22


def sx(ms):
    return X0 + ms * SCALE


def lane(body, y, name, col, segments):
    body.append(text(X0 - 14, y + 26, name, 19, 700, C[col], "end"))
    body.append(line(sx(0), y + 34, sx(HORIZON), y + 34, GRID, 2))
    for a, b in segments:
        body.append(rect(sx(a), y + 6, (b - a) * SCALE, 28, T[col], C[col]))


def axis(body, y):
    for ms in range(0, int(HORIZON) + 1, 10):
        body.append(text(sx(ms), y, f"{ms} ms", 16, 400, MUTED, "middle"))


def hog():
    releases = [k * PERIOD for k in range(int(HORIZON // PERIOD))]
    body, y = [], 20

    body.append(text(X0, y + 24, "loop at FIFO 90, hog at FIFO 95", 22, 700, INK))
    lane(body, y + 40, "pump loop", "c5", [(0, C_LOOP)])
    for t in releases[1:]:
        body.append(text(sx(t + 0.2), y + 68, "✕ miss", 18, 700, C["c5"]))
    lane(body, y + 84, "hog", "c7", [(HOG_START, HORIZON)])
    axis(body, y + 150)

    y += 190
    body.append(text(X0, y + 24, "loop at DEADLINE 2 ms / 10 ms, same hog", 22, 700, INK))
    lane(body, y + 40, "pump loop", "c5", [(t, t + C_LOOP) for t in releases])
    lane(body, y + 84, "hog", "c7", [(max(t + C_LOOP, HOG_START), t + PERIOD) for t in releases])
    by = y + 170
    budget = []
    for t in releases:
        budget += [(t, RUNTIME), (t + C_LOOP, RUNTIME - C_LOOP), (t + PERIOD, RUNTIME - C_LOOP)]
    body.append(text(X0 - 14, by + 6, "loop's budget", 19, 700, C["c6"], "end"))
    body.append(line(sx(0), by + 20, sx(HORIZON), by + 20, GRID, 2))
    body.append(poly([(sx(t), by + 20 - 22 * q) for t, q in budget], C["c6"], 3))
    axis(body, by + 52)
    return svg(sx(HORIZON) + 40, by + 70, body)


MONO = "'DejaVu Sans Mono', 'Courier New', monospace"
HATCH = (f'<defs><pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" '
         f'patternTransform="rotate(45)"><rect width="10" height="10" fill="#fff"/>'
         f'<rect width="4" height="10" fill="{GRID}"/></pattern></defs>')
LOOP, HOG, BUDGET = "c5", "c7", "c6"


def box(x, y, w, h, label, col=None, size=20, sub=""):
    fill, stroke, fg = (T[col], C[col], C[col]) if col else (PANEL, MUTED, INK)
    out = [rect(x, y, w, h, fill, stroke, 2, 10)]
    if sub:
        out.append(text(x + w / 2, y + h / 2 - 4, label, size, 700, fg, "middle"))
        out.append(text(x + w / 2, y + h / 2 + size - 2, sub, size - 4, 400, MUTED, "middle"))
    else:
        out.append(text(x + w / 2, y + h / 2 + size / 3, label, size, 700, fg, "middle"))
    return "\n".join(out)


def mono(x, y, s, size, fill=INK, anchor="start"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="700" '
            f'fill="{fill}" font-family="{MONO}">{s}</text>')


def claim():
    """A priority orders the queue; it doesn't size anyone's share."""
    body = [text(40, 40, "who goes first on core 3", 20, 700, INK)]
    body.append(box(40, 70, 500, 70, "FIFO 95 · someone's service", HOG, 21, "an installer default, a typo, a toolkit"))
    body.append(line(290, 146, 290, 178, INK, 3, arrow=True))
    body.append(text(306, 168, "runs first, for as long as it wants", 17, 700, INK))
    body.append(box(40, 186, 500, 70, "FIFO 90 · pump loop", LOOP, 21, "reviewed, measured, 1.1 ms every 10 ms"))
    body.append(line(290, 262, 290, 294, INK, 3, arrow=True))
    body.append(box(40, 302, 500, 56, "normal tasks: GUI, routing", None, 19))
    x0, x1, y = 640, 1160, 120
    body.append(text(x0, 40, "what core 3 gives each, every second", 20, 700, INK))
    body.append(rect(x0, y, (x1 - x0) * 0.95, 64, T[HOG], C[HOG], 2, 6))
    body.append(text(x0 + 20, y + 41, "the service: 95 %", 21, 700, C[HOG]))
    body.append(rect(x0 + (x1 - x0) * 0.95, y, (x1 - x0) * 0.05, 64, PANEL, MUTED, 2, 0))
    body.append(line(x1 - 13, y + 64, x1 - 13, y + 100, MUTED, 2))
    body.append(text(x1, y + 122, "5 % kept for normal tasks", 17, 400, MUTED, "end"))
    body.append(text(x0, y + 190, "pump loop: 0 ms", 26, 800, C[LOOP]))
    body.append(text(x0, y + 226, "a priority says who goes first,", 19, 400, INK))
    body.append(text(x0, y + 252, "not how much anyone gets", 19, 400, INK))
    return svg(1200, 400, body)


def rules():
    """SCHED_DEADLINE's CBS, Q = 2 ms, T = 10 ms: one job of 3 ms, one late arrival of 1 ms."""
    x0, k = 170, 28
    sx = lambda t: x0 + k * t
    yj, yq0, yq2, yd = 80, 250, 180, 300
    body = [HATCH, text(40, 34, "reservation Q = 2 ms every T = 10 ms (SCHED_DEADLINE: a hard CBS)", 20, 700, INK)]
    body.append(text(x0 - 16, yj + 24, "job", 19, 700, C[LOOP], "end"))
    body.append(line(sx(0), yj + 34, sx(36), yj + 34, GRID, 2))
    for a, b in ((0, 2), (10, 11), (24, 25)):
        body.append(rect(sx(a), yj + 4, (b - a) * k, 30, T[LOOP], C[LOOP], 2, 3))
    body.append(rect(sx(2), yj + 4, 8 * k, 30, "url(#hatch)", MUTED, 2, 3, "6 4"))
    body.append(text(sx(6), yj + 25, "throttled", 16, 700, MUTED, "middle"))
    body.append(text(sx(0), yj - 10, "needs 3 ms", 16, 400, MUTED))
    body.append(text(sx(24), yj - 10, "needs 1 ms", 16, 400, MUTED))
    body.append(text(x0 - 16, yq2 + 6, "budget q", 19, 700, C[BUDGET], "end"))
    body.append(text(x0 - 16, yq2 + 28, "(Q = 2 ms)", 15, 400, MUTED, "end"))
    body.append(line(sx(0), yq0, sx(36), yq0, GRID, 2))
    qy = lambda q: yq0 - (yq0 - yq2) * q / 2
    pts = [(0, 2), (2, 0), (10, 0), (10, 2), (11, 1), (24, 1), (24, 2), (25, 1), (36, 1)]
    body.append(poly([(sx(t), qy(q)) for t, q in pts], C[BUDGET], 4))
    body.append(text(x0 - 16, yd + 6, "deadline d", 19, 700, INK, "end"))
    body.append(line(sx(0), yd, sx(36), yd, GRID, 2))
    for d in (10, 20, 34):
        body.append(line(sx(d), yd - 24, sx(d), yd - 2, INK, 3, arrow=True))
        body.append(text(sx(d), yd + 24, f"{d}", 16, 700, INK, "middle"))
    for t in (0, 10, 20, 30):
        body.append(text(sx(t), yd + 52, f"{t} ms", 15, 400, MUTED, "middle"))
    badges = [(0, yj + 50, "1"), (1, qy(1) - 18, "2"), (10, qy(2) - 18, "3"), (24, qy(2) - 18, "1")]
    for t, y, n in badges:
        body.append(f'<circle cx="{sx(t) + 14:.1f}" cy="{y:.1f}" r="13" fill="{C[BUDGET]}"/>')
        body.append(text(sx(t) + 14, y + 6, n, 16, 800, "#fff", "middle"))
    legend = [("1", "a job wakes an idle server: fresh deadline now + T, full budget Q"),
              ("2", "running spends the budget"),
              ("3", "budget gone: throttled until its period ends, then q = Q, d += T")]
    for i, (n, s) in enumerate(legend):
        y = 380 + i * 30
        body.append(f'<circle cx="54" cy="{y - 6}" r="12" fill="{C[BUDGET]}"/>')
        body.append(text(54, y, n, 15, 800, "#fff", "middle"))
        body.append(text(76, y, s, 18, 400, INK))
    body.append(text(1160, 470, "bandwidth U = Q/T = 20 %: never more, never less", 19, 700, C[BUDGET], "end"))
    return svg(1200, 486, body)


def contract():
    """The call, annotated, and the admission test it triggers."""
    l1 = "taskset -c 3 \\"
    l2 = "chrt -d --sched-runtime 2000000 --sched-deadline 10000000 --sched-period 10000000 0 ./pump_loop"
    body = [rect(40, 24, 1120, 104, "#0f172a", "#0f172a", 0, 12),
            mono(64, 64, l1, 22, "#f8fafc"), mono(64, 106, l2, 18, "#f8fafc")]
    def under(ln, y, size, tok, label, sub, col):
        cw = size * 0.602
        i = ln.index(tok)
        xa, xb = 64 + i * cw, 64 + (i + len(tok)) * cw
        body.append(line(xa, y + 8, xb, y + 8, C[col] if col else "#94a3b8", 3))
        cx = (xa + xb) / 2
        body.append(line(cx, 132, cx, 166, GRID, 2))
        body.append(text(cx, 190, label, 18, 700, C[col] if col else INK, "middle"))
        body.append(text(cx, 212, sub, 16, 400, MUTED, "middle"))
    under(l1, 64, 22, "taskset -c 3", "1. pin first", "core 3, isolated", "c2")
    under(l2, 106, 18, "--sched-runtime 2000000", "2 ms of CPU", "Q, in ns", LOOP)
    under(l2, 106, 18, "--sched-deadline 10000000", "done within 10 ms", "D", None)
    under(l2, 106, 18, "--sched-period 10000000", "every 10 ms", "T", None)
    y, x0, x1 = 300, 260, 1000
    sx = lambda u: x0 + (x1 - x0) * u
    body.append(text(40, y - 26, "admission control: the kernel adds up every reservation on these cores", 19, 700, INK))
    body.append(text(x0 - 14, y + 22, "already", 17, 700, MUTED, "end"))
    body.append(text(x0 - 14, y + 42, "reserved", 17, 700, MUTED, "end"))
    body.append(rect(sx(0), y, sx(0.2) - sx(0), 52, T[LOOP], C[LOOP], 2, 4))
    body.append(text(sx(0.1), y + 32, "pump 20 %", 17, 700, C[LOOP], "middle"))
    body.append(rect(sx(0.2), y, sx(0.6) - sx(0.2), 52, PANEL, MUTED, 2, 4))
    body.append(text(sx(0.4), y + 32, "others 40 %", 17, 700, INK, "middle"))
    body.append(rect(sx(0.6), y, sx(1.05) - sx(0.6), 52, "url(#hatch)", C["c5"], 2, 4, "8 5"))
    body.append(rect(sx(0.66), y + 12, 150, 28, "#fff", "none", 0, 4))
    body.append(text(sx(0.66) + 75, y + 32, "new 45 %", 17, 700, C["c5"], "middle"))
    body.append(line(sx(0.95), y - 12, sx(0.95), y + 64, C["c5"], 3))
    body.append(text(sx(0.95), y + 84, "95 % cap", 16, 700, C["c5"], "middle"))
    body.append(text(1160, y + 22, "refused:", 18, 800, C["c5"], "end"))
    body.append(text(1160, y + 44, "EBUSY", 18, 800, C["c5"], "end"))
    body.append(text(40, y + 124, "runtime ≤ deadline ≤ period, in nanoseconds. Week 6's utilisation test, run at syscall time.",
                     18, 400, INK))
    return svg(1200, y + 140, [HATCH] + body)

if __name__ == "__main__":
    figs = {"cbs_hog.svg": hog, "cbs_claim.svg": claim, "cbs_rules.svg": rules, "cbs_contract.svg": contract}
    for name, fn in figs.items():
        save(HERE, name, fn())
    print(" ".join(figs))
