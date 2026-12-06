# Stack disposition and merge candidate

The Dec 5, 2026 Build 1 specification calls for a fresh review of the
verified PR #65 tree on `main`. PRs #10 and #11 are **NOT APPROVED**.
Both scored DT3 1/11, with 68 and 280 confirmed false flags respectively.
PR #65 measured 10/11 with two false flags.

| Candidate | Base | Required before merge |
|---|---|---|
| [Stack-top rebuild draft and Build 1 specification record](https://github.com/atireksd11/extrude/pulls?q=is%3Apr+head%3Acodex%2Fstack-top-rebuild) | `main` at `ce5826d` | Review and verification of the rebuild, plus Legacy hardware harness CI adjudication |

[Disposition ADR](adr/0030-stack-top-rebuild.md) · [Scored evidence from PR #66](merge-evidence-pr10-pr11.md) · [CI adjudication](adr/0025-ci-gate-adjudication.md)

## Live chain inventory

| PR | Head SHA | Base ref | Branch | Draft |
|---|---|---|---|---|
| [#10](https://github.com/atireksd11/extrude/pull/10) | `20d66bbd27750c5b437b4a0b009a2133f4533d74` | `main` | `codex/general-electrical-reasoning` | Yes |
| [#11](https://github.com/atireksd11/extrude/pull/11) | `b04aad503f7e11c1ecf48a8be2f8a87451857234` | `codex/general-electrical-reasoning` | `codex/general-electrical-trust-blockers` | Yes |
| [#12](https://github.com/atireksd11/extrude/pull/12) | `08e1373fba8d75a3f5ffb45bb7a710dee21920df` | `codex/general-electrical-trust-blockers` | `codex/m1-electrical-robustness` | Yes |
| [#13](https://github.com/atireksd11/extrude/pull/13) | `aa950ee17e81260e0d5ca5c68145c55c28ecc198` | `codex/m1-robustness-reapply` | `codex/m1-memory-bounded-pcb` | Yes |
| [#14](https://github.com/atireksd11/extrude/pull/14) | `c893e42c5ca141747c550f25151074942590efbc` | `codex/m1-memory-bounded-pcb` | `codex/m3-assembly-instances` | Yes |
| [#15](https://github.com/atireksd11/extrude/pull/15) | `2ce31a42cdafc12ef15acb037fe926ff326d1822` | `codex/m3-assembly-instances` | `codex/m3-models-kiprjmod` | Yes |
| [#16](https://github.com/atireksd11/extrude/pull/16) | `3fad673972ecbeb6cc0547aca242bf451ce831d4` | `codex/m3-models-kiprjmod` | `codex/m3-pullup-real-bus` | Yes |
| [#17](https://github.com/atireksd11/extrude/pull/17) | `87ae4a85d83a316e01fd6b1151462ec4abff9194` | `codex/m3-pullup-real-bus` | `codex/m3-models-followon` | Yes |
| [#18](https://github.com/atireksd11/extrude/pull/18) | `3b4d0eebd875d67b8e43125f32493cabf45fbdfc` | `codex/m3-models-followon` | `codex/m3-usb-cc-ground` | Yes |
| [#19](https://github.com/atireksd11/extrude/pull/19) | `eab8047b7e6901116c7ce179f5f0c2c8ed5452f7` | `codex/m3-models-followon` | `codex/m3-assembly-placeholders` | Yes |
| [#20](https://github.com/atireksd11/extrude/pull/20) | `544ff2fbd90e50b2222e4c72f050a458260d15f4` | `codex/m3-assembly-placeholders` | `codex/m3-ldo-output-cap` | Yes |
| [#21](https://github.com/atireksd11/extrude/pull/21) | `bae857a4577b998d2cf8acae301ef775f01295cf` | `codex/m3-ldo-output-cap` | `codex/m3-parser-locked-fptext` | Yes |
| [#22](https://github.com/atireksd11/extrude/pull/22) | `ffdffa7b32144f6a9391cea83d42d37ba34c37af` | `codex/m3-parser-locked-fptext` | `codex/m3-usb-c-shield` | Yes |
| [#23](https://github.com/atireksd11/extrude/pull/23) | `ebbcf143d72b397c4562bd77e01b7380884438d6` | `codex/m3-usb-c-shield` | `codex/m3-crystal-load-cap` | Yes |
| [#24](https://github.com/atireksd11/extrude/pull/24) | `0a2c6fcfeaed1cce17469f92b96579ae676af15b` | `codex/m3-crystal-load-cap` | `codex/m3-usb-shield-pcb` | Yes |
| [#25](https://github.com/atireksd11/extrude/pull/25) | `21b2df7911ba84ff8547a7a759887231807eec18` | `codex/m3-usb-shield-pcb` | `codex/m3-pin-overvoltage` | Yes |
| [#26](https://github.com/atireksd11/extrude/pull/26) | `fc17b49ceed2bc94de72ce89e71234b54285aefc` | `codex/m3-pin-overvoltage` | `codex/m3-assembly-scope-guard` | Yes |
| [#27](https://github.com/atireksd11/extrude/pull/27) | `ea41bdff1963f143fdd70a923dbf46659a85d4f9` | `codex/m3-assembly-scope-guard` | `codex/m3-dnp-by-value` | Yes |
| [#28](https://github.com/atireksd11/extrude/pull/28) | `93cf74fde4fa6594dcfc541039e360c39a2c7c8f` | `codex/m3-dnp-by-value` | `codex/ex20-stale-audit` | Yes |
| [#29](https://github.com/atireksd11/extrude/pull/29) | `38ccde058d6f20321dab79cfae70438ddd9174b0` | `codex/ex20-stale-audit` | `codex/m3-vddout-core-tie` | Yes |
| [#30](https://github.com/atireksd11/extrude/pull/30) | `a0b4b2611cc3c47a14c2a46df1b0db633a9055b7` | `codex/ex20-stale-audit` | `codex/m3-vddpll-filter` | Yes |
| [#31](https://github.com/atireksd11/extrude/pull/31) | `45206699de774d54e9d6d841eb2831f35176c808` | `codex/m3-vddpll-filter` | `codex/m3-footprint-pin-count` | Yes |
| [#32](https://github.com/atireksd11/extrude/pull/32) | `0ac254ec6b3b35234a17fbe9b3ec6a0569ff7b95` | `codex/m3-vddpll-filter` | `codex/m3-footprint-pin-count-v2` | Yes |
| [#33](https://github.com/atireksd11/extrude/pull/33) | `dbdf8d6e2c72d8ad4baeaffca1c68567409aa9eb` | `codex/general-electrical-trust-blockers` | `codex/m1-robustness-reapply` | Yes |
| [#35](https://github.com/atireksd11/extrude/pull/35) | `a6913da2e492f036b86a259ce7f29d1237ae5a9e` | `codex/m3-footprint-pin-count-v2` | `codex/m3-firmware-pin-crosscheck` | Yes |
| [#37](https://github.com/atireksd11/extrude/pull/37) | `af1d5eadd08c1ecf6a3a0a5a6a62cfedc363b06a` | `codex/m3-firmware-pin-crosscheck` | `codex/m3-firmware-compile-check` | Yes |
| [#38](https://github.com/atireksd11/extrude/pull/38) | `1fd0439a70c1134559ea903fc17a68f7b4a5c400` | `codex/m3-firmware-pin-crosscheck` | `codex/ex19-fetch-resilience` | Yes |
| [#39](https://github.com/atireksd11/extrude/pull/39) | `d113e550841bbd2bbd96548a6536a21e7356620f` | `codex/ex19-fetch-resilience` | `codex/m3-firmware-compile-check-v2` | Yes |
| [#40](https://github.com/atireksd11/extrude/pull/40) | `1e8961d9497eb0cbb4f2cf97135dbdcde9cc03bb` | `codex/ex19-fetch-resilience` | `codex/m3-finding-dedupe` | Yes |
| [#41](https://github.com/atireksd11/extrude/pull/41) | `e41ac70b98d5a8886d6364b43c0856cbd54446e0` | `codex/ex19-fetch-resilience` | `codex/m3-firmware-compile-check-v3` | Yes |
| [#42](https://github.com/atireksd11/extrude/pull/42) | `6d4a56c3f0d6fc86ef617cfd7a9589816b260b42` | `codex/ex19-fetch-resilience` | `codex/m3-finding-dedupe-v2` | Yes |
| [#43](https://github.com/atireksd11/extrude/pull/43) | `deaf98e0135447c8dafdf390f9f9cd8bcafdf221` | `codex/ex19-fetch-resilience` | `codex/m3-firmware-compile-check-v4` | Yes |
| [#44](https://github.com/atireksd11/extrude/pull/44) | `32f80b23be8a30967d849e2248d581d60494f1de` | `codex/ex19-fetch-resilience` | `codex/m3-finding-dedupe-v3` | Yes |
| [#45](https://github.com/atireksd11/extrude/pull/45) | `6093afbc32d72a36bed47fb4fb7c508bb8d4219c` | `codex/ex19-fetch-resilience` | `codex/m3-firmware-compile-check-v5` | Yes |
| [#46](https://github.com/atireksd11/extrude/pull/46) | `3ade8a99771da42e3afaae0f305002996c940c05` | `codex/ex19-fetch-resilience` | `codex/m3-finding-dedupe-v4` | Yes |
| [#47](https://github.com/atireksd11/extrude/pull/47) | `77ecedf6effb70fd73b77f55ff007a3e363cb70b` | `codex/m3-finding-dedupe-v4` | `codex/m3-firmware-compile-check-v6` | Yes |
| [#48](https://github.com/atireksd11/extrude/pull/48) | `9dc1558ae2b9be9d8661e80659ec0328e955e446` | `codex/m3-firmware-compile-check-v6` | `codex/m3-assembly-bom-exclusion-lists` | Yes |
| [#49](https://github.com/atireksd11/extrude/pull/49) | `11838cde2323af53e7ad6521194d758ce6d86f89` | `codex/m3-assembly-bom-exclusion-lists` | `codex/m3-firmware-compile-check-v7` | Yes |
| [#50](https://github.com/atireksd11/extrude/pull/50) | `edbd2519ca9fa0e36da0cfeb600fb0cc4e8f07f9` | `codex/m3-firmware-compile-check-v7` | `codex/m3-firmware-compile-check-v8` | Yes |
| [#51](https://github.com/atireksd11/extrude/pull/51) | `951e801c62f9efae9a3b49a05d21981b3e42d8ae` | `codex/m3-firmware-compile-check-v8` | `codex/m3-ground-plane-copper-zones` | Yes |
| [#52](https://github.com/atireksd11/extrude/pull/52) | `1f4836967b8136d37e03cca79610f60f2a8d87a0` | `codex/m3-ground-plane-copper-zones` | `codex/m3-firmware-compile-check-v9` | Yes |
| [#53](https://github.com/atireksd11/extrude/pull/53) | `42fa067bdf9b62e0bb9a30dffda54c4edfb37201` | `codex/m3-firmware-compile-check-v9` | `codex/m3-dead-protection-device` | Yes |
| [#54](https://github.com/atireksd11/extrude/pull/54) | `a2a9f66e67aca65a5ceadc44184964d718d2ab2e` | `codex/m3-dead-protection-device` | `codex/m3-dead-protection-device-v2` | Yes |
| [#55](https://github.com/atireksd11/extrude/pull/55) | `2230e30f2cb770d7f4a358288220996b57c33066` | `codex/m3-dead-protection-device-v2` | `codex/m3-nest-parser-robustness` | Yes |
| [#56](https://github.com/atireksd11/extrude/pull/56) | `d83bbf444585aee088e5eddc28d61eda8bedfe9d` | `codex/m3-nest-parser-robustness` | `codex/m3-nest-parser-robustness-v2` | Yes |
| [#57](https://github.com/atireksd11/extrude/pull/57) | `4f84c513d965c7eec7ad22b5c220e212d37028a1` | `codex/m3-nest-parser-robustness-v2` | `codex/m3-capacitor-mpn-voltage-code` | Yes |
| [#58](https://github.com/atireksd11/extrude/pull/58) | `f0efde0027af62b0e61a2305e71f7a18ad58ee55` | `codex/m3-capacitor-mpn-voltage-code` | `codex/m3-graph-power-symbol-custom-libraries` | Yes |
| [#59](https://github.com/atireksd11/extrude/pull/59) | `f2fcb8ae0b6be5e1d7122d1bcfefb72020f20a4f` | `codex/m3-capacitor-mpn-voltage-code` | `codex/m3-capacitor-mpn-voltage-code-v2` | Yes |
| [#60](https://github.com/atireksd11/extrude/pull/60) | `f6e9bc7d1d9c48097895ff4b33e4ee7dfd3b2275` | `codex/m3-capacitor-mpn-voltage-code-v2` | `codex/m3-graph-power-symbol-custom-libraries-v2` | Yes |
| [#61](https://github.com/atireksd11/extrude/pull/61) | `818745e0b53dc9934b7c5fa11f13409e35130397` | `codex/m3-graph-power-symbol-custom-libraries-v2` | `codex/m3-capacitor-mpn-voltage-code-v3` | Yes |
| [#62](https://github.com/atireksd11/extrude/pull/62) | `41a79638e1ad6ccb9328e952d9bae4288345e2f7` | `codex/m3-capacitor-mpn-voltage-code-v3` | `codex/merge-readiness-ci-gate` | Yes |
| [#63](https://github.com/atireksd11/extrude/pull/63) | `435b0c02be64838fd85e49de3bc3b82e10afd445` | `codex/merge-readiness-ci-gate` | `codex/kicad-forms-semicolon` | Yes |
| [#64](https://github.com/atireksd11/extrude/pull/64) | `abba769aedc583f2ed7b2594a55199b67df64dc6` | `codex/kicad-forms-semicolon` | `codex/board-only-audit-mode` | Yes |
| [#65](https://github.com/atireksd11/extrude/pull/65) | `535b22d8f049c0dbd6d0a06f6d6fd5cd74cadf4d` | `codex/board-only-audit-mode` | `codex/footprint-vs-datasheet-v2` | Yes |
| [#66](https://github.com/atireksd11/extrude/pull/66) | `22157601595a7f440b23daa86749a181060316c7` | `codex/board-only-audit-mode` | `codex/pr10-pr11-scored-evidence` | Yes |
| [#67](https://github.com/atireksd11/extrude/pull/67) | `bfb10a6e6711cd430cbed6d36f41a4b53df9a6a0` | `codex/board-only-audit-mode` | `codex/fab-profile-dfm-v1` | Yes |

## Per-capability provenance

Files are the Git changes from each PR’s merge base to its inventoried head. The #66 and #67 rows list the evidence files carried into the rebuild.

| PR | Capability or evidence | Disposition | Files |
|---|---|---|---|
| [#10](https://github.com/atireksd11/extrude/pull/10) | Add general electrical graph reasoning with pinned acceptance evidence | Stack ancestry | `docs/electrical-reasoning.md`, `docs/evidence/electrical-gate-2026-11-10.json`, `eval/electrical_correct_items.json`, `eval/electrical_gate.py`, `eval/electrical_manifest.json`, `extrude/electrical_graph.py`, `extrude/electrical_reasoning.py`, `extrude/workspace_audit.py`, `tests/conftest.py`, `tests/test_electrical_reasoning.py` |
| [#11](https://github.com/atireksd11/extrude/pull/11) | Fix four hardware-audit trust blockers: parity, protocols, backup noise and bus drivers | Stack ancestry | `docs/electrical-reasoning.md`, `docs/evidence/astra-trust-2026-11-15.json`, `docs/evidence/electrical-gate-2026-11-15.json`, `docs/trust-blockers.md`, `eval/astra_trust_expectations.json`, `eval/workspace_gate.py`, `extrude/electrical_graph.py`, `extrude/electrical_reasoning.py`, `extrude/parse/kicad_pcb.py`, `extrude/pcb_review.py`, `extrude/workspace_audit.py`, `extrude/workspace_checks.py`, `tests/conftest.py`, `tests/test_trust_blockers.py` |
| [#12](https://github.com/atireksd11/extrude/pull/12) | M1 fallback: isolate electrical input failures; retain 8 MiB caps | Reapplied in #33 | `docs/adr/0007-electrical-layer-robustness.md`, `docs/electrical-robustness.md`, `docs/evidence/electrical-robustness-2026-11-15.json`, `extrude/electrical_graph.py`, `extrude/electrical_reasoning.py`, `extrude/kicad_snapshot.py`, `extrude/parse/kicad_pcb.py`, `extrude/parse/kicad_schematic.py`, `extrude/parse/workspace_bom.py`, `extrude/parse/workspace_firmware.py`, `extrude/workspace_audit.py`, `extrude/workspace_netlist.py`, `tests/conftest.py`, `tests/test_electrical_robustness.py` |
| [#13](https://github.com/atireksd11/extrude/pull/13) | M1: bound PCB parse memory per form; raise electrical PCB cap to 32 MiB | Stack ancestry | `docs/adr/0008-memory-bounded-pcb-parse.md`, `docs/evidence/memory-bounded-pcb-2026-11-16.json`, `docs/memory-bounded-pcb.md`, `extrude/electrical_reasoning.py`, `extrude/parse/kicad_pcb.py`, `extrude/workspace_audit.py`, `tests/profile_pcb_memory.py`, `tests/test_electrical_robustness.py`, `tests/test_memory_bounded_pcb.py` |
| [#14](https://github.com/atireksd11/extrude/pull/14) | Resolve assembly references from KiCad sheet instances | Stack ancestry | `extrude/electrical_graph.py`, `extrude/electrical_reasoning.py`, `extrude/parse/kicad_schematic.py`, `tests/test_assembly_instances.py` |
| [#15](https://github.com/atireksd11/extrude/pull/15) | Resolve KiCad 3D models against project-relative bases | Stack ancestry | `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#16](https://github.com/atireksd11/extrude/pull/16) | Require a real on-board bus for pull-up findings | Stack ancestry | `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py`, `tests/test_trust_blockers.py` |
| [#17](https://github.com/atireksd11/extrude/pull/17) | Resolve KiCad model path variables, case, and library roots | Stack ancestry | `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#18](https://github.com/atireksd11/extrude/pull/18) | Recognize hierarchical USB-C pull-downs and ground names | Stack ancestry | `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#19](https://github.com/atireksd11/extrude/pull/19) | Skip unannotated PCB footprint references in assembly checks | Stack ancestry | `extrude/electrical_reasoning.py`, `tests/test_assembly_instances.py`, `tests/test_electrical_reasoning.py` |
| [#20](https://github.com/atireksd11/extrude/pull/20) | Flag ceramic-only output capacitance on 1117 regulators | Stack ancestry | `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#21](https://github.com/atireksd11/extrude/pull/21) | Read locked KiCad footprint references and values correctly | Stack ancestry | `extrude/electrical_reasoning.py`, `extrude/parse/kicad_pcb.py`, `tests/test_assembly_instances.py`, `tests/test_kicad_pcb.py` |
| [#22](https://github.com/atireksd11/extrude/pull/22) | Check USB connector shield termination by schematic pins | Stack ancestry | `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#23](https://github.com/atireksd11/extrude/pull/23) | Warn when crystal load capacitors undervalue specified CL | Stack ancestry | `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#24](https://github.com/atireksd11/extrude/pull/24) | Check for floating USB shield tabs on paired PCBs | Stack ancestry | `docs/adr/0009-unnumbered-pcb-pads.md`, `extrude/electrical_reasoning.py`, `extrude/parse/kicad_pcb.py`, `tests/test_electrical_reasoning.py`, `tests/test_kicad_pcb.py` |
| [#25](https://github.com/atireksd11/extrude/pull/25) | Flag CP2102 VDD overvoltage and floating REGIN | Stack ancestry | `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#26](https://github.com/atireksd11/extrude/pull/26) | Guard assembly comparison for partial PCB inventories | Stack ancestry | `extrude/electrical_reasoning.py`, `tests/test_assembly_instances.py`, `tests/test_electrical_reasoning.py`, `tests/test_memory_bounded_pcb.py`, `tests/test_trust_blockers.py` |
| [#27](https://github.com/atireksd11/extrude/pull/27) | M3: Recognize DNP markers in part values | Stack ancestry | `docs/adr/0010-part-dnp-flag.md`, `extrude/electrical_graph.py`, `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#28](https://github.com/atireksd11/extrude/pull/28) | EXTRUDE-20: Invalidate stale workspace audits | Stack ancestry | `extrude/api/github.py`, `extrude/workspace_audit.py`, `tests/test_github_workspace.py` |
| [#29](https://github.com/atireksd11/extrude/pull/29) | Document the SAM4S regulator rule spec blocker | Side record | `docs/adr/0007-electrical-layer-robustness.md`, `docs/adr/0008-memory-bounded-pcb-parse.md`, `docs/adr/0009-unnumbered-pcb-pads.md`, `docs/adr/0010-part-dnp-flag.md`, `docs/adr/0011-vddout-core-tie.md`, `docs/electrical-robustness.md`, `docs/evidence/electrical-robustness-2026-11-15.json`, `docs/evidence/memory-bounded-pcb-2026-11-16.json`, `docs/memory-bounded-pcb.md`, `extrude/api/github.py`, `extrude/electrical_graph.py`, `extrude/electrical_reasoning.py`, `extrude/kicad_snapshot.py`, `extrude/parse/kicad_pcb.py`, `extrude/parse/kicad_schematic.py`, `extrude/parse/workspace_bom.py`, `extrude/parse/workspace_firmware.py`, `extrude/workspace_audit.py`, `extrude/workspace_netlist.py`, `tests/conftest.py`, `tests/profile_pcb_memory.py`, `tests/test_assembly_instances.py`, `tests/test_electrical_reasoning.py`, `tests/test_electrical_robustness.py`, `tests/test_github_workspace.py`, `tests/test_kicad_pcb.py`, `tests/test_memory_bounded_pcb.py`, `tests/test_trust_blockers.py` |
| [#30](https://github.com/atireksd11/extrude/pull/30) | Warn when VDDPLL bypasses the core-rail filter | Stack ancestry | `docs/adr/0012-vddpll-filter.md`, `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#31](https://github.com/atireksd11/extrude/pull/31) | Record EXTRUDE-25 footprint mechanism check stop | Side record | `docs/adr/0007-electrical-layer-robustness.md`, `docs/adr/0008-memory-bounded-pcb-parse.md`, `docs/adr/0009-unnumbered-pcb-pads.md`, `docs/adr/0010-part-dnp-flag.md`, `docs/adr/0012-vddpll-filter.md`, `docs/adr/0013-footprint-pin-count.md`, `docs/electrical-robustness.md`, `docs/evidence/electrical-robustness-2026-11-15.json`, `docs/evidence/memory-bounded-pcb-2026-11-16.json`, `docs/memory-bounded-pcb.md`, `extrude/api/github.py`, `extrude/electrical_graph.py`, `extrude/electrical_reasoning.py`, `extrude/kicad_snapshot.py`, `extrude/parse/kicad_pcb.py`, `extrude/parse/kicad_schematic.py`, `extrude/parse/workspace_bom.py`, `extrude/parse/workspace_firmware.py`, `extrude/workspace_audit.py`, `extrude/workspace_netlist.py`, `tests/conftest.py`, `tests/profile_pcb_memory.py`, `tests/test_assembly_instances.py`, `tests/test_electrical_reasoning.py`, `tests/test_electrical_robustness.py`, `tests/test_github_workspace.py`, `tests/test_kicad_pcb.py`, `tests/test_memory_bounded_pcb.py`, `tests/test_trust_blockers.py` |
| [#32](https://github.com/atireksd11/extrude/pull/32) | EXTRUDE-25: Check footprint pin counts against used pins | Stack ancestry | `docs/adr/0013-footprint-pin-count.md`, `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#33](https://github.com/atireksd11/extrude/pull/33) | Re-apply electrical robustness at the bottom of the stack | Stack ancestry | `docs/adr/0007-electrical-layer-robustness.md`, `docs/electrical-robustness.md`, `docs/evidence/electrical-robustness-2026-11-15.json`, `extrude/electrical_graph.py`, `extrude/electrical_reasoning.py`, `extrude/kicad_snapshot.py`, `extrude/parse/kicad_pcb.py`, `extrude/parse/kicad_schematic.py`, `extrude/parse/workspace_bom.py`, `extrude/parse/workspace_firmware.py`, `extrude/workspace_audit.py`, `extrude/workspace_netlist.py`, `tests/conftest.py`, `tests/test_electrical_robustness.py` |
| [#35](https://github.com/atireksd11/extrude/pull/35) | Cross-check firmware pin bindings against paired PCB nets | Stack ancestry | `docs/adr/0014-firmware-pin-crosscheck.md`, `extrude/electrical_reasoning.py`, `extrude/parse/workspace_firmware.py`, `tests/test_electrical_reasoning.py`, `tests/test_workspace_phase4.py` |
| [#37](https://github.com/atireksd11/extrude/pull/37) | Firmware compile check — blocked by pinned mechanism evidence | Side record | — |
| [#38](https://github.com/atireksd11/extrude/pull/38) | EXTRUDE-19: Retry stalled GitHub repository imports | Stack ancestry | `docs/adr/0016-fetch-resilience.md`, `extrude/github_history.py`, `tests/test_github_history.py` |
| [#39](https://github.com/atireksd11/extrude/pull/39) | Firmware compile check v2 — mechanism check blocker | Side record | — |
| [#40](https://github.com/atireksd11/extrude/pull/40) | EXTRUDE-27: Record finding dedupe mechanism gate blocker | Side record | — |
| [#41](https://github.com/atireksd11/extrude/pull/41) | Firmware compile check v3 — mechanism check blocker | Side record | — |
| [#42](https://github.com/atireksd11/extrude/pull/42) | EXTRUDE-27: Record finding dedupe v2 mechanism gate blocker | Side record | — |
| [#43](https://github.com/atireksd11/extrude/pull/43) | Firmware compile check v4 — mechanism check blocker | Side record | — |
| [#44](https://github.com/atireksd11/extrude/pull/44) | EXTRUDE-27 v3: Record finding dedupe mechanism blocker | Side record | — |
| [#45](https://github.com/atireksd11/extrude/pull/45) | Firmware compile check v5 — mechanism check blocker | Side record | — |
| [#46](https://github.com/atireksd11/extrude/pull/46) | EXTRUDE-27 v4: Deduplicate findings across schematic roots | Stack ancestry | `docs/adr/0017-finding-dedupe.md`, `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#47](https://github.com/atireksd11/extrude/pull/47) | Firmware compile check v6 — AC1 mechanism blocker | Stack ancestry | — |
| [#48](https://github.com/atireksd11/extrude/pull/48) | Consult fab exclusion lists for assembly BOM omissions | Stack ancestry | `docs/adr/0018-assembly-bom-exclusion-lists.md`, `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#49](https://github.com/atireksd11/extrude/pull/49) | Firmware compile check v7 — AC1 mechanism blocker | Stack ancestry | — |
| [#50](https://github.com/atireksd11/extrude/pull/50) | Firmware compile check v8 | Stack ancestry | `docs/adr/0015-firmware-compile-check.md`, `extrude/electrical_reasoning.py`, `extrude/parse/workspace_firmware.py`, `tests/test_electrical_reasoning.py`, `tests/test_workspace_phase4.py` |
| [#51](https://github.com/atireksd11/extrude/pull/51) | Check paired PCBs for ground-plane copper zones (EXTRUDE-24) | Stack ancestry | `docs/adr/0019-ground-plane-copper-zones.md`, `extrude/electrical_reasoning.py`, `extrude/parse/kicad_pcb.py`, `tests/test_electrical_reasoning.py`, `tests/test_kicad_pcb.py` |
| [#52](https://github.com/atireksd11/extrude/pull/52) | Fix the EVB firmware compile-check regression (v9) | Stack ancestry | `docs/adr/0020-firmware-compile-check-v9.md`, `extrude/electrical_reasoning.py`, `extrude/parse/workspace_firmware.py`, `tests/test_electrical_reasoning.py`, `tests/test_workspace_phase4.py` |
| [#53](https://github.com/atireksd11/extrude/pull/53) | Dead protection device mechanism check (blocked on AC1) | Stack ancestry | `docs/evidence/dead-protection-device-mechanism-2026-11-30.md` |
| [#54](https://github.com/atireksd11/extrude/pull/54) | Flag fitted protection devices with floating terminals | Stack ancestry | `docs/adr/0021-dead-protection-device.md`, `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#55](https://github.com/atireksd11/extrude/pull/55) | Record Nest parser robustness pin census blocker | Stack ancestry | `docs/evidence/nest-parser-robustness-mechanism-2026-11-30.md` |
| [#56](https://github.com/atireksd11/extrude/pull/56) | Recover Nest schematic pins when symbol graphics fail | Stack ancestry | `docs/adr/0022-nest-parser-robustness.md`, `extrude/electrical_graph.py`, `tests/test_electrical_robustness.py` |
| [#57](https://github.com/atireksd11/extrude/pull/57) | Capacitor MPN voltage codes — blocked by cohort census | Stack ancestry | — |
| [#58](https://github.com/atireksd11/extrude/pull/58) | Record custom power-symbol census blocker | Side record | — |
| [#59](https://github.com/atireksd11/extrude/pull/59) | Capacitor MPN voltage codes v2 — blocked by required catalog case | Stack ancestry | — |
| [#60](https://github.com/atireksd11/extrude/pull/60) | Recognize custom-library power symbols and VBUS variants | Stack ancestry | `docs/adr/0023-graph-power-symbol-custom-libraries.md`, `extrude/electrical_graph.py`, `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#61](https://github.com/atireksd11/extrude/pull/61) | Resolve Panasonic capacitor voltage codes for derating | Stack ancestry | `docs/adr/0024-capacitor-mpn-voltage-code-v3.md`, `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py` |
| [#62](https://github.com/atireksd11/extrude/pull/62) | Document merge readiness and adjudicate the legacy CI gate | Stack ancestry | `docs/adr/0025-ci-gate-adjudication.md`, `docs/merge-order.md` |
| [#63](https://github.com/atireksd11/extrude/pull/63) | Preserve semicolons in KiCad PCB form spans | Stack ancestry | `docs/adr/0026-kicad-forms-semicolon.md`, `extrude/parse/kicad_pcb.py`, `tests/test_kicad_pcb.py` |
| [#64](https://github.com/atireksd11/extrude/pull/64) | Audit PCB ground planes without schematic parts | Stack ancestry | `docs/adr/0027-board-only-audit-mode.md`, `extrude/electrical_reasoning.py`, `tests/test_electrical_reasoning.py`, `tests/test_github_workspace.py` |
| [#65](https://github.com/atireksd11/extrude/pull/65) | Implement calibrated footprint-vs-datasheet v2 | Stack ancestry | `docs/adr/0028-footprint-vs-datasheet-v2.md`, `docs/evidence/footprint-vs-datasheet-mechanism-2026-12-03.md`, `extrude/electrical_reasoning.py`, `extrude/footprint_land_patterns.py`, `extrude/parse/kicad_pcb.py`, `tests/conftest.py`, `tests/test_electrical_reasoning.py`, `tests/test_footprint_land_patterns.py`, `tests/test_kicad_pcb.py`, `tests/test_memory_bounded_pcb.py` |
| [#66](https://github.com/atireksd11/extrude/pull/66) | Record scored evidence for the #10/#11 disposition | Specified evidence carried | `docs/merge-evidence-pr10-pr11.md` |
| [#67](https://github.com/atireksd11/extrude/pull/67) | Fab-profile DFM v1 preflight (blocked on KiCad) | Specified evidence carried | `docs/evidence/fab-profile-dfm-v1-preflight.md` |

## Historical first-parent order through #61

Evidence records with heads in this chain (#47, #49, #53, #55, #57 and #59) are retained in their ancestry positions. Their contributions below describe the evidence they recorded.


| PR | Branch | Head | Contribution | Review and verification | Blocker |
|---|---|---|---|---|---|
| [#10](https://github.com/atireksd11/extrude/pull/10) | `codex/general-electrical-reasoning` | `20d66bb` | Add general electrical graph reasoning with pinned acceptance evidence | Draft, no GitHub review decision, red GitHub checks, partial local QA recorded | **NOT APPROVED** · [Scored evidence](merge-evidence-pr10-pr11.md) |
| [#11](https://github.com/atireksd11/extrude/pull/11) | `codex/general-electrical-trust-blockers` | `b04aad5` | Fix four hardware-audit trust blockers: parity, protocols, backup noise and bus drivers | Draft, no GitHub review decision, red GitHub checks, partial local QA recorded | **NOT APPROVED** · [Scored evidence](merge-evidence-pr10-pr11.md) |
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
