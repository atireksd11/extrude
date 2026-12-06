# 0019 Ground-plane and copper-zone checks

The PCB parser at the parent revision collected the version, net table, and
footprints. Its source had zero occurrences of `zone`, and electrical reasoning
had no evidence about copper pours.

## Decision

Read zone metadata from the existing paired-board parse. Keep only the net,
ordered unique layer names, and keepout flag for each top-level zone. Legacy
integer net codes resolve through the board net table. KiCad 10 stores net names
directly. Unassigned and unknown nets have no name. Layer metadata comes from
direct `layer` and `layers` rows, including the legacy `F&B.Cu` layer pair.
A direct `keepout` row excludes a zone from the copper census. Mask and
silkscreen zones are excluded as well. Footprint-local zones and layers inside
polygon geometry do not contribute to board-level zone counts.

Count non-keepout zones with a layer ending in `.Cu`, including unassigned and
unfilled zones. A ground zone uses the existing electrical ground pattern,
`(?i)(GND[A-Z]*|AGND|DGND|VSS)`, on the final slash-delimited net segment.
Sweep passes on lowercase `gnd`. Its separate `gnd_r` net falls outside the
pattern.

A board with zero copper zones gets a warning regardless of whether any parsed
net matches the ground predicate. If copper zones exist, a warning requires a
matching pad or zone net and zero ground zones. Report counts in coverage.
Skip malformed zones individually and report the skip count. An unbalanced zone
can be recovered at a recognizable indented sibling boundary or at the end of
the board. Existing board and form size caps still apply.

## Pinned board census

| Board | KiCad | Zone forms | Keepouts | Copper zones | Ground zones | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| crkbd | 20221018 | 933 | 8 | 925 | 98 (33 GND, 65 GNDR) | Ground zone |
| lily58 | 20241229 | 19 | 13 | 6 | 2 | Ground zone |
| olimex-poe | 20221018 | 636 | 8 | 626 | 9 | Ground zone |
| hackrf | 20211014 | 9 | 3 | 5 | 1 | Ground zone |
| webcam | 20241229 | 2 | 0 | 2 | 1 | Ground zone |
| devkit | 20241229 | 3 | 0 | 3 | 1 | Ground zone |
| esp32hat | 20260206 | 3 | 0 | 3 | 2 | Ground zone |
| sofle | 20221018 | 522 | 1 | 521 | 43 | Ground zone |
| evb | 20221014 | 672 | 8 | 664 | 46 | Ground zone |
| sweep | 20211014 | 2 | 0 | 2 | 1 | Ground zone |
| aura | 20260206 | 3 | 2 | 1 | 1 | Ground zone |
| ssp | 20241229 | 2 | 0 | 2 | 2 | Ground zone |
| nest | 20260206 | 299 | 2 | 297 | 2 | Ground zone |
| easyduino | 20260206 | 5 | 0 | 5 | 3 | Ground zone |
| beatbox | 20260206 | 81 | 5 | 75 | 3 | Ground zone |
| shashvat | 20260206 | 0 | 0 | 0 | 0 | Zero copper zones, warning |
| astra | 20260206 | 2 | 0 | 2 | 1 | Ground zone |

Shashvat's two-layer board has USB-C data, I2S clocks BCK and LRCK, and the SCKI
clock input. It routes ground as traces, including J3's ground pad on KiCad's
automatically named `Net-(J3-GND)`. That name falls outside the ground predicate.
Zero copper zones still produces a warning because a ground pour can improve
return paths and shielding. The board can function with trace-only ground, so
the finding has warning severity.

EVB includes 18 copper zones without a filled polygon. They count in the
census. Fill staleness, area, plane continuity, splits, and islanding are outside
this check. Atlas PCB comparison remains footprint-based. Audit invalidation
uses the checker code version and `RULE_VERSION` remains 9.
