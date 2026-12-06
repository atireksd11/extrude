# 0023. Recognize custom-library power symbols in the electrical graph

## Context

Nest U13 reported missing I²C pull-ups on SDA pin 10 and SCL pin 11 in both the root and alternate designs. R18 and R19 are fitted 4.7 kΩ pull-ups. Their bus ends join the audio sheet through `I2C_SDA` and `I2C_SCL`. Their supply ends share the net at `('esp32s3.kicad_sch', 73.66, 175.26)` with pin 1 of `#PWR044`. That pin has an empty pin name, library ID `New_Library:ESP_3V3`, and Value `S3_3V3`. The graph gave the net no name because the ID lacked the `power:` prefix. The existing voltage parser reads `S3_3V3` as 3.3 V once the graph supplies the name.

## Decision

Use the placed `#PWR` reference convention alongside the existing `power:` library prefix. The electrical graph previously had no `#PWR` check. A qualifying symbol adds its nonempty Value to the net's names and uses the existing `("global", value)` join across sheets and with global labels. The distinct Nest rail values `C6_3V3`, `P4_3V3`, and `S3_3V3` join by their respective values.

A library allow-list would require a change for each new library. A `power_in` pin with a nonempty Value also occurs on ordinary components and is insufficient evidence of a global net. The pinned census found embedded KiCad power definitions for the custom markers in Nest, crkbd, the two OLIMEX repositories, and SofleKeyboard's rescue library.

Exclude `PWR_FLAG` and empty Values from naming and global joining for both reference and library matches. Sweep Mini has 20 empty-valued standard power placements (six GND, six GNDA, four VCC, four VDD). These previously gave disconnected nets an empty name and joined them globally. Their connectivity now comes from schematic topology. The selected Sweep audit target is Sweep Bling LP.

Use one case-insensitive full-match expression for nominal USB VBUS net names and for VBUS pin names in voltage inference and the divider's 5.25 V override. The divider keeps its existing substring check on net names.

| Name | Graph evidence | Decision |
| --- | --- | --- |
| `VBUSR` | crkbd's `#PWR065` was on an anonymous net with a flag. `#PWR066` is on the right USB-C rail. | Join the right-side markers and recognize 5.0 V. The left `VBUS` rail has a distinct global name. |
| `VBUSA`, `VBUS__1/2/3` | ESP32_HAT J3 has an exact VBUS pin and three duplicate-pin suffixes on the same rail. | Recognize the rail name and each of its VBUS pins independently. |
| `VBUS1`, `VBUS2` | Easyduino J1 and J2 each provide four exact VBUS pins. | Infer 5.0 V from pins. A digit suffix alone supplies insufficient evidence. |
| `VBUSCTRL` | hackrf uses this signal to control a transistor. | The multi-letter suffix is outside the nominal-VBUS pattern. |
| `USB_VBUS_PIN` | crkbd uses this divider output for GPIO13 sensing. | The prefixed sense label is outside the nominal-VBUS pattern. |

The v1 check in PR #58 stopped when it found the SofleKeyboard rescue symbols and five suffixed VBUS power pins. V2 includes the rescue symbols, records the observed VBUS cases, and applies the shared name pattern to pins unconditionally.
