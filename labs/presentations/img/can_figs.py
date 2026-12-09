#!/usr/bin/env python3
"""Figures for the week-12 deck (12_can.md). Standard library only.

    python3 can_figs.py       # writes the can_*.svg figures here

Entities keep their course colors (control c5, telemetry c3, display c7, isr c8); the
bus itself is slate, and arbitration takes segment 2's blue (c2), as in the agenda.
"""
import math
from pathlib import Path

from figlib import C, GRID, INK, MUTED, PANEL, T, line, poly, rect, save, svg, text

HERE = Path(__file__).resolve().parent
BUS, BUS_T, WIRE_L, WATER = "#334155", "#e2e8f0", "#94a3b8", "#38bdf8"
MONO = "'DejaVu Sans Mono', Consolas, monospace"
HATCH = ('<defs><pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" '
         'patternTransform="rotate(45)"><rect width="9" height="9" fill="#f1f5f9"/>'
         f'<line x1="0" y1="0" x2="0" y2="9" stroke="{WIRE_L}" stroke-width="4"/></pattern></defs>')

BITRATE = 500_000
TAU_US = 1e6 / BITRATE


def frame_bits(data_bytes, extended=False):
    """Worst-case bits of a frame with bit stuffing (Davis et al. 2007, eq. 1)."""
    g = 54 if extended else 34
    return g + 8 * data_bytes + 13 + (g + 8 * data_bytes - 1) // 4


