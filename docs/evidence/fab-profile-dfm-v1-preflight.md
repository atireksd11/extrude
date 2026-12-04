## Stopped before implementation — AC2 blocked

The spec requires KiCad to refill zones in the fab DRC command and emit the
sentinel exactly once. Both conditions failed on the available Linux CLI:

- KiCad CLI 9.0.2 returned exit 1 and `Unknown argument: --refill-zones`
  for the required invocation. There was no JSON report.
- A diagnostic run without that flag on a four-layer copy of the phase 2
  clean fixture produced these results. The copy adds two inner layers to
  the fixture. The original board stayed untouched.

| Diagnostic | Exit | Total DRC violations | Sentinel occurrences |
| --- | ---: | ---: | ---: |
| Stock rules | 5 | 3 | 0 |
| Valid fab rules with the specified unconditional 100 mm clearance sentinel | 5 | 6 | 3 |
| Same rules with an invalid constraint appended | 5 | 3 | 0 |

The three stock violations also appeared in the valid run. The malformed
rule dropped the sentinel with the same exit code as the other runs.
An exact-once assertion would reject the valid rule file on this board.
No production coverage row or fallback was implemented. The existing
native harness directly invoked on the clean fixture returned
`KiCad DRC JSON is invalid or lacks required check coverage` on this CLI.

## Stack and sources

Fresh `git ls-remote` and GitHub PR metadata agreed that PR #64 points to
`abba769aedc583f2ed7b2594a55199b67df64dc6` on `codex/board-only-audit-mode`.
This differs from the supplied full SHA `abba769ead587f2d7f29a4551986b7fd64c6`.
A fresh listing at the verified revision showed ADR 0027 as the highest
number and 0029 available. The draft carries a preflight record only.

- `hidden_files/specs/2026-12-03-fab-profile-dfm-v1.md`
- `hidden_files/fab-profile-dfm-ground-truth-2026-12-04.md`

Re-read JLCPCB's [Rigid PCB capabilities](https://jlcpcb.com/capabilities/Capabilities)
on 2026-12-04. For the evaluated two-layer and multilayer standard service:

- **C1.** Trace and space are 0.10 mm for two layers and 0.09 mm for
  multilayer. The competing two-layer design-guide/blog value is 0.127 mm.
- **C2.** Standard vias are 0.15 mm drill and 0.25 mm pad. The published
  preferred drill is 0.20 mm, which the original spec expected as the
  two-layer limit. The page lists single-layer fabrication separately as NPTH only.
- **C3.** PTH pad absolute annular minima are 0.18 mm for two layers and
  0.15 mm for multilayer, versus the spec's 0.125 and 0.10 mm. The
  capability heading says ≥0.20 mm. Recommended values are 0.25 and
  0.20 mm. Via capability is specified by drill and pad size.
- **C4.** The design-guide/blog conflict recorded by ground truth is
  0.127 mm trace/space and 0.13 mm annular ring. The capabilities page governs.
- Standard PTH drill is 0.15 mm for both evaluated classes. NPTH drill is
  0.50 mm. Copper edge clearance is 0.20 mm routed and 0.40 mm V-cut.

## Baseline and remaining acceptance

Fifteen pinned boards were attempted before any implementation. Ten
produced stock DRC reports. ESP32 HAT, Aura, Nest, Easyduino and BeatBox
failed to load under KiCad 9.0.2. The workspace ground-truth file records
each count or failure. The table below counts the JSON violations array
separately from unconnected items.

