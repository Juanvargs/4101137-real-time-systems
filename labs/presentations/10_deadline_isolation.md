---
marp: true
---

<!--
theme: course
paginate: true
title: SCHED_DEADLINE and isolation
math: mathjax
style: |
  section { --course: #0d9488; }
-->

<!-- _class: lead -->
<!-- _paginate: false -->

# Contracts and isolation

**Week 10** · CBS → `SCHED_DEADLINE`; affinity, isolated cores, IRQ steering

One process at FIFO 95, a typo or an installer default, and the pump loop gets no CPU. Forever.

<!--
0:00–1:30. On the node we reviewed every task. The Hub runs a GUI toolkit and a
network stack we didn't write, and it will render and take telemetry in bursts.
Today the loop gets a contract, then armor. The lab's rig is checkpoint 2's rig.
-->

---

<!-- _class: agenda -->

## Today

1. **Why priorities stop being enough**
2. **Reservation**: the Constant Bandwidth Server
3. **`SCHED_DEADLINE`**: the CBS, in the Linux kernel
4. **Isolation**: the doors a contract doesn't close
5. **Lab**: the Hub's dress rehearsal

Goal: turn a measured loop into a runtime/period contract, and name what each isolation layer removes.

<!--
1:30–2:30. Reading: Buttazzo §6.9.1–6.9.4 (CBS), §9.3, all of ch. 12, §13.1.1.
The rest of chs. 5–6 gets one intuition sentence: other servers exist.
-->

---

<!-- _class: s1 figure -->
<!-- _header: 1 · Priorities -->

## A priority is a relative claim

![w:1150](img/cbs_claim.svg)

<!--
2:30–4:30. Left: a priority guarantees you beat whoever is below you, nothing else.
On the node that was enough: all the code was ours, and reviewed. On the Hub the GUI
toolkit, the routing stack and every installer are someone else's code, and one of
them at FIFO 95 takes core 3. Right: what that costs, every second. The kernel keeps
5 % for normal tasks; the pump loop at FIFO 90 gets nothing. Question for the room:
whose code review protects you here? Nobody's: that's the point.
-->

---

<!-- _class: s2 figure -->
<!-- _header: 2 · Reservation -->

## The same hog, two policies

![h:470](img/cbs_hog.svg)

<!--
4:30–7:30. Top: the hog at FIFO 95 starts at 3 ms and never stops; the loop at 90
never runs again. No bug, just arithmetic. Bottom: the loop holds a reservation of
2 ms every 10 ms. Deadline tasks run before any FIFO task, so the loop gets its
1.1 ms each period and the hog gets everything else. The purple line is the loop's
budget: spent while it runs, recharged each period.
7:30–10:30, LIVE DEMO, still on this slide. In the laptop terminal:
ssh -t debian@192.168.7.2 'cd demo10 && ./demo10.sh' (password rtdemo2026). The
BeaglePlay runs a PREEMPT_RT kernel. Steps 1–3: FIFO 90 alone (0 misses), plus the
FIFO 95 hog on core 3 (the status line freezes for 8 s: rehearsal 811 misses), then
DEADLINE 2/10 with the same hog (0 misses). This slide, measured. Stop before step 4.
-->

---

<!-- _class: s2 figure -->
<!-- _header: 2 · Reservation -->

## The Constant Bandwidth Server, in three rules

![w:1150](img/cbs_rules.svg)

<!--
10:30–14:00. Buttazzo Fig. 6.15 and Theorem 6.8, as SCHED_DEADLINE runs it. Rule 1:
a job wakes an idle server; if the old deadline still fits the leftover budget keep
it, else deadline = now + T and budget = Q (24 ms here: the old deadline had passed).
Rule 2: running spends budget. Rule 3: budget at zero. Buttazzo's soft CBS recharges
at once with a later deadline; SCHED_DEADLINE throttles the task until its period
ends (2 → 10 ms here), then recharges: a hard reservation. EDF picks among servers.
Isolation: U_s = Q_s/T_s whatever else runs; inside it, R_i ≈ C_i / U_s.
-->

---

<!-- _class: s2 question -->
<!-- _header: 2 · Reservation -->

## The loop asks for 1 ms every 10 ms but needs 1.1 ms. Who suffers?

1. The hog: DEADLINE always wins
2. The loop: it's throttled until the next period
3. Nobody: the kernel lends it the extra 0.1 ms
4. The GUI: it loses its slice

<!--
14:00–16:30. Answer: 2. Misconception to anticipate: "DEADLINE is just a very high
priority". It is a contract, and it binds you too. Undersizing Q_s hurts you, not
the neighbors: hence the lab's margin question. Then demo step 4 (Enter in the
terminal): DEADLINE asks 1 ms but each job needs 1.5 ms, no hog. Rehearsal: 384
misses, the loop alone pays. Close with the summary table.
-->

---

<!-- _class: s3 figure -->
<!-- _header: 3 · SCHED_DEADLINE -->

## Signing the contract

![w:1150](img/cbs_contract.svg)

