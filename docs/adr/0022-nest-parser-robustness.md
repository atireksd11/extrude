# ADR 0022 — Nest parser robustness

## V1 blocker record

PR #55 records the stopped v1 build in [the November 30 mechanism check](../evidence/nest-parser-robustness-mechanism-2026-11-30.md). On pinned Nest, the graphics resolver rejected five colored fills in U4 on each ESP32-P4 sheet. All 14 sheets constructed as `Schematic(root)`, but the resolver failure aborted the graph. V1 required 96 pins while preserving the normal unit filter. The two raw sub-symbols both have unit 1, so that filter keeps 105 pins. V1 stopped before implementation.

## V2 decision and corrected census

The December 1 specification at `hidden_files/specs/2026-12-01-m3-nest-parser-robustness-v2.md` adopts 105 pins. Both copies at Nest `7094b18aac562fbd5d164eb156f45ce5035f65a7` have 96 pins numbered 10–105 in `ESP32-P4X_1_0` and nine numbered 1–9 in `ESP32-P4X_1_1`. The final suffix identifies the variant. Placed U4 is unit 1. Replacing the five fills in memory with `(fill (type none))` lets kicad-tools 0.27.0 return all 105 pins as unit 1, and the existing unit filter retains all of them.

The proposed fallback is scoped to the symbol resolver's `ValueError`. It reads pins and Description from the same embedded definition, uses the normal unit filter and Part construction, records a recovery issue, and skips the individual symbol if pin recovery fails. The existing per-sheet failure handling applies to other failures. TI SLVSAG7F Rev F, FSW pin-table footnote (2), defines floating FSW as low through the internal pull-down, selecting 2.5 MHz.

## V2 implementation record — stopped at the mechanism check

The base was reverified at PR #55 head `2230e30f2cb770d7f4a358288220996b57c33066`. The direct mechanism check reproduced the U4 resolver error and both graph aborts. All 14 sheets passed construction. The variant's C6 and S3 symbol totals were 54 and 79. The carried v1 figures of 53 and 78 matched the root sheets. The v2 test plan directs the build to stop on a differing census, so the parser change and regression tests were skipped.

The survey of tracked schematics at the 15 target pins published in PR #51, plus Shashvat and Astra, found zero colored fills outside Nest. Easyduino fetched at its published pin and was measured for this survey. The seven additional electrical-manifest pins also had zero matches. The two Nest ESP32-P4 sheets were byte-identical and each contained all five matches at lines 1408, 1443, 1521, 1548, and 1573 in `ESP32-P4X_1_0`.

Post-fix graph checks, report-mode findings and unused-pin adjudication, canonical count comparison, and Atlas remain pending.

## Census clarification and implementation

The figures in the v1 record describe the root design. The alternate C6 and S3 sheets legitimately have 54 and 79 placements. A fresh comparison of placed library IDs at the pinned Nest commit identified the extra placements as `power:GND` symbols `#PWR101` (C6) and `#PWR100` (S3). The `Device:C` counts are 15 and 20 respectively in both designs. Every other sheet has the same placed library-ID counts as its root counterpart. The variant totals therefore do not trigger the census stop.

The graph now catches `ValueError` at embedded-symbol resolution and reads pins from the matching definition. The fallback reuses the library pin parser and unit decoding. It validates the pin fields before adding any part, then uses the normal unit filter, placement transform, and graph construction. Recovery is recorded as a graph issue. Missing or invalid pin data uses the existing missing-symbol issue. Other errors still use the existing per-sheet handler.

The seven-sheet graph built with 466 placements, 267 nets, and one U4 recovery. The combined 14-sheet graph built with 934 placements, 493 nets, and two U4 recoveries. All 105 recovered pins matched the raw pin numbers, names, types, and transformed sheet positions. The live root no-connect census was P4 56, C6 16, S3 15, LED6 DOUT one, and FSW one per buck. None produced a finding.

The repository-wide electrical collector emitted four pull-up warnings, one for each U13 SDA and SCL pin in each design. Both paired PCBs show fitted 4.7 kΩ pull-ups to S3_3V3 through R18 (SDA) and R19 (SCL), so all four warnings are false positives newly exposed by graph recovery. The existing reasoning code was left unchanged and the v2 expectation of zero new false flags is unmet.
