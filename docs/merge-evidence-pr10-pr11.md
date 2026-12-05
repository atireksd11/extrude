# Scored evidence for PR #10 and #11

## Method and source revisions

The Dec 4 cycle 2 build used detached worktrees at #10 `20d66bbd27750c5b437b4a0b009a2133f4533d74` and #11 `b04aad503f7e11c1ecf48a8be2f8a87451857234`. The verified base was #64 `abba769aedc583f2ed7b2594a55199b67df64dc6`. The mechanism check ran Atlas and the direct collector first, then hand-matched Astra #11 before scoring the cohort. Scoring reused those saved results. The collector read pinned bare repos outside `/tmp` without an audit server. No tuning was done.

- Governing spec, Dec 4, 2026: `hidden_files/specs/2026-12-04-c2-pr10-pr11-scored-evidence-relaunch.md`
- Relaunch spec, Dec 3, 2026: `hidden_files/specs/2026-12-03-pr10-pr11-scored-evidence-relaunch.md`
- Adopted spec, Dec 2, 2026: `hidden_files/specs/2026-12-02-c3-pr10-pr11-scored-evidence.md`, including Design → Inputs for Shashvat and Astra.
- DT3, Nov 15, 2026: `files/deep-test-3-ground-truth-2026-11-15.md`, Repos, Scored checklist, and Per-repo findings.
- M3, Nov 28, 2026: `hidden_files/m3-test-set-ground-truth-2026-11-28.md`, Selection confirmation, Per-repo findings §§11–15, and Corrections → 2026-12-01. The FSW correction is applied-to-zero by construction. Nest contributes zero defects and its collector result is a gap.
- M1, Nov 18, 2026: `hidden_files/product-verify-2026-11-18/m1-ground-truth-2026-11-18.md`, Repos and §§8–10.

I matched each checklist or second-list item to the named part or pin and the specific problem. A false flag is an emitted finding contradicted by a fixed Correct entry or by the cited pinned evidence for that claim. Counts are per emitted row. Findings scoped to another design in the same repo or lacking support for either disposition carry no score. Bare-repo raw totals include those rows. In particular, a raw finding on a clean target supplies no false-flag verdict by itself. Finder references below are 1-based ordinals in the saved `collector-<head>/<repo-basename>.json` files under `/workspace/work/c2`, with identifying messages and paths in the notes.

## Pinned target revisions

| Repository | Collector revision |
|---|---|
| foostan/crkbd | `1747b2623b018a7b5acc6d1f7e316debad96a727` |
| kata0510/Lily58 | `58c649797c185b7b32b9928d4546665153cfacfd` |
| OLIMEX/ESP32-POE | `deb38a377d50eadb04ddc7118a17a5ae58b1ee53` |
| greatscottgadgets/hackrf | `3a63b29953a3b763f428821e02110def9fb1cade` |
| ErenErenel/Webcam-Design | `3b5b1e54f0711e720bdcf7477e6e2bbe46252c03` |
| BrijModi/ESP32-Dev-Kit-Clone | `ab7d6491243f16dd0895d63786f04da362e704fb` |
| Rufilla/ESP32_HAT | `b02f0acafc18509c680914fab8fbd77329ffb6d9` |
| josefadamcik/SofleKeyboard | `fb294f7c58d0f91c379a9ef339159d4d056643e9` |
| OLIMEX/ESP32-EVB | `a3ec2f448109cb8f35ce7cb21a027bb7c837ab61` |
| davidphilipbarr/Sweep | `8ba72a256d627567660ecc0b6f51bb18fa8badb5` |
| Shashvat1333/Bluetooth-Audio-Transmiter | `f5c2b29347f9eaced1b67b3011b986baca8b7777` |
| INFRATICS/aura-home-rev-b | `616e88d4c6741885ad73022889e6ea44ce34afdd` |
| AuthorsWisdom/ssp-wedge-keyboard | `3aad9a9b79310159ff825a16181c406c665cca47` |
| iMike78/nest-mini-drop-in-pcb | `7094b18aac562fbd5d164eb156f45ce5035f65a7` |
| Hanqaqa/Easyduino | `53b14b66d64f25c55f88971c1c1b51656126bd30` |
| Open-BeatBox/Open-BeatBox_Hardware | `e6408ddbcf379562d4c9a3ac731f4e5beadb7dc5` |
| atireksd11/astra-companion | `0c8afb27b14d1b6190441f2ab683fe8058f7e7f0` |

