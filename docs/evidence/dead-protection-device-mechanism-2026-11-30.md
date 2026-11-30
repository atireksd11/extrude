# Dead protection device mechanism check

AC1 failed against Open-BeatBox/Open-BeatBox_Hardware at `e6408ddbcf379562d4c9a3ac731f4e5beadb7dc5`.
The target lighting board reproduces the two predicted cases. Nosepoke and tunnel each have two fitted CAN clamps with a floating common terminal, where AC1 requires one. The extra case is D403 on CANH on each board. D405 is absent from the schematic graph on both boards.

The graph reports the MMBZ pin names as `K`, `K`, `A`. The lighting PCB records CANH/CANL on pad 2 and the unconnected pad 3 explicitly. The graph leaves these nets unlabeled. Connectivity below uses the graph peer count. PCB pad nets are shown separately.

Feeder has fitted D304/D305 and screen has fitted D503/D504. All four have PCB footprints and a single-peer pin 3. The references D404/D405 are absent from those schematic graphs. The RPI shield has two connected pins each on D404/D405. Its fitted three-pin D304/D305 both have a floating pin 3.

The eight board roots yield 10 predicted warnings in total. Two standalone schematics produce zero predicted warnings. The check evaluates the proposed predicates offline. The production rule was not run.

## `electronics/BB_IR_light_curtain_V2_38k/BB_IR_light_curtain_V2_38.kicad_sch`

Zero protection regex matches.

## `electronics/BB_RPI_shield_V1/BB_RPI_shield_V1.kicad_sch`

