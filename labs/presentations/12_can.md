---
marp: true
---

<!--
theme: course
paginate: true
title: CAN
math: mathjax
style: |
  section { --course: #0d9488; }
-->

<!-- _class: lead -->
<!-- _paginate: false -->

# CAN: the bus as a scheduled resource

**Week 12** · one deadline across two cores, a wire and Linux

A node trips its e-stop. How long does the pump keep pushing water?

<!--
0:00–1:00. Edwin's question, from the scenario: the Hub must stop the pump within
20 ms of a node's e-stop. Until now every deadline lived on one CPU. This one
crosses the node's two cores, a wire and the Hub, and each hop has its own
scheduler.
-->

---

<!-- _class: figure -->

## 20 ms from a pressure spike to a stopped pump

![w:1150](img/can_hook.svg)

**Guess now:** how much of the 20 ms does the wire take?

<!--
1:00–3:00. Walk the path left to right: the gauge trips on the node, a frame
crosses the twisted pair, the Hub's interlock thread switches the pump off. Show
of hands: under 1 ms, 1–5 ms, 5–10 ms, more than 10 ms. Write the counts on the
board; slide 17 answers it (0.4 ms, 2 % of the budget). Most students blame the
wire: the surprise later is that the Linux side owns almost all of the budget.
-->

---

<!-- _class: agenda -->

## Today

1. **Why CAN**: the field bus of trucks and tractors
2. **Arbitration**: fixed priorities, on a wire
3. **Bus RTA**: frame time and worst-case response
4. **End to end**: one budget, four schedulers
5. **Lab**: checkpoint 1

Goal: give the e-stop frame a response time, and find where the rest of 20 ms goes.

<!--
3:00–3:30. The reading is Davis et al. 2007: the model, the frame-time formula and
the sufficient test. READINGS.md has the two formulas.
-->

---

<!-- _class: s1 figure -->
<!-- _header: 1 · Why CAN -->

## One twisted pair, a resistor at each end, no master

![w:1150](img/can_topology.svg)

<!--
3:30–5:00. This is the lab bench: the S3 and its transceiver on one end, the Pi
and its HAT on the other. Frames carry an ID that names the content, not a
destination: every node hears every frame and keeps the IDs it filters for. The
two 120 Ω resistors match the cable and stop reflections; in parallel they read
60 Ω, the first check of SOP-12. Adding a node is one more stub, no
reconfiguration.
-->

---

<!-- _class: s1 figure -->
<!-- _header: 1 · Why CAN -->

## Why not a UART, or Wi-Fi?

![w:1150](img/can_compare.svg)

The worst case is what this course cares about.

<!--
5:00–6:30. UART: two nodes, the wiring decides who talks; bounded, but it does not
scale to a field of nodes. Wi-Fi: everyone contends, collisions, random backoff:
no worst case you can write down, and a 2.4 GHz link next to a metal tank
promises nothing. CAN: a differential pair that survives a pump station's noise,
and an arbitration we can analyze like week 6's scheduler.
-->

---

<!-- _class: s1 figure -->
<!-- _header: 1 · Why CAN -->

## Your truck and your tractor speak it

![w:1150](img/can_j1939.svg)

Trucks run **SAE J1939**; tractors run **ISOBUS** (ISO 11783), built on it: 29-bit IDs at 250&nbsp;kbit/s. The first three bits are a priority.

<!--
6:30–9:00. Industry story, told live: a telematics unit on a truck's J1939 bus
reads engine speed, fuel and fault codes from frames like this one and sends
them over cellular. Point at the priority bits: J1939 put the urgency into the
first bits of the ID on purpose, because arbitration compares those first. EEC1
(engine speed, torque) runs at priority 3. ISOBUS reuses this layout so an
implement from one brand works behind a tractor from another. Most cars built
since the 1990s run CAN too.
-->

---

<!-- _class: s2 figure -->
<!-- _header: 2 · Arbitration -->

## Two wires, one difference: the noise cancels

![h:420](img/can_differential.svg)

**Recessive (1):** nobody drives; the resistors pull H and L together. **Dominant (0):** one transceiver pulls them apart, so a single 0 beats every 1.

<!--
9:00–10:30. Point at the top panel: the same noise lands on both wires because
they are twisted together. The receiver only looks at the difference, bottom
panel, which stays clean. Then the part arbitration needs: a 1 is the absence of
a driver, a 0 is a driver. Any one node sending 0 makes the whole bus 0. That is
a wired-AND, and the rest of this segment follows from it.
-->

---

<!-- _class: s2 -->
<!-- _header: 2 · Arbitration -->

## Play the bus: five volunteers, one card each

![w:1150](img/can_game.svg)

On each clap, read your next bit, left to right. **0**: raise your hand. **1** while a hand is up: you lost, sit down. The last one standing sends.

<!--
10:30–13:30. Five volunteers to the front; each takes a card. Clap eleven times,
slowly. B sits at the third clap (bit 8), E at the fourth (bit 7), C at the
eighth (bit 3), A at the tenth (bit 1); D, ID 0x010, wins. Ask D: "did you notice
a contest?" No: D never saw a 0 it didn't send. Ask the room: what did the losers
lose? Nothing, they retry after the frame. Misconception: "the fastest node
wins". Speed plays no part: every node clocks the same bit at the same instant.
-->

---

<!-- _class: s2 figure -->
<!-- _header: 2 · Arbitration -->

## In silicon: the lowest ID wins, and nobody loses time

![w:1150](img/can_arbitration.svg)

<!--
13:30–14:30. The game, as the controllers play it. Every node transmits and
listens at the same time. A node that sends a recessive 1 but reads a dominant 0
knows someone more important is talking and stops; the winner never notices. No
collision, no lost time: the bus is a fixed-priority scheduler, and the ID is the
priority. Losers retry after the frame. The explorable (../explorables/can_bus.html)
steps the same three frames bit by bit, or the five game cards.
-->

---

<!-- _class: s2 -->
<!-- _header: 2 · Arbitration -->

## Week 6, on a wire

| Week 6: threads on a CPU | Week 12: frames on a bus |
|---|---|
| priority | the **ID** |
| WCET $C_i$ | frame time $C_m$ |
| preemption | **none**: a started frame finishes |
| blocking $B_i$: a mutex | $B_m$: a frame already on the wire |
| $U = \sum C_i / T_i$ | bus load, same sum |

Assign IDs in deadline order: **DM**, week 6.

<!--
14:30–16:00. Same theory, one new twist: non-preemption. In week 6 blocking came
from a lower-priority thread holding a lock; here it comes from a lower-priority
frame already being transmitted, with no mutex anywhere.
-->

---

<!-- _class: s2 question -->
<!-- _header: 2 · Arbitration -->

## The e-stop frame has the lowest ID on the bus. Its worst wait before it starts?

1. Zero: it always wins arbitration
2. One longest frame: one may already be on the wire
3. Every higher-priority frame, once each
4. The bus period, until its slot comes round

<!--
16:00–18:00. Vote, pairs, vote. Answer: B. A forgets non-preemption: arbitration
only happens between frames. C: there are none above it. D describes a
time-triggered bus (TDMA), not CAN.
-->

---

<!-- _class: s3 figure -->
<!-- _header: 3 · Bus RTA -->

## 135 bits to carry 8 bytes: where they go

![w:1150](img/can_anatomy.svg)

<!--
18:00–19:30. Left to right: start of frame, the 11-bit ID with its RTR bit (the
arbitration field, where the priority lives), control bits, the data, the CRC,
then the tail: ACK slot, end of frame, interframe space. The hatched block is the
worst-case stuffing. After five equal bits the sender inserts an opposite one so
receivers keep seeing edges; that is why a frame's length depends on its
content, and why the analysis takes the worst content.
-->

---

<!-- _class: s3 -->
<!-- _header: 3 · Bus RTA -->

## Frame time, worst case

$$C_m = (55 + 10\,s_m)\,\tau_{bit} \qquad \text{11-bit IDs, } s_m \text{ data bytes}$$

| Frame | Bits | Time |
|---|---|---|
| 11-bit ID, 1 byte | 65 | **130 µs** at 500 kbit/s |
| 11-bit ID, 8 bytes | 135 | **270 µs** at 500 kbit/s |
| 29-bit ID (J1939), 8 bytes | 160 | **640 µs** at 250 kbit/s |

<!--
19:30–20:30. The 55 + 10 s is the previous slide in one line: 47 fixed bits plus
8 data bits per byte, plus the worst-case stuff bits. A 29-bit ID costs 80 + 10 s.
Ask: why does a truck's frame take five times the e-stop's? Longer ID, more data,
half the bit rate.
-->

---

<!-- _class: s3 -->
<!-- _header: 3 · Bus RTA -->

## Response time on the bus

$$R_m = J_m + w_m + C_m \qquad w_m = B_{max} + \sum_{k \in hp(m)} \left\lceil \frac{w_m + J_k + \tau_{bit}}{T_k} \right\rceil C_k$$

- Iterate $w_m$ like week 6's RTA; $B_{max}$ is the longest frame on the bus

<!--
20:30–22:00. J_m is queuing jitter: how late, after its event, the frame is
queued. The τ_bit term: a higher-priority frame queued within one bit time of
arbitration still wins it. This is the sufficient test of Davis et al.: they
showed in 2007 that the analysis everyone had used since 1994 was optimistic for
low-priority frames, which is why the blocking term is B_max. Bus load is
ΣC_k/T_k, as for tasks; canbusload measures it on the Hub.
-->

---

<!-- _class: s3 figure -->
<!-- _header: 3 · Bus RTA -->

## The e-stop's worst case: a long frame just began

![w:1150](img/can_rta.svg)

<!--
22:00–23:00. The formula with numbers. Top: bus idle, the e-stop goes out at once,
130 µs. Bottom: the e-stop is queued one bit after an 8-byte frame won
arbitration; it waits the whole 270 µs, then sends. R = 0 + 270 + 130 = 400 µs.
No higher-priority frames, so the sum is empty. That 400 µs goes into ADR-P5.
-->

---

<!-- _class: s4 figure -->
<!-- _header: 4 · End to end -->

## One e-stop, four schedulers, four priorities to choose

![w:1150](img/can_chain.svg)

<!--
23:00–24:30. The node and the bus are already small and analyzed: detection on
APPCPU, the IPM hop to PROCPU (week 8 measured it), the frame. Everything else is
the Hub: the MCP2515 raises an interrupt, its handler thread reads the frame over
SPI, the interlock thread wakes, the pump output switches. Each hop has a
priority someone chose, or forgot to choose. Point at FIFO 50: nobody chose that
one.
-->

---

<!-- _class: s4 figure -->
<!-- _header: 4 · End to end -->

## The wire takes 2 % of the budget; the Hub decides the rest

![w:1150](img/can_budget.svg)

<!--
24:30–25:30. Back to the guess from slide 2: compare with the board. The bus is
the part we can prove, and it is tiny. The 18.6 ms of white space is Linux: the
IRQ thread, the interlock, the GPIO. That is where checkpoint 2 measures, and
where the next question lives.
-->

---

<!-- _class: s4 question -->
<!-- _header: 4 · End to end -->

## Interlock at FIFO 80, GUI at FIFO 60, CAN interrupt thread at its default 50. Who can delay the e-stop?

1. Nobody: the interlock has the highest priority
2. The GUI: it outranks the thread that reads the frame
3. The bus: arbitration is unbounded
4. The SPI clock

<!--
25:30–27:30. Vote, pairs, vote. Answer: B. Under PREEMPT_RT the CAN controller's
interrupt handler is a thread, SCHED_FIFO 50 by default; a GUI busy at 60 starves
it, and the interlock never sees the frame. A path is as urgent as its least
urgent hop: week 6's inversion, along a chain. C contradicts the last segment; D
is microseconds.
-->

---

<!-- _class: s4 figure -->
<!-- _header: 4 · End to end -->

## The fix: lift the IRQ thread above the GUI

![w:1150](img/can_ladder.svg)

<!--
27:30–28:30. Left: the default. The interlock outranks everyone, but it is
asleep waiting for a frame that sits under the GUI. Right: one chrt and the IRQ
thread preempts the GUI, reads the frame and wakes the interlock. 70 is one
choice: above the GUI, below the interlock. The thread is named irq/<N>-spi0.0;
ps -eLo pid,rtprio,comm shows it. Week 10's recipe has the rest.
-->

---

<!-- _class: s4 -->
<!-- _header: What about FreeRTOS? -->

## What about FreeRTOS?

- The CAN driver comes with the vendor SDK (ESP-IDF's TWAI driver); Zephyr's is the same API on every chip
- The frames, the IDs and the bus RTA don't change: the wire doesn't know the kernel

<!--
28:30–29:00. One sentence each; move on.
-->

---

<!-- _class: takeaway -->

## The one thing to remember

> An end-to-end deadline is only as urgent as its least urgent hop: the thread, the frame ID, the interrupt thread, the interlock. Give each a priority that matches the deadline.

<!--
29:00–29:30. Read it once, then point back at the chain slide's four badges.
-->

---

<!-- _class: s5 figure -->
<!-- _header: 5 · Lab -->

## Day one at the bench: three things break

![h:500](img/can_bench.svg)

<!--
29:30–31:00. The three first-day failures, in the order to check them: the
multimeter before any power, then candump, then the build flags. SOP-12's
troubleshooting table has the rest. Bring its wiring table up on the screen.
-->

---

<!-- _class: s5 -->
<!-- _header: 5 · Lab -->

## Checkpoint 1, and today's predictions

| Predict now | Then measure |
|---|---|
| Bus load with your frame plan | `canbusload` on the Hub |
| e-stop frame's response on the bus | node GPIO → end of frame on the CTX pin (analyzer, CAN decoder) |
| The Hub path: frame in → pump GPIO | the analyzer, at checkpoint 2 |

Checkpoint 1 adds the CAN link (SOP-12) and ADR-P5; check its RTA in the [explorable](../explorables/can_bus.html).

<!--
31:00–34:00. Predictions are written before anyone touches a wire. The bus RTA
in ADR-P5 is this talk's two formulas applied to their own frame plan; the
explorable checks it and shows the worked sum.
-->

---

## References

- R. I. Davis, A. Burns, R. J. Bril, J. J. Lukkien, "Controller Area Network (CAN) schedulability analysis: refuted, revisited and revised", *Real-Time Systems* 35, 2007
- ISO 11898-1 (CAN); SAE J1939-21 (trucks); ISO 11783 (ISOBUS) for where it runs on a farm
- Linux kernel docs: *SocketCAN*; Zephyr docs: *Controller Area Network (CAN)*
- [SOP-12](../sops/sop12_can.md): wiring, the Pi's overlay, the node's overlay
- [CAN bus explorer](../explorables/can_bus.html): arbitration bit by bit; a frame plan's bus load, response bounds and timeline

<!--
34:00–40:00. Questions, then the checkpoint.
-->
