# 0028 — Check sourced footprint land-pattern geometry

## Decision

Extend the existing `electrical.footprint` rule at rule version 9. Check
signal-pad pitch, sourced row span and chip size class for calibrated package
tokens. Use three explicit manufacturer part numbers to check package
assignments against their datasheets. Record unavailable checks in coverage.
The board-only collector can check dimensions from the PCB. Connected symbol
pin count and MPN checks require schematic evidence.

Fine IPC-7351 geometry needs more evidence. The production OLIMEX 0805
inductor in G3 has a 0.508 mm gap and 1.524 mm pad length, compared with
KEMET B values of 0.89 mm and 1.24 mm. The KiCad stock 0603 resistor in N2
has 0.80 mm pads, below KEMET C's 0.85 mm. A single-source envelope would
flag both. The 1206 size-class band is 2.7–4.0 mm. It covers OLIMEX at
2.794 mm, stock KiCad at 2.925 and 2.950 mm, and OLIMEX ISO at 3.556 mm.
The largest measured 0805 is 2.032 mm. Some adjacent chip-size bands
overlap. J-prefixed references receive jumper coverage for size class.

SOT-23-3 has a 0.95 mm grid and one unpopulated position between the
same-side pins. Compare the occupied positions to 1.90 ±0.15 mm. This
includes the HackRF One production spacing of 1.778 mm. Other pitch
comparisons use ±0.05 mm. Row spans use their cited package limits.

## Copper geometry and pin counts

Keep the existing number-to-nets PCB comparison data. Store one geometry
record for each distinct numbered copper pad, taking the largest copper area.
Prefer SMD to through-hole at equal area and keep source order for remaining
ties. The exposed-pad number contributes one counted pin and is excluded
from signal-row measurements. Nest U3's pad 17 represents the 1.68 × 1.68 mm
exposed pad. Its source minimum over distinct centres is 0.24 mm, while its
signal pitch is 0.50 mm. Compare census measurements rounded to two decimal
places. The G7 source drill of 0.29972 mm rounds to 0.30 mm.

Gateway U1 has 7 dictionary keys, 6 distinct copper pad numbers and 12
source pad rows. U4 has 34 keys, 33 distinct copper pad numbers and 50
source rows. Use 6 and 33 for pin count. The copper-layer test excludes both
`Paste` and `PAST` apertures by layer and retains connected alphanumeric pad
labels such as `A1`, `3_1`, `COM0`, `SH1`, `CH1` and `MP`. The trial's
numeric filter removed 16 connected alphanumeric pads from real counts.
Unnumbered pads retain their separate representation.

## Calibration and follow-up

The Dec 4 ruling scopes the SOIC-8 census to the cohort's pinned hardware
revisions and collapses repeated land patterns within each repo. The
ESP32-PoE Rev L and L1 observations are one out-of-scope pattern. The
pinned census found zero qualifying patterns in the 5.4 ±0.3 mm band and
four patterns at 7.18–7.20 mm. AC5 takes the coverage-only branch. The
wide-body hypothesis needs datasheet evidence for both variants.

The initial build stop exposed two prerequisites. The KiCad lexer must
preserve unquoted semicolons, and the collector must run with board-only
inputs. ADRs 0026 and 0027 document those decisions. The memory-gate test
allows footprint-family coverage skips and still checks all other families.
Fine geometry needs a primary IPC-7351 source and validation across production
libraries. Pin-1 and polarity need silk or courtyard evidence. BGA, diodes
and other uncalibrated packages need their own sourced measurements.

## Rollback

Revert the feature commits to restore the base parser and footprint check.
The package flags can disable calibrated geometry independently.
