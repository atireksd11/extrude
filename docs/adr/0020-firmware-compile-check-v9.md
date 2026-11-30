# 0020 Attribute compile-check macro families to project code

Spec `hidden_files/specs/2026-11-30-m3-firmware-compile-check-v9.md`
revises ADR 0015. The direct collector at PR #51, on EVB pin
`a3ec2f448109cb8f35ce7cb21a027bb7c837ab61`, reports 16 findings.
Thirteen are compile-check false positives.

| Baseline findings | Evidence | V9 disposition |
| --- | --- | --- |
| `esphome/components/binary_sensor/binary_sensor.h`, `esphome/components/i2c/i2c.h`, `esphome/components/output/float_output.h`, `esphome/components/sx1509/sx1509.h`, `esphome/core/component.h`, `esphome/core/hal.h` | Quoted by the EVB SX1509 external component | Classify the `esphome/` include directory as framework |
| `sdmmc_cmd.h` | Quoted by three ESP-IDF SD-card examples | Classify the `sdmmc_` basename prefix as framework |
| `catch.hpp`, `unity.h` | Quoted by ESP-IDF NVS host and unit tests | Classify only these observed test-framework basenames |
| `SIMULATE_VERSION_TWEAK` | Quoted-source scan reached a CMake compiler-identification probe under a committed `build/` tree | Exclude generated inputs from the compile surface |
| `ESP_ERR_INVALID_ARG`, `ESP_ERR_NOT_SUPPORTED`, `ESP_ERR_TIMEOUT` | ESP-IDF error codes whose baseline family evidence came from the NVS header | Require a project definition to license a family warning |

There are 26 in-repo `ESP_ERR` family definitions, all in the framework
header `nvs.h`. Zero are project-defined. The spec's reference to only
`ESP_ERR_NVS_BASE` describes the peer named in the warning text. The
collector census includes all 26.

A repo-relative path is generated if any segment is exactly `build` or
`CMakeFiles` or ends in `.build`. Generated C sources, headers, and
definition files contribute no compile facts. The existing firmware coverage
row reports the number excluded. The pin crosscheck still receives its
original inputs.

Record defining paths and project attribution for each collected identifier.
A definition licenses a family warning only when its source passes both the
existing vendoring test and the framework-header test. A definition anywhere
on the compile surface still suppresses a warning on that identifier itself.
Suppressing uses throughout example trees would hide real defects in examples
with project-defined family members, so the existing use-site rules carry
forward. Webcam's `WIFI_NET_PIN` and `WIFI_RESET_PIN` in `conf_board.h`
still license their two findings.

The cycle-2 review reproduced 2,046 unique definitions with declaring
`__MREG__` collection off under the 193-file HackRF firmware scope plus
quoted definition files, and 2,278 repository-wide. The earlier 2,340
firmware-scope count did not reproduce. The naive counter over-counts
enum-block identifiers by 359 and typedef names by 64.

The previous collector caught its in-loop cap exceptions. It passed capped
exclusions as empty bytes and silently omitted capped firmware context. Skip
optional inputs explicitly with path-specific coverage notes. Enforce the
256-file cap before a read and the 64 MiB cap before storing the returned
blob or advancing the byte total. Candidate overflow at 256 files still
fails closed before reads, while an individual candidate that would cross
the byte cap still receives input coverage and the audit continues.
