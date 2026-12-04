# Merge order for PRs #10 through #61

Verified Dec 2, 2026. The first parent of PR #10 (`20d66bb`) is current `main` (`ce5826d`), which is also its merge base. The stack is already based on `main`. The remaining blockers are **PR #10 and #11 approval and CI adjudication**. [CI adjudication](adr/0025-ci-gate-adjudication.md)

Follow the first-parent order from PR #10 to PR #61. PR #33 lands third because its head is immediately after #11 and #13 builds on it. The table reports observed GitHub review and check status. The earlier review and verification dispositions are referenced in the spec and do not appear as formal GitHub approvals.

## First-parent landing order

Evidence records with heads in this chain (#47, #49, #53, #55, #57 and #59) are retained in their ancestry positions. Their contributions below describe the evidence they recorded.


| PR | Branch | Head | Contribution | Review and verification | Blocker |
|---|---|---|---|---|---|
| [#10](https://github.com/atireksd11/extrude/pull/10) | `codex/general-electrical-reasoning` | `20d66bb` | Add general electrical graph reasoning with pinned acceptance evidence | Draft, no GitHub review decision, red GitHub checks, partial local QA recorded. DT3 1/11, 68 confirmed false flags, electrical ran on 13/13 measurable targets, second list 2/7. [Scored evidence](merge-evidence-pr10-pr11.md) | Approval and CI adjudication |
| [#11](https://github.com/atireksd11/extrude/pull/11) | `codex/general-electrical-trust-blockers` | `b04aad5` | Fix four hardware-audit trust blockers: parity, protocols, backup noise and bus drivers | Draft, no GitHub review decision, red GitHub checks, partial local QA recorded. DT3 1/11, 280 confirmed false flags, electrical ran on 13/13 measurable targets, second list 2/7. [Scored evidence](merge-evidence-pr10-pr11.md) | Approval and CI adjudication |
| [#33](https://github.com/atireksd11/extrude/pull/33) | `codex/m1-robustness-reapply` | `dbdf8d6` | Re-apply electrical robustness at the bottom of the stack | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#13](https://github.com/atireksd11/extrude/pull/13) | `codex/m1-memory-bounded-pcb` | `aa950ee` | M1: bound PCB parse memory per form; raise electrical PCB cap to 32 MiB | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#14](https://github.com/atireksd11/extrude/pull/14) | `codex/m3-assembly-instances` | `c893e42` | Resolve assembly references from KiCad sheet instances | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#15](https://github.com/atireksd11/extrude/pull/15) | `codex/m3-models-kiprjmod` | `2ce31a4` | Resolve KiCad 3D models against project-relative bases | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#16](https://github.com/atireksd11/extrude/pull/16) | `codex/m3-pullup-real-bus` | `3fad673` | Require a real on-board bus for pull-up findings | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#17](https://github.com/atireksd11/extrude/pull/17) | `codex/m3-models-followon` | `87ae4a8` | Resolve KiCad model path variables, case, and library roots | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#18](https://github.com/atireksd11/extrude/pull/18) | `codex/m3-usb-cc-ground` | `3b4d0ee` | Recognize hierarchical USB-C pull-downs and ground names | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#19](https://github.com/atireksd11/extrude/pull/19) | `codex/m3-assembly-placeholders` | `eab8047` | Skip unannotated PCB footprint references in assembly checks | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#20](https://github.com/atireksd11/extrude/pull/20) | `codex/m3-ldo-output-cap` | `544ff2f` | Flag ceramic-only output capacitance on 1117 regulators | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#21](https://github.com/atireksd11/extrude/pull/21) | `codex/m3-parser-locked-fptext` | `bae857a` | Read locked KiCad footprint references and values correctly | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#22](https://github.com/atireksd11/extrude/pull/22) | `codex/m3-usb-c-shield` | `ffdffa7` | Check USB connector shield termination by schematic pins | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#23](https://github.com/atireksd11/extrude/pull/23) | `codex/m3-crystal-load-cap` | `ebbcf14` | Warn when crystal load capacitors undervalue specified CL | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#24](https://github.com/atireksd11/extrude/pull/24) | `codex/m3-usb-shield-pcb` | `0a2c6fc` | Check for floating USB shield tabs on paired PCBs | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#25](https://github.com/atireksd11/extrude/pull/25) | `codex/m3-pin-overvoltage` | `21b2df7` | Flag CP2102 VDD overvoltage and floating REGIN | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#26](https://github.com/atireksd11/extrude/pull/26) | `codex/m3-assembly-scope-guard` | `fc17b49` | Guard assembly comparison for partial PCB inventories | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#27](https://github.com/atireksd11/extrude/pull/27) | `codex/m3-dnp-by-value` | `ea41bdf` | M3: Recognize DNP markers in part values | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#28](https://github.com/atireksd11/extrude/pull/28) | `codex/ex20-stale-audit` | `93cf74f` | EXTRUDE-20: Invalidate stale workspace audits | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#30](https://github.com/atireksd11/extrude/pull/30) | `codex/m3-vddpll-filter` | `a0b4b26` | Warn when VDDPLL bypasses the core-rail filter | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#32](https://github.com/atireksd11/extrude/pull/32) | `codex/m3-footprint-pin-count-v2` | `0ac254e` | EXTRUDE-25: Check footprint pin counts against used pins | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#35](https://github.com/atireksd11/extrude/pull/35) | `codex/m3-firmware-pin-crosscheck` | `a6913da` | Cross-check firmware pin bindings against paired PCB nets | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#38](https://github.com/atireksd11/extrude/pull/38) | `codex/ex19-fetch-resilience` | `1fd0439` | EXTRUDE-19: Retry stalled GitHub repository imports | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#46](https://github.com/atireksd11/extrude/pull/46) | `codex/m3-finding-dedupe-v4` | `3ade8a9` | EXTRUDE-27 v4: Deduplicate findings across schematic roots | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#47](https://github.com/atireksd11/extrude/pull/47) | `codex/m3-firmware-compile-check-v6` | `77ecedf` | Firmware compile check v6 — AC1 mechanism blocker | Draft, no GitHub review decision, red GitHub checks | Evidence record within the chain |
| [#48](https://github.com/atireksd11/extrude/pull/48) | `codex/m3-assembly-bom-exclusion-lists` | `9dc1558` | Consult fab exclusion lists for assembly BOM omissions | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#49](https://github.com/atireksd11/extrude/pull/49) | `codex/m3-firmware-compile-check-v7` | `11838cd` | Firmware compile check v7 — AC1 mechanism blocker | Draft, no GitHub review decision, red GitHub checks | Evidence record within the chain |
| [#50](https://github.com/atireksd11/extrude/pull/50) | `codex/m3-firmware-compile-check-v8` | `edbd251` | Firmware compile check v8 | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#51](https://github.com/atireksd11/extrude/pull/51) | `codex/m3-ground-plane-copper-zones` | `951e801` | Check paired PCBs for ground-plane copper zones (EXTRUDE-24) | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#52](https://github.com/atireksd11/extrude/pull/52) | `codex/m3-firmware-compile-check-v9` | `1f48369` | Fix the EVB firmware compile-check regression (v9) | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#53](https://github.com/atireksd11/extrude/pull/53) | `codex/m3-dead-protection-device` | `42fa067` | Dead protection device mechanism check (blocked on AC1) | Draft, no GitHub review decision, red GitHub checks | Evidence record within the chain |
| [#54](https://github.com/atireksd11/extrude/pull/54) | `codex/m3-dead-protection-device-v2` | `a2a9f66` | Flag fitted protection devices with floating terminals | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#55](https://github.com/atireksd11/extrude/pull/55) | `codex/m3-nest-parser-robustness` | `2230e30` | Record Nest parser robustness pin census blocker | Draft, no GitHub review decision, red GitHub checks | Evidence record within the chain |
| [#56](https://github.com/atireksd11/extrude/pull/56) | `codex/m3-nest-parser-robustness-v2` | `d83bbf4` | Recover Nest schematic pins when symbol graphics fail | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#57](https://github.com/atireksd11/extrude/pull/57) | `codex/m3-capacitor-mpn-voltage-code` | `4f84c51` | Capacitor MPN voltage codes — blocked by cohort census | Draft, no GitHub review decision, red GitHub checks | Evidence record within the chain |
| [#59](https://github.com/atireksd11/extrude/pull/59) | `codex/m3-capacitor-mpn-voltage-code-v2` | `f2fcb8a` | Capacitor MPN voltage codes v2 — blocked by required catalog case | Draft, no GitHub review decision, red GitHub checks | Evidence record within the chain |
| [#60](https://github.com/atireksd11/extrude/pull/60) | `codex/m3-graph-power-symbol-custom-libraries-v2` | `f6e9bc7` | Recognize custom-library power symbols and VBUS variants | Draft, no GitHub review decision, red GitHub checks | Dependencies on earlier reviews and CI adjudication |
| [#61](https://github.com/atireksd11/extrude/pull/61) | `codex/m3-capacitor-mpn-voltage-code-v3` | `818745e` | Resolve Panasonic capacitor voltage codes for derating | Draft, no GitHub review decision, red GitHub checks, harness failure reproduced locally | Dependencies on earlier reviews and CI adjudication |

## Side records

These PR heads are outside the first-parent chain and have no landing position. PR #12 is the earlier robustness branch whose work was reapplied in #33. GitHub exposed no PRs at #34 or #36.


| PR | Branch | Head | Contribution | Review and verification | Blocker |
|---|---|---|---|---|---|
| [#12](https://github.com/atireksd11/extrude/pull/12) | `codex/m1-electrical-robustness` | `08e1373` | M1 fallback: isolate electrical input failures; retain 8 MiB caps | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |
| [#29](https://github.com/atireksd11/extrude/pull/29) | `codex/m3-vddout-core-tie` | `38ccde0` | Document the SAM4S regulator rule spec blocker | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |
| [#31](https://github.com/atireksd11/extrude/pull/31) | `codex/m3-footprint-pin-count` | `4520669` | Record EXTRUDE-25 footprint mechanism check stop | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |
| [#37](https://github.com/atireksd11/extrude/pull/37) | `codex/m3-firmware-compile-check` | `af1d5ea` | Firmware compile check — blocked by pinned mechanism evidence | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |
| [#39](https://github.com/atireksd11/extrude/pull/39) | `codex/m3-firmware-compile-check-v2` | `d113e55` | Firmware compile check v2 — mechanism check blocker | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |
| [#40](https://github.com/atireksd11/extrude/pull/40) | `codex/m3-finding-dedupe` | `1e8961d` | EXTRUDE-27: Record finding dedupe mechanism gate blocker | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |
| [#41](https://github.com/atireksd11/extrude/pull/41) | `codex/m3-firmware-compile-check-v3` | `e41ac70` | Firmware compile check v3 — mechanism check blocker | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |
| [#42](https://github.com/atireksd11/extrude/pull/42) | `codex/m3-finding-dedupe-v2` | `6d4a56c` | EXTRUDE-27: Record finding dedupe v2 mechanism gate blocker | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |
| [#43](https://github.com/atireksd11/extrude/pull/43) | `codex/m3-firmware-compile-check-v4` | `deaf98e` | Firmware compile check v4 — mechanism check blocker | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |
| [#44](https://github.com/atireksd11/extrude/pull/44) | `codex/m3-finding-dedupe-v3` | `32f80b2` | EXTRUDE-27 v3: Record finding dedupe mechanism blocker | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |
| [#45](https://github.com/atireksd11/extrude/pull/45) | `codex/m3-firmware-compile-check-v5` | `6093afb` | Firmware compile check v5 — mechanism check blocker | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |
| [#58](https://github.com/atireksd11/extrude/pull/58) | `codex/m3-graph-power-symbol-custom-libraries` | `f0efde0` | Record custom power-symbol census blocker | Draft, no GitHub review decision, red GitHub checks | Outside the first-parent chain |

## Verified first-parent chain

The chain contains 43 commits and zero merges. Five intermediate commits have no matching PR head.

```text
20d66bb b04aad5 dbdf8d6 889ed19 aa950ee 0636c82 c893e42 2ce31a4
3fad673 87ae4a8 3b4d0ee eab8047 544ff2f bae857a ebf4397 ffdffa7
ebbcf14 0a2c6fc 21b2df7 b25ae0b fc17b49 ea41bdf 93cf74f a0b4b26
0ac254e a6913da 1fd0439 3ade8a9 77ecedf 9dc1558 11838cd edbd251
951e801 1f48369 42fa067 a2a9f66 2230e30 1e56567 d83bbf4 4f84c51
f2fcb8a f6e9bc7 818745e
```