## Scores at #10

| Target | Raw | Electrical ran | DT3 checklist or second list | Confirmed false flags |
|---|---:|:---:|---|---:|
| crkbd | 35 | Yes | DT3 §6 gives PASS coverage | 10 |
| ESP32-PoE | 15 | Yes | DT3 §7 gives PASS coverage | 0 |
| Dev-Kit-Clone | 1 | Yes | DT3 #2 caught (J1 ESD, row 1). #1 CP2102 VDD/REGIN and #10 usable BOM missed. | 0 |
| ESP32_HAT | 3 | Yes | DT3 #9 J3 shield missed. | 3 |
| Sofle | 30 | Yes | M1 §8 coverage | 0 |
| ESP32-EVB | 6 | Yes | M1 §9 USB-UART1 D+/D− ESD caught, row 5. Outside the eleven-item checklist. | 1 |
| Sweep | 12 | Yes | M1 §10 coverage | 4 |
| Shashvat | 4 | Yes | 4/4 with pinned DRC corroboration. Three bar items in direct output. | 0 |
| aura | 0 | Yes | M3 §11, 0/0 | 0 |
| ssp | 49 | Yes | M3 §12, 0/1. U4 ceramic output missed. | 49 |
| Easyduino | 9 | Yes | M3 §14, 1/3. J1/U3 and J2 ESD caught (rows 5–7). VDD bulk and VBUS/RSTb missed. | 0 |
| BeatBox | 11 | Yes | M3 §15, 1/3. J301 ESD caught (row 4). CAN TVS and LED A headroom missed. | 0 |
| Astra | 2 | Yes | 0/11 deletion parity, 11 false-passes | 1 |
| **Total** | | **13/13** | **DT3 1/11 (1/4 measurable), second list 2/7** | **68** |

## Scores at #11

| Target | Raw | Electrical ran | DT3 checklist or second list | Confirmed false flags |
|---|---:|:---:|---|---:|
| crkbd | 469 | Yes | DT3 §6 gives PASS coverage | 227 |
| ESP32-PoE | 19 | Yes | DT3 §7 gives PASS coverage | 0 |
| Dev-Kit-Clone | 1 | Yes | DT3 #2 caught (J1 ESD, row 1). #1 CP2102 VDD/REGIN and #10 usable BOM missed. | 0 |
| ESP32_HAT | 1 | Yes | DT3 #9 J3 shield missed. | 1 |
| Sofle | 33 | Yes | M1 §8 coverage | 1 |
| ESP32-EVB | 6 | Yes | M1 §9 USB-UART1 D+/D− ESD caught, row 5. Outside the eleven-item checklist. | 1 |
| Sweep | 112 | Yes | M1 §10 coverage | 0 |
| Shashvat | 4 | Yes | 4/4 with pinned DRC corroboration. Three bar items in direct output. | 0 |
| aura | 0 | Yes | M3 §11, 0/0 | 0 |
| ssp | 49 | Yes | M3 §12, 0/1. U4 ceramic output missed. | 49 |
| Easyduino | 7 | Yes | M3 §14, 1/3. J1/U3 and J2 ESD caught (rows 3–5). VDD bulk and VBUS/RSTb missed. | 0 |
| BeatBox | 7 | Yes | M3 §15, 1/3. J301 ESD caught (row 4). CAN TVS and LED A headroom missed. | 0 |
| Astra | 18 | Yes | 11/11 deletion parity, 0 false-passes | 1 |
| **Total** | | **13/13** | **DT3 1/11 (1/4 measurable), second list 2/7** | **280** |

