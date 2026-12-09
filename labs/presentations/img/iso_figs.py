#!/usr/bin/env python3
"""Figures for the week-10 deck (10_deadline_isolation.md).

    python3 iso_figs.py       # writes iso_*.svg here
"""
from pathlib import Path

from figlib import C, GRID, INK, MUTED, PANEL, T, line, rect, save, svg, text

HERE = Path(__file__).resolve().parent

LAYERS = [("IRQ affinity", "device interrupts", "c1"),
          ("isolcpus · nohz_full · rcu_nocbs", "other tasks, ticks, RCU", "c6"),
          ("affinity (taskset)", "where the loop may run", "c2"),
          ("SCHED_DEADLINE", "CPU time, by contract", "c3")]


def layers():
    cx, cy, body = 440, 310, []
    for i, (name, stops, col) in enumerate(LAYERS):
        w, h = 820 - i * 150, 580 - i * 130
        x, y = cx - w / 2, cy - h / 2
        body.append(rect(x, y, w, h, T[col] if i == len(LAYERS) - 1 else "none", C[col], 4, 26))
        body.append(text(x + 18, y + 30, name, 22, 700, C[col]))
        body.append(text(x + 18, y + 56, f"stops: {stops}", 19, 400, MUTED))
    body.append(text(cx, cy + 46, "core 3: the pump loop", 26, 700, INK, "middle"))
    body.append(line(1010, 200, cx + 120, cy + 30, C["c5"], 3, "8 6", arrow=True))
    body.append(text(1250, 160, "shared cache and memory bus:", 22, 700, C["c5"], "end"))
    body.append(text(1250, 188, "no layer stops it", 22, 700, C["c5"], "end"))
    return svg(1270, 620, body)


MONO = "'DejaVu Sans Mono', 'Courier New', monospace"
HATCH = (f'<defs><pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" '
         f'patternTransform="rotate(45)"><rect width="10" height="10" fill="#fff"/>'
         f'<rect width="4" height="10" fill="{GRID}"/></pattern></defs>')
LOOP = "c5"


def box(x, y, w, h, label, col=None, size=20, sub=""):
    fill, stroke, fg = (T[col], C[col], C[col]) if col else (PANEL, MUTED, INK)
    out = [rect(x, y, w, h, fill, stroke, 2, 10)]
    if sub:
        out.append(text(x + w / 2, y + h / 2 - 4, label, size, 700, fg, "middle"))
        out.append(text(x + w / 2, y + h / 2 + size - 2, sub, size - 4, 400, MUTED, "middle"))
    else:
        out.append(text(x + w / 2, y + h / 2 + size / 3, label, size, 700, fg, "middle"))
    return "\n".join(out)


def badge(cx, cy, n):
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="15" fill="{INK}"/>\n'
            + text(cx, cy + 6, n, 17, 800, "#fff", "middle"))


def mono(x, y, s, size, fill=INK):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="700" fill="{fill}" '
            f'font-family="{MONO}" xml:space="preserve">{s}</text>')


def doors():
    """What still reaches core 3 once its CPU time is reserved."""
    body = [box(600, 24, 250, 62, "kernel housekeeping", None, 19, "the tick, RCU callbacks"),
            box(880, 24, 260, 62, "device interrupts", "c8", 19, "network, SD card, USB")]
    for i, sub in enumerate(("GUI rendering", "routing", "anything")):
        body.append(box(60 + i * 270, 140, 250, 110, f"core {i}", None, 22, sub))
    body.append(box(870, 140, 270, 110, "core 3", LOOP, 22, "pump loop · DEADLINE 2/10"))
    body.append(rect(60, 300, 1080, 54, "#fff", MUTED, 2, 10))
    body.append(text(560, 324, "shared L2 cache", 20, 700, INK, "middle"))
    body.append(rect(60, 380, 1080, 46, PANEL, MUTED, 2, 10))
    body.append(text(600, 410, "DRAM, one memory bus", 19, 400, MUTED, "middle"))
    body.append(line(1010, 88, 1010, 136, C["c8"], 4, arrow=True))
    body.append(badge(1040, 112, "1"))
    body.append(line(800, 88, 900, 136, INK, 4, arrow=True))
    body.append(badge(830, 124, "2"))
    body.append(line(185, 252, 185, 296, INK, 4, arrow=True))
    body.append(text(198, 284, "thrashes", 16, 700, INK))
    body.append(poly_arrow([(220, 340), (930, 340), (930, 254)]))
    body.append(badge(960, 280, "3"))
    body.append(text(60, 462, "1 and 2 take time slices from core 3; 3 takes none, it only makes "
                     "every instruction slower.", 19, 400, INK))
    return svg(1200, 480, body)


