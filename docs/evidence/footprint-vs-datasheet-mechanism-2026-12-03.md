# Footprint-vs-datasheet v2 mechanism check

The pre-implementation stop condition in the adopted spec was triggered by the
N6 measurements. This draft records the stop under AC1.

## Inputs

- `hidden_files/specs/2026-12-03-footprint-vs-datasheet-v2-relaunch.md`
- `hidden_files/specs/2026-12-02-c3-footprint-vs-datasheet-v2.md`
- `hidden_files/footprint-vs-datasheet-ground-truth-2026-12-02.md`

A fresh `git ls-remote` resolved both `refs/pull/64/head` and
`refs/heads/codex/board-only-audit-mode` to
`f56612a6a7642bacd0c3b37f5df69205f4940d8d`, matching the requested base.
A fresh listing of `docs/adr/` showed that 0028 was available.

## Base reproduction

`parse_board()` read OLIMEX ESP32-GATEWAY Rev H at
`d45c9bc8120534b130a4f8bb8fa6cd3dc78e4ea0` and returned 110 footprints.
The counts came from the base pad dictionary and the ordered source pad rows.

| Rev H reference | Base dictionary keys | Base distinct numeric Cu | Base raw rows | Draft head |
| --- | ---: | ---: | ---: | --- |
| U1 | 7 | 6 | 12 | Same parser and collector as base |
| U4 | 34 | 33 | 50 | Same parser and collector as base |

The base S-expression reader preserved the full U1 description:

```text
SOT-563-6;https://www.ti.com/lit/ds/symlink/tps62a02a.pdf?ts=1713163235452&ref_url=https%253A%252F%252Fwww.ti.com%252Fproduct%252FTPS62A02A%252Fpart-details%252FTPS62A02ADRLR
```

The direct collector used the pinned Git blobs and inventory scoped to Rev H
because the full Gateway inventory selects Rev A first. Rev H ran board-only,
returned one finding in total and zero `electrical.footprint` findings, and
reported 19 parsed zone forms, zero skipped, and four copper zones including two
on GND. It emitted the schematic and pin-count skips. The full pinned Nest
inventory at `7094b18aac562fbd5d164eb156f45ce5035f65a7` yielded zero findings,
including zero footprint pin-count findings. Its root design yielded zero
when scoped separately as well.

## AC1 stop

Both copies of `nest-mini-v2-drop-in-pcb.kicad_pcb` have the same N6 U3
measurements. Computing Euclidean distances over all pairs of its 26 raw pad
rows gives a minimum of **0.00 mm**. The 1.68 × 1.68 mm front and back copper
rows for pad 17 share the centre (0, 0). The ground truth calls **0.24 mm** the
raw minimum. Deduplicating centres first gives **0.240416 mm**. N6 still has
17 distinct numeric copper numbers and 0.50 mm signal pitch.

The first copper row for pad 17 is a 0.50 × 0.50 mm thermal via at
(−0.59, −0.59) with a 0.30 mm drill and `*.Cu` layers. Design §1 would retain
that row. The 1.68 × 1.68 mm exposed-pad rows listed in N6 occur later in source
order. The implementation gate requires exact reproduction and directs a stop
when the census differs.

## Acceptance status

AC1 is unmet. Implementation, the SOIC-8 census (AC5), post-fix calibration and
Astra byte comparison (AC2), the 17-target collector comparison and Astra
workspace gate (AC3), and synthetic, Atlas, ADR, and production review checks
(AC4, AC6, AC7) stopped at that gate. No cohort deltas were adjudicated.
The requested comparison targets are zero finding changes on the 15 repos
except adjudicated genuine geometry findings, byte-identical Astra MK1
footprint evidence, checklist score 10/11, two existing false flags, and
10 synthetic outcomes as specified. Those are expectations for the build.
The Atlas allowance for the three pre-existing native KiCad failures was not
exercised. The recorded commands were the direct base parser/collector runs
and the independent pad-row distance calculation.

## Dec 4, 2026 — Cycle 3 addendum

The footprint-vs-datasheet v2 implementation landed on PR #65 at
`535b22d`. AC1 is met. The N6 calibration distinguishes duplicate copper
rows at a shared centre from distinct centres used for the spacing check.
The Dec 3 stop above records the original trial.

Cycle 3 verified all seven acceptance criteria. The 15-repo measurement
returned 10/11 and two existing false flags, with zero finding changes
against PR #64 at `abba769`.

[PR #65 implementation](https://github.com/atireksd11/extrude/pull/65)
· [ADR 0028](../adr/0028-footprint-vs-datasheet-v2.md)