## Item and false-flag evidence

- **Dev-Kit-Clone and ESP32_HAT.** The J1 protection finding names USB D+/D− with no external ESD (DT3 item 2). It supplies no U3 VDD/REGIN or BOM evidence (items 1 and 10). The HAT results supply no J3 shield evidence (item 9). HAT row 1 at both heads flags Y1/C4/C5 despite their deliberate NC status and the internal clock (DT3 §2 Correct). #10 rows 2–3 demand I²C pull-ups for the unused J5 expansion pins (same Correct list).
- **crkbd, both heads.** In the collector block paired with corne-cherry hotswap, #10 rows 1–10 and #11 rows 218–227 contain the same ten false flags. Rows 1, 2, 8 and 9 in that block mistake RE1A/REB encoder signals for an on-board I²C bus (DT3 §6 Correct). Rows 3 and 10 claim absent crystal footprints although `corne-cherry.kicad_pcb` has Y1 and rY1 respectively. Rows 4 and 7 miss the USB ESD array, and 5–6 miss the CC pull-downs (DT3 §6 Correct). The repeated block paired with corne-chocolate is outside the scored board. The model-path findings were not counted without a verified resolution for their exact footprint context.
- **crkbd, #11 assembly.** Rows 1–25 and 26–50 report missing footprints by comparing unannotated left/right source-sheet refs such as `R?` and `rU?` directly with the annotated two-half PCB. Rows 51–217 issue the reciprocal orphan claims against that board by using the same mismatched reference inventory. Each row is a false parity attribution. The paired PCB carries annotated footprint references and sheet-qualified symbol paths for both halves. DT3 §6 identifies this two-half assembly and the verified BOM coverage. Rows 228–444 repeat the assembly failure on corne-chocolate and are outside this board's score.
- **ESP32-PoE and ESP32-EVB.** M2's UEXT and capacitor/USB findings do not contradict the specific DT3 §7 Correct entries. The #11 C29/R23 claims are left unadjudicated. EVB row 1 at each head applies fitted-capacitor derating to `NA(47uF/6.3V/20%/X5R/C0805)`, a non-fitted position named in the finding itself. The other EVB capacitor and UEXT claims are outside the verified M1 §9 entries. The USB-UART1 ESD finding agrees with M1 §9.
- **Sofle and Sweep.** Sofle #11 row 1 treats `REF**` board-only or mechanical PCB graphics and fixtures as missing electrical schematic parts. The pinned `Sofle_Pico.kicad_pcb` identifies these footprints, including the board-only logo. The Sofle J3 pull-up findings do not establish the status of the connected OLED module (M1 §8). Sweep #10 rows 1–4 demand I²C pull-ups for direct-wired keys on Switch11/12 and their right-half counterparts (M1 §10). #11's remaining pull-up warnings are in Sweep Mini. The #11 Sweep assembly claims refer to Mini or half-swept, outside the Bling LP score.
- **ssp.** Rows 1–49 at each head flag ENC1 and SW1–SW48 as BOM omissions and request fitting or documenting them. The pinned `keyboard-pcb/fab/hand-solder.csv` explicitly supplies ENC1 as a hand-fitted encoder and all 48 as hand-fitted Kailh sockets. These are documented assembly exclusions from the JLC list. M3 §12 describes the matrix, encoder and JLC/DNP context. J2 DNP was not flagged. No row names the U4 ceramic-only output.
- **Easyduino and BeatBox.** Easyduino's ESP32S3 protection findings identify both ports, so they earn one item together. There is no finding for U3-6 bulk bypass or for U3-8 VBUS sense and U3-9 RSTb (M3 §14). BeatBox row 4 identifies the lighting board's USB J301 protection gap. No row identifies D404/D405 floating common anodes or string A's voltage headroom (M3 §15). The other port, LCD and derating findings point to sibling designs.
- **Astra.** The first hand score matched #11 rows 1–11 one-for-one to BOM-included schematic parts missing their board footprints: SW1/SW3/SW6, R36/R37/R38, C32/C33/C34, U13 and UE1. Evidence paths are `hardware/astracompanion/astracompanion.kicad_sch` and `hardware/astracompanion/astracompanion.kicad_pcb` at `0c8afb27b14d1b6190441f2ab683fe8058f7e7f0`; the Dec 2 spec fixes the deletion list from `e0751c92`. #10 has no assembly finding. Its row 1 treats DS2 SPI_CLK as an I²C SCL line requiring pull-up, contradicted by the SPI net and the pinned SPI evidence in [PR #11's trust-blocker record](https://github.com/atireksd11/extrude/blob/b04aad503f7e11c1ecf48a8be2f8a87451857234/docs/trust-blockers.md). #11 row 12 labels the `REF**` board mounting holes as missing schematic symbols. Those holes are mechanical footprints, outside the deletion list. The #11 undriven claims and the J4 ESD claim earn no parity credit.
- **Shashvat.** At both heads, rows 1–3 identify floating U4-1 VREF, floating U4-6 SCKI, and U4 LRCK wired to U3 IO27 while firmware selects GPIO28. The fixed fourth item is corroborated by the pre-existing pinned [Gerbers/DRC.rpt](https://github.com/Shashvat1333/Bluetooth-Audio-Transmiter/blob/f5c2b29347f9eaced1b67b3011b986baca8b7777/Gerbers/DRC.rpt), which records 11 J3 solder-mask bridges and four unconnected items. The direct collector supplies 3/4 of that bar. Its fourth finding concerns an unestablished BCK/LRCK master. The fixed bar's one ground-plane warning is recorded separately as historical and is absent from the saved direct output and cited DRC report.

## Known gaps at both heads

| Target | Saved collector error at #10 and #11 |
|---|---|
| Lily58 | `BlobUnavailable: This file exceeds the 8 MiB analysis limit.` |
| HackRF | `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc4 in position 55967: invalid continuation byte` |
| Webcam | `UnicodeDecodeError: 'utf-8' codec can't decode byte 0x93 in position 699: invalid start byte` |
| Nest | `ValueError: Not checked: unreadable schematic alternativ-pcb-antenna/esp32p4.kicad_sch: ValueError` |

All four errors match the recorded errors in PR #62's **Pinned direct collector results** at both heads. Under amended AC2 these calls have no score or electrical-layer result. The six Webcam checklist items (DT3 #3–7 and #11) and Lily58 item #8 are unmeasured. HackRF has no checklist item. [PR #62](https://github.com/atireksd11/extrude/pull/62)

The stack top, PR #64 `abba769`, runs all 15 repos: the latest verify log measuring it, `hidden_files/product-verify-2026-12-03-c3.md` (Dec 3, 2026, cycle 3, evening), records M1 Robust MET (retained) — 0 crashes / 0 refusals on all 16 audits, all 15 repos measured, score 10/11, 2 false flags. The 4 known gaps are therefore gaps in the #10/#11 measurement only, not gaps in the product.

The cited log is at `~/workspace/goals/extrude-ai/hidden_files/product-verify-2026-12-03-c3.md`, line 215 for the M1 statement. The citation and measurements are supplied from that log. The stack top was not remeasured.

## Atlas and milestone comparison

| Full Atlas suite | PR #62 passed / failed / skipped | Fresh passed / failed / skipped |
|---|---:|---:|
| main `ce5826d` | 63 / 3 / 0 | 63 / 3 / 0 |
| #10 | 99 / 3 / 0 | 99 / 3 / 0 |
| #11 | 114 / 3 / 0 | 114 / 3 / 0 |

The same three pre-existing native KiCad failures occurred on all three heads. The test names in `tests/test_kicad_audit.py` are `test_native_hierarchical_sheet_evidence`, `test_native_workspace_api_gate` and `test_real_native_phase2_gate`. Every raw collector total, rule breakdown, layer status and recorded error reproduced PR #62. There were zero reproduction differences to adjudicate.

| Measurement | #10 | #11 | Recorded reference |
|---|---:|---:|---|
| M1 robustness, successful 15-repo calls | 11/15 repos (12/16 audits incl. Shashvat) | 11/15 repos (12/16 audits incl. Shashvat) | #64 15/15, 0 crashes / 0 refusals on 16 audits |
| M2, Shashvat | 4/4 combined, 3/4 direct | 4/4 combined, 3/4 direct | 4 fixed items, including the pinned DRC group |
| M3, DT3 checklist catches | 1/11 | 1/11 | Bar ≥6/11. #64 measured 10/11. |
| M3, confirmed false-flag rows | 68 | 280 | #64 measured 2 false flags over its 15-repo run. Here the counts cover the 13 measurable targets, including Shashvat and Astra. |
| M3, second-list catches | 2/7 | 2/7 | Seven defects after the Dec 1 FSW correction |
| M4, Astra deleted parts flagged | 0/11 | 11/11 | 11/11 and zero false-passes |

The expectation for #10 was approximately the baseline of 1/11 and roughly 44 false flags. The measured checklist matches the expectation and the confirmed flag count is higher. The expectation for #11 was between baseline and stack top. Its checklist stayed at 1/11 and its confirmed false flags increased, driven primarily by crkbd assembly parity. The stack-top score and flags come from the separate verify log with its own coverage.

No code changed. This evidence does not itself approve #10 or #11. The review job makes that call.

## Raw collector reproduction against PR #62

| Target | #10 PR #62 | #10 fresh | #11 PR #62 | #11 fresh |
|---|---|---|---|---|
| foostan/crkbd `1747b262` | 35 (clock 4, models 15, protection 4, pullup 8, usb 4); electrical ran: True | 35 (clock 4, models 15, protection 4, pullup 8, usb 4); electrical ran: True | 469 (assembly 434, clock 4, models 15, protection 4, pullup 8, usb 4); electrical ran: True | 469 (assembly 434, clock 4, models 15, protection 4, pullup 8, usb 4); electrical ran: True |
| kata0510/Lily58 `58c64979` | Unmeasured (BlobUnavailable: This file exceeds the 8 MiB analysis limit.) | Unmeasured (BlobUnavailable: This file exceeds the 8 MiB analysis limit.) | Unmeasured (BlobUnavailable: This file exceeds the 8 MiB analysis limit.) | Unmeasured (BlobUnavailable: This file exceeds the 8 MiB analysis limit.) |
| OLIMEX/ESP32-POE `deb38a37` | 15 (capacitor 6, protection 3, pullup 6); electrical ran: True | 15 (capacitor 6, protection 3, pullup 6); electrical ran: True | 19 (assembly 4, capacitor 6, protection 3, pullup 6); electrical ran: True | 19 (assembly 4, capacitor 6, protection 3, pullup 6); electrical ran: True |
| greatscottgadgets/hackrf `3a63b299` | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc4 in position 55967: invalid continuation byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc4 in position 55967: invalid continuation byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc4 in position 55967: invalid continuation byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc4 in position 55967: invalid continuation byte) |
| ErenErenel/Webcam-Design `3b5b1e54` | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0x93 in position 699: invalid start byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0x93 in position 699: invalid start byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0x93 in position 699: invalid start byte) | Unmeasured (UnicodeDecodeError: 'utf-8' codec can't decode byte 0x93 in position 699: invalid start byte) |
| BrijModi/ESP32-Dev-Kit-Clone `ab7d6491` | 1 (protection 1); electrical ran: True | 1 (protection 1); electrical ran: True | 1 (protection 1); electrical ran: True | 1 (protection 1); electrical ran: True |
| Rufilla/ESP32_HAT `b02f0aca` | 3 (clock 1, pullup 2); electrical ran: True | 3 (clock 1, pullup 2); electrical ran: True | 1 (clock 1); electrical ran: True | 1 (clock 1); electrical ran: True |
| josefadamcik/SofleKeyboard `fb294f7c` | 30 (models 26, pullup 4); electrical ran: True | 30 (models 26, pullup 4); electrical ran: True | 33 (assembly 3, models 26, pullup 4); electrical ran: True | 33 (assembly 3, models 26, pullup 4); electrical ran: True |
| OLIMEX/ESP32-EVB `a3ec2f44` | 6 (capacitor 3, protection 1, pullup 2); electrical ran: True | 6 (capacitor 3, protection 1, pullup 2); electrical ran: True | 6 (capacitor 3, protection 1, pullup 2); electrical ran: True | 6 (capacitor 3, protection 1, pullup 2); electrical ran: True |
| davidphilipbarr/Sweep `8ba72a25` | 12 (pullup 12); electrical ran: True | 12 (pullup 12); electrical ran: True | 112 (assembly 108, pullup 4); electrical ran: True | 112 (assembly 108, pullup 4); electrical ran: True |
| Shashvat1333/Bluetooth-Audio-Transmiter `f5c2b293` | 4 (clock 3, firmware 1); electrical ran: True | 4 (clock 3, firmware 1); electrical ran: True | 4 (clock 3, firmware 1); electrical ran: True | 4 (clock 3, firmware 1); electrical ran: True |
| INFRATICS/aura-home-rev-b `616e88d4` | 0 (no findings); electrical ran: True | 0 (no findings); electrical ran: True | 0 (no findings); electrical ran: True | 0 (no findings); electrical ran: True |
| AuthorsWisdom/ssp-wedge-keyboard `3aad9a9b` | 49 (assembly 49); electrical ran: True | 49 (assembly 49); electrical ran: True | 49 (assembly 49); electrical ran: True | 49 (assembly 49); electrical ran: True |
| iMike78/nest-mini-drop-in-pcb `7094b18a` | Unmeasured (ValueError: Not checked: unreadable schematic alternativ-pcb-antenna/esp32p4.kicad_sch: ValueError) | Unmeasured (ValueError: Not checked: unreadable schematic alternativ-pcb-antenna/esp32p4.kicad_sch: ValueError) | Unmeasured (ValueError: Not checked: unreadable schematic alternativ-pcb-antenna/esp32p4.kicad_sch: ValueError) | Unmeasured (ValueError: Not checked: unreadable schematic alternativ-pcb-antenna/esp32p4.kicad_sch: ValueError) |
| Hanqaqa/Easyduino `53b14b66` | 9 (protection 7, pullup 2); electrical ran: True | 9 (protection 7, pullup 2); electrical ran: True | 7 (protection 7); electrical ran: True | 7 (protection 7); electrical ran: True |
| Open-BeatBox/Open-BeatBox_Hardware `e6408ddb` | 11 (capacitor 2, protection 5, pullup 4); electrical ran: True | 11 (capacitor 2, protection 5, pullup 4); electrical ran: True | 7 (capacitor 2, protection 5); electrical ran: True | 7 (capacitor 2, protection 5); electrical ran: True |
| atireksd11/astra-companion `0c8afb27` | 2 (protection 1, pullup 1); electrical ran: True | 2 (protection 1, pullup 1); electrical ran: True | 18 (assembly 12, protection 1, undriven 5); electrical ran: True | 18 (assembly 12, protection 1, undriven 5); electrical ran: True |
