## Dec 4 cycle 3 relaunch stopped at the stock DRC baseline

Four independently measured stock DRC counts differ from the expected
counts in the previous preflight. Crkbd measured 128 vs 194, Lily58 483
vs 434, DevKit 3 vs 27, and SSP 50 vs 142. The relaunch requires a stop
on any difference. The remaining six loadable boards matched, including
the one Olimex-POE unconnected item. The workspace ground-truth file at
`hidden_files/fab-profile-dfm-ground-truth-2026-12-04.md` now records the
measured counts and each load failure. Its fixed profile values, mutants,
and guards are preserved.

Fresh `git ls-remote` verified PR #64 at
`abba769aedc583f2ed7b2594a55199b67df64dc6`. ADR 0027 is the highest at the
verified revision; 0028 is the next free number (held for footprint v2 per
the plan), so the fab ADR is 0029. Work ran directly in the published
Extrude Cloud workspace on the existing PR #67 branch.

## AC2 fixture recheck

System Python imported KiCad 9.0.2's `pcbnew`. This binding exposes
`ZONE_FILLER(board).Fill(board.Zones())` for the refill operation. The
named `RefillAllZones()` method is absent. Fill and `SaveBoard` both
returned true on the four-layer copy of the phase-2 clean fixture. This
fixture contains zero zones. KiCad read the resulting saved copy and
reported the same stock total as the original four-layer copy before save.

| Fixture run | Exit | Total violations | Sentinel |
| --- | ---: | ---: | ---: |
| Stock, before refill | 5 | 3 | 0 |
| Stock, after refill and save | 5 | 3 | 0 |
| Valid fab rules after refill | 5 | 6 | 3 |
| Same rules with an invalid constraint appended | 5 | 3 | 0 |

A direct subprocess ran `kicad-cli pcb drc --severity-all --format json
--exit-code-violations` and parsed the JSON `violations` array. The
sentinel appears by exact rule name in each matching clearance violation's
`description`. Its three firings explain the entire increase on the clean
fixture. The malformed file lost all sentinel firings with unchanged exit
5. The existing native harness returned “KiCad DRC JSON is invalid or
lacks required check coverage” and no rows. The 9.0.2 DRC JSON lacks
`included_severities`, which the native parser requires. The verified
base has no fab profile module or fab findings.

## Source recheck

The [JLCPCB rigid PCB capabilities page](https://jlcpcb.com/capabilities/Capabilities)
was re-read December 4, 2026. Standard 1 oz trace and spacing match
the expected 0.10 mm for 1–2 layers and 0.09 mm for multilayer. The
standard 2-layer and multilayer via entry is 0.15 mm drill and 0.25 mm
diameter, with 0.20 mm preferred. The PTH-only annular minima are 0.18 mm
for 2-layer and 0.15 mm for multilayer. Standard PTH drill is 0.15 mm
for both of those classes. NPTH minimum is 0.50 mm and routed/V-cut
clearances are 0.20/0.40 mm. The page lists single-layer drilling
separately at 0.30 mm, with an NPTH-only 0.30/0.50 mm entry. C4's
conflicting design-guide/blog figures remain 0.127 mm trace/space and
0.13 mm annular ring in ground truth. The capabilities page governs.

## Stock DRC measurements

KiCad CLI 9.0.2 ran the direct stock command above on each pinned
board, with available original project and rules files. Counts are from
the JSON arrays. Expected unconnected counts are one for Olimex-POE and
zero for all other loadable boards. The five load gaps occurred without
fab code. The CLI returned the same generic stderr on each of those
KiCad 10-format inputs.

| Pinned board | Expected violations | Measured violations | Measured unconnected | Stock CLI result |
| --- | ---: | ---: | ---: | --- |
| crkbd | 194 | 128 | 0 | Exit 5, report saved (count mismatch) |
| lily58 | 434 | 483 | 0 | Exit 5, report saved (count mismatch) |
| olimex-poe | 178 | 178 | 1 | Exit 5, report saved |
| hackrf | 447 | 447 | 0 | Exit 5, report saved |
| webcam | 140 | 140 | 0 | Exit 5, report saved |
| devkit | 27 | 3 | 0 | Exit 5, report saved (count mismatch) |
| esp32hat | — | — | — | Exit 3, stderr: `Failed to load board`. Board header: KiCad 10.0, format `20260206`. |
| sofle | 506 | 506 | 0 | Exit 5, report saved |
| evb | 321 | 321 | 0 | Exit 5, report saved |
| sweep | 184 | 184 | 0 | Exit 5, report saved |
| aura | — | — | — | Exit 3, stderr: `Failed to load board`. Board header: KiCad 10.0, format `20260206`. |
| ssp | 142 | 50 | 0 | Exit 5, report saved (count mismatch) |
| nest | — | — | — | Exit 3, stderr: `Failed to load board`. Board header: KiCad 10.0, format `20260206`. |
| easyduino | — | — | — | Exit 3, stderr: `Failed to load board`. Board header: KiCad 10.0, format `20260206`. |
| beatbox | — | — | — | Exit 3, stderr: `Failed to load board`. Board header: KiCad 10.0, format `20260206`. |

## Base Atlas and remaining acceptance

Base Atlas: **639 passed, 3 failed, 1 skipped, 284 deselected**. The
three failures are in `tests/test_kicad_audit.py`:

- `test_real_native_phase2_gate`
- `test_native_hierarchical_sheet_evidence`
- `test_native_workspace_api_gate`

The stop occurred before production changes. Gerber parser evaluation,
mutants and guards, the collector comparison with Shashvat and Astra,
the Astra workspace gate, and implementation regression tests were
skipped. There are no head-versus-base finding deltas to adjudicate.
`RULE_VERSION` remains 9.

Review the pinned baseline inputs and local KiCad setup for the four
count mismatches before a further relaunch.

## Previous preflight input pins

These are the previous preflight's expected results and exact inputs.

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