def poly_arrow(pts):
    from figlib import poly
    return poly(pts, C["c7"], 3, dash="8 6", arrow=True)


def recipe():
    """ADR-004 as a card: every line tied to the lab row that justifies it."""
    body = [rect(40, 20, 840, 420, "#fff", MUTED, 2, 14), rect(40, 20, 840, 56, PANEL, MUTED, 2, 14),
            text(64, 56, "ADR-004 · the pump loop's runtime recipe", 22, 800, INK)]
    rows = [("# kernel command line, one reboot", None, None),
            ("isolcpus=3 nohz_full=3 rcu_nocbs=3", "row 5", "c6"),
            ("# every device interrupt off core 3", None, None),
            ("echo 0-2 > /proc/irq/N/smp_affinity_list", "row 6", "c1"),
            ("# the loop: pin, then contract", None, None),
            ("taskset -c 3 chrt -d --sched-runtime 2000000 \\", "rows 3, 5", "c3"),
            ("  --sched-deadline 10000000 --sched-period 10000000 \\", None, None),
            ("  0 ./pump_loop", None, None)]
    y = 112
    for ln, tag, col in rows:
        comment = ln.startswith("#")
        body.append(mono(64, y, ln.replace("&", "&amp;").replace(">", "&gt;").replace("<", "&lt;"), 17,
                         MUTED if comment else INK))
        if tag:
            body.append(rect(744, y - 22, 116, 30, T[col], C[col], 2, 15))
            body.append(text(802, y - 1, tag, 16, 700, C[col], "middle"))
        y += 34 if not comment else 30
    body.append(text(64, y + 26, "measured: 0 misses · max jitter ____ µs, 5 min", 18, 700, INK))
    body.append(rect(744, y + 4, 116, 30, PANEL, MUTED, 2, 15))
    body.append(text(802, y + 25, "row 6", 16, 700, INK, "middle"))
    cx, cy = 1030, 170
    body.append(f'<circle cx="{cx}" cy="{cy}" r="78" fill="#fff" stroke="{INK}" stroke-width="6"/>')
    body.append(rect(cx - 14, cy - 104, 28, 20, INK, INK, 0, 4))
    body.append(f'<path d="M{cx} {cy} L{cx} {cy - 78} A78 78 0 0 1 {cx + 74.2:.1f} {cy - 24.1:.1f} Z" '
                f'fill="{T["c2"]}" stroke="{C["c2"]}" stroke-width="2"/>')
    body.append(line(cx, cy, cx + 50, cy - 40, INK, 5))
    body.append(text(cx, cy + 120, "Edwin's bar:", 21, 800, INK, "middle"))
    body.append(text(cx, cy + 148, "another group replays it", 19, 400, INK, "middle"))
    body.append(text(cx, cy + 174, "in 10 minutes", 19, 400, INK, "middle"))
    return svg(1200, 460, body)