| Part | Value | Pins | Fitted | PCB footprint | Schematic pins (number, name/stem, net, peer count) | PCB pad nets | Predicted verdict |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| D201 | `TVS_ESD5Z3.3T5G` | 2 | True | True | 1 `K`/`K`, unlabeled, 4 [SW202.3:3, R201.1:, D201.1:K, R203.1:]<br>2 `A`/`A`, GND, 208 | 1 Net-(D201-K)<br>2 GND | silent |
| D202 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, unlabeled, 3 [J202.1:In, U202.4:B, D202.1:K]<br>2 `A`/`A`, GND, 208 | 1 Net-(D202-K)<br>2 GND | silent |
| D301 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, 22<br>2 `A`/`A`, GND, 208 | 1 +5V<br>2 GND | silent |
| D302 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, 22<br>2 `A`/`A`, GND, 208 | 1 +5V<br>2 GND | silent |
| D303 | `TVS_ESD5Z12T1G` | 2 | True | True | 1 `K`/`K`, +12V, 16<br>2 `A`/`A`, GND, 208 | 1 +12V<br>2 GND | silent |
| D304 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 208<br>2 `K`/`K`, CANH, 6<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 /CAN bus/CANH<br>3 unconnected-(D304-A-Pad3) | fires |
| D305 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 208<br>2 `K`/`K`, CANL, 6<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 /CAN bus/CANL<br>3 unconnected-(D305-A-Pad3) | fires |
| D401 | `TVS_ESD5Z12T1G` | 2 | True | True | 1 `K`/`K`, +12V, 16<br>2 `A`/`A`, GND, 208 | 1 +12V<br>2 GND | silent |
| D403 | `TVS_ESD321DYAR` | 2 | True | True | 1 `K`/`K`, unlabeled, 5 [D403.1:K, C409.1:, R412.2:, J403.A6:D+, J403.B6:D+]<br>2 `A`/`A`, GND, 208 | 1 Net-(D403-K)<br>2 GND | silent |
| D404 | `TVS_ESD321DYAR` | 2 | True | True | 1 `K`/`K`, unlabeled, 5 [R411.2:, J403.A7:D-, J403.B7:D-, D404.1:K, C408.1:]<br>2 `A`/`A`, GND, 208 | 1 Net-(D404-K)<br>2 GND | silent |
| D405 | `TVS_ESD321DYAR` | 2 | True | True | 1 `K`/`K`, unlabeled, 4 [R405.2:, J401.A6:D+, J401.B6:D+, D405.1:K]<br>2 `A`/`A`, GND, 208 | 1 Net-(D405-K)<br>2 GND | silent |
| D406 | `TVS_ESD321DYAR` | 2 | True | True | 1 `K`/`K`, unlabeled, 4 [D406.1:K, J401.A7:D-, J401.B7:D-, R404.2:]<br>2 `A`/`A`, GND, 208 | 1 Net-(D406-K)<br>2 GND | silent |
| D407 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, unlabeled, 18 [D408.1:K, D407.1:K, U403.3:~{CE}, #FLG0404.1:, J401.A4:VBUS, J401.A9:VBUS, J401.B4:VBUS, J401.B9:VBUS, U405.4:VCC, C411.1:, C401.2:, U401.1:VIN, J403.A4:VBUS, J403.A9:VBUS, J403.B4:VBUS, J403.B9:VBUS, #FLG0401.1:, C410.1:]<br>2 `A`/`A`, GND, 208 | 1 Net-(D407-K)<br>2 GND | silent |
| D408 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, unlabeled, 18 [D408.1:K, D407.1:K, U403.3:~{CE}, #FLG0404.1:, J401.A4:VBUS, J401.A9:VBUS, J401.B4:VBUS, J401.B9:VBUS, U405.4:VCC, C411.1:, C401.2:, U401.1:VIN, J403.A4:VBUS, J403.A9:VBUS, J403.B4:VBUS, J403.B9:VBUS, #FLG0401.1:, C410.1:]<br>2 `A`/`A`, GND, 208 | 1 Net-(D407-K)<br>2 GND | silent |
| D501 | `TVS_ESD5Z3.3T5G` | 2 | True | True | 1 `K`/`K`, +3.3V, 63<br>2 `A`/`A`, GND, 208 | 1 +3.3V<br>2 GND | silent |
| D502 | `UDD32C03L01` | 2 | True | True | 1 `K`/`K`, MEMORY.CD, 3<br>2 `A`/`A`, GND, 208 | 1 /MCU/MEMORY.CD<br>2 GND | silent |
| D503 | `UDD32C03L01` | 2 | True | True | 1 `K`/`K`, MEMORY.SCLK, 2<br>2 `A`/`A`, GND, 208 | 1 /MCU/MEMORY.SCLK<br>2 GND | silent |
| D504 | `UDD32C03L01` | 2 | True | True | 1 `K`/`K`, MEMORY.MOSI, 3<br>2 `A`/`A`, GND, 208 | 1 /MCU/MEMORY.MOSI<br>2 GND | silent |
| D505 | `UDD32C03L01` | 2 | True | True | 1 `K`/`K`, MEMORY.CS, 3<br>2 `A`/`A`, GND, 208 | 1 /MCU/MEMORY.CS<br>2 GND | silent |
| D506 | `UDD32C03L01` | 2 | True | True | 1 `K`/`K`, MEMORY.MISO, 3<br>2 `A`/`A`, GND, 208 | 1 /MCU/MEMORY.MISO<br>2 GND | silent |

## `electronics/BB_RPI_shield_V1/SBC.kicad_sch`

| Part | Value | Pins | Fitted | PCB footprint | Schematic pins (number, name/stem, net, peer count) | PCB pad nets | Predicted verdict |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| D401 | `TVS_ESD5Z5.0T1G` | 2 | True | False | 1 `K`/`K`, unlabeled, 3 [J401.1:In, D401.1:K, U401.4:B]<br>2 `A`/`A`, GND, 32 | — | silent |

## `electronics/BB_feeder_IRBarrier_V1/BB_feeder_IRBarrier_V1.kicad_sch`

Zero protection regex matches.

## `electronics/BB_feeder_main_V1/BB_feeder_main_V1.kicad_sch`

| Part | Value | Pins | Fitted | PCB footprint | Schematic pins (number, name/stem, net, peer count) | PCB pad nets | Predicted verdict |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| D201 | `TVS_ESD5Z3.3T5G` | 2 | True | True | 1 `K`/`K`, unlabeled, 5 [SW202.1:1, SW202.2:2, R201.1:, D201.1:K, R203.1:]<br>2 `A`/`A`, GND, 161 | 1 Net-(D201-K)<br>2 GND | silent |
| D202 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, unlabeled, 3 [U202.4:B, J202.1:In, D202.1:K]<br>2 `A`/`A`, GND, 161 | 1 Net-(D202-K)<br>2 GND | silent |
| D301 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, +5V_CAN, 21<br>2 `A`/`A`, GND, 161 | 1 +5V_CAN<br>2 GND | silent |
| D302 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, +5V_CAN, 21<br>2 `A`/`A`, GND, 161 | 1 +5V_CAN<br>2 GND | silent |
| D303 | `TVS_ESD5Z12T1G` | 2 | True | True | 1 `K`/`K`, +12V, 16<br>2 `A`/`A`, GND, 161 | 1 +12V<br>2 GND | silent |
| D304 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 161<br>2 `K`/`K`, CANH, 7<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 /CAN bus/CANH<br>3 unconnected-(D304-A-Pad3) | fires |
| D305 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 161<br>2 `K`/`K`, CANL, 7<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 /CAN bus/CANL<br>3 unconnected-(D305-A-Pad3) | fires |

## `electronics/BB_feeder_main_V1/Sensor.kicad_sch`

Zero protection regex matches.

## `electronics/BB_lighting_V1/BB_lighting_V1.kicad_sch`

| Part | Value | Pins | Fitted | PCB footprint | Schematic pins (number, name/stem, net, peer count) | PCB pad nets | Predicted verdict |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| D304 | `TVS_ESD5Z3.3T5G` | 2 | True | True | 1 `K`/`K`, unlabeled, 4 [R310.1:, D304.1:K, R309.1:, SW301.4:4]<br>2 `A`/`A`, GND, 126 | 1 Net-(D304-K)<br>2 GND | silent |
| D401 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, +5V_CAN, 19<br>2 `A`/`A`, GND, 126 | 1 +5V<br>2 GND | silent |
| D402 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, +5V_CAN, 19<br>2 `A`/`A`, GND, 126 | 1 +5V<br>2 GND | silent |
| D403 | `TVS_ESD5Z12T1G` | 2 | True | True | 1 `K`/`K`, +12V, 12<br>2 `A`/`A`, GND, 126 | 1 +12V<br>2 GND | silent |
| D404 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 126<br>2 `K`/`K`, unlabeled, 7 [R401.2:, U401.4:CANH, D404.2:K, J401.8:8, C401.2:, J402.7:7, TP403.1:1]<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 Net-(U401-CANH)<br>3 unconnected-(D404-A-Pad3) | fires |
| D405 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 126<br>2 `K`/`K`, unlabeled, 7 [C406.1:, D405.2:K, U401.3:CANL, R404.1:, J401.4:4, J402.2:2, TP404.1:1]<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 Net-(U401-CANL)<br>3 unconnected-(D405-A-Pad3) | fires |

## `electronics/BB_nosepoke_V1/BB_nosepoke_V1.kicad_sch`

| Part | Value | Pins | Fitted | PCB footprint | Schematic pins (number, name/stem, net, peer count) | PCB pad nets | Predicted verdict |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| D304 | `TVS_ESD5Z3.3T5G` | 2 | True | True | 1 `K`/`K`, unlabeled, 4 [R309.1:, R310.1:, D304.1:K, SW301.1:1]<br>2 `A`/`A`, GND, 118 | 1 Net-(D304-K)<br>2 GND | silent |
| D401 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, +5V_CAN, 22<br>2 `A`/`A`, GND, 118 | 1 +5V<br>2 GND | silent |
| D402 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, +5V_CAN, 22<br>2 `A`/`A`, GND, 118 | 1 +5V<br>2 GND | silent |
| D403 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 118<br>2 `K`/`K`, unlabeled, 7 [TP403.1:1, D403.2:K, C401.2:, R401.2:, J401.8:8, J402.7:7, U401.4:CANH]<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 Net-(U401-CANH)<br>3 unconnected-(D403-A-Pad3) | fires |
| D404 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 118<br>2 `K`/`K`, unlabeled, 7 [J401.4:4, TP404.1:1, D404.2:K, J402.2:2, R404.1:, U401.3:CANL, C406.1:]<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 Net-(U401-CANL)<br>3 unconnected-(D404-A-Pad3) | fires |

## `electronics/BB_screen_main_V1/BB_screen_main_V1.kicad_sch`

| Part | Value | Pins | Fitted | PCB footprint | Schematic pins (number, name/stem, net, peer count) | PCB pad nets | Predicted verdict |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| D304 | `TVS_ESD5Z3.3T5G` | 2 | True | True | 1 `K`/`K`, unlabeled, 4 [R309.1:, R310.1:, D304.1:K, SW301.3:3]<br>2 `A`/`A`, GND, 114 | 1 Net-(D304-K)<br>2 GND | silent |
| D501 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, +5V_CAN, 24<br>2 `A`/`A`, GND, 114 | 1 +5V<br>2 GND | silent |
| D502 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, +5V_CAN, 24<br>2 `A`/`A`, GND, 114 | 1 +5V<br>2 GND | silent |
| D503 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 114<br>2 `K`/`K`, unlabeled, 7 [R501.2:, TP503.1:1, J502.7:7, U501.4:CANH, J501.8:8, D503.2:K, C501.2:]<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 Net-(U501-CANH)<br>3 unconnected-(D503-A-Pad3) | fires |
| D504 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 114<br>2 `K`/`K`, unlabeled, 7 [R504.1:, J502.2:2, D504.2:K, U501.3:CANL, C506.1:, J501.4:4, TP504.1:1]<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 Net-(U501-CANL)<br>3 unconnected-(D504-A-Pad3) | fires |

## `electronics/BB_tunnel_V1/BB_tunnel_V1.kicad_sch`

| Part | Value | Pins | Fitted | PCB footprint | Schematic pins (number, name/stem, net, peer count) | PCB pad nets | Predicted verdict |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| D304 | `TVS_ESD5Z3.3T5G` | 2 | True | True | 1 `K`/`K`, unlabeled, 4 [D304.1:K, R310.1:, SW301.1:1, R309.1:]<br>2 `A`/`A`, GND, 120 | 1 Net-(D304-K)<br>2 GND | silent |
| D401 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, +5V_CAN, 27<br>2 `A`/`A`, GND, 120 | 1 +5V<br>2 GND | silent |
| D402 | `TVS_ESD5Z5.0T1G` | 2 | True | True | 1 `K`/`K`, +5V, +5V_CAN, 27<br>2 `A`/`A`, GND, 120 | 1 +5V<br>2 GND | silent |
| D403 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 120<br>2 `K`/`K`, unlabeled, 7 [C401.2:, J402.7:7, D403.2:K, U401.4:CANH, J401.8:8, R401.2:, TP403.1:1]<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 Net-(U401-CANH)<br>3 unconnected-(D403-A-Pad3) | fires |
| D404 | `MMBZ27VCLT1G` | 3 | True | True | 1 `K`/`K`, GND, 120<br>2 `K`/`K`, unlabeled, 7 [R404.1:, J402.2:2, D404.2:K, TP404.1:1, U401.3:CANL, J401.4:4, C406.1:]<br>3 `A`/`A`, unlabeled, 1 | 1 GND<br>2 Net-(U401-CANL)<br>3 unconnected-(D404-A-Pad3) | fires |
