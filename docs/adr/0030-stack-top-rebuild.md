# ADR 0030 — Rebuild the verified stack top on main

**Date** — December 5, 2026

PRs #10 and #11 are **NOT APPROVED**. Both scored DT3 1/11.
PR #10 produced 68 confirmed false flags and PR #11 produced 280.
Bottom-up merging would expose those regressions. PR #65 scored
10/11 with two false flags in the Dec 4 cycle 3 verification.

The Build 1 disposition is a fresh draft against `main` with the verified
PR #65 tree in one commit. The live merge base was `ce5826d`, and a scratch
rebase preserved the same tree. The rebuild preserves the verified behavior,
the old PRs and their provenance, and the scored and fab preflight evidence.
The remaining changes are documentation, including the corrected KiCad
citations and completed footprint mechanism record.

The rebuild needs its own review and verification approval. Verification
must reproduce 10/11 and two false flags across the 15 repositories, with
findings byte-identical to PR #65. The weekly engineering review owns the
remaining Legacy hardware harness CI fix-or-adjudicate decision. The
pre-existing five-test gap involves missing evaluation JSON and OpenSCAD.

[Merge candidate and chain inventory](../merge-order.md)
· [Scored evidence from PR #66](../merge-evidence-pr10-pr11.md)
· [Legacy CI adjudication](0025-ci-gate-adjudication.md)