def rtos():
    cols = ["FreeRTOS", "Zephyr", "Linux (the Hub)"]
    rows = [("priorities", [("✓", ""), ("✓", ""), ("✓", "SCHED_FIFO")]),
            ("pin a task to a core", [("✓", "vTaskCoreAffinitySet"), ("✓", "k_thread_cpu_pin"), ("✓", "taskset")]),
            ("a CPU reservation", [("✗", ""), ("✗", ""), ("✓", "SCHED_DEADLINE")])]
    x0, cw, y0, rh = 420, 250, 40, 100
    body = [HATCH]
    for j, c in enumerate(cols):
        body.append(text(x0 + j * cw + cw / 2, y0 + 26, c, 21, 800, INK, "middle"))
    for i, (name, cells) in enumerate(rows):
        y = y0 + 50 + i * rh
        body.append(text(x0 - 24, y + rh / 2 + 7, name, 21, 700, INK, "end"))
        for j, (mark, sub) in enumerate(cells):
            x = x0 + j * cw + 8
            no = mark == "✗"
            body.append(rect(x, y + 6, cw - 16, rh - 12, "url(#hatch)" if no else PANEL, MUTED, 2, 10,
                             "8 6" if no else ""))
            body.append(text(x + (cw - 16) / 2, y + (44 if sub else 58), mark, 30, 800, MUTED if no else INK, "middle"))
            if sub:
                body.append(text(x + (cw - 16) / 2, y + 76, sub, 15, 600, MUTED, "middle"))
    body.append(text(40, y0 + 50 + 3 * rh + 40, "No reservations on the MCU: there you review every task instead. "
                     "The Hub runs code nobody on the team reviewed.", 19, 400, INK))
    return svg(1200, y0 + 50 + 3 * rh + 60, body)


def lab():
    layers = [("DL", "c3"), ("pin", "c2"), ("iso", "c6"), ("IRQ", "c1")]
    rows = [("1", "FIFO 90 on core 3, quiet", "—", (0, 1, 1, 0)),
            ("2", "+ a FIFO 95 hog on core 3", "the hog", (0, 1, 1, 0)),
            ("3", "DEADLINE 2/10 on core 3, same hog", "the hog", (1, 1, 1, 0)),
            ("4", "DEADLINE on shared cores 0–2", "full", (1, 0, 0, 0)),
            ("5", "DEADLINE on isolated core 3", "full", (1, 1, 1, 0)),
            ("6", "row 5 + IRQs moved off core 3", "full", (1, 1, 1, 1))]
    lx = [610, 664, 718, 772]
    body = [text(90, 36, "configuration", 18, 700, MUTED), text(820, 36, "interference", 18, 700, MUTED),
            text(960, 36, "predict", 18, 700, MUTED)]
    for (lab_, col), x in zip(layers, lx):
        body.append(text(x, 36, lab_, 17, 800, C[col], "middle"))
    for i, (n, cfg, inter, on) in enumerate(rows):
        y = 56 + i * 58
        last = n == "6"
        body.append(rect(40, y, 1120, 50, T["c3"] if last else ("#fff" if i % 2 else PANEL), C["c3"] if last else GRID,
                         2, 8))
        body.append(text(64, y + 32, n, 20, 800, INK, "middle"))
        body.append(text(90, y + 32, cfg, 19, 700 if last else 400, INK))
        for (lab_, col), x, v in zip(layers, lx, on):
            fill = C[col] if v else "#fff"
            body.append(f'<circle cx="{x}" cy="{y + 25}" r="11" fill="{fill}" stroke="{C[col]}" stroke-width="2"/>')
        body.append(text(820, y + 32, inter, 18, 400, MUTED))
        body.append(text(960, y + 32, "__ misses · __ µs", 18, 400, INK))
    body.append(text(40, 56 + 6 * 58 + 34, "DL = SCHED_DEADLINE · pin = taskset · iso = isolcpus, nohz_full, rcu_nocbs "
                     "· IRQ = interrupts moved · full = stress-ng --vm 2 + iperf3 on cores 0–2", 15, 400, MUTED))
    body.append(text(40, 56 + 6 * 58 + 60, "Every row: the 10 ms loop, 5 minutes. Row 6 is the number the project inherits.",
                     18, 700, INK))
    return svg(1200, 56 + 6 * 58 + 76, body)

if __name__ == "__main__":
    figs = {"iso_layers.svg": layers, "iso_doors.svg": doors, "iso_recipe.svg": recipe, "iso_rtos.svg": rtos,
            "iso_lab.svg": lab}
    for name, fn in figs.items():
        save(HERE, name, fn())
    print(" ".join(figs))
