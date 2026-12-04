# PR #10 and #11 scored evidence build stopped at collector reproduction

The full Atlas suite reproduced PR #62 at all three revisions. The collector comparison is a prerequisite for hand scoring. The review job owns the approval decision.

## Inputs and revisions

- Relaunch spec dated Dec 3, 2026: `hidden_files/specs/2026-12-03-pr10-pr11-scored-evidence-relaunch.md`
- Adopted cycle-3 spec dated Dec 2, 2026: `hidden_files/specs/2026-12-02-c3-pr10-pr11-scored-evidence.md`
- Deep Test 3 checklist dated Nov 15, 2026: `files/deep-test-3-ground-truth-2026-11-15.md`
- M3 ground truth dated Nov 28, 2026, with the Dec 1 FSW correction: `hidden_files/m3-test-set-ground-truth-2026-11-28.md`. The corrected Nest Mini defect denominator is zero.
- M1 ground truth dated Nov 18, 2026: `hidden_files/product-verify-2026-11-18/m1-ground-truth-2026-11-18.md`

Fresh `git ls-remote` verified `main` at `ce5826d089c3a5c8bf679b0545b24a1f7c2e6dc0`, #10 at `20d66bbd27750c5b437b4a0b009a2133f4533d74`, #11 at `b04aad503f7e11c1ecf48a8be2f8a87451857234`, and the specified #64 base at `abba769aedc583f2ed7b2594a55199b67df64dc6`. The single Codex task-service launch attempt returned HTTP 403 `Domain forbidden` while listing environments, so the runs used the published Extrude workspace. Atlas ran in detached worktrees with Python 3.12.14 and KiCad 9.0.2. The direct electrical reasoning collector read bare Git repositories under `/workspace/work/pr10-pr11-evidence` without starting the audit server.

## Atlas reproduction

| Revision | PR #62 passed / failed / skipped | Fresh passed / failed / skipped |
|---|---:|---:|
| `main` | 63 / 3 / 0 | 63 / 3 / 0 |
| #10 | 99 / 3 / 0 | 99 / 3 / 0 |
| #11 | 114 / 3 / 0 | 114 / 3 / 0 |

All three failures were present on `main` and reproduced at both historical heads.

- `tests/test_kicad_audit.py::test_native_hierarchical_sheet_evidence` failed the ERC JSON or required-coverage assertion.
- `tests/test_kicad_audit.py::test_native_workspace_api_gate` failed the native coverage assertion.
- `tests/test_kicad_audit.py::test_real_native_phase2_gate` failed the native DRC/ERC JSON or required-coverage assertion.

## Raw collector reproduction

