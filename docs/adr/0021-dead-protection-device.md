# ADR 0021 — Check whether fitted protection devices can conduct

## Context

BeatBox's lighting board has two fitted MMBZ27VCLT1G clamps, D404 on CANH
and D405 on CANL. Pad 1 is on GND and pad 2 is on the protected signal.
Pad 3 is the common anode and has one peer in the schematic graph. It has
a dedicated unconnected pad net on the PCB. With the common terminal open,
neither channel can conduct. The embedded description calls this device
“Dual Common Cathode”. The K/K/A pin names, K_1/K_2/A_3 pad functions, and
onsemi datasheet identify the common anode.

The [PR #53 evidence](../evidence/dead-protection-device-mechanism-2026-11-30.md)
records the per-pad nets and connectivity. A rerun found the same pattern
on lighting, nosepoke, tunnel, feeder, screen, and RPI shield, with two
devices on each board. The two other boards and the separately checked
SBC and Sensor sheets yielded zero. The first spec predicted several
sibling references from PCB-only evidence. The hierarchy-resolved
schematic census corrected those references and reproduced 12 cases.
The “10” in the original evidence summary was an arithmetic error.

## Decision

Use the existing protection recognizer and the schematic graph. For a
fitted two-pin device, flag a single-peer terminal. For a fitted
three-pin device, strip trailing digits and underscores from pin names.
A unique stem alongside a pair of equal stems identifies the common
terminal. Flag the device only when that terminal has one peer. With a
connected common terminal, an unused channel may float. Larger arrays
can also have intentionally unused channels, so coverage records these
parts and unresolved stems without judging them.

Identify the channel and return nets using graph labels, then named
peer pins, then an explicit list of peer pins on an unlabeled net. Treat
a missing PCB footprint as context. The same schematic defect applies
whenever the fitted symbol has a broken path.

The warning uses the existing electrical protection family. The
absence-of-protection review keeps its existing predicate. The check
does not infer device ratings or topology from a part number or
description.