def can_response_us(c_us, b_max_us, hp=()):
    """Sufficient CAN RTA, no jitter: hp = [(C_k, T_k)] of higher-priority frames, in µs."""
    w = b_max_us
    while True:
        nxt = b_max_us + sum(-(-(w + TAU_US) // t) * c for c, t in hp)
        if nxt == w:
            return w + c_us
        w = nxt


C1_US = frame_bits(1) * TAU_US
C8_US = frame_bits(8) * TAU_US
R_ESTOP_US = can_response_us(C1_US, C8_US)


def mono(x, y, s, size=22, weight=700, fill=INK, anchor="middle"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" font-family="{MONO}">{s}</text>')


def badge(x, y, n, r=17):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{INK}"/>'
            + text(x, y + 7, n, 20, 800, "#fff", "middle"))


def bracket(x1, x2, y, col, up=False, tick=10):
    d = -tick if up else tick
    return poly([(x1, y - d), (x1, y), (x2, y), (x2, y - d)], col, 2)


def pair(x1, x2, ym, half, amp=11, period=46, straight=40, ramp=30, sw=4):
    """CANH over CANL: apart at the ends, twisted in the middle."""
    lines = []
    for sign, col in ((-1, BUS), (1, WIRE_L)):
        pts = []
        n = max(2, int((x2 - x1) / 2))
        for i in range(n + 1):
            x = x1 + (x2 - x1) * i / n
            w = min(1, max(0, (min(x - x1, x2 - x) - straight) / ramp))
            s = half * (1 - w) + amp * math.sin(2 * math.pi * (x - x1) / period) * w
            pts.append((x, ym + sign * s))
        lines.append(poly(pts, col, sw))
    return lines


def resistor(x, y1, y2, label="120 Ω", side=1):
    a, b = y1 + (y2 - y1) * 0.22, y2 - (y2 - y1) * 0.22
    pts = [(x, y1), (x, a)] + [(x + (9 if i % 2 else -9), a + (b - a) * (i + 0.5) / 6) for i in range(6)]
    pts += [(x, b), (x, y2)]
    return [poly(pts, INK, 3),
            text(x + side * 16, (y1 + y2) / 2 + 6, label, 17, 700, INK, "start" if side > 0 else "end")]


def gauge(cx, cy, r):
    p = lambda a, rr=r: (cx + rr * math.cos(math.radians(a)), cy - rr * math.sin(math.radians(a)))
    (x1, y1), (x2, y2), (x3, y3) = p(210), p(-30), p(30)
    nx, ny = p(8, r - 10)
    return [f'<path d="M{x1:.1f} {y1:.1f} A{r} {r} 0 1 1 {x2:.1f} {y2:.1f}" fill="none" stroke="{GRID}" '
            f'stroke-width="11" stroke-linecap="round"/>',
            f'<path d="M{x3:.1f} {y3:.1f} A{r} {r} 0 0 1 {x2:.1f} {y2:.1f}" fill="none" stroke="{C["c5"]}" '
            f'stroke-width="11" stroke-linecap="round"/>',
            line(cx, cy, nx, ny, INK, 4),
            f'<circle cx="{cx}" cy="{cy}" r="7" fill="{INK}"/>']


def pump(cx, cy, r):
    out = [rect(cx, cy - r, r + 60, 24, PANEL, INK, 3),
           f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PANEL}" stroke="{INK}" stroke-width="3"/>']
    for k in range(5):
        a = math.radians(72 * k)
        x1, y1 = cx + 9 * math.cos(a), cy + 9 * math.sin(a)
        qx, qy = cx + 0.7 * r * math.cos(a + 0.15), cy + 0.7 * r * math.sin(a + 0.15)
        x2, y2 = cx + (r - 9) * math.cos(a + 0.8), cy + (r - 9) * math.sin(a + 0.8)
        out.append(f'<path d="M{x1:.1f} {y1:.1f} Q{qx:.1f} {qy:.1f} {x2:.1f} {y2:.1f}" fill="none" '
                   f'stroke="{MUTED}" stroke-width="4" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="{INK}"/>')
    for k, (dx, dy) in enumerate(((0, 0), (14, 30), (-4, 58))):
        x, y = cx + r + 68 + dx, cy - r + 26 + dy
        out.append(f'<path d="M{x} {y - 11} Q{x + 9} {y + 2} {x} {y + 7} Q{x - 9} {y + 2} {x} {y - 11} Z" '
                   f'fill="{WATER}"/>')
    return out


def hook():
    b = []
    nx, ny, nw, nh = 30, 140, 270, 220
    b.append(rect(nx, ny, nw, nh, PANEL, INK, 2, 16))
    b.append(text(nx + nw / 2, ny + 36, "Control node", 26, 800, INK, "middle"))
    b.append(text(nx + nw / 2, ny + 62, "ESP32-S3 · Zephyr", 18, 400, MUTED, "middle"))
    b += gauge(nx + nw / 2, ny + 140, 46)
    b.append(text(nx + nw / 2, ny + 206, "overpressure: e-stop!", 19, 800, C["c5"], "middle"))
    hx, hw = 660, 270
    b += pair(nx + nw, hx, ny + 110, 14, straight=20)
    b.append(text((nx + nw + hx) / 2, ny + 70, "CAN bus", 22, 800, BUS, "middle"))
    b.append(text((nx + nw + hx) / 2, ny + 170, "the wire: ? ms", 26, 800, C["c5"], "middle"))
    b.append(rect(hx, ny, hw, nh, PANEL, INK, 2, 16))
    b.append(text(hx + hw / 2, ny + 36, "Hub", 26, 800, INK, "middle"))
    b.append(text(hx + hw / 2, ny + 62, "Raspberry Pi 4 · PREEMPT_RT", 16, 400, MUTED, "middle"))
    b.append(rect(hx + 35, ny + 95, hw - 70, 46, T["c5"], C["c5"], 2, 23))
    b.append(text(hx + hw / 2, ny + 125, "interlock thread", 20, 800, C["c5"], "middle"))
    b.append(text(hx + hw / 2, ny + 190, "+ GUI, routing, Linux", 18, 400, MUTED, "middle"))
    px = 1040
    b.append(line(hx + hw, ny + 110, px - 62, ny + 110, INK, 3, arrow=True))
    b.append(text((hx + hw + px - 60) / 2, ny + 98, "GPIO", 17, 700, MUTED, "middle"))
    b += pump(px, ny + 110, 56)
    b.append(text(px, ny + 200, "pump", 22, 800, INK, "middle"))
    y = 70
    b.append(bracket(nx, px + 56, y, C["c5"], tick=14))
    b.append(text((nx + px) / 2, y - 18, "≤ 20 ms, end to end", 32, 800, C["c5"], "middle"))
    return svg(1200, 380, b)


def topology(faults=False):
    b = [HATCH]
    yH, yL, ym = 220, 290, 255
    sx, tx, hx, px = 30, 300, 830, 1040
    b.append(rect(sx, 110, 200, 240, PANEL, INK, 2, 14))
    b.append(text(sx + 100, 150, "ESP32-S3", 24, 800, INK, "middle"))
    b.append(text(sx + 100, 174, "Control node", 18, 400, MUTED, "middle"))
    b.append(text(sx + 190, yH + 6, "GPIO10 TX", 16, 700, INK, "end"))
    b.append(text(sx + 190, yL + 6, "GPIO11 RX", 16, 700, INK, "end"))
    b.append(line(sx + 200, yH, tx, yH, INK, 3))
    b.append(line(sx + 200, yL, tx, yL, INK, 3))
    b.append(rect(tx, 170, 160, 160, PANEL, INK, 2, 10))
    b.append(text(tx + 80, 198, "SN65HVD230", 17, 800, INK, "middle"))
    b.append(text(tx + 10, yH + 6, "CTX", 15, 700, MUTED))
    b.append(text(tx + 10, yL + 6, "CRX", 15, 700, MUTED))
    b.append(text(tx + 150, yH + 6, "H", 16, 800, BUS, "end"))
    b.append(text(tx + 150, yL + 6, "L", 16, 800, WIRE_L, "end"))
    b += pair(tx + 160, hx, ym, (yL - yH) / 2, amp=13, straight=60, ramp=40)
    for rx in (tx + 195, hx - 35):
        b += resistor(rx, yH, yL, label="")
        b.append(text(rx, yH - 14, "120 Ω", 17, 800, INK, "middle"))
    b.append(rect(hx, 170, 160, 160, PANEL, INK, 2, 10))
    b.append(text(hx + 80, 198, "CAN HAT", 18, 800, INK, "middle"))
    b.append(text(hx + 80, 220, "MCP2515", 15, 400, MUTED, "middle"))
    b.append(text(hx + 12, yH + 6, "H", 16, 800, BUS))
    b.append(text(hx + 12, yL + 6, "L", 16, 800, WIRE_L))
    b.append(line(hx + 160, ym - 18, px - 2, ym - 18, INK, 2, arrow=True))
    b.append(line(px, ym + 18, hx + 162, ym + 18, INK, 2, arrow=True))
    b.append(text((hx + 160 + px) / 2, ym - 30, "SPI", 15, 700, MUTED, "middle"))
    b.append(text((hx + 160 + px) / 2, ym + 44, "IRQ", 15, 700, MUTED, "middle"))
    b.append(rect(px, 110, 140, 240, PANEL, INK, 2, 14))
    b.append(text(px + 70, 150, "Pi 4", 24, 800, INK, "middle"))
    b.append(text(px + 70, 174, "Hub", 18, 400, MUTED, "middle"))
    b.append(poly([(sx + 100, 350), (sx + 100, 395), (px + 70, 395), (px + 70, 350)], MUTED, 2, dash="8 6"))
    b.append(text((sx + px) / 2 + 50, 388, "GND, shared", 16, 700, MUTED, "middle"))
    if not faults:
        for k, gx in enumerate((560, 680)):
            b.append(rect(gx - 50, 60, 100, 60, "#fff", MUTED, 2, 10, dash="6 5"))
            b.append(text(gx, 97, "node " + "23"[k], 18, 700, MUTED, "middle"))
            b.append(line(gx, 120, gx, ym - 12, MUTED, 2, dash="6 5"))
        b.append(text(760, 82, "more nodes:", 17, 700, MUTED))
        b.append(text(760, 104, "short stubs, anywhere", 17, 400, MUTED))
        b.append(text(620, 450, "both 120 Ω in parallel: with power off, H–L reads ≈ 60 Ω", 21, 700, INK, "middle"))
        return svg(1200, 470, b)
    b.append(badge(tx + 195, 165, "1"))
    b.append(badge(hx - 35, 165, "1"))
    b.append(badge(sx + 250, 255, "2"))
    b.append(badge(sx + 34, 320, "3"))
    notes = ("no 120 Ω at one end: with power off, H–L must read ≈ 60 Ω",
             "TX and RX swapped: candump on the Pi stays silent",
             "the sample left in loopback: it talks to itself, never the bus")
    for k, s in enumerate(notes):
        y = 440 + k * 38
        b.append(badge(60, y - 7, str(k + 1), 15))
        b.append(text(88, y, s, 20, 700, INK))
    return svg(1200, 540, b)


def compare():
    b = []
    for k, (title, who, worst, col) in enumerate((
            ("UART", "2 nodes, wired", "bounded", MUTED),
            ("Wi-Fi", "contention, random backoff", "unbounded", MUTED),
            ("CAN", "the ID decides, bit by bit", "analyzable", C["c2"]))):
        x = 20 + k * 395
        b.append(rect(x, 20, 370, 330, "#fff" if k < 2 else T["c2"], col, 3 if k == 2 else 2, 16))
        b.append(text(x + 185, 64, title, 30, 800, INK if k < 2 else C["c2"], "middle"))
        cy = 160
        if k == 0:
            for dx in (-110, 60):
                b.append(rect(x + 185 + dx, cy - 35, 50, 70, PANEL, INK, 2, 8))
            b.append(line(x + 125, cy - 12, x + 245, cy - 12, INK, 3, arrow=True))
            b.append(line(x + 245, cy + 12, x + 125, cy + 12, INK, 3, arrow=True))
        elif k == 1:
            for dx in (-120, 0, 120):
                b.append(rect(x + 185 + dx - 22, cy + 5, 44, 44, PANEL, INK, 2, 8))
                for rr in (16, 28):
                    b.append(f'<path d="M{x + 185 + dx - rr:.1f} {cy - 5} A{rr} {rr} 0 0 1 '
                             f'{x + 185 + dx + rr:.1f} {cy - 5}" fill="none" stroke="{MUTED}" stroke-width="3"/>')
            b.append(text(x + 185, cy - 50, "✕ collision ✕", 20, 800, C["c5"], "middle"))
        else:
            b += pair(x + 30, x + 340, cy + 20, 0, amp=8, straight=0, ramp=24, sw=3)
            for dx in (-120, -40, 40, 120):
                b.append(rect(x + 185 + dx - 22, cy - 60, 44, 44, PANEL, INK, 2, 8))
                b.append(line(x + 185 + dx, cy - 16, x + 185 + dx, cy + 12, INK, 2))
        b.append(text(x + 185, 262, who, 20, 400, INK, "middle"))
        b.append(text(x + 185, 312, "worst case: " + worst, 22, 800, col if k == 2 else INK, "middle"))
    return svg(1200, 370, b)


def j1939():
    ident = 0x0CF00400
    bits = [(ident >> (28 - i)) & 1 for i in range(29)]
    groups = (("priority", 3, C["c2"], T["c2"], "3"), ("EDP", 1, MUTED, PANEL, "0"), ("DP", 1, MUTED, PANEL, "0"),
              ("PDU format", 8, BUS, BUS_T, "0xF0"), ("PDU specific", 8, BUS, BUS_T, "0x04"),
              ("source", 8, MUTED, PANEL, "0x00"))
    x0, cw, y = 60, 37, 110
    b = [mono(x0, 50, "ID 0x0CF00400", 28, 800, INK, "start"),
         text(x0 + 290, 50, "29-bit ID, SAE J1939", 20, 400, MUTED)]
    i = 0
    spans = {}
    for name, n, col, tint, val in groups:
        xs = x0 + i * cw
        for j in range(n):
            b.append(rect(xs + j * cw, y, cw, 50, tint, col, 2))
            b.append(mono(xs + j * cw + cw / 2, y + 34, str(bits[i + j]), 22, 700, INK))
        xe = xs + n * cw
        spans[name] = (xs, xe)
        b.append(bracket(xs + 3, xe - 3, y + 66, col))
        b.append(text((xs + xe) / 2, y + 96, name, 17 if n < 3 else 19, 700, col, "middle"))
        b.append(mono((xs + xe) / 2, y + 126, val, 20, 700, INK))
        i += n
    px1, px2 = spans["priority"]
    b.append(line(px1 + 55, y - 40, px1 + 55, y - 6, C["c2"], 3, arrow=True))
    b.append(text(px1 + 75, y - 22, "sent first: arbitration compares these bits before any other", 18, 700, C["c2"]))
    a, _ = spans["PDU format"]
    _, e = spans["PDU specific"]
    y2 = y + 160
    b.append(bracket(a, e, y2, BUS))
    b.append(text((a + e) / 2, y2 + 32, "PGN 61444 (EEC1): engine speed, torque", 20, 800, BUS, "middle"))
    s1, s2 = spans["source"]
    b.append(bracket(s1, s2, y2, MUTED))
    b.append(text((s1 + s2) / 2, y2 + 32, "the engine ECU", 21, 800, MUTED, "middle"))
    b.append(bracket(px1, px2, y2, C["c2"]))
    b.append(text(px1, y2 + 32, "0 urgent … 7 least", 19, 800, C["c2"]))
    return svg(1200, y2 + 50, b)


def differential():
    bits = [1, 1, 0, 1, 0, 0, 1, 0, 1, 1]
    x0, bw = 250, 86
    xe = x0 + bw * len(bits)
    vy = lambda v: 300 - v * 44
    dy = lambda v: 470 - v * 46

    def dom(t):
        i = min(int(t), len(bits) - 1)
        now = 1.0 if bits[i] == 0 else 0.0
        prev = 1.0 if i > 0 and bits[i - 1] == 0 else 0.0
        f = min(1.0, (t - i) / 0.07)
        return prev + (now - prev) * f

    noise = lambda t: (0.5 * math.sin(2 * math.pi * t / 4.3 + 0.4) + 0.22 * math.sin(2 * math.pi * t / 1.1 + 1.3)
                       + 0.1 * math.sin(2 * math.pi * t / 0.29 + 2.1))
    ts = [k / 100 for k in range(len(bits) * 100)]
    b = []
    for i, bit in enumerate(bits):
        x = x0 + i * bw
        if bit == 0:
            b.append(rect(x, 70, bw, 420, T["c2"], "none", 0))
        b.append(text(x + bw / 2, 52, str(bit), 28, 800, C["c2"] if bit == 0 else MUTED, "middle"))
    b.append(text(x0 - 20, 52, "bit", 20, 700, MUTED, "end"))
    b.append(text(x0 + 2.5 * bw, 98, "dominant", 17, 700, C["c2"], "middle"))
    b.append(text(x0 + 1 * bw, 98, "recessive", 17, 700, MUTED, "middle"))
    for v in (0, 2.5, 5):
        b.append(line(x0, vy(v), xe, vy(v), GRID, 1, dash="" if v != 2.5 else "6 6"))
        b.append(text(x0 - 10, vy(v) + 6, f"{v:g} V", 15, 400, MUTED, "end"))
    b.append(poly([(x0 + t * bw, vy(2.5 + dom(t) + noise(t))) for t in ts], INK, 3))
    b.append(poly([(x0 + t * bw, vy(2.5 - dom(t) + noise(t))) for t in ts], WIRE_L, 3))
    b.append(text(xe + 10, vy(2.5 + 0.6), "CANH", 18, 800, INK))
    b.append(text(xe + 10, vy(2.5 - 0.6), "CANL", 18, 800, WIRE_L))
    b.append(text(20, vy(4.0), "each wire:", 22, 800, INK))
    b.append(text(20, vy(4.0) + 26, "noisy", 22, 400, INK))
    for v in (0, 2):
        b.append(line(x0, dy(v), xe, dy(v), GRID, 1))
        b.append(text(x0 - 10, dy(v) + 6, f"{v:g} V", 15, 400, MUTED, "end"))
    b.append(line(x0, dy(0.9), xe, dy(0.9), MUTED, 1.5, dash="6 6"))
    b.append(text(xe + 10, dy(0.9) + 6, "0.9 V", 15, 700, MUTED))
    b.append(poly([(x0 + t * bw, dy(2 * dom(t))) for t in ts], C["c4"], 5))
    b.append(text(xe + 10, dy(2) + 6, "H − L", 18, 800, C["c4"]))
    b.append(text(20, dy(1.6), "the difference:", 22, 800, C["c4"]))
    b.append(text(20, dy(1.6) + 26, "clean", 22, 400, C["c4"]))
    return svg(1220, 500, b)


GAME = [("A", 0x012), ("B", 0x100), ("C", 0x018), ("D", 0x010), ("E", 0x0C0)]


def game_order():
    """Who sits down at which bit (10 = first sent), and the winner."""
    alive, out = [n for n, _ in GAME], []
    ids = dict(GAME)
    for i in range(10, -1, -1):
        bus = min((ids[n] >> i) & 1 for n in alive)
        lost = [n for n in alive if (ids[n] >> i) & 1 != bus]
        out += [(n, i) for n in lost]
        alive = [n for n in alive if n not in lost]
    return out, alive[0]


def game():
    b = []
    w, gap = 214, 22
    for k, (name, ident) in enumerate(GAME):
        x = 10 + k * (w + gap)
        s = f"{ident:011b}"
        b.append(rect(x, 10, w, 200, T["c6"], C["c6"], 3, 18))
        b.append(text(x + w / 2, 104, name, 80, 800, C["c6"], "middle"))
        b.append(mono(x + w / 2, 172, f"{s[:3]} {s[3:7]} {s[7:]}", 21, 800, INK))
    return svg(10 + 5 * w + 4 * gap + 10, 220, b)


def arbitration():
    nodes = [("e-stop, node", 0x010, C["c5"], T["c5"]), ("telemetry, node", 0x012, C["c3"], T["c3"]),
             ("command, Hub", 0x100, BUS, BUS_T)]
    x0, cell, row = 270, 64, 66
    bits = {name: [int(c) for c in f"{ident:011b}"] for name, ident, *_ in nodes}
    lost = {}
    for i in range(11):
        alive = [n for n, *_ in nodes if n not in lost]
        bus = min(bits[n][i] for n in alive)
        for n in alive:
            if bits[n][i] != bus:
                lost[n] = i
    b = [text(x0 + 5.5 * cell, 26, "identifier bits, most significant first →", 20, 400, MUTED, "middle")]
    for i in range(11):
        b.append(text(x0 + i * cell + cell / 2, 58, str(10 - i), 18, 400, MUTED, "middle"))
    for r, (name, ident, col, tint) in enumerate(nodes):
        y = 74 + r * row
        b.append(text(x0 - 16, y + 26, name, 21, 800, col, "end"))
        b.append(mono(x0 - 16, y + 48, f"ID 0x{ident:03X}", 17, 400, MUTED, "end"))
        stop = lost.get(name, 11)
        for i in range(11):
            x = x0 + i * cell
            on = i <= stop
            b.append(rect(x, y, cell, 50, tint if on else "#fff", col if on else GRID, 2))
            b.append(mono(x + cell / 2, y + 34, str(bits[name][i]) if on else "·", 24, 800, INK if on else GRID))
        if name in lost:
            x = x0 + lost[name] * cell
            b.append(rect(x, y, cell, 50, "none", INK, 5))
            b.append(text(x0 + 11 * cell + 16, y + 33, f"bit {10 - lost[name]}: sent 1, read 0", 19, 700, MUTED))
        else:
            b.append(text(x0 + 11 * cell + 16, y + 33, "wins, never noticed", 19, 800, col))
    y = 74 + len(nodes) * row + 18
    b.append(text(x0 - 16, y + 32, "the bus", 21, 800, INK, "end"))
    for i in range(11):
        alive = [n for n, *_ in nodes if lost.get(n, 11) >= i]
        level = min(bits[n][i] for n in alive)
        b.append(rect(x0 + i * cell, y, cell, 50, BUS_T, BUS, 2))
        b.append(mono(x0 + i * cell + cell / 2, y + 34, str(level), 24, 800, INK))
    b.append(text(x0, y + 90, "no collision, no retry, no time lost: the frame on the wire is the winner's", 21, 700, INK))
    return svg(x0 + 11 * cell + 250, y + 108, b)


def anatomy():
    fields = [("SOF", 1), ("ID", 11), ("RTR", 1), ("IDE", 1), ("r0", 1), ("DLC", 4), ("data", 64), ("CRC", 15),
              ("stuff", 24), ("del", 1), ("ACK", 2), ("EOF", 7), ("IFS", 3)]
    total = sum(n for _, n in fields)
    assert total == frame_bits(8)
    x0, x1, y, h = 40, 1160, 150, 72
    px = (x1 - x0) / total
    style = {"ID": (T["c2"], C["c2"]), "data": (BUS_T, BUS), "CRC": ("#cbd5e1", BUS), "stuff": ("url(#hatch)", MUTED)}
    inside = {"ID": "ID 11", "data": "data: 8 bytes = 64 bits", "CRC": "CRC 15", "stuff": "+24 stuff", "EOF": "EOF"}
    above = {"SOF": (1, "SOF"), "RTR": (2, "RTR·IDE·r0"), "DLC": (1, "DLC"), "del": (2, "CRC del"),
             "ACK": (1, "ACK"), "IFS": (2, "IFS")}
    b = [HATCH]
    pos, x = {}, x0
    for name, n in fields:
        w = n * px
        fill, stroke = style.get(name, (PANEL, MUTED))
        b.append(rect(x, y, w, h, fill, stroke, 2))
        pos[name] = (x, x + w)
        if name in inside:
            col = C["c2"] if name == "ID" else INK
            b.append(text(x + w / 2, y + h / 2 + 8, inside[name], 21 if name != "EOF" else 16, 800, col, "middle"))
        x += w
    for name, (lvl, label) in above.items():
        a, e = pos[name]
        mid = (a + pos["r0"][1]) / 2 if name == "RTR" else (a + e) / 2
        ly = y - 18 - (lvl - 1) * 30
        anchor = {"del": "end", "ACK": "start"}.get(name, "middle")
        b.append(line(mid, ly + 5, mid, y, MUTED, 1.5))
        b.append(text(mid + {"end": 6, "start": -3}.get(anchor, 0), ly, label, 16, 700, MUTED, anchor))
    a, _ = pos["ID"]
    _, e = pos["RTR"]
    b.append(bracket(a, e, y + h + 16, C["c2"], up=True))
    b.append(text(a, y + h + 44, "arbitration: the priority", 19, 800, C["c2"]))
    a, e = pos["SOF"][0], pos["stuff"][1]
    b.append(bracket(a, e, y + h + 70, MUTED, up=True))
    b.append(text((a + e) / 2, y + h + 98, "stuffing covers SOF to CRC: 98 bits, up to 24 stuff bits spread among them",
                  19, 700, MUTED, "middle"))
    b.append(text(x0, y + h + 152, "47 fixed + 64 data + 24 stuff = 135 bits = 270 µs at 500 kbit/s", 26, 800, INK))
    sy, cw = y + h + 190, 44
    b.append(text(x0, sy + 30, "stuffing: after 5 equal bits, 1 opposite", 19, 400, INK))
    sx = x0 + 520
    for i, v in enumerate("00000" + "1" + "00"):
        stuffed = i == 5
        b.append(rect(sx + i * cw, sy, cw, 44, "url(#hatch)" if stuffed else PANEL, MUTED, 2))
        b.append(mono(sx + i * cw + cw / 2, sy + 31, v, 22, 800, INK))
    b.append(text(sx + 8 * cw + 16, sy + 30, "receivers keep seeing edges", 17, 400, MUTED))
    return svg(1200, sy + 60, b)


def rta():
    x0, s = 330, 1.65
    sx = lambda us: x0 + us * s
    b = []
    rows = (("bus idle", 110, []), ("a long frame just began", 310, [(0, C8_US)]))
    for label, y, before in rows:
        b.append(text(x0 - 24, y + 8, label, 22, 800, INK, "end"))
        b.append(line(x0, y + 34, sx(450), y + 34, GRID, 2))
        start = 0
        for a, e in before:
            b.append(rect(sx(a), y - 24, (e - a) * s, 58, T["c3"], C["c3"], 2, 6))
            b.append(text((sx(a) + sx(e)) / 2, y + 2, "8 bytes, lower priority", 19, 800, C["c3"], "middle"))
            b.append(text((sx(a) + sx(e)) / 2, y + 24, "on the wire: can't be preempted", 16, 400, INK, "middle"))
            start = e
        q = 2
        b.append(line(sx(q), y - 72, sx(q), y - 28, C["c5"], 3, arrow=True))
        b.append(text(sx(q) + 8, y - 54, "e-stop queued", 17, 700, C["c5"]))
        b.append(rect(sx(start), y - 24, C1_US * s, 58, T["c5"], C["c5"], 2, 6))
        b.append(text(sx(start) + C1_US * s / 2, y + 12, "e-stop", 19, 800, C["c5"], "middle"))
        end = start + C1_US
        ry = y + 58
        if before:
            b.append(bracket(sx(0), sx(start), ry, C["c3"], up=True))
            b.append(text((sx(0) + sx(start)) / 2, ry + 26, f"B = {C8_US:.0f} µs", 20, 800, C["c3"], "middle"))
        b.append(bracket(sx(start), sx(end), ry, C["c5"], up=True))
        b.append(text((sx(start) + sx(end)) / 2, ry + 26, f"C = {C1_US:.0f} µs", 20, 800, C["c5"], "middle"))
        b.append(text(sx(end) + 22, y + 14, f"R = {end:.0f} µs", 30, 800, INK))
    ay = 450
    b.append(line(x0, ay, sx(450), ay, MUTED, 2))
    for us in range(0, 451, 50):
        b.append(line(sx(us), ay, sx(us), ay + 8, MUTED, 2))
        b.append(text(sx(us), ay + 30, str(us), 16, 400, MUTED, "middle"))
    b.append(text(x0 - 24, ay + 6, "µs", 18, 700, MUTED, "end"))
    return svg(1220, ay + 44, b)


def chain():
    hops = (("detect", "APPCPU thread", "Zephyr prio", C["c5"], T["c5"]),
            ("hand off", "IPM → PROCPU", "Zephyr prio", C["c5"], T["c5"]),
            ("frame", "on the bus", "ID 0x010", BUS, BUS_T),
            ("read frame", "IRQ thread, SPI", "FIFO 50", C["c8"], T["c8"]),
            ("interlock", "Hub thread", "FIFO 80", C["c5"], T["c5"]),
            ("pump off", "GPIO", "", INK, PANEL))
    w, gap, x0, y, h = 168, 30, 20, 150, 170
    b = []
    xs = [x0 + k * (w + gap) for k in range(len(hops))]
    for k, (title, sub, prio, col, tint) in enumerate(hops):
        x = xs[k]
        b.append(rect(x, y, w, h, tint, col, 2, 14))
        b.append(text(x + w / 2, y + 42, title, 23, 800, col, "middle"))
        b.append(text(x + w / 2, y + 72, sub, 17, 400, INK, "middle"))
        if prio:
            b.append(rect(x + 14, y + h - 58, w - 28, 40, "#fff", col, 2, 20))
            b.append(mono(x + w / 2, y + h - 31, prio, 18, 800, col))
        if k:
            b.append(line(xs[k - 1] + w + 2, y + h / 2, x - 4, y + h / 2, INK, 3, arrow=True))
    for n, (a, e, label) in enumerate(((0, 0, "Zephyr · APPCPU"), (1, 1, "Zephyr · PROCPU"),
                                       (2, 2, "CAN arbitration"), (3, 4, "Linux · PREEMPT_RT"))):
        x1, x2 = xs[a] + 6, xs[e] + w - 6
        b.append(bracket(x1, x2, y - 22, INK))
        b.append(badge((x1 + x2) / 2, y - 100, str(n + 1), 16))
        b.append(text((x1 + x2) / 2, y - 44, label, 18, 800, INK, "middle"))
    b.append(text(600, y + h + 56, "each hop waits for its own scheduler: the path is as fast as its slowest priority",
                  21, 700, INK, "middle"))
    return svg(1200, y + h + 74, b)


def budget():
    deadline_ms, node_ms = 20, 1.0
    can_ms = R_ESTOP_US / 1000
    rest = node_ms + can_ms
    x0, x1, y = 40, 1160, 90
    sx = lambda ms: x0 + (x1 - x0) * ms / deadline_ms
    b = [text(x0, 44, f"node trips → pump stops: {deadline_ms} ms", 24, 800, INK)]
    b.append(rect(sx(0), y, sx(node_ms) - sx(0), 64, T["c5"], C["c5"], 2))
    b.append(rect(sx(node_ms), y, sx(rest) - sx(node_ms), 64, BUS_T, BUS, 2))
    b.append(rect(sx(rest), y, sx(deadline_ms) - sx(rest), 64, "#fff", MUTED, 2, dash="8 6"))
    b.append(text((sx(rest) + sx(deadline_ms)) / 2, y + 40,
                  f"{deadline_ms - rest:.1f} ms: Hub path, actuation, margin: measure it", 22, 800, MUTED, "middle"))
    b.append(line(sx(deadline_ms), y - 22, sx(deadline_ms), y + 86, C["c5"], 5))
    b.append(text(sx(deadline_ms), y - 30, "deadline", 19, 800, C["c5"], "end"))
    zs, ze, zy = 0, 1.5, 270
    zx0, zx1 = 40, 760
    zx = lambda ms: zx0 + (zx1 - zx0) * (ms - zs) / (ze - zs)
    b.append(poly([(sx(zs), y + 64), (zx0, zy)], MUTED, 1.5, dash="5 5"))
    b.append(poly([(sx(ze), y + 64), (zx1, zy)], MUTED, 1.5, dash="5 5"))
    b.append(rect(zx0, zy, zx1 - zx0, 80, "#fff", GRID, 1))
    b.append(rect(zx(0), zy + 8, zx(node_ms) - zx(0), 64, T["c5"], C["c5"], 2))
    b.append(text((zx(0) + zx(node_ms)) / 2, zy + 36, "node: detect ≈ 1 ms", 20, 800, C["c5"], "middle"))
    b.append(text((zx(0) + zx(node_ms)) / 2, zy + 60, "ADR-005, + the IPM hop", 16, 400, INK, "middle"))
    b.append(rect(zx(node_ms), zy + 8, zx(rest) - zx(node_ms), 64, BUS_T, BUS, 2))
    b.append(text((zx(node_ms) + zx(rest)) / 2, zy + 36, f"CAN {R_ESTOP_US:.0f} µs", 20, 800, BUS, "middle"))
    b.append(text((zx(node_ms) + zx(rest)) / 2, zy + 60, "worst case", 16, 400, INK, "middle"))
    b.append(text(zx1 - 4, zy + 106, "zoom: first 1.5 ms", 16, 700, MUTED, "end"))
    b.append(text(800, zy + 34, "the wire:", 26, 700, BUS))
    b.append(text(800, zy + 86, f"{100 * can_ms / deadline_ms:.0f} %", 60, 800, BUS))
    b.append(text(930, zy + 86, "of the budget", 24, 700, BUS))
    return svg(1200, zy + 120, b)


def ladder():
    lo, hi, top, bot = 40, 90, 70, 370
    py = lambda p: bot - (p - lo) * (bot - top) / (hi - lo)
    b = []
    for p in range(lo, hi + 1, 10):
        b.append(line(110, py(p), 1180, py(p), GRID, 1))
        b.append(text(96, py(p) + 6, str(p), 17, 400, MUTED, "end"))
    b.append(text(20, py(hi) - 24, "SCHED_FIFO priority", 17, 700, MUTED))
    panels = ((150, "default", (("interlock", 80, "c5"), ("GUI, busy", 60, "c7"), ("CAN IRQ thread", 50, "c8"))),
              (680, "fixed", (("interlock", 80, "c5"), ("CAN IRQ thread", 70, "c8"), ("GUI, busy", 60, "c7"))))
    for x, title, bars in panels:
        b.append(text(x + 160, top - 30, title, 24, 800, INK, "middle"))
        for name, p, col in bars:
            b.append(rect(x, py(p) - 20, 320, 40, T[col], C[col], 2, 20))
            b.append(text(x + 160, py(p) + 7, f"{name} · {p}", 19, 800, C[col], "middle"))
    x = 150 + 330
    b.append(poly([(x, py(50)), (x + 30, py(50)), (x + 30, py(80)), (x + 4, py(80))], C["c8"], 3, dash="6 5", arrow=True))
    b.append(text(x + 40, py(57), "frame stuck", 17, 800, C["c8"]))
    b.append(text(x + 40, py(57) + 22, "while GUI runs", 17, 400, C["c8"]))
    x = 680 + 330
    b.append(poly([(x, py(70)), (x + 30, py(70)), (x + 30, py(80)), (x + 4, py(80))], C["c8"], 3, arrow=True))
    b.append(text(x + 40, py(72), "wakes", 17, 800, C["c8"]))
    b.append(text(x + 40, py(72) + 22, "the interlock", 17, 400, C["c8"]))
    b.append(mono(680, bot + 50, "chrt -f -p 70 $(pgrep 'irq/.*spi0')", 19, 700, INK, "start"))
    return svg(1220, bot + 70, b)


FIGS = {"can_hook.svg": hook, "can_topology.svg": topology, "can_bench.svg": lambda: topology(faults=True),
        "can_compare.svg": compare, "can_j1939.svg": j1939, "can_differential.svg": differential,
        "can_game.svg": game, "can_arbitration.svg": arbitration, "can_anatomy.svg": anatomy, "can_rta.svg": rta,
        "can_chain.svg": chain, "can_budget.svg": budget, "can_ladder.svg": ladder}

if __name__ == "__main__":
    assert [frame_bits(n) for n in (0, 1, 8)] == [55, 65, 135]
    assert [frame_bits(n, True) for n in (0, 8)] == [80, 160]
    assert R_ESTOP_US == 400
    print("game:", game_order())
    print(" ".join(save(HERE, name, fn()) for name, fn in FIGS.items()))