| Pinned target | Revision | Project/rules HTTP status | DRC violations | Unconnected items |
| --- | --- | --- | ---: | ---: |
| [crkbd](https://github.com/foostan/crkbd/blob/1747b2623b018a7b5acc6d1f7e316debad96a727/pcbs/corne-cherry/hotswap/corne-cherry.kicad_pcb) | 1747b2623b018a7b5acc6d1f7e316debad96a727 | 200/404 | 194 | 0 |
| [lily58](https://github.com/kata0510/Lily58/blob/58c649797c185b7b32b9928d4546665153cfacfd/Pro_V2/Pro_V2.kicad_pcb) | 58c649797c185b7b32b9928d4546665153cfacfd | 200/404 | 434 | 0 |
| [olimex-poe](https://github.com/OLIMEX/ESP32-POE/blob/deb38a377d50eadb04ddc7118a17a5ae58b1ee53/HARDWARE/ESP32-PoE-hardware-revision-M2/ESP32-PoE_Rev_M2.kicad_pcb) | deb38a377d50eadb04ddc7118a17a5ae58b1ee53 | 200/404 | 178 | 1 |
| [hackrf](https://github.com/greatscottgadgets/hackrf/blob/3a63b29953a3b763f428821e02110def9fb1cade/hardware/hackrf-one/hackrf-one.kicad_pcb) | 3a63b29953a3b763f428821e02110def9fb1cade | 200/404 | 447 | 0 |
| [webcam](https://github.com/ErenErenel/Webcam-Design/blob/3b5b1e54f0711e720bdcf7477e6e2bbe46252c03/Hardware/Ereno2.kicad_pcb) | 3b5b1e54f0711e720bdcf7477e6e2bbe46252c03 | 200/200 | 140 | 0 |
| [devkit](https://github.com/BrijModi/ESP32-Dev-Kit-Clone/blob/ab7d6491243f16dd0895d63786f04da362e704fb/ESP32%20Dev%20Kit.kicad_pcb) | ab7d6491243f16dd0895d63786f04da362e704fb | 200/404 | 27 | 0 |
| [esp32hat](https://github.com/Rufilla/ESP32_HAT/blob/b02f0acafc18509c680914fab8fbd77329ffb6d9/esp32_HAT.kicad_pcb) | b02f0acafc18509c680914fab8fbd77329ffb6d9 | 200/200 | Unavailable | Unavailable |
| [sofle](https://github.com/josefadamcik/SofleKeyboard/blob/fb294f7c58d0f91c379a9ef339159d4d056643e9/Sofle_Pico/PCB/Sofle_Pico.kicad_pcb) | fb294f7c58d0f91c379a9ef339159d4d056643e9 | 200/404 | 506 | 0 |
| [evb](https://github.com/OLIMEX/ESP32-EVB/blob/a3ec2f448109cb8f35ce7cb21a027bb7c837ab61/HARDWARE/REV-L/ESP32-EVB_Rev_L.kicad_pcb) | a3ec2f448109cb8f35ce7cb21a027bb7c837ab61 | 200/404 | 321 | 0 |
| [sweep](https://github.com/davidphilipbarr/Sweep/blob/8ba72a256d627567660ecc0b6f51bb18fa8badb5/Sweep%20Bling%20LP/pcb/sweepbling-lp__pcb.kicad_pcb) | 8ba72a256d627567660ecc0b6f51bb18fa8badb5 | 200/404 | 184 | 0 |
| [aura](https://github.com/INFRATICS/aura-home-rev-b/blob/616e88d4c6741885ad73022889e6ea44ce34afdd/hardware/aura-home-rev-b.kicad_pcb) | 616e88d4c6741885ad73022889e6ea44ce34afdd | 200/200 | Unavailable | Unavailable |
| [ssp](https://github.com/AuthorsWisdom/ssp-wedge-keyboard/blob/3aad9a9b79310159ff825a16181c406c665cca47/keyboard-pcb/ssp-wedge-kb.kicad_pcb) | 3aad9a9b79310159ff825a16181c406c665cca47 | 200/200 | 142 | 0 |
| [nest](https://github.com/iMike78/nest-mini-drop-in-pcb/blob/7094b18aac562fbd5d164eb156f45ce5035f65a7/nest-mini-v2-drop-in-pcb.kicad_pcb) | 7094b18aac562fbd5d164eb156f45ce5035f65a7 | 200/200 | Unavailable | Unavailable |
| [easyduino](https://github.com/Hanqaqa/Easyduino/blob/53b14b66d64f25c55f88971c1c1b51656126bd30/ESP32S3/Easyduino_ESP32S3.kicad_pcb) | 53b14b66d64f25c55f88971c1c1b51656126bd30 | 200/404 | Unavailable | Unavailable |
| [beatbox](https://github.com/Open-BeatBox/Open-BeatBox_Hardware/blob/e6408ddbcf379562d4c9a3ac731f4e5beadb7dc5/electronics/BB_lighting_V1/BB_lighting_V1.kicad_pcb) | e6408ddbcf379562d4c9a3ac731f4e5beadb7dc5 | 200/404 | Unavailable | Unavailable |

Base Atlas reported **639 passed, 3 failed, 1 skipped, 284 deselected**.
The three pre-existing failures are in `tests/test_kicad_audit.py`:

- `test_real_native_phase2_gate`
- `test_native_hierarchical_sheet_evidence`
- `test_native_workspace_api_gate`

AC2 stopped implementation. AC1, AC4, AC5 and AC6 feature work and AC7
production review remain pending. Gerber parser evaluation, the six
mutants, the three guards, the 17-target collector comparison and the
Astra workspace gate were not run. AC3 has no measured head-versus-base
comparison or adjudicated count deltas. Its expectations remain that
only `dfm.fab_profile` findings change, native ERC/DRC counts match,
the score stays 10/11 and the 15-repo false-flag count stays two unless
a new finding is adjudicated false. `RULE_VERSION` is 9.

Review the sentinel's per-violation behavior with a CLI that supports
the required refill operation before approving an exact-once contract.
