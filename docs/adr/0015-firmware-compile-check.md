# 0015 Firmware compile checks from gathered source

## Decision

Extend the existing `electrical.firmware` family and its single coverage row. Use a literal C source scan over tracked firmware bytes. The audit invokes no compiler, preprocessor, cppcheck binary, or SDK lookup.

Quoted unconditional project includes resolve relative to the including file, at the repository root, then against a tracked path suffix. C standard-library and curated framework headers are excluded. A warning groups all project quoters of the same missing path and can name undefined identifiers in the missing header's namespace from transitive dependents. Header guards preserve ordinary include behavior. Vendoring is determined by directory segments or a tracked ancestor `VENDORED.md`.

An undefined macro warning requires an eligible project use and a defined member sharing its first two underscore-separated segments. Repository-wide defines, enum members, and typedefs include vendored sources. Quoted framework headers suppress a file's Arm B uses. A quoted-included `.def` contributes only definitions. A git submodule with no gathered files and a matching project include disables Arm B for that repository. Both repository-relative paths and matching the first include segment to the submodule basename are supported. A project-local directory that shares an absent submodule's basename can therefore suppress Arm B. The second firmware check reports coverage only.

## Mechanism evidence

The v5 check stopped because four `__MREG__` arguments also occur as bare names in C. V6 distinguished value declarations from accessors, but its per-file counts included the definition line. Each definition line contains the formal argument `n`, which accounts for the six extra occurrences. V7 reproduced the enumeration and stopped at its 102-candidate prediction.

| HackRF file | Actual invocations | Occurrences including definition | Literal defines | Declares a value |
| --- | ---: | ---: | ---: | --- |
| fpga_regs.def | 10 | 11 | 3 | Yes |
| max2831_regs.def | 30 | 31 | 47 | No |
| max2837_regs.def | 150 | 151 | 160 | No |
| max2839_regs.def | 112 | 113 | 55 | No |
| rffc5071_regs.def | 144 | 145 | 6 | No |
| si5351c_regs.def | 220 | 221 | 6 | Yes |
| Total | 666 | 672 | 277 | 230 declaring, 436 non-declaring |

The max2831 count is 47 with the literal function-like `#define __MREG__` line and 46 without it. The four non-declaring bodies generate get_/set_ accessors. The declaring bodies contain `const uint8_t n = r;` at `fpga_regs.def:50` and `si5351c_regs.def:58`. The 666 first arguments are distinct and the declaring and non-declaring sets are disjoint. The other macro families contributed 55 first arguments with no bare uses across the cohort's 281 C files.

| Name | Project use | Declaring body | Prefix with collection off |
| --- | --- | --- | --- |
| FPGA_STANDARD_CTRL | firmware/common/fpga.c:88 | fpga_regs.def:50 | FPGA_STANDARD, zero sharers |
| LOS_CLKIN | firmware/common/si5351c.c:331 | si5351c_regs.def:58 | LOS_CLKIN, zero sharers |
| REVID | firmware/common/si5351c.c:416 | si5351c_regs.def:58 | No two-segment prefix |
| SYS_INIT | firmware/common/si5351c.c:438 | si5351c_regs.def:58 | SYS_INIT, zero sharers |

V8 records 98 historical candidates. The prior 82 dispositions comprise 46 HackRF enums, 32 UPS enums, two framework quote suppressions, one local static variable and one OLIMEX typedef. Seven candidates clear through the HackRF `firmware/libopencm3` basename skip and nine through the quoted `max2831_regs.def` definitions. The four bare `__MREG__` names fail the two-segment family gate with collection off and are defined with it on. They sit outside the 98.

On pinned Webcam, the missing quote `helpers/ov2640.h` and the undefined `WIFI_NET_MASK` and `WIFI_RESET_MASK` have independent evidence. The static check identifies defects that block compilation without asserting that a workspace with zero warnings builds successfully.