The columns give raw findings and rule-family counts, followed by the electrical-layer status. An unmeasured call returned an exception before yielding findings or coverage. [PR #62](https://github.com/atireksd11/extrude/pull/62)

| Target revision | #10 PR #62 | #10 fresh | #11 PR #62 | #11 fresh |
|---|---|---|---|---|
| foostan/crkbd `1747b2623b018a7b5acc6d1f7e316debad96a727` | 35 (clock 4, models 15, protection 4, pullup 8, usb 4); electrical ran: True | 35 (clock 4, models 15, protection 4, pullup 8, usb 4); electrical ran: True | 469 (assembly 434, clock 4, models 15, protection 4, pullup 8, usb 4); electrical ran: True | 469 (assembly 434, clock 4, models 15, protection 4, pullup 8, usb 4); electrical ran: True |
| kata0510/Lily58 `58c649797c185b7b32b9928d4546665153cfacfd` | Unmeasured (BlobUnavailable: This file exceeds the 8 MiB analysis limit.) | Unmeasured (BlobUnavailable: This file exceeds the 8 MiB analysis limit.) | Unmeasured (BlobUnavailable: This file exceeds the 8 MiB analysis limit.) | Unmeasured (BlobUnavailable: This file exceeds the 8 MiB analysis limit.) |
| OLIMEX/ESP32-POE `deb38a377d50eadb04ddc7118a17a5ae58b1ee53` | 15 (capacitor 6, protection 3, pullup 6); electrical ran: True | 15 (capacitor 6, protection 3, pullup 6); electrical ran: True | 19 (assembly 4, capacitor 6, protection 3, pullup 6); electrical ran: True | 19 (assembly 4, capacitor 6, protection 3, pullup 6); electrical ran: True |
| greatscottgadgets/hackrf `3a63b29953a3b763f428821e02110def9fb1cade` | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc4 in position 55967: invalid continuation byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc4 in position 55967: invalid continuation byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc4 in position 55967: invalid continuation byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc4 in position 55967: invalid continuation byte) |
| ErenErenel/Webcam-Design `3b5b1e54f0711e720bdcf7477e6e2bbe46252c03` | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0x93 in position 699: invalid start byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0x93 in position 699: invalid start byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0x93 in position 699: invalid start byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0x93 in position 699: invalid start byte) |
| BrijModi/ESP32-Dev-Kit-Clone `ab7d6491243f16dd0895d63786f04da362e704fb` | 1 (protection 1); electrical ran: True | 1 (protection 1); electrical ran: True | 1 (protection 1); electrical ran: True | 1 (protection 1); electrical ran: True |
| Rufilla/ESP32_HAT `b02f0acafc18509c680914fab8fbd77329ffb6d9` | 3 (clock 1, pullup 2); electrical ran: True | 3 (clock 1, pullup 2); electrical ran: True | 1 (clock 1); electrical ran: True | 1 (clock 1); electrical ran: True |
| josefadamcik/SofleKeyboard `fb294f7c58d0f91c379a9ef339159d4d056643e9` | 30 (models 26, pullup 4); electrical ran: True | 30 (models 26, pullup 4); electrical ran: True | 33 (assembly 3, models 26, pullup 4); electrical ran: True | 33 (assembly 3, models 26, pullup 4); electrical ran: True |
| OLIMEX/ESP32-EVB `a3ec2f448109cb8f35ce7cb21a027bb7c837ab61` | 6 (capacitor 3, protection 1, pullup 2); electrical ran: True | 6 (capacitor 3, protection 1, pullup 2); electrical ran: True | 6 (capacitor 3, protection 1, pullup 2); electrical ran: True | 6 (capacitor 3, protection 1, pullup 2); electrical ran: True |
| davidphilipbarr/Sweep `8ba72a256d627567660ecc0b6f51bb18fa8badb5` | 12 (pullup 12); electrical ran: True | 12 (pullup 12); electrical ran: True | 112 (assembly 108, pullup 4); electrical ran: True | 112 (assembly 108, pullup 4); electrical ran: True |
| Shashvat1333/Bluetooth-Audio-Transmiter `f5c2b29347f9eaced1b67b3011b986baca8b7777` | 4 (clock 3, firmware 1); electrical ran: True | 4 (clock 3, firmware 1); electrical ran: True | 4 (clock 3, firmware 1); electrical ran: True | 4 (clock 3, firmware 1); electrical ran: True |
| INFRATICS/aura-home-rev-b `616e88d4c6741885ad73022889e6ea44ce34afdd` | 0 (no findings); electrical ran: True | 0 (no findings); electrical ran: True | 0 (no findings); electrical ran: True | 0 (no findings); electrical ran: True |
| AuthorsWisdom/ssp-wedge-keyboard `3aad9a9b79310159ff825a16181c406c665cca47` | 49 (assembly 49); electrical ran: True | 49 (assembly 49); electrical ran: True | 49 (assembly 49); electrical ran: True | 49 (assembly 49); electrical ran: True |
| iMike78/nest-mini-drop-in-pcb `7094b18aac562fbd5d164eb156f45ce5035f65a7` | Unmeasured (ValueError: Not checked: unreadable schematic alternativ-pcb-antenna/esp32p4.kicad_sch: ValueError) | Unmeasured (ValueError: Not checked: unreadable schematic alternativ-pcb-antenna/esp32p4.kicad_sch: ValueError) | Unmeasured (ValueError: Not checked: unreadable schematic alternativ-pcb-antenna/esp32p4.kicad_sch: ValueError) | Unmeasured (ValueError: Not checked: unreadable schematic alternativ-pcb-antenna/esp32p4.kicad_sch: ValueError) |
| Hanqaqa/Easyduino `53b14b66d64f25c55f88971c1c1b51656126bd30` | 9 (protection 7, pullup 2); electrical ran: True | 9 (protection 7, pullup 2); electrical ran: True | 7 (protection 7); electrical ran: True | 7 (protection 7); electrical ran: True |
| Open-BeatBox/Open-BeatBox_Hardware `e6408ddbcf379562d4c9a3ac731f4e5beadb7dc5` | 11 (capacitor 2, protection 5, pullup 4); electrical ran: True | 11 (capacitor 2, protection 5, pullup 4); electrical ran: True | 7 (capacitor 2, protection 5); electrical ran: True | 7 (capacitor 2, protection 5); electrical ran: True |
| atireksd11/astra-companion `0c8afb27b14d1b6190441f2ab683fe8058f7e7f0` | 2 (protection 1, pullup 1); electrical ran: True | 2 (protection 1, pullup 1); electrical ran: True | 18 (assembly 12, protection 1, undriven 5); electrical ran: True | 18 (assembly 12, protection 1, undriven 5); electrical ran: True |

The collector returned findings for **13/17** targets at #10 and **13/17** at #11.
Every recorded total, rule-family breakdown, layer status, and unmeasured error reproduced.

## Stop condition and acceptance status

- **AC1 met.** Atlas totals and the three failures match PR #62.
- **AC2 unmet.** Both heads reproduced four collector failures before the layer returned results. Lily58 hit the 8 MiB analysis limit, HackRF and Webcam Design hit strict UTF-8 decoding errors, and Nest Mini hit a parse error in a schematic under the alternate-antenna design. These are collector coverage failures at the pinned revisions. Nest Mini's zero-defect ground truth comes from the Dec 1 FSW correction and supplies no finding count for the failed calls.
- **AC3 and AC4 unmet.** The full-cohort prerequisite blocked the initial Astra hand score, all cohort scores, the milestone comparison, and the scored merge-order row updates.
- **AC5 partially met.** The diff contains this Markdown record only. No production code changed. The scored two-file deliverable remains incomplete.
- **AC6 partially met.** The expected #10 result was about 1/11 with roughly 44 false flags. The expected #11 result was between baseline and the stack top. Neither expectation yielded a measured score because the full-cohort gate failed. No tuning was done. The review job owns the approval call.