<!--
16:30–19:00. The call is sched_setattr(); chrt -d is its shell wrapper, values in ns,
runtime ≤ deadline ≤ period. Admission control is week 6's utilisation test at
syscall time: the kernel adds every reservation and answers EBUSY past the cap. Ask: the loop measured C ≈ 1.1 ms per 10 ms. What runtime do you
request, and what's the argument for the cushion? (Measured high-water mark under
load, plus margin for what the measurement may have missed: week 8.) The default
limit leaves 5 % of each CPU to non-RT work (sched_rt_runtime_us). One rule bites
in the lab: a DEADLINE task's affinity must cover its whole scheduling domain, so
pin first (to the isolated core), then set the policy.
-->

---

<!-- _class: s4 figure -->
<!-- _header: 4 · Isolation -->

## CPU time is secured. Interference has other doors

![w:1150](img/iso_doors.svg)

<!--
19:00–21:30. 1: device interrupts land on core 3 and run before you. 2: kernel
housekeeping, the tick and RCU callbacks, run on every core by default. 3: core 0
rendering the GUI thrashes the shared L2, so the loop's data is gone when it runs:
slower instructions, no time slice taken. Week 3's silicon lesson with four cores,
and week 8's: a dedicated core still shares the cache. Today's demo hang is a
story for door 2: a FIFO 95 hog left running starved core 3's RCU thread (FIFO 1),
and within 20 s the whole board stopped answering.
-->

---

<!-- _class: s4 figure -->
<!-- _header: 4 · Isolation -->

## One layer per door

![h:520](img/iso_layers.svg)

<!--
21:30–25:00. SCHED_DEADLINE: CPU time. Affinity (taskset, sched_setaffinity):
placement. isolcpus nohz_full rcu_nocbs on the kernel command line: evict the
scheduler's other clients and the housekeeping from core 3. /proc/irq/*/smp_affinity:
send device interrupts elsewhere. Rows 4–6 of the lab add one layer per row; each
row should eat tail. The shared cache has no Linux knob on the Pi: it is the
residue the measurement will show. A dedicated core (week 8) is this recipe in
silicon; Linux needs it spelled out because the box is shared.
-->

---

<!-- _class: s4 question -->
<!-- _header: 4 · Isolation -->

## `isolcpus=3` is set and the loop is pinned to core 3. Still jittery. Why?

1. isolcpus doesn't work on ARM
2. Device interrupts still land on core 3
3. The loop needs a higher FIFO priority
4. Core 3 is slower than the others

<!--
25:00–27:00. Answer: 2. Misconception to anticipate: "isolcpus alone is enough".
Unpinned IRQs still land there, and without the contract a rogue FIFO task pinned
to the same core still wins: rows 2 and 6 of the lab. No single layer survives
alone.
-->

---

<!-- _class: s4 figure -->
<!-- _header: 4 · Isolation -->

## A configuration in someone's shell history dies at deployment

![w:1150](img/iso_recipe.svg)

<!--
27:00–28:30. ADR-004 is the recipe as literal commands and command-line parameters,
and every line cites the table row that justifies it. Edwin's bar: another group
replays it in 10 minutes. ADR-004 is homework, due at the kickoff: ADR-P3 adapts it.
-->

---

<!-- _class: s4 figure -->
<!-- _header: What about FreeRTOS? -->

## What about FreeRTOS?

![w:1100](img/iso_rtos.svg)

<!--
28:30–29:30. No reservations in FreeRTOS or Zephyr: priorities only, and on the MCU
review replaces contracts. Both pin tasks to cores; isolation there is "put nothing
else on that core". Same principle as week 8 (partitioning cuts tails), a more hostile
ecosystem: that is why the Hub is Linux, and why these mechanisms live there.
-->

---

<!-- _class: takeaway -->

## The one thing to remember

> A priority says who goes first. A reservation says how much you get, no matter who else runs. Isolation closes the other doors, one layer at a time, and the recipe is the deliverable.

<!--
29:30–30:30.
-->

---

<!-- _class: s5 figure -->
<!-- _header: 5 · Lab -->

## Today in the lab: six rows, one layer at a time

![w:1150](img/iso_lab.svg)

<!--
30:30–35:00. Predictions first, every row. Rows 2–3 they've now seen live; rows 4–6
are the real work. Buttazzo ch. 12's ptask pattern nearly verbatim. Core 3 is isolated
before the lab (one reboot), so every row runs without touching the cmdline.
Expected shape: row 2 starves, row 3 holds; the max collapses as layers stack in
rows 4–6, and row 6's number is the one the project inherits. Content closes
today: everything after this is the Hub.
-->

---

## References

- Buttazzo, §6.9.1–6.9.4 (CBS, Fig. 6.15, Theorem 6.8), §9.3; ch. 12 (the ptask pattern); §13.1.1 (RT-POSIX)
- Linux kernel docs: *Deadline Task Scheduling*; *kernel-parameters* (`isolcpus`, `nohz_full`, `rcu_nocbs`); *IRQ affinity*
- `man 7 sched`, `man 2 sched_setattr`, `man 1 chrt`
- SOP-09 §5: the commands

<!--
35:00–40:00. Questions, then the rig.
-->
