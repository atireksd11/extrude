# 0018 Assembly BOM exclusion lists

## Context

SSP's `keyboard-pcb/fab/bom-jlc.csv` lists 82 schematic references. The BOM
omission check flagged 49 fitted parts, ENC1 and SW1–SW48, already documented
for hand assembly in `keyboard-pcb/fab/hand-solder.csv`. That file lists 50
references. Its remaining reference, J2, is also the sole reference in
`keyboard-pcb/fab/dnp.csv`. The schematic marks J2 as DNP, so the check
already omits it.

## Decision

For BOM omissions, consult CSV and TSV files in the BOM's directory whose names
start with `hand-solder`, `hand_solder`, or `dnp`, ignoring case. Use the same
reference-column parser and 80% schematic-overlap gate as the BOM. Unreadable,
column-less, and ambiguous lists suppress nothing and receive a coverage note.
Coverage records the reference count and suppressed part count for each accepted
file. When multiple files list a part, credit the first in sorted path order.

A fab DNP entry is an explicit assembly exclusion. Detecting a contradiction
between a fitted schematic part and a fab DNP entry is a separate future check.

Rewording the finding to mention the JLC assembly BOM alone would leave all 49
false flags in the report. The existing finding text already asks for evidence
of an explicit exclusion, which the check now reads from the fab records.
