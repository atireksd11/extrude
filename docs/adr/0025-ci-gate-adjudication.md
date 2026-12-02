# 0025. Legacy hardware CI gate adjudication

**Date:** 2026-12-02
**Status:** Proposed for weekly engineering review

## Context

At PR #61 head `818745e`, the workflow `Offline stabilization gate` (`.github/workflows/offline.yml`), job `test`, failed only at **Legacy hardware harness**. Both GitHub runs reported 316 passed, 5 failed and 2 skipped. The same workflow command, `xvfb-run -a python -m pytest -q -m legacy --basetemp "$RUNNER_TEMP/pytest-legacy"`, reproduced the same five failures locally under Python 3.13 with 315 passed and 3 skipped. The downstream smoke steps were skipped on GitHub after the harness failed. [Push job](https://github.com/atireksd11/extrude/actions/runs/46781423258/job/143120325150) · [PR job](https://github.com/atireksd11/extrude/actions/runs/46781659254/job/143121122878)

PR #59 is a zero-file control. Its runner failed the same five tests with the same missing paths and missing STL assertion. That establishes a pre-existing failure signature shared with the control. It does not establish a runner-only cause or exclude a fix in shared repository code. [PR #59 files](https://github.com/atireksd11/extrude/pull/59/files) · [Control job](https://github.com/atireksd11/extrude/actions/runs/46726782703/job/142926868052)

## Decision

Record the control match and carry forward the Nov 30 review's wording, as quoted in the spec, “This does not block the stack”. The weekly engineering review owns the final disposition. AC2 remains unmet pending a verified fix or final adjudication.

| Failing test | Evidence | Classification | Re-open condition |
|---|---|---|---|
| `tests/phase0/test_phase0_gate.py::test_baseline_snapshot_exists` | Missing `eval/proxy_tasks/results-baseline.json`. The assertion says `run: python -m eval.snapshot_baseline`. | In-repo fix candidate, unverified. | Re-open when the generator produces a valid snapshot in a clean CI-equivalent checkout and the unchanged test can be rerun against it. |
| `tests/phase0/test_phase0_gate.py::test_repair_results_use_solid_verifier` | `FileNotFoundError` for `eval/arm_benchmark/results-repair.json`. | Environmental input missing. The existing generator requires live model calls and the workspace had no configured model key. | Re-open when an authenticated generation run or a verified canonical repair report is available to a clean runner and the unchanged test can be rerun. |
| `tests/test_quote_as_improvement_guard.py::test_solid_repair_report_is_valid` | `FileNotFoundError` for `eval/arm_benchmark/results-repair.json`. | Same model-dependent input as above. | Re-open when the verified repair report is available on a clean runner and the unchanged guard can be rerun. |
| `tests/test_quote_as_improvement_guard.py::test_legacy_results_json_without_quote_flag_passes` | `FileNotFoundError` for `eval/arm_benchmark/results.json`. | Environmental input missing. The existing benchmark generator requires live model calls and the workspace had no configured model key. | Re-open when an authenticated generation run or a verified canonical legacy report is available to a clean runner and the unchanged guard can be rerun. |
| `tests/test_mechanical_e2e.py::test_real_openscad_emits_preview_and_stl` | Preview assertion passed. `assert result.stl_path is not None` failed with `stl_path=None` locally and on the runner. | Unresolved. OpenSCAD and Xvfb were present and the zero-file control failed identically. | Re-open when an instrumented reproduction captures the STL export command's exit status and stderr or identifies the code path that drops the STL result. |

Re-open this decision immediately if a later PR changes the affected fixture generation or OpenSCAD export paths and adds a failure or changes this signature against an unchanged control under the same runner configuration.

## Consequences

The gate stays red and the merge-readiness pack records the evidence for review. PR #10 and #11 still need approval and the stack still needs CI adjudication. The evidence pack adds documentation only. The test skips reported above are from the original runs. The two workflow smoke steps were skipped because the harness failed.
