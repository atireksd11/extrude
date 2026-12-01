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
