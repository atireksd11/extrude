"""Topology regressions use invented components, independent of the acceptance repos."""

import json
import math
from types import SimpleNamespace

import pytest
from extrude.electrical_graph import _is_dnp_value, build
from extrude.electrical_reasoning import (
    _capacitor_voltage_rating, _dedupe_findings, _revision_base, analyze, capacitance,
    inductance, resistance, volts,
)
from extrude.workspace_audit import Finding, Coverage


def design(parts, labels=(), wires=(), junctions=()):
    """Each pin has its own explicit sheet point (angle/mirror tested separately)."""
    libs = []
    placed = []
    for ref, symbol, value, pins, props in parts:
        definitions = []
        for number, name, kind, x, y in pins:
            definitions.append(
                f'(pin {kind} line (at {x} {-y} 0) (length 2.54) (name "{name}") (number "{number}"))'
            )
        libs.append(
            f'(symbol "{symbol}" (property "Description" "{props.get("_description", "")}") (symbol "X_1_1" {" ".join(definitions)}))'
        )
        fields = {
            "Reference": ref,
            "Value": value,
            **{k: v for k, v in props.items() if not k.startswith("_")},
        }
        properties = " ".join(
            f"(property {json.dumps(k)} {json.dumps(v, ensure_ascii=False)})" for k, v in fields.items()
        )
        dnp = " (dnp yes)" if props.get("_dnp") else ""
        placed.append(
            f'(symbol (lib_id "{symbol}") (at 0 0 0) (unit 1) (in_bom yes) (on_board yes){dnp} (uuid "{ref}") {properties})'
        )
    text = f'(kicad_sch (version 20250114) (generator "test") (uuid "root") (lib_symbols {" ".join(libs)}) {" ".join(placed)}'
    for name, x, y in labels:
        text += f' (label "{name}" (at {x} {y} 0) (uuid "label-{x}-{y}"))'
    for x1, y1, x2, y2 in wires:
        text += f" (wire (pts (xy {x1} {y1}) (xy {x2} {y2})))"
    for x, y in junctions:
        text += f" (junction (at {x} {y}))"
    return (text + ")").encode()


def resistor(ref, value, a, b):
    return (
        ref,
        "Device:" + ref,
        value,
        [("1", "~", "passive", *a), ("2", "~", "passive", *b)],
        {},
    )


def summaries(files):
    return [f["summary"] for f in analyze(files)[0]]


@pytest.mark.parametrize(
    "value,vdd,regin_floating,vbus,dnp,expected_finding,expected_coverage",
    [
        ("CP2102-GMR_NRND", "5V", False, "VBUS", False,
         "U3: pin 6 VDD is on a 5 V net; CP2102 VDD is rated 3–3.6 V "
         "(absolute maximum 4.2 V). Move the pin to a 3.6 V rail or fit a regulator; "
         "verify against the datasheet.", None),
        ("CP2102-GMR_NRND", "3V3", False, "sense", False, None, None),
        ("CP2102-GMR_NRND", "3V3", True, "VBUS", False,
         "U3: pin 7 REGIN is floating; tie REGIN to the 3.6 V rail when VDD is "
         "externally powered to disable the internal regulator, per the datasheet.", None),
        ("CP2102-GMR_NRND", "3V3", False, "5V", False, None, None),
        ("CP2102N-Axx-xQFN28", "5V", True, "VBUS", False, None,
         "Not checked: U3 CP2102N-Axx-xQFN28 supply limits are not tabulated; "
         "pin voltages not judged."),
        ("CP2102-GMR_NRND", "sense", False, "VBUS", False, None,
         "Not checked: U3 VDD net voltage is unknown; overvoltage cannot be judged."),
        ("CP2102-GMR_NRND", "5V", True, "VBUS", True, None, None),
        ("CH340X", "5V", True, "VBUS", False, None, None),
    ],
    ids=["vdd-5v", "vdd-3v3", "regin-floating", "vbus-5v",
         "cp2102n", "vdd-unknown", "dnp", "unrelated-part"],
)
def test_pin_supply_overvoltage(
    value, vdd, regin_floating, vbus, dnp, expected_finding, expected_coverage
):
    parts = [
        ("U3", "Interface:Bridge", value, [
            ("6", "VDD", "passive", 0, 0),
            ("7", "REGIN", "power_in", 10, 0),
            ("8", "VBUS", "input", 20, 0),
        ], {"_dnp": dnp}),
    ]
    labels = [(vdd, 0, 0), (vbus, 20, 0)]
    if not regin_floating:
        parts.append(resistor("R1", "1k", (10, 0), (30, 0)))
        labels.append(("3V3", 10, 0))

    path = "board.kicad_sch"
    findings, coverage = analyze({path: design(parts, labels)})
    assert [(f["rule_id"], f["summary"]) for f in findings] == (
        [("electrical.overvoltage", expected_finding)] if expected_finding else []
    )
    assert [row for row in coverage if row[1] == "overvoltage"] == (
        [(path, "overvoltage", expected_coverage)] if expected_coverage else []
    )


@pytest.mark.parametrize(
    "value,expected",
    [
        ("5k6", 5600),
        ("10k", 10000),
        ("4R7", 4.7),
        ("1M", 1e6),
        ("10m", 0.01),
        ("3.3 k", 3300),
        ("DNP", None),
        ("100foo", None),
        ("10kR 1%", 10000),
        ("22k1R 1%", 22100),
        ("5k1R 1%", 5100),
        ("5.1K(1%)", 5100),
        ("10K(5%)", 10000),
        ("0(1%)", 0),
        ("5.1K(±1%)", 5100),
        ("5.1K(1%)x", None),
        ("5.1K%", None),
        ("5.1K ±1%", 5100),
    ],
)
def test_resistor_units(value, expected):
    assert resistance(value) == expected


def test_crossing_requires_junction_and_t_junction_connects():
    parts = [
        resistor("R91", "1k", (-10, 0), (10, 0)),
        resistor("R92", "2k", (0, -10), (0, 10)),
    ]
    wires = [(-10, 0, 10, 0), (0, -10, 0, 10)]
    g = build({"c.kicad_sch": design(parts, wires=wires)})
    assert g.parts[0].pins[0].net != g.parts[1].pins[0].net
    g = build({"c.kicad_sch": design(parts, wires=wires, junctions=[(0, 0)])})
    assert g.parts[0].pins[0].net == g.parts[1].pins[0].net
    g = build({"c.kicad_sch": design(parts, wires=[(-10, 0, 10, 0), (0, -10, 0, 0)])})
    assert g.parts[0].pins[0].net == g.parts[1].pins[0].net


@pytest.mark.parametrize("angle", [0, 90, 180, 270])
@pytest.mark.parametrize("mirror", ["", "x", "y"])
def test_rotation_and_mirror(angle, mirror):
    # Asymmetric point; independently calculate rotation then reflection.
    data = design([resistor("R3", "1k", (3, 7), (9, 11))]).decode()
    replacement = f"(at 20 30 {angle})" + (f" (mirror {mirror})" if mirror else "")
    data = data.replace("(at 0 0 0) (unit 1)", replacement + " (unit 1)")
    p = build({"x.kicad_sch": data.encode()}).parts[0].pins[0]
    rad = math.radians(angle)
    x = 3 * math.cos(rad) + 7 * math.sin(rad)
    y = 3 * math.sin(rad) - 7 * math.cos(rad)
    if mirror == "x":
        y = -y
    if mirror == "y":
        x = -x
    assert p.net[1:] == pytest.approx((20 + x, 30 - y), abs=1e-5)


@pytest.mark.parametrize("ten_k_value", ["10k", "10K(1%)"])
def test_divider_and_corrected_design_have_no_flags(ten_k_value):
    adc = (
        "U99",
        "Generic:Converter",
        "converter",
        [("1", "AIN_ADC", "input", 0, 0), ("2", "ADC_VREF", "power_in", 30, 0)],
        {},
    )
    parts = [
        adc,
        resistor("R9", "5k6", (10, 0), (0, 0)),
        resistor("R10", ten_k_value, (0, 0), (20, 0)),
    ]
    labels = [("VBUS", 10, 0), ("GND", 20, 0), ("3V3", 30, 0)]
    files = {"board.kicad_sch": design(parts, labels)}
    assert any("3.37V" in s and "U99" in s and "AIN_ADC" in s for s in summaries(files))
    parts[1] = resistor("R9", ten_k_value, (10, 0), (0, 0))
    assert summaries({"board.kicad_sch": design(parts, labels)}) == []


def test_variants_do_not_share_global_nets():
    adc = (
        "U99",
        "Generic:Converter",
        "converter",
        [("1", "AIN_ADC", "input", 0, 0), ("2", "ADC_VREF", "power_in", 30, 0)],
        {},
    )
    good = [
        adc,
        resistor("R9", "10k", (10, 0), (0, 0)),
        resistor("R10", "10k", (0, 0), (20, 0)),
    ]
    bad = [
        adc,
        resistor("R9", "5k6", (10, 0), (0, 0)),
        resistor("R10", "10k", (0, 0), (20, 0)),
    ]
    labels = [("VBUS", 10, 0), ("GND", 20, 0), ("3V3", 30, 0), ("sense", 0, 0)]
    f, c = analyze(
        {"good.kicad_sch": design(good, labels), "bad.kicad_sch": design(bad, labels)}
    )
    assert len(f) == 1 and f[0]["sources"][0][0] == "bad.kicad_sch"


@pytest.mark.parametrize(
    "value,marked",
    [
        (marker, True) for marker in ("NA", "DNP", "DNI", "DNF", "NF", "NC")
    ] + [
        ("NA(47uF/6.3V)", True),
        ("DNP(10uF)", True),
        ("DNI(10uF)", True),
        ("DNF(10uF)", True),
        ("NF(10uF)", True),
        ("NC(10uF)", True),
        ("32.768KHz(NC)", True),
        ("10M/0402(NC)", True),
        ("12pF/50V(5%)(NC)", True),
        ("10uF (DNP)", True),
        ("na(10uf)", True),
        ("  nc  ", True),
        ("10uF ( dni )", True),
        ("47uF/6.3V/20%/X5R/C0805", False),
        ("10uF/25V(20%)", False),
        ("12pF/50V(5%)", False),
        ("10K(1%)", False),
        ("5.1K(1%)", False),
        ("SN74LVC1G04", False),
        ("NC100", False),
        ("10uF(NC100)", False),
        ("10uF", False),
        ("", False),
    ],
)
def test_is_dnp_value(value, marked):
    assert _is_dnp_value(value) is marked


@pytest.mark.parametrize("value,derated", [("NA(47uF/6.3V)", False), ("47uF/6.3V", True)])
def test_dnp_value_capacitor_derating(value, derated):
    part = (
        "C1", "Device:C", value,
        [("1", "~", "passive", 0, 0), ("2", "~", "passive", 10, 0)], {},
    )
    findings, _ = analyze({"board.kicad_sch": design([part], [("5V", 0, 0), ("GND", 10, 0)])})
    assert [row["rule_id"] for row in findings] == (["electrical.capacitor"] if derated else [])


def test_cap_derating_and_corrected_rating():
    part = (
        "C93",
        "Device:C",
        "100uF 6.3V",
        [("1", "~", "passive", 0, 0), ("2", "~", "passive", 10, 0)],
        {},
    )
    labels = [("VBUS_A", 0, 0), ("GND", 10, 0)]
    assert any("79.4%" in s for s in summaries({"a.kicad_sch": design([part], labels)}))
    corrected = (*part[:2], "100uF 16V", *part[3:])
    assert summaries({"a.kicad_sch": design([corrected], labels)}) == []


@pytest.mark.parametrize(
    "code,expected",
    [
        ("0J", 6.3), ("1A", 10), ("1C", 16), ("1E", 25), ("1V", 35),
        ("1H", 50), ("1J", 63), ("1K", 80), ("2A", 100),
        ("J", 6.3), ("A", 10), ("C", 16), ("E", 25), ("V", 35), ("H", 50), ("K", 80),
    ],
)
def test_panasonic_voltage_codes(code, expected):
    part = SimpleNamespace(value=f"EEEFN{code}100UP", properties={})
    assert _capacitor_voltage_rating(part) == expected


@pytest.mark.parametrize(
    "value,expected",
    [
        ("EEE-FN1V680UP", 35), ("EEEFN1V680UV", 35), ("EEEFN1V220R", 35),
        ("EEEFN1C470UR", 16), ("EEEFN0J151UR", 6.3), ("EEEFN1H820XUL", 50),
        ("EEEFN1J100P", 63), ("EEEFN1K100XP", 80), ("EEEFN2A100V", 100),
        ("EEEFNA331XUL", 10), ("EEEFNJ471XUL", 6.3),
        ("EEEFNC271XUL", 16), ("EEEFNE151XUL", 25),
        ("16V", 16), ("6.3V", 6.3), ("1V8", 1.8), ("3V3", 3.3), ("4.7µF 16V", 16),
        ("22uF/6.3V/20%/X5R/C0603", 6.3), ("12pF/50V(5%)(NC)", 50),
        ("EEE-FN9Z999UP", None), ("10uF", None),
    ],
)
def test_capacitor_rating_value(value, expected):
    assert _capacitor_voltage_rating(SimpleNamespace(value=value, properties={})) == expected


@pytest.mark.parametrize("key", ["MPN", "Part Number", "Manufacturer Part Number"])
def test_capacitor_rating_from_mpn_property(key):
    part = SimpleNamespace(value="68µF", properties={key: "Panasonic (EEE-FN1V680UP)"})
    assert _capacitor_voltage_rating(part) == 35


@pytest.mark.parametrize(
    "value,properties,expected",
    [
        ("10uF", {"Rated Voltage": "16V"}, 16),
        ("10uF", {"MPN": "EEE-FN9V999UP", "Voltage": "35V"}, None),
        ("EEE-FN9Z999UP", {"MPN": "EEE-FN1V680UP", "Voltage": "35V"}, None),
        ("XEEE-FN9Z999UP 16V", {}, 16),
        ("EEE-FN9Z999UP-extra 16V", {}, 16),
    ],
)
def test_capacitor_rating_precedence_and_token_boundaries(value, properties, expected):
    assert _capacitor_voltage_rating(SimpleNamespace(value=value, properties=properties)) == expected


@pytest.mark.parametrize(
    "value,rail,expected,unrated",
    [
        ("EEE-FN1V680UP", "12V", None, False),
        ("EEE-FN1V680UP", "30V", "85.7% of 35V rating", False),
        ("4.7µF 16V", "12V", "75.0% of 16V rating", False),
        ("EEE-FN9Z999UP", "12V", None, True),
        ("22uF/6.3V/20%/X5R/C0603", "5V", "79.4% of 6.3V rating", False),
        ("EEEFNA331XUL", "12V", "120.0% of 10V rating", False),
    ],
)
def test_capacitor_derating_with_resolved_rating(value, rail, expected, unrated):
    part = (
        "C1", "Device:C", value,
        [("1", "~", "passive", 0, 0), ("2", "~", "passive", 10, 0)], {},
    )
    path = "board.kicad_sch"
    findings, coverage = analyze({path: design([part], [(rail, 0, 0), ("GND", 10, 0)])})
    derating = [row["summary"] for row in findings if row["rule_id"] == "electrical.capacitor"]
    if expected is None:
        assert derating == []
    else:
        assert len(derating) == 1 and expected in derating[0]
    assert ((
        path, "capacitor",
        "Not checked: C1 capacitor voltage rating could not be determined from its value",
    ) in coverage) == unrated


@pytest.mark.parametrize(
    "reference,value,ground_name,marker,dnp,attached",
    [
        ("rR1", "5.1k", "GNDR", "pin", False, None),
        ("R1", "5.1k", "GND", "label", False, None),
        ("lR1", "5.1kΩ", "GNDA", "label", False, None),
        ("R1", "5.1k", "GNDR", "label", False, None),
        ("R1", "5.1k", "GNDPWR", "label", False, None),
        ("R1", "5.1k", "GNDREF", "label", False, None),
        # 4.7 kΩ is within the preserved 4080–6120 Ω window.
        ("R1", "4.7k", "GND", "label", False, None),
        (None, None, None, "label", False, "no load"),
        ("R1", "3.9k", "GND", "label", False, "R1 ~"),
        ("R1", "5.1k", "SIGNAL", "label", False, "R1 ~"),
        ("R1", "5.1k", "GND_SENSE", "label", False, "R1 ~"),
        ("R1", "5.1k", "GND1", "label", False, "R1 ~"),
        ("rR1", "5.1k", "GND", "label", True, "rR1 ~"),
    ],
)
def test_usb_cc_pull_down_recognition(reference, value, ground_name, marker, dnp, attached):
    connector = (
        "J1",
        "Connector:USB_C",
        "USB-C",
        [("1", "D+", "passive", 0, 0), ("2", "CC1", "passive", 10, 0)],
        {},
    )
    parts = [connector]
    labels = []
    if reference:
        parts.append(resistor(reference, value, (10, 0), (20, 0)))
        if marker == "pin":
            parts.append(
                ("#PWR01", "Custom:Ground", ground_name,
                 [("1", ground_name, "power_in", 20, 0)], {})
            )
        else:
            labels.append((ground_name, 20, 0))
    schematic = design(parts, labels)
    if dnp:
        schematic = schematic.replace(
            f'(uuid "{reference}")'.encode(), f'(dnp yes) (uuid "{reference}")'.encode()
        )
    findings, _ = analyze({"usb.kicad_sch": schematic})
    usb_findings = [f for f in findings if f["rule_id"] == "electrical.usb"]
    if attached is None:
        assert usb_findings == []
    else:
        assert [(f["summary"], f["status"]) for f in usb_findings] == [
            (
                "J1: CC1 has no independent 5.1kΩ Rd to GND for a USB-C sink; "
                f"connected to {attached}. Fit separate Rd resistors and remove non-CC connections.",
                "verified",
            )
        ]


@pytest.mark.parametrize("rd_value", ["5.1k", "5.1K(1%)"])
def test_usb_uart_cc_and_corrected_usb_sink(rd_value):
    connector = (
        "J90",
        "Connector:USB_C",
        "USB-C",
        [
            ("1", "D+", "passive", 0, 0),
            ("2", "D-", "passive", 10, 0),
            ("3", "CC1", "passive", 20, 0),
            ("4", "CC2", "passive", 30, 0),
            ("5", "SHIELD", "passive", 40, 0),
        ],
        {},
    )
    uart = (
        "U91",
        "Generic:MCU",
        "MCU",
        [("1", "UART_TX", "output", 0, 0), ("2", "UART_RX", "input", 10, 0)],
        {},
    )
    f = summaries({"a.kicad_sch": design([connector, uart])})
    assert (
        any("UART_TX" in s for s in f)
        and any("CC1" in s for s in f)
        and any("shield pins 5" in s for s in f)
    )
    usb = (
        *uart[:3],
        [
            ("1", "USB_D+", "bidirectional", 0, 0),
            ("2", "USB_D-", "bidirectional", 10, 0),
        ],
        {},
    )
    esd = (
        "D90",
        "Protection:TVS",
        "TVS",
        [
            ("1", "D+", "passive", 0, 0),
            ("2", "D-", "passive", 10, 0),
            ("3", "GND", "power_in", 40, 0),
        ],
        {},
    )
    parts = [
        connector,
        usb,
        esd,
        resistor("R90", rd_value, (20, 0), (40, 0)),
        resistor("R91", rd_value, (30, 0), (40, 0)),
    ]
    assert summaries({"a.kicad_sch": design(parts, [("GND", 40, 0)])}) == []


@pytest.mark.parametrize(
    ("model", "actual_path"),
    [
        ("${KIPRJMOD}/models/part.step", "pcb/Models/Part.STEP"),
        (":MY_LIB:kicad-packages3D/part.step", "shared/kicad-packages3D/Part.STEP"),
        ("models/part.step", "pcb/Models/Part.STEP"),
    ],
)
def test_model_paths_resolve_case_insensitively(model, actual_path):
    path = "pcb/a.kicad_pcb"
    pcb = f'(kicad_pcb (footprint "X" (model "{model}")))'.encode()
    findings, coverage = analyze({path: pcb}, {path, actual_path})
    assert not findings
    assert (path, "models", f"model {model} resolves as {actual_path} with different case") in coverage


def test_model_exact_match_wins_over_case_fallback():
    path = "pcb/a.kicad_pcb"
    pcb = b'(kicad_pcb (footprint "X" (model "${KIPRJMOD}/models/part.step")))'
    inventory = {
        path,
        "another/a.kicad_pro",
        "another/models/Part.STEP",
        "pcb/models/Part.STEP",
        "pcb/models/part.step",
    }
    findings, coverage = analyze({path: pcb}, inventory)
    assert not findings
    assert not any("different case" in detail for _, _, detail in coverage)


@pytest.mark.parametrize(
    ("model", "model_path", "library_marker"),
    [
        (":MY_LIB:kicad-packages3D/part.step", "shared/kicad-packages3D/part.step", None),
        ("${KIPRJMOD}/kicad-packages3D/part.step", "shared/kicad-packages3D/part.step", None),
        ("${KIPRJMOD}/models/part.step", "shared/models/part.step", "shared/X.pretty/X.kicad_mod"),
    ],
)
def test_model_paths_resolve_from_sibling_library_root(model, model_path, library_marker):
    path = "pcb/a.kicad_pcb"
    pcb = f'(kicad_pcb (footprint "X" (model "{model}")))'.encode()
    inventory = {path, "pcb/a.kicad_pro", model_path}
    if library_marker:
        inventory.add(library_marker)
    findings, coverage = analyze({path: pcb}, inventory)
    assert not findings
    assert not any(coverage_path == path and family == "models"
                   for coverage_path, family, _ in coverage)


def test_colon_model_variable_must_be_at_start():
    path = "pcb/a.kicad_pcb"
    model = "models/:MY_LIB:part.step"
    pcb = f'(kicad_pcb (footprint "X" (model "{model}")))'.encode()
    findings, coverage = analyze({path: pcb}, {path, "pcb/models/part.step"})
    assert len(findings) == 1
    assert findings[0]["rule_id"] == "electrical.models"
    assert f"does not resolve at pcb/{model}." in findings[0]["summary"]
    assert not any(coverage_path == path and family == "models"
                   for coverage_path, family, _ in coverage)


@pytest.mark.parametrize(
    "model_dir",
    ["projects/second", "shared", "lib", "lib/footprints/X.pretty", ""],
    ids=["project", "root-schematic", "ancestor", "containing-file", "repo-root"],
)
def test_kiprjmod_model_resolves_from_candidate_base(model_dir):
    path = "lib/footprints/X.pretty/part.kicad_mod"
    files = {
        path: b'(footprint "X" (model "${KIPRJMOD}/models/part.step"))',
        "shared/root.kicad_sch": design([]),
    }
    model_path = "/".join(filter(None, (model_dir, "models/part.step")))
    inventory = {*files, "projects/first/a.kicad_pro", "projects/second/b.kicad_pro", model_path}
    findings, _ = analyze(files, inventory)
    assert not [finding for finding in findings if finding["rule_id"] == "electrical.models"]


def test_kiprjmod_typo_keeps_warning_and_reports_first_candidate():
    path = "lib/footprints/X.pretty/part.kicad_mod"
    files = {
        path: b'(footprint "X" (property "Reference" "J90") (model "${KIPRJMOD}/models/prat.step"))',
        "shared/root.kicad_sch": design([]),
    }
    inventory = {*files, "projects/board.kicad_pro", "projects/models/part.step"}
    findings, _ = analyze(files, inventory)
    assert len(findings) == 1
    assert findings[0]["rule_id"] == "electrical.models"
    assert findings[0]["severity"] == "warning"
    assert findings[0]["summary"] == (
        "J90: referenced 3D STEP file ${KIPRJMOD}/models/prat.step does not resolve at "
        "projects/models/prat.step. Correct the path/case or include the model."
    )


@pytest.mark.parametrize(
    ("model", "coverage_detail"),
    [
        (":MY_LIB:part.step", "external library model"),
        ("${KICAD6_3DMODEL_DIR}/part.step", "external library model"),
        ("/opt/models/part.step", "absolute external model"),
        ("C:/models/part.step", "absolute external model"),
    ],
)
def test_external_model_paths_keep_coverage(model, coverage_detail):
    path = "pcb/a.kicad_pcb"
    pcb = f'(kicad_pcb (footprint "X" (model "{model}")))'.encode()
    findings, coverage = analyze({path: pcb})
    assert not findings
    assert (path, "models", f"Not checked: {coverage_detail} {model}") in coverage


def test_polarity_requires_limits_and_checks_declared_intent():
    ref = (
        "U90",
        "Generic:ShuntReference",
        "reference",
        [
            ("1", "REF", "input", 0, 0),
            ("2", "K", "open_collector", 30, 0),
            ("3", "A", "power_in", 20, 0),
        ],
        {},
    )
    parts = [
        ref,
        resistor("R90", "10k", (10, 0), (0, 0)),
        resistor("R91", "10k", (0, 0), (20, 0)),
    ]
    labels = [("GND", 20, 0)]
    f, c = analyze({"a.kicad_sch": design(parts, labels)})
    assert not f and any(
        "U90 REF/K/A" in d and d.startswith("Not checked:") for _, _, d in c
    )
    parts[0] = (
        *ref[:4],
        {
            "ReferenceVoltage": "1.25V",
            "HealthyVoltage": "4V",
            "LowVoltage": "2V",
            "EnableActiveHigh": "yes",
        },
    )
    assert any(
        "inverts the declared enable polarity" in s
        for s in summaries({"a.kicad_sch": design(parts, labels)})
    )
    parts[0] = (
        *ref[:4],
        {
            "ReferenceVoltage": "1.25V",
            "HealthyVoltage": "4V",
            "LowVoltage": "2V",
            "EnableActiveHigh": "no",
        },
    )
    assert summaries({"a.kicad_sch": design(parts, labels)}) == []


def test_production_collector_pinned_evidence_and_limits(monkeypatch):
    from extrude import electrical_reasoning as e

    data = design(
        [
            (
                "C99",
                "Device:C",
                "100uF 6.3V",
                [("1", "~", "passive", 0, 0), ("2", "~", "passive", 10, 0)],
                {},
            )
        ],
        [("VBUS", 0, 0), ("GND", 10, 0)],
    )
    calls = []
    monkeypatch.setattr(
        "extrude.github_history.inventory",
        lambda repo, sha, limit: {
            "files": [{"path": "a.kicad_sch", "type": "blob"}],
            "next_offset": None,
        },
    )

    def blob(repo, sha, path, **kwargs):
        calls.append((repo, sha, path))
        return data

    monkeypatch.setattr("extrude.github_history.regular_blob", blob)
    f, c = e.collect("repo", "a" * 40)
    assert calls == [("repo", "a" * 40, "a.kicad_sch")]
    assert f[0]["evidence"][0]["sha"] == "a" * 40
    for row in f:
        Finding.model_validate(row)
    for row in c:
        Coverage.model_validate(row)
    assert not any("passed" in row["detail"].lower() for row in c)
    monkeypatch.setattr(
        "extrude.github_history.inventory",
        lambda *a, **k: {"files": [], "next_offset": 10000},
    )
    with pytest.raises(ValueError, match="10,000"):
        e.collect("repo", "a" * 40)


def test_audit_runs_whole_design_even_with_no_changed_files(monkeypatch):
    from extrude import (
        workspace_audit as audit,
        electrical_reasoning as e,
        workspace_links,
    )

    monkeypatch.setattr(
        audit.git,
        "changes",
        lambda *a, **k: {"total": 0, "next_offset": None, "files": []},
    )
    monkeypatch.setattr(audit.kicad_audit, "collect", lambda *a: ([], []))
    monkeypatch.setattr(audit.workspace_checks, "collect", lambda *a: ([], []))
    monkeypatch.setattr(workspace_links, "collect", lambda *a: ([], []))
    monkeypatch.setattr(workspace_links, "attach", lambda *a: None)
    calls = []

    def collect(repo, sha):
        calls.append((repo, sha))
        return [
            dict(
                rule_id="electrical.example",
                domain="schematic",
                status="verified",
                severity="warning",
                summary="U90 pin 1: missing source",
                lifecycle="present_at_head",
            )
        ], []

    monkeypatch.setattr(e, "collect", collect)
    report = audit.Audit(
        id="audit",
        base_sha=None,
        repo_id="repo",
        head_sha="a" * 40,
        tool_versions={},
        config_hash="test",
    )
    audit._collect(report)
    assert calls == [("repo", "a" * 40)]
    assert report.findings[0].summary == "U90 pin 1: missing source"

    def fail(*a):
        raise ValueError("Not checked: bounded input failed")

    monkeypatch.setattr(e, "collect", fail)
    report.findings.clear()
    audit._collect(report)
    assert not report.findings
    assert report.coverage[-1].outcome == "unavailable"


def test_hierarchical_ports_and_local_label_scope():
    root = design([resistor("R1", "1k", (0, 0), (10, 0))], [("same", 10, 0)]).decode()
    sheet = """(sheet (at 0 0) (size 20 20) (uuid "child-instance")
        (property "Sheetname" "Child") (property "Sheetfile" "child.kicad_sch")
        (pin "port" input (at 0 0 0)))"""
    root = root[:-1] + sheet + ")"
    child = design([resistor("R2", "1k", (0, 0), (10, 0))], [("same", 10, 0)]).decode()
    child = child[:-1] + ' (hierarchical_label "port" (shape input) (at 0 0 0)))'
    g = build({"root.kicad_sch": root.encode(), "child.kicad_sch": child.encode()})
    r1 = next(p for p in g.parts if p.reference == "R1")
    r2 = next(p for p in g.parts if p.reference == "R2")
    assert r1.pins[0].net == r2.pins[0].net
    assert r1.pins[1].net != r2.pins[1].net
    repeated = root[:-1] + sheet.replace("child-instance", "other-instance") + ")"
    f, c = analyze(
        {"root.kicad_sch": repeated.encode(), "child.kicad_sch": child.encode()}
    )
    assert not f and any("repeated sheet instances" in d for _, _, d in c)


def test_input_voltage_is_not_output_and_optional_crystal_loads_are_not_defects():
    from extrude.electrical_reasoning import output_voltage

    assert output_voltage("Positive 1.5A 35V Linear Regulator, Fixed Output 12V") == 12
    assert output_voltage("250mA LDO, 1.2V output, SOT-89") == 1.2
    assert output_voltage("35V absolute maximum") is None
    crystal = (
        "Y90",
        "Device:Crystal",
        "32.768kHz",
        [("1", "1", "passive", 0, 0), ("2", "2", "passive", 10, 0)],
        {"Footprint": "Crystal:generic"},
    )
    caps = [
        (
            "C90",
            "Device:C",
            "DNF",
            [("1", "~", "passive", 0, 0), ("2", "~", "passive", 20, 0)],
            {},
        ),
        (
            "C91",
            "Device:C",
            "DNF",
            [("1", "~", "passive", 10, 0), ("2", "~", "passive", 20, 0)],
            {},
        ),
    ]
    f, c = analyze({"rtc.kicad_sch": design([crystal, *caps], [("GND", 20, 0)])})
    assert not f
    assert any("integrated load capacitance" in d for _, _, d in c)


@pytest.mark.parametrize("prefix", ["", "r"])
@pytest.mark.parametrize("pullup_value", ["10kR 1%", "5.1K(1%)"])
def test_i2c_pullups_with_tolerance_notation_are_recognized(prefix, pullup_value):
    mcu = (
        "U90",
        "Generic:MCU",
        "controller",
        [("1", "SDA", "bidirectional", 0, 0), ("2", "SCL", "bidirectional", 10, 0)],
        {},
    )
    parts = [
        mcu,
        ("U91", "Generic:Sensor", "sensor", mcu[3], {}),
        resistor(f"{prefix}R90", pullup_value, (0, 0), (20, 0)),
        resistor(f"{prefix}R91", pullup_value, (10, 0), (20, 0)),
    ]
    assert not summaries({"i2c.kicad_sch": design(parts, [("+3V3", 20, 0)])})


@pytest.mark.parametrize(
    "value,checkbox,paired_pcb",
    [
        ("32.768KHz(NC)", True, False),
        ("32.768KHz(NC)", True, True),
        ("32.768KHz(NC)", False, True),
    ],
)
def test_dnp_crystal_skips_clock_and_footprint_checks(value, checkbox, paired_pcb):
    path = "board.kicad_sch"
    crystal = (
        "Y1", "Device:Crystal", value,
        [("1", "1", "passive", 0, 0), ("2", "2", "passive", 10, 0)],
        {"Footprint": "Crystal:generic", "_dnp": checkbox},
    )
    files = {path: design([crystal])}
    if paired_pcb:
        files["board.kicad_pcb"] = b"(kicad_pcb (version 20240108))"
    findings, coverage = analyze(files)
    assert not any(row["rule_id"].startswith("electrical.clock") for row in findings)
    assert [row for row in coverage if row[0] == path and row[1].startswith("clock")] == [
        (path, "clock", "Not checked: Y1 is marked not fitted; internal-clock "
         "configuration assumed - crystal and load capacitors not judged.")
    ]


def test_fitted_crystal_with_incomplete_assembly_and_missing_load_caps():
    crystal = (
        "Y1", "Device:Crystal", "32.768KHz",
        [("1", "1", "passive", 0, 0), ("2", "2", "passive", 10, 0)], {},
    )
    findings, _ = analyze({"board.kicad_sch": design([crystal])})
    assert [row["rule_id"] for row in findings] == ["electrical.clock"]
    assert "crystal assembly is incomplete: BOM included=True, fitted=True, footprint=missing" in findings[0]["summary"]
    assert "missing/unvalued/DNP load capacitors: not both present" in findings[0]["summary"]


def test_crystal_footprint_must_exist_in_paired_pcb():
    crystal = (
        "Y90",
        "Device:Crystal",
        "8MHz",
        [("1", "1", "passive", 0, 0), ("2", "2", "passive", 10, 0)],
        {"Footprint": "Crystal:generic"},
    )
    files = {
        "board.kicad_sch": design([crystal]),
        "board.kicad_pcb": b"(kicad_pcb (version 20240108))",
    }
    assert any(
        "Y90: crystal is present in the schematic but its footprint is absent" in s
        for s in summaries(files)
    )


@pytest.mark.parametrize(
    "value,expected",
    [
        ("10u", 10e-6),
        ("10uf", 10e-6),
        ("2.2uF", 2.2e-6),
        ("10uF/25V(20%)", 10e-6),
        ("100n", 100e-9),
        ("0.1uf", 0.1e-6),
        ("18pF", 18e-12),
        ("1uF", 1e-6),
        ("1 μF", 1e-6),
        ("10mF", 10e-3),
        ("DNP", None),
        ("10m", None),
        ("100foo", None),
    ],
)
def test_capacitance_units(value, expected):
    assert capacitance(value) == expected


CERAMIC = "Capacitor_SMD:C_0805_2012Metric"
TANTALUM = "Capacitor_Tantalum_SMD:CP_Elec_3528"
ELECTROLYTIC = "Capacitor_SMD:CP_Elec_5x5.3"


def ldo_cap(ref, value="10uF", footprint=CERAMIC, *, dnp=False, return_y=10):
    return ref, f"Device:{ref}", value, [
        ("1", "~", "passive", 10, 0),
        ("2", "~", "passive", 10, return_y),
    ], {"Footprint": footprint, "_dnp": dnp}


def ldo_design(caps, *, ref="U1", value="AMS1117", symbol="Regulator_Linear:AMS1117",
               output_pins=(("2", "VO", "power_out", 10, 0),), extra_parts=()):
    regulator = ref, symbol, value, [
        ("1", "ADJ", "input", 20, 0),
        ("3", "VI", "power_in", 30, 0),
        *output_pins,
    ], {"Comment": "A property mentioning 1117"}
    findings, coverage = analyze({
        "ldo.kicad_sch": design([regulator, *caps, *extra_parts], [
            ("GND", 10, 10), ("+3V3", 10, 0),
        ]),
    })
    return [row for row in findings if row["rule_id"] == "electrical.ldo"], [
        detail for _, family, detail in coverage if family == "ldo"
    ]


def test_ldo_ceramic_bulk_message():
    findings, _ = ldo_design([ldo_cap("C11"), ldo_cap("C13", "2.2uF")])
    assert len(findings) == 1
    finding = findings[0]
    assert (finding["severity"], finding["status"]) == ("warning", "verified")
    assert finding["summary"] == (
        "U1 AMS1117 output +3V3: fitted bulk output capacitance is ceramic-only "
        "(C11 10uF, C13 2.2uF) — the 1117 family needs tantalum/electrolytic output "
        "capacitance with ESR in the 0.3–22 Ω window (AMS1117: 22 µF solid tantalum; "
        "LM1117: ≥10 µF tantalum, ESR 0.3–22 Ω). Ceramic MLCC ESR is a few mΩ, "
        "below the window, and the loop can oscillate. Fit a tantalum or aluminium "
        "electrolytic bulk capacitor on this rail, or add series resistance, or use "
        "an LDO designed for ceramics."
    )


@pytest.mark.parametrize("footprint,dnp", [(TANTALUM, False), (ELECTROLYTIC, False),
                                           (TANTALUM, True)])
def test_ldo_fitted_polarized_cap_prevents_warning(footprint, dnp):
    findings, _ = ldo_design([ldo_cap("C1", dnp=dnp), ldo_cap("C2", footprint=footprint)])
    assert not findings


@pytest.mark.parametrize("footprint", ["custom:Capacitor", ""])
def test_ldo_unknown_dielectric(footprint):
    findings, coverage = ldo_design([ldo_cap("C1"), ldo_cap("C2", footprint=footprint)])
    assert not findings
    assert (
        "Not checked: U1 AMS1117 output +3V3 has a bulk output capacitor of unknown "
        "dielectric (C2); ceramic-only cannot be established."
    ) in coverage


@pytest.mark.parametrize("cap", [ldo_cap("C1", dnp=True), ldo_cap("C1", "100n"),
                                 ldo_cap("C1", return_y=40)])
def test_ldo_no_fitted_bulk_output_cap(cap):
    findings, coverage = ldo_design([cap])
    assert not findings
    assert (
        "Not checked: U1 AMS1117 output +3V3 has no fitted bulk (≥1 µF) output "
        "capacitor in this schematic; output capacitance cannot be evaluated."
    ) in coverage


def test_ldo_deduplicates_passive_output_pins_and_accepts_unannotated_reference():
    findings, _ = ldo_design(
        [ldo_cap("C1")], ref="U?", value="NCP1117",
        symbol="Custom:Device",
        output_pins=(("2", "OUTPUT_1", "passive", 10, 0),
                     ("4", "OUTPUT_2", "passive", 10, 0)),
    )
    assert len(findings) == 1
    assert findings[0]["summary"].startswith("U? NCP1117 output +3V3:")


@pytest.mark.parametrize(
    "value,symbol,count",
    [
        ("Voltage Regulator", "Custom:ldl1117s30r", 0),
        ("tlv1117lv", "Custom:Device", 0),
        ("TLV1117", "Custom:Device", 1),
        ("LD1117", "Custom:Device", 1),
        ("LM1117-ADJ", "Custom:Device", 1),
        ("Other regulator", "Custom:Device", 0),
        ("Voltage Regulator", "Custom:NCP1117", 1),
    ],
)
def test_ldo_identifies_family_by_value_or_symbol(value, symbol, count):
    findings, _ = ldo_design([ldo_cap("C1")], value=value, symbol=symbol)
    assert len(findings) == count


def test_ldo_never_uses_pin_kind_to_identify_output():
    findings, coverage = ldo_design(
        [ldo_cap("C1")], output_pins=(("2", "SENSE", "power_out", 10, 0),),
    )
    assert not findings
    assert (
        "Not checked: U1 AMS1117 has no identifiable output pin (VO/VOUT/OUTPUT); "
        "LDO output capacitance cannot be evaluated."
    ) in coverage


def test_ldo_shared_rail_only_checks_regulator_on_output_side():
    downstream = "U2", "Custom:Downstream", "NCP1117", [
        ("1", "IN", "power_in", 10, 0),
        ("2", "OUT", "power_out", 40, 0),
    ], {}
    findings, _ = ldo_design([ldo_cap("C1")], extra_parts=[downstream])
    assert len(findings) == 1
    assert findings[0]["summary"].startswith("U1 AMS1117 output +3V3:")


@pytest.mark.parametrize(
    ("case", "floating", "missing"),
    [
        ("floating", ("SH1", "SH2"), False),
        ("grounded", (), False),
        ("rc", (), False),
        ("numbered name", ("SH1",), False),
        ("missing", (), True),
        ("dnp", (), False),
        ("dnp missing", (), False),
        ("omitted note", ("SH1", "SH2"), False),
        ("one cc pin", (), False),
        ("no-connect marker", ("SH1", "SH2"), False),
        ("split", ("SH2",), False),
        ("legacy USB", ("SH1", "SH2"), False),
    ],
)
def test_usb_shield_topology(case, floating, missing):
    symbol = "Connector:USB_B_Micro" if case == "legacy USB" else "Vendor:UJ32-C"
    pins = [("A5", "CC1", "passive", 0, 0), ("B12", "GND__3", "passive", 50, 0)]
    if case == "legacy USB":
        pins += [("A6", "D+", "passive", 10, 0), ("A7", "D-", "passive", 15, 0)]
    elif case != "one cc pin":
        pins.append(("B5", "CC2", "passive", 10, 0))
    if case == "numbered name":
        pins.append(("SH1", "SH1", "passive", 20, 0))
    elif case not in {"missing", "dnp missing"}:
        pins += [
            ("SH1", "SHIELD", "passive", 20, 0),
            ("SH2", "SHIELD__1", "passive", 30, 0),
        ]

    parts = [("J3", symbol, "Receptacle", pins, {"_dnp": case.startswith("dnp")})]
    labels = []
    wires = []
    if case in {"grounded", "split"}:
        ground = ("#PWR01", "power:GND", "GND", [("1", "GND", "power_in", 20, 0)], {})
        parts.append(ground)
        if case == "grounded":
            wires.append((20, 0, 30, 0))
    elif case == "rc":
        parts += [
            resistor("R3", "1M", (20, 0), (60, 0)),
            ("C4", "Device:C", "100n", [("1", "~", "passive", 20, 0),
                                       ("2", "~", "passive", 60, 0)], {}),
        ]
        labels.append(("GND", 60, 0))
        wires.append((20, 0, 30, 0))

    schematic = design(parts, labels=labels, wires=wires)
    if case == "omitted note":
        schematic = schematic[:-1] + b' (text "J3 Omitted, insufficient space" (at 0 1 0)))'
    if case == "no-connect marker":
        schematic = schematic[:-1] + b' (no_connect (at 20 0) (uuid "nc")))'
    findings, coverage = analyze({"shield.kicad_sch": schematic})
    shields = [f for f in findings if f["rule_id"] == "electrical.usb_shield"]
    assert len(shields) == bool(floating)
    if floating:
        connector = "USB" if case == "legacy USB" else "USB-C"
        assert shields[0]["summary"] == (
            f"J3: {connector} shield pins {', '.join(floating)} are unconnected — "
            "the connector shell has no ground path. Provide an intentional "
            "chassis/ground termination (direct GND, or an RC termination)."
        )
        assert (shields[0]["severity"], shields[0]["status"]) == ("warning", "verified")
    missing_shield = (
        "Not checked: J3 USB-C connector has no shield pin in its symbol; "
        "shield termination cannot be evaluated from the schematic."
    )
    assert (missing_shield in [detail for _, _, detail in coverage]) == missing
    if case == "legacy USB":
        assert any(
            f["rule_id"] == "electrical.protection" and "ESD" in f["summary"]
            for f in findings
        )


@pytest.mark.parametrize(
    "value, cap_values, crystal_dnp, cap_dnp, expected",
    [
        ("ABM7-12.000MHZ-D2Y-T", ("18pF", "18pF"), False, False, "12"),
        ("ABM7-12.000MHZ-D2Y-T", ("30pF", "30pF"), False, False, ""),
        ("ABM7-12.000MHZ-D2Y-T", ("27pF", "27pF"), False, False, ""),
        ("ABM7-12.000MHZ-D2Y-T", ("22pF", "22pF"), False, False, "14"),
        ("ABM7-12.000MHZ-D2Y-T", ("18pF", "27pF"), False, False, "13.8"),
        ("ABM7-12.000MHZ-D-2-Y-T", ("18pF", "18pF"), False, False, "12"),
        ("MAIN_XTAL", ("18pF", "18pF"), False, False, "unknown"),
        ("12 MHz", ("18pF", "18pF"), False, False, "unknown"),
        ("12MHz 18pF", ("18pF", "18pF"), False, False, "unknown"),
        ("ABM7-12.000MHZ-D2Y-T", ("18pF", "18pF"), True, False, "dnp"),
        ("ABM7-12.000MHZ-D2Y-T", ("18pF",), False, False, "optional"),
        ("ABM7-12.000MHZ-D2Y-T", ("18pF", "18pF"), False, True, "optional"),
        ("ABM7-12.000MHZ-D2Y-T", ("18pF", "18pF", "18pF"), False, False, "count"),
        ("ABM7-12.000MHZ-D2Y-T", ("18pF", "50V"), False, False, "unparseable"),
    ],
)
def test_crystal_load(value, cap_values, crystal_dnp, cap_dnp, expected):
    ref = "Y?" if value == "12MHz 18pF" else "X1"
    crystal = (
        ref,
        "Device:Crystal",
        value,
        [("1", "~", "passive", 0, 0), ("2", "~", "passive", 10, 0)],
        {"Footprint": "Crystal:generic", "_dnp": crystal_dnp},
    )
    caps = [
        (
            f"C{8 + i}",
            f"Device:C{i}",
            cap_value,
            [("1", "~", "passive", 10 * (i % 2), 0), ("2", "~", "passive", 20, 0)],
            {"_dnp": cap_dnp and i == 1},
        )
        for i, cap_value in enumerate(cap_values)
    ]
    findings, coverage = analyze(
        {"rtc.kicad_sch": design([crystal, *reversed(caps)], [("GND", 20, 0)])}
    )
    clock_coverage = [
        (check, detail)
        for path, check, detail in coverage
        if path == "rtc.kicad_sch" and check in {"clock", "clock_load"}
    ]
    if expected in {"12", "14", "13.8"}:
        assert [row["rule_id"] for row in findings] == ["electrical.clock_load"]
        assert f"effective load of ~{expected} pF" in findings[0]["summary"]
        assert findings[0]["severity"] == "warning"
        assert not clock_coverage
        if value == "ABM7-12.000MHZ-D2Y-T" and expected == "12":
            assert findings[0]["summary"] == (
                "X1 ABM7-12.000MHZ-D2Y-T: fitted load capacitors C8 18pF + C9 18pF "
                "give an effective load of ~12 pF (series 9 pF + 3 pF stray) against "
                "the crystal's specified 18 pF load capacitance — the crystal is underloaded "
                "and will run off-frequency, with reduced start-up margin. Fit ~30 pF "
                "load capacitors (2 × (CL − stray)) or a crystal specified for the fitted capacitance."
            )
    elif expected == "dnp":
        assert not findings
        assert clock_coverage == [
            ("clock", f"Not checked: {ref} is marked not fitted; internal-clock "
             "configuration assumed - crystal and load capacitors not judged.")
        ]
    else:
        assert not findings
        if expected == "unknown":
            assert clock_coverage == [
                (
                    "clock_load",
                    f"Not checked: {ref} crystal load capacitance cannot be evaluated — "
                    f"load capacitance (CL) is not known for {value}; add the part "
                    "to the crystal load-capacitance table with a datasheet reference.",
                )
            ]
        elif expected == "optional":
            assert len(clock_coverage) == 1
            assert clock_coverage[0][0] == "clock"
            assert "optional/unvalued external load capacitors" in clock_coverage[0][1]
        elif expected == "count":
            assert clock_coverage == [
                ("clock_load", "Not checked: X1 has 3 load capacitors on its nets; "
                 "the two-capacitor load calculation does not apply.")
            ]
        elif expected == "unparseable":
            assert len(clock_coverage) == 1
            assert clock_coverage[0][0] == "clock_load"
            assert "from the fitted capacitor values" in clock_coverage[0][1]
        else:
            assert not clock_coverage


@pytest.mark.parametrize(
    "case,pads,expected_count",
    [
        ("floating", '(pad "" thru_hole oval)' * 4, 4),
        ("grounded", '(pad "" thru_hole oval (net "GND"))' * 4, 0),
        ("mixed", '(pad "" thru_hole oval (net "GND")) (pad "" thru_hole oval)' * 2, 2),
        ("mounting", '(pad "" np_thru_hole circle)' * 2, 0),
        ("smd", '(pad "" smd rect)' * 11, 0),
        ("numbered", '(pad "0" thru_hole oval)', 0),
        ("dnp", '(pad "" thru_hole oval)', 0),
        ("missing footprint", "", 0),
        ("missing board", "", 0),
        ("pseudo-net", '(pad "" thru_hole oval (net "unconnected-(J1-SH)"))', 1),
        ("symbol gate", '(pad "" thru_hole oval)', 1),
        ("two connectors", '(pad "" thru_hole oval)', 1),
        ("non-usb", '(pad "" thru_hole oval)', 0),
    ],
)
def test_usb_shield_pcb(case, pads, expected_count):
    symbol = "Connector:USB_Test" if case == "symbol gate" else "Connector:Test"
    names = {
        "symbol gate": ("D+", "D-"),
        "non-usb": ("IN", "OUT"),
    }.get(case, ("CC1", "CC2"))
    pins = [(str(i), name, "passive", i * 10, 0) for i, name in enumerate(names, 1)]
    parts = [("J1", symbol, "connector", pins, {"_dnp": case == "dnp"})]

    def footprint(ref, rows):
        return f'(footprint "Test:A" (at 1 2) (layer "F.Cu") (property "Reference" "{ref}") {rows})'

    footprints = "" if case == "missing footprint" else footprint("J1", pads)
    if case == "two connectors":
        parts.append(("J2", "Connector:Second", "connector",
                      [(n, name, kind, x, 20) for n, name, kind, x, _ in pins], {}))
        footprints += footprint("J2", '(pad "" thru_hole oval (net "GND"))')

    files = {"test.kicad_sch": design(parts)}
    if case != "missing board":
        files["test.kicad_pcb"] = f"(kicad_pcb (version 20251028) {footprints})".encode()
    findings, coverage = analyze(files)
    rows = [row for row in findings if row["rule_id"] == "electrical.usb_shield_pcb"]
    if expected_count:
        row, = rows
        connector = "USB" if case == "symbol gate" else "USB-C"
        tabs = "tab has" if expected_count == 1 else "tabs have"
        assert row["summary"] == (
            f"J1: {connector} connector shell has no ground path on the PCB — "
            f"{expected_count} thru-hole shield {tabs} no net. Provide an intentional "
            "chassis/ground termination (direct GND, or an RC termination)."
        )
        assert (row["severity"], row["status"]) == ("warning", "verified")
    else:
        assert rows == []
    shield_coverage = [row for row in coverage if row[1] == "usb_shield_pcb"]
    if case == "missing footprint":
        assert shield_coverage == [(
            "test.kicad_pcb", "usb_shield_pcb",
            "Not checked: J1 USB connector has no paired PCB footprint; "
            "shield-tab termination cannot be evaluated from the board.",
        )]
    else:
        assert shield_coverage == []


def test_assembly_scope_guard_is_per_root():
    from test_trust_blockers import board, device

    findings, coverage = analyze({
        "split.kicad_sch": design([device(ref) for ref in ("U1", "U2", "U3", "U4")]),
        "split.kicad_pcb": board(["U1", "U9"]),
        "other.kicad_sch": design([device("U3")]),
        "other.kicad_pcb": board(["U3"]),
    })

    assert not [f for f in findings if f["rule_id"] == "electrical.assembly"]
    assert [row for row in coverage if row[0].endswith(".kicad_pcb") and row[1] == "assembly"] == [
        ("other.kicad_pcb", "assembly", "Compared paired schematic and PCB component inventories."),
        ("split.kicad_pcb", "assembly",
         "Not checked: split.kicad_sch schematic covers more hardware than the paired board "
         "(1 of 4 fitted references present on split.kicad_pcb); "
         "split/multi-board design — assembly comparison skipped."),
    ]


@pytest.mark.parametrize(
    "schematic_refs,pcb_refs,expected_findings",
    [
        pytest.param(["U1", "U2", "U3"], ["U1", "U2"], ["U3"], id="missing-footprint"),
        pytest.param(["U1", "U2"], ["U1"], ["U2"], id="exactly-half"),
        pytest.param(["U1", "U2"], [], [], id="empty-board"),
        pytest.param(["U1", "U1_r1", "U1_r2"], ["U1"], [], id="repeated-sheet-refs"),
    ],
)
def test_assembly_scope_guard_for_single_root(schematic_refs, pcb_refs, expected_findings):
    from test_trust_blockers import board, device

    schematic_path = "main.kicad_sch"
    board_path = "main.kicad_pcb"
    findings, coverage = analyze({
        schematic_path: design([device(ref) for ref in schematic_refs]),
        board_path: board(pcb_refs),
    })

    assembly = [f["summary"] for f in findings if f["rule_id"] == "electrical.assembly"]
    assert [summary.split(":")[0] for summary in assembly] == expected_findings
    assert all("has no footprint on the paired board" in summary for summary in assembly)

    if expected_findings:
        detail = "Compared paired schematic and PCB component inventories."
    else:
        detail = (
            f"Not checked: {schematic_path} schematic covers more hardware than the paired board "
            f"({len(pcb_refs)} of {len(schematic_refs)} fitted references present on {board_path}); "
            "split/multi-board design — assembly comparison skipped."
        )
    assert [row for row in coverage if row[1] == "assembly"] == [(board_path, "assembly", detail)]


@pytest.mark.parametrize(
    "fitted, dnp, present, missing",
    [
        pytest.param(["U1"], ["U2"], ["U1"], [], id="dnp-without-footprint"),
        pytest.param(["U1", "U2", "U3"], ["U4", "U5", "U6", "U7"],
                     ["U1", "U2"], ["U3"], id="dnp-heavy"),
        pytest.param([], ["U1", "U2", "U3"], ["U1"], [], id="all-dnp"),
        pytest.param(
            [f"J{i}" for i in range(1, 12)]
            + ["SW1", "SW3", "SW6", "R36", "R37", "R38", "C32", "C33", "C34", "U13", "UE1"],
            ["U99"], [f"J{i}" for i in range(1, 12)] + ["REF**"],
            ["SW1", "SW3", "SW6", "R36", "R37", "R38", "C32", "C33", "C34", "U13", "UE1"],
            id="astra-fitted-boundary",
        ),
    ],
)
def test_assembly_scope_guard_uses_fitted_parts(fitted, dnp, present, missing):
    from test_trust_blockers import board, device

    parts = [device(ref) for ref in fitted]
    parts.extend((*device(ref)[:-1], {"_dnp": True}) for ref in dnp)
    findings, coverage = analyze({
        "main.kicad_sch": design(parts),
        "main.kicad_pcb": board(present),
    })

    assembly = [f["summary"] for f in findings if f["rule_id"] == "electrical.assembly"]
    assert [summary.split(":")[0] for summary in assembly] == missing
    assert all("has no footprint on the paired board" in summary for summary in assembly)
    assembly_coverage = [detail for _, family, detail in coverage if family == "assembly"]
    if "REF**" in present:
        assert assembly_coverage.pop(0) == (
            "Skipped 1 placeholder footprint(s) (REF**): un-annotated, no schematic symbol expected."
        )
    assert assembly_coverage == ["Compared paired schematic and PCB component inventories."]


@pytest.mark.parametrize(
    "value,expected",
    [
        ("10 uH", 10e-6),
        ("10uH", 10e-6),
        ("1uH", 1e-6),
        ("100nH", 100e-9),
        ("10 µH", 10e-6),
        ("10uH(±5%)", 10e-6),
        ("10K", None),
        ("10 uF", None),
    ],
)
def test_inductance_units(value, expected):
    assert inductance(value) == expected


@pytest.mark.parametrize(
    "pll_rail,core_rail,inductor,dnp,has_output,expected",
    [
        ("CORE", "CORE", "stub", False, True, "stub"),
        ("FILTERED", "CORE", "series", False, True, "separate"),
        ("CORE", "CORE", None, False, True, "tie"),
        ("CORE", "CORE", "series", False, True, "tie"),
        ("CORE", "CORE", "camera-load", False, True, "tie"),
        ("CORE", "OTHER", None, False, True, "output-only-tie"),
        ("OTHER", "OTHER", None, False, True, "core-only-tie"),
        ("CORE", None, None, False, True, "output-only-tie"),
        (None, "CORE", None, False, True, None),
        ("CORE", "CORE", "stub", True, True, None),
        ("CORE", "CORE", "stub", False, False, None),
    ],
    ids=[
        "misplaced-inductor", "separate-nets", "no-inductor",
        "inductor-leads-to-active-part", "inductor-leads-to-camera",
        "pll-tied-to-output-only",
        "pll-tied-to-core-only", "part-without-core-pin", "part-without-pll",
        "unfitted", "unrelated-inductor",
    ],
)
def test_vddpll_filter(pll_rail, core_rail, inductor, dnp, has_output, expected):
    pin_specs = [
        ("8", "vddout", "power_out", 0, "CORE" if has_output else None),
        ("12", "VDDCORE", "power_in", 10, core_rail),
        ("64", "VDDPLL", "power_in", 20, pll_rail),
    ]
    pins = [(num, name, kind, x, 0) for num, name, kind, x, rail in pin_specs if rail]
    labels = [(rail, x, 0) for _, _, _, x, rail in pin_specs if rail]
    parts = [("U1", "MCU:Fixture", "Fixture", pins, {"_dnp": dnp})]
    if inductor:
        far_rail = "FILTERED" if inductor == "series" else "DECOUPLING"
        parts.append(resistor("L9", "10 uH", (30, 0), (40, 0)))
        labels.extend([("CORE", 30, 0), (far_rail, 40, 0)])
        if inductor == "stub":
            parts.append(resistor("C7", "100 nF", (40, 0), (50, 0)))
            labels.append(("GND", 50, 0))
        elif pll_rail != far_rail:
            ref = "CAM2" if inductor == "camera-load" else "U2"
            parts.append((ref, "Power:Load", "Load", [
                ("1", "SUPPLY", "power_in", 40, 0),
            ], {}))

    path = "fixture.kicad_sch"
    findings, coverage = analyze({path: design(parts, labels)})
    regulator_coverage = [row for row in coverage if row[1] == "regulator"]
    if expected == "separate":
        assert findings == []
        assert regulator_coverage == [(
            path, "regulator",
            "Not checked: U1 VDDPLL is on a separate net from VDDOUT/VDDCORE; "
            "the filter element's values are not judged.",
        )]
        return
    assert not regulator_coverage
    if expected is None:
        assert findings == []
        return

    (finding,) = findings
    assert finding["rule_id"] == "electrical.regulator"
    assert finding["severity"] == "warning"
    summary = finding["summary"]
    assert f"pin 64 VDDPLL is tied directly to the core rail {pll_rail}" in summary
    assert "with no series filter element" in summary
    assert "AT03463" in summary
    assert ("VDDOUT pin 8" in summary) == (expected != "core-only-tie")
    assert ("VDDCORE pin 12" in summary) == (expected != "output-only-tie")
    if expected == "stub":
        assert "L9 (10 µH) is not in series" in summary
        assert "capacitor-only net DECOUPLING (C7)" in summary
    else:
        assert "L9" not in summary


@pytest.mark.parametrize(
    "case,expected",
    [
        ("oversized", "pads 3, 4, 5, 6 have no net"),
        ("paralleled", None),
        ("one-unused", None),
        ("three-pads", None),
        ("resistor-array", None),
        ("dnp", None),
        ("undersized", "Pins 6 Signal"),
        ("duplicate", None),
        ("shield", None),
        ("no-connect", None),
        ("zero-pads", None),
        ("multi-unit", None),
        ("missing-footprint", None),
        ("unnumbered", None),
    ],
)
def test_footprint_pin_count(case, expected):
    passive_cases = {
        "oversized", "paralleled", "one-unused", "three-pads", "resistor-array",
        "dnp", "missing-footprint", "unnumbered",
    }
    reference = "R1" if case in passive_cases else "U1"
    pin_specs = [(str(number), "Signal", "passive") for number in range(1, 7)]
    if case in passive_cases - {"resistor-array"}:
        pin_specs = pin_specs[:2]
    if case == "duplicate":
        pin_specs[-1] = pin_specs[0]
    if case == "shield":
        pin_specs[-1] = ("SH1", "SHIELD__1", "passive")
    if case == "no-connect":
        pin_specs[-1] = ("6", "DNC", "no_connect")

    pins = [(*spec, 10 * index, 0) for index, spec in enumerate(pin_specs, 1)]
    value = "10k" if case in passive_cases else "Test device"
    properties = {"_dnp": case == "dnp"}
    parts = [(reference, "Test:Part", value, pins, properties)]
    if case == "multi-unit":
        parts = [
            (reference, "Test:UnitA", value, pins[:3], properties),
            (reference, "Test:UnitB", value, pins[3:], properties),
        ]
    schematic = design(parts, labels=[(f"NET{index}", x, y)
                                     for index, (_, _, _, x, y) in enumerate(pins, 1)])
    numbered = {
        "one-unused": 4, "three-pads": 3, "zero-pads": 0,
        "multi-unit": 6, "unnumbered": 2,
    }.get(case, 6 if case in passive_cases else 5)
    wired = {"paralleled": 6, "one-unused": 3, "three-pads": 1}.get(case, 2)
    pads = []
    for number in range(1, numbered + 1):
        net = f' (net "NET{number}")' if number <= wired else ""
        pads.append(f'(pad "{number}" smd rect (at {number} 0) (size 1 1) (layers "F.Cu"){net})')
    if case in {"zero-pads", "unnumbered"}:
        pads.extend(['(pad "" np_thru_hole circle)'] * 4)
    footprint = (
        f'(footprint "Test:Package" (at 1 2) (layer "F.Cu") '
        f'(property "Reference" "{reference}") {" ".join(pads)})'
    )
    if case == "missing-footprint":
        footprint = ""
    board = f"(kicad_pcb (version 20251028) {footprint})".encode()
    findings, _ = analyze({"test.kicad_sch": schematic, "test.kicad_pcb": board})
    rows = [f for f in findings if f["rule_id"] == "electrical.footprint"]
    if expected is None:
        assert rows == []
    else:
        row, = rows
        assert expected in row["summary"]
        assert row["severity"] == "warning"
        assert "Test:Package" in row["summary"]


@pytest.mark.parametrize(
    "arm, scenario, expected",
    [
        ("RESET", "correct", 0), ("RESET", "wrong", 1),
        ("RESET", "unconnected", 1), ("RESET", "ambiguous", 0),
        ("NET", "correct", 0), ("NET", "wrong", 1),
        ("NET", "unconnected", 1), ("NET", "ambiguous", 0),
        ("WS", "wrong", 1), ("RESET", "dnp", 0),
        ("UART", "correct", 0), ("UART", "straight", 1),
        ("UART", "header", 0), ("UART", "unknown", 0),
    ],
)
def test_firmware_pin_crosscheck(arm, scenario, expected):
    uart = arm == "UART"
    mcu = [("1", "PA21", "input", 10, 10), ("2", "PA22", "output", 10, 20)] if uart else [
        ("1", "PB0/AD4", "output", 10, 10)
    ]
    peer_name = {"RESET": "EN", "NET": "IO22", "WS": "GPIO22"}.get(arm)
    peer = [("1", "RXD0", "input", 20, 10), ("2", "TXD0", "output", 20, 20)] if uart else [
        ("1", peer_name, "input", 20, 10)
    ]
    parts = [
        ("U1", "MCU", "ATSAM4S-example", mcu, {"_dnp": scenario == "dnp"}),
        ("U2", "Peer", "Radio", peer, {}),
    ]
    if scenario == "ambiguous":
        parts.append(("U3", "Other", "Alternate", [("1", peer_name, "input", 30, 10)], {}))

    def footprint(ref, nets):
        pads = " ".join(f'(pad "{i}" smd rect (at 0 0) (size 1 1) (layers "F.Cu") (net "{net}"))'
                        for i, net in enumerate(nets, 1))
        return f'(footprint "Connector:Test" (layer "F.Cu") (at 0 0) (property "Reference" "{ref}") {pads})'

    if uart:
        nets = {"U1": ["A", "B"], "U2": ["B", "A"] if scenario == "correct" else ["A", "B"]}
        peripheral = "USART1" if scenario == "unknown" else "USART0"
        source = f"/* Configures {peripheral} for ESP32 */\nvoid init(void) {{ usart_init_rs232(x); }}"
        if scenario == "header":
            nets = {"U1": ["A", "B"], "U2": ["C", "D"], "J1": ["A", "B", "C", "D"]}
            source = "/* ESP32 USART0 */"
    else:
        nets = {"U1": ["A"], "U2": ["A" if scenario == "correct" else "B"], "J1": ["B"]}
        if scenario == "wrong":
            nets["J1"].append("A")
        if scenario == "ambiguous":
            nets["U3"] = ["C"]
        source = f"/* ESP32 {arm} (GPIO22)\n * SAM4S: PB0 */\n#define RADIO_{arm}_PIN PIO_PB0"
    pcb = " ".join(footprint(ref, values) for ref, values in nets.items())
    findings, coverage = analyze({
        "test.kicad_sch": design(parts),
        "test.kicad_pcb": f"(kicad_pcb (version 20251028) {pcb})".encode(),
        "firmware.c": source.encode(),
    })
    actual = [finding for finding in findings if finding["rule_id"] == "electrical.firmware"]
    assert len(actual) == expected
    rows = [detail for _, family, detail in coverage if family == "firmware"]
    assert len(rows) == 1
    if scenario in {"ambiguous", "header", "unknown"}:
        assert any(word in rows[0] for word in ("ambiguous", "gate", "unsupported"))
    if expected:
        assert "firmware.c" in actual[0]["summary"]


def _dedupe_example(*sources, **changes):
    finding = dict(
        rule_id="project.example", summary="Example finding", severity="warning",
        status="verified", domain="project", lifecycle="present_at_head",
        before={"value": 1}, after={"value": 2}, related=[],
        sources=list(sources),
    )
    finding.update(changes)
    return finding


def test_dedupe_identical_findings_preserves_all_evidence_and_order():
    first = _dedupe_example(("board.kicad_sch", "pin 2"), ("board.kicad_sch", "pin 1"))
    second = _dedupe_example(("board.kicad_sch", "pin 3"), summary="Second finding")
    duplicate = json.loads(json.dumps(first))
    duplicate["sources"] = [tuple(source) for source in duplicate["sources"]]
    result = _dedupe_findings([first, second, duplicate])
    assert json.dumps(result) == json.dumps([first, second])


def test_dedupe_revisions_unions_evidence_in_first_seen_order():
    paths = ["board-v3.kicad_sch", "board-v1.kicad_sch", "board-v2.kicad_sch"]
    sources = [(path, "pin 1") for path in paths]
    first, second, third = [_dedupe_example(source) for source in sources]
    result = _dedupe_findings([first, second, first, third])
    assert result == [{**first, "sources": sources}]
    assert first["sources"] == sources[:1]


@pytest.mark.parametrize(
    "changes",
    [
        {"rule_id": "project.other"},
        {"summary": "Different finding"},
        {"severity": "info"},
        {"status": "suggestion"},
        {"domain": "schematic"},
        {"lifecycle": "new"},
        {"before": {"value": 0}},
        {"after": {"value": 3}},
        {"related": [{"path": "notes.txt"}]},
        {"sources": [("pcb/left/board.kicad_sch", "pin 2")]},
        {"sources": [("pcb/left/board.kicad_sch", "pin 1")] * 2},
        {"sources": [("pcb/right/board.kicad_sch", "pin 1")]},
        {"sources": [("pcb/right/board-v2.kicad_sch", "pin 1")]},
    ],
)
def test_dedupe_keeps_distinct_findings(changes):
    first = _dedupe_example(("pcb/left/board.kicad_sch", "pin 1"))
    second = {**first, **changes}
    assert _dedupe_findings([first, second]) == [first, second]


@pytest.mark.parametrize("locator", ["", None])
def test_dedupe_skips_findings_with_any_missing_locator(locator):
    finding = _dedupe_example(("board.kicad_sch", "pin 1"), ("board.kicad_sch", locator))
    assert _dedupe_findings([finding, finding]) == [finding, finding]


@pytest.mark.parametrize(
    "path,expected",
    [
        *[
            (
                f"HARDWARE/ESP32-PoE-hardware-revision-{revision}/ESP32-PoE_Rev_{revision}.kicad_sch",
                "HARDWARE/ESP32-PoE-hardware/ESP32-PoE.kicad_sch",
            )
            for revision in ("M", "M1", "M2")
        ],
        ("foo-revision-M.kicad_sch", "foo.kicad_sch"),
        ("foo-rev2.kicad_sch", "foo.kicad_sch"),
        ("foo_revB.kicad_sch", "foo.kicad_sch"),
        ("foo_rev2.kicad_sch", "foo.kicad_sch"),
        ("foo_RevA.kicad_sch", "foo.kicad_sch"),
        ("foo_revision-M.kicad_sch", "foo.kicad_sch"),
        ("foo-v3.kicad_sch", "foo.kicad_sch"),
        *[(path, path) for path in (
            "pcb/left/keyboard_pcb.kicad_sch",
            "pcb/right/keyboard_pcb.kicad_sch",
            "pcbs/common/left.kicad_sch",
            "pcbs/common/right.kicad_sch",
            "corne-cherry.kicad_sch",
            "foo-RevA.kicad_sch",
            "foo-Revision-M.kicad_sch",
            "v1.2/board.kicad_sch",
            "./../board.kicad_sch",
        )],
    ],
)
def test_revision_base(path, expected):
    assert _revision_base(path) == expected


@pytest.mark.parametrize(
    "roots,source_paths",
    [
        (["board_Rev_A.kicad_sch", "board_Rev_B.kicad_sch"], [["board_Rev_A.kicad_sch", "board_Rev_B.kicad_sch"]]),
        (["left/board.kicad_sch", "right/board.kicad_sch"], [["left/board.kicad_sch"], ["right/board.kicad_sch"]]),
        (
            [f"board-revision-{rev}/board_Rev_{rev}.kicad_sch" for rev in ("A", "B", "C")],
            [[f"board-revision-{rev}/board_Rev_{rev}.kicad_sch" for rev in ("A", "B", "C")]],
        ),
    ],
    ids=["two-revisions", "two-boards", "three-revisions"],
)
def test_analyze_dedupes_only_matching_roots(roots, source_paths):
    part = (
        "C1", "Device:C", "47uF/6.3V",
        [("1", "~", "passive", 0, 0), ("2", "~", "passive", 10, 0)], {},
    )
    schematic = design([part], [("5V", 0, 0), ("GND", 10, 0)])
    findings, _ = analyze(dict.fromkeys(reversed(roots), schematic))
    assert [row["rule_id"] for row in findings] == ["electrical.capacitor"] * len(source_paths)
    assert [[path for path, _ in row["sources"]] for row in findings] == source_paths


@pytest.mark.parametrize(
    "extra,expected_omissions,expected_notes",
    [
        ({"fab/hand-solder.csv": b"Designator\nR2\n"}, 0,
         ["assembly exclusions consulted: fab/hand-solder.csv (1 refs, 1 suppressed)"]),
        ({"fab/dnp.csv": b"Ref\nR2\n"}, 0,
         ["assembly exclusions consulted: fab/dnp.csv (1 refs, 1 suppressed)"]),
        ({}, 1, []),
        ({"other/hand-solder.csv": b"Ref\nR2\n"}, 1, []),
        ({"fab/designators.csv": b"Ref\nR2\n"}, 1, []),
        ({"fab/positions.csv": b"Ref\nR2\n"}, 1, []),
        ({"fab/cpl-jlc.csv": b"Ref\nR2\n"}, 1, []),
        ({"fab/dnp.csv": b'Ref\n"R2\n'}, 1,
         ["exclusion list fab/dnp.csv unreadable or has no reference column — consulted for nothing"]),
        ({"fab/dnp.csv": b"Part\nR2\n"}, 1,
         ["exclusion list fab/dnp.csv unreadable or has no reference column — consulted for nothing"]),
        ({"fab/dnp.csv": b"Ref\nR2\nR99\n"}, 1,
         ["exclusion list fab/dnp.csv scope ambiguous"]),
        ({"fab/hand_solder-v2.tsv": b"Value\tReferences\n10k\tR2\n"}, 0,
         ["assembly exclusions consulted: fab/hand_solder-v2.tsv (1 refs, 1 suppressed)"]),
        ({"fab/Hand-Solder.CSV": b"Ref\nR2\n"}, 0,
         ["assembly exclusions consulted: fab/Hand-Solder.CSV (1 refs, 1 suppressed)"]),
        ({"fab/hand-solder.csv": b"Ref\nR2\n", "fab/dnp.csv": b"Ref\nR2\n"}, 0,
         ["assembly exclusions consulted: fab/dnp.csv (1 refs, 1 suppressed), "
          "fab/hand-solder.csv (1 refs, 0 suppressed)"]),
    ],
)
def test_assembly_bom_exclusions(extra, expected_omissions, expected_notes):
    files = {
        "board.kicad_sch": design([
            resistor("R1", "10k", (0, 0), (1, 0)),
            resistor("R2", "10k", (2, 0), (3, 0)),
        ]),
        "fab/bom.csv": b"Designator\nR1\n",
        **extra,
    }
    findings, coverage = analyze(files)
    assert [f["summary"] for f in findings if f["rule_id"] == "electrical.assembly"] == [
        "R2: is omitted from fab/bom.csv reference column Designator. "
        "Add its fitted part or explicitly mark the assembly exclusion."
    ] * expected_omissions
    assert [detail for path, family, detail in coverage
            if path == "fab/bom.csv" and family == "assembly"] == expected_notes


def test_collect_reads_only_matching_exclusions_beside_a_bom(monkeypatch):
    from extrude import electrical_reasoning as e, github_history

    files = {
        "board.kicad_sch": design([
            resistor("R1", "10k", (0, 0), (1, 0)),
            resistor("R2", "10k", (2, 0), (3, 0)),
        ]),
        "fab/bom.csv": b"Ref\nR1\n",
        "fab/dnp.csv": b"Ref\nR2\n",
        "fab/hand-solder.csv": None,
        "fab/designators.csv": b"Ref\nR2\n",
        "fab/positions.csv": b"Ref\nR2\n",
        "fab/cpl-jlc.csv": b"Ref\nR2\n",
        "other/dnp.csv": b"Ref\nR2\n",
    }
    reads = []
    monkeypatch.setattr(github_history, "inventory", lambda *args, **kwargs: {
        "files": [{"path": path, "type": "blob"} for path in files],
        "next_offset": None,
    })

    def blob(repo, sha, path, **kwargs):
        reads.append(path)
        return files[path]

    monkeypatch.setattr(github_history, "regular_blob", blob)
    findings, coverage = e.collect("owner/repo", "a" * 40)
    assert reads == ["board.kicad_sch", "fab/bom.csv", "fab/dnp.csv", "fab/hand-solder.csv"]
    assert not findings
    assert [entry["detail"] for entry in coverage
            if entry["path"] == "fab/bom.csv" and entry["check"] == "Electrical assembly"] == [
        "exclusion list fab/hand-solder.csv unreadable or has no reference column — consulted for nothing",
        "assembly exclusions consulted: fab/dnp.csv (1 refs, 1 suppressed)",
    ]
    assert [entry["outcome"] for entry in coverage
            if entry["path"] == "fab/bom.csv" and entry["check"] == "bom.lifecycle"] == ["unavailable"]


@pytest.mark.parametrize(("include", "declares", "fires"), [
    (True, True, False), (True, False, True), (False, True, True),
])
def test_compile_check_only_uses_declarations_from_quoted_def(include, declares, fires):
    source = b'#define CHIP_REG_PIN 1\nint main(void) { return CHIP_REG_CTRL + REVID; }'
    if include:
        source = b'#include "regs.def"\n' + source
    body = b"const uint8_t n = r;" if declares else b"int get_##n(void) { return r; }"
    files = {
        "fw/main.c": source,
        "fw/regs.def": b"#define __MREG__(n,r,o,l) " + body
        + b"\n__MREG__(CHIP_REG_CTRL, 1, 0, 1)\n",
    }
    findings, coverage = analyze(files)
    actual = [f for f in findings if f["rule_id"] == "electrical.firmware"]
    assert len(actual) == int(fires)
    assert all("CHIP_REG_CTRL" in f["summary"] for f in actual)
    assert len([r for r in coverage if r[1] == "firmware"]) == 1


def test_compile_check_uses_only_transitive_project_sources_for_missing_namespace():
    files = {
        "fw/camera.h": b'#include "helpers/ab123.h"\n',
        "fw/main.c": b'#include "helpers/ab123.h"\nint a = AB_DIRECT;\n',
        "fw/camera.c": b'#include "camera.h"\nint a = AB123_SIGNAL; /* AB_COMMENT */\n',
        "fw/vendor/chip.c": b'#include "missing.h"\n',
        "marked/other.c": b'#include "missing.h"\n',
    }
    findings, _ = analyze(files, set(files) | {"marked/VENDORED.md"})
    summary, = [f["summary"] for f in findings if f["rule_id"] == "electrical.firmware"]
    assert all(s in summary for s in ("helpers/ab123.h", "camera.h:1", "main.c:1", "AB123_SIGNAL"))
    assert "AB_DIRECT" not in summary
    assert "AB_COMMENT" not in summary


@pytest.mark.parametrize(("include", "rule"), [
    ("deps/platform/sys.h", "a"), ("platform/sys.h", "b"),
])
def test_compile_check_absent_submodule_only_skips_arm_b(include, rule):
    files = {
        ".gitmodules": b'[submodule "platform"]\n    path = deps/platform\n',
        "main.c": (f'#include <{include}>\n'
                   '#include "missing.h"\n'
                   '#define CHIP_REG_PIN 1\n'
                   'int main(void) { return CHIP_REG_MASK; }\n').encode(),
    }
    findings, coverage = analyze(files)
    actual = [f["summary"] for f in findings if f["rule_id"] == "electrical.firmware"]
    assert len(actual) == 1
    assert "missing.h" in actual[0]
    assert any(f"deps/platform, rule ({rule}), at main.c:1" in detail
               for _, family, detail in coverage if family == "firmware")


def test_compile_check_distinguishes_fw_headers_and_defines_from_uses():
    files = {
        "main.c": b"""#include <driver/uart.h>
#include "regs.def"
#include "string.h"
#if OPTIONAL
#include "optional.h"
#endif
#define CHIP_REG_WRITE CHIP_REG_MISSING
static int CHIP_REG_STATE;
int first = CHIP_REG_MODE + CHIP_REG_STATE + CHIP_REG_READY;
""",
        "sdk.c": b'#include "driver/uart.h"\nint second = CHIP_REG_EXTERNAL;\n',
        "vendor/board.h": b"#define CHIP_REG_READY 1\n",
        "regs.def": b'#define CHIP_REG_MODE 2\n#include "ignored.h"\nCHIP_REG_IGNORED\n',
    }
    findings, _ = analyze(files)
    summary, = [f["summary"] for f in findings if f["rule_id"] == "electrical.firmware"]
    assert "CHIP_REG_MISSING" in summary


@pytest.mark.parametrize("pad_net,zones,warning,coverage_fragment", [
    ("GND", "", "No copper zones", "0 zone forms"),
    ("Net-(J1-GND)", "", "No copper zones", "no ground net on this board matches"),
    ("GND", '(zone (net "3V3") (layer "F.Cu"))', "No copper zone is tied to GND", "1 on F.Cu (0 on GND)"),
    ("3V3", '(zone (net "3V3") (layer "F.Cu"))', None, "no ground net on this board matches"),
    ("GND", '(zone (net "gnd_r") (layer "B.Cu"))', "No copper zone is tied to GND", "1 on B.Cu (0 on GND)"),
    ("GND", '(zone (net "GND") (layer "F.Cu") (keepout))', "No copper zones", "1 zone forms"),
    ("GND", '(zone (net "GND") (layer "B.SilkS"))', "No copper zones", "1 zone forms"),
    ("GND", '(zone (layer "F.Cu"))', "No copper zone is tied to GND", "1 on F.Cu (0 on GND)"),
    ("GND", '(zone (net 1 "GND") (layer "F.Cu"))', "No copper zones", "1 skipped as unparseable"),
    *[("3V3", f'(zone (net "{net}") (layer "F.Cu"))', None, "1 on F.Cu (1 on GND)")
      for net in ("GND", "GNDR", "gnd", "/hier/GND")],
])
def test_ground_plane_warning_and_coverage(pad_net, zones, warning, coverage_fragment):
    files = {
        "board.kicad_sch": design([resistor("R1", "1k", (0, 0), (20, 0))]),
        "board.kicad_pcb": (
            f'(kicad_pcb (version 20260206) (footprint "Test:R" (at 1 2) (layer "F.Cu") '
            f'(property "Reference" "R1") (pad "1" smd rect (net "{pad_net}"))) {zones})'
        ).encode(),
    }
    findings, coverage = analyze(files)
    warnings = [row for row in findings if row["rule_id"] == "electrical.ground_plane"]
    assert len(warnings) == bool(warning)
    if warning:
        finding, = warnings
        assert finding["severity"] == "warning"
        assert finding["summary"].startswith(warning)
        assert "board.kicad_pcb" in finding["summary"]
        assert {source[0] for source in finding["sources"]} == {"board.kicad_pcb"}
        if "tied to GND" in warning:
            assert any(net in finding["summary"] for net in ("3V3", "gnd_r", "(no net)"))
    detail, = [detail for _, family, detail in coverage if family == "ground_plane"]
    assert coverage_fragment in detail


@pytest.mark.parametrize("board,detail", [(None, "no paired PCB"), (b"invalid", "could not be parsed")])
def test_ground_plane_unavailable_without_a_parsed_paired_board(board, detail):
    files = {"board.kicad_sch": design([resistor("R1", "1k", (0, 0), (20, 0))])}
    if board is not None:
        files["board.kicad_pcb"] = board
    findings, coverage = analyze(files)
    assert not any(row["rule_id"] == "electrical.ground_plane" for row in findings)
    row, = [row for row in coverage if row[1] == "ground_plane"]
    assert row[2].startswith("Not checked:")
    assert detail in row[2]


BOARD_ONLY_PCB = b'''(kicad_pcb (version 20260206)
    (footprint "Test:R" (at 1 2) (layer "F.Cu")
        (property "Reference" "R1") (pad "1" smd rect (net "GND"))))'''


@pytest.mark.parametrize("native_schematic", [None, design([])], ids=["pcb-only", "empty-root"])
def test_board_only_ground_plane(native_schematic):
    files = {"board.kicad_pcb": BOARD_ONLY_PCB}
    if native_schematic is not None:
        files["board.kicad_sch"] = native_schematic

    findings, coverage = analyze(files)

    assert [row["rule_id"] for row in findings] == ["electrical.ground_plane"]
    assert ("", "ground_plane",
            "Copper zones: 0 on no copper layers (0 on GND); 0 zone forms, "
            "0 skipped as unparseable; 0 parsed for board.kicad_pcb.") in coverage
    assert ("board.kicad_pcb", "graph",
            "Not checked: no native .kicad_sch schematic — legacy .sch unsupported; "
            "schematic-side checks not run.") in coverage
    assert ("board.kicad_pcb", "assembly",
            "Not checked: no schematic parts — pin count, MPN↔footprint "
            "and assembly comparison not run.") in coverage
    assert not any(family == "firmware cross-check" for _, family, _ in coverage)


def test_collect_board_only_preserves_single_legacy_schematic_row(monkeypatch):
    from extrude import github_history
    from extrude.electrical_reasoning import collect

    monkeypatch.setattr(github_history, "inventory", lambda *args, **kwargs: {
        "files": [
            {"path": "board.sch", "type": "blob"},
            {"path": "board.kicad_pcb", "type": "blob"},
        ],
        "next_offset": None,
    })

    def board_blob(repo, sha, path, *, max_bytes):
        assert path == "board.kicad_pcb"
        return BOARD_ONLY_PCB

    monkeypatch.setattr(github_history, "regular_blob", board_blob)
    findings, coverage = collect("test/board", "0" * 40)

    assert [row["rule_id"] for row in findings] == ["electrical.ground_plane"]
    legacy, = [row for row in coverage if row["path"] == "board.sch"]
    assert legacy["detail"] == (
        "Not checked: legacy schematic geometry is unsupported; use a native "
        ".kicad_sch with embedded symbol definitions."
    )
    assert any(row["check"] == "Electrical ground_plane" and row["outcome"] == "ran"
               for row in coverage)


def test_board_only_skipped_when_native_root_has_parts():
    files = {
        "board.kicad_sch": design([resistor("R1", "1k", (0, 0), (20, 0))]),
        "board.kicad_pcb": BOARD_ONLY_PCB,
    }

    findings, coverage = analyze(files)

    assert [row["rule_id"] for row in findings] == ["electrical.ground_plane"]
    assert ("board.kicad_pcb", "assembly",
            "Compared paired schematic and PCB component inventories.") in coverage
    assert not any("schematic-side checks not run" in detail or "no schematic parts" in detail
                   for _, _, detail in coverage)
    ground_plane, = [detail for _, family, detail in coverage if family == "ground_plane"]
    assert "0 parsed for board.kicad_pcb." in ground_plane


def test_board_only_unparseable_pcb():
    findings, coverage = analyze({"board.kicad_pcb": b"invalid"})

    assert findings == []
    ground_plane, = [detail for _, family, detail in coverage if family == "ground_plane"]
    assert ground_plane.startswith("Not checked: board.kicad_pcb could not be parsed:")
    assert any(path == "board.kicad_pcb" and family == "clock"
               and detail.startswith("Not checked: PCB footprint inventory could not be parsed:")
               for path, family, detail in coverage)


@pytest.mark.parametrize(("defining_path", "markers", "fires"), [
    ("fw/nvs.h", set(), False),
    ("fw/config.h", set(), True),
    ("vendor/config.h", set(), False),
    ("third-party/config.h", {"third-party/VENDORED.md"}, False),
])
def test_compile_family_requires_project_definition(defining_path, markers, fires):
    files = {
        defining_path: b"#define CHIP_REG_PIN 1\n",
        "examples/main.c": b"int x = CHIP_REG_PIN + CHIP_REG_MISSING;\n",
    }
    findings, _ = analyze(files, set(files) | markers)
    warnings = [f["summary"] for f in findings if f["rule_id"] == "electrical.firmware"]
    if fires:
        assert len(warnings) == 1
        assert "CHIP_REG_MISSING" in warnings[0]
        assert defining_path in warnings[0]
    else:
        assert not warnings


def test_compile_family_uses_project_file_when_peer_also_defined_elsewhere():
    files = {
        "a/nvs.h": b"#define CHIP_REG_PIN 1\n",
        "fw/config.h": b"#define CHIP_REG_PIN 2\n",
        "fw/main.c": b"int x = CHIP_REG_PIN + CHIP_REG_MISSING;\n",
    }
    findings, _ = analyze(files)
    summary, = [f["summary"] for f in findings if f["rule_id"] == "electrical.firmware"]
    assert "defined family member CHIP_REG_PIN in fw/config.h" in summary


def test_compile_check_excludes_generated_uses_includes_and_definitions():
    files = {
        "main.c": b'#include "build/regs.def"\n#define CHIP_REG_PIN 1\n'
                  b'int x = CHIP_REG_MISSING + OTHER_REG_MISSING;\n',
        "build/regs.def": b"#define CHIP_REG_MISSING 1\n",
        "tools/CMakeFiles/main.c": b'#include "missing.h"\n'
                                  b"int x = CHIP_REG_GENERATED;\n",
        "output/debug.build/defs.h": b"#define OTHER_REG_PIN 1\n",
    }
    findings, coverage = analyze(files)
    summary, = [f["summary"] for f in findings if f["rule_id"] == "electrical.firmware"]
    assert "CHIP_REG_MISSING" in summary
    detail, = [detail for _, family, detail in coverage if family == "firmware"]
    assert "3 generated firmware files excluded" in detail


@pytest.mark.parametrize(("path", "file_cap"), [
    ("fab/dnp.csv", True),
    ("regs.def", True),
    ("regs.def", False),
    ("z.c", False),
])
def test_collect_reports_input_caps_without_passing_skipped_blobs(monkeypatch, path, file_cap):
    from extrude import electrical_reasoning as e, github_history

    large = b" " * (8 * 1024 * 1024)
    if file_cap:
        files = {f"{index:03}.c": b"" for index in range(255)}
        files["fab/bom.csv"] = b"Ref\n"
    else:
        files = {f"{index:03}.c": large for index in range(8)}
    files[path] = b"x"
    reads = []
    monkeypatch.setattr(github_history, "inventory", lambda *args, **kwargs: {
        "files": [{"path": name, "type": "blob"} for name in files],
        "next_offset": None,
    })

    def blob(repo, sha, name, **kwargs):
        reads.append(name)
        return files[name]

    def analyze_inputs(collected, paths):
        assert path not in collected
        assert paths == set(files)
        assert set(collected) == set(files) - {path}
        return [], []

    monkeypatch.setattr(github_history, "regular_blob", blob)
    monkeypatch.setattr(e, "analyze", analyze_inputs)
    findings, coverage = e.collect("owner/repo", "a" * 40)
    assert not findings
    assert (path in reads) is not file_cap
    note, = coverage
    assert note["path"] == path
    assert note["outcome"] == "unavailable"
    assert ("256 files" if file_cap else "64 MiB") in note["detail"]


@pytest.mark.parametrize(
    "names, connected, expected, dnp, description",
    [
        (("K_1", "K_2", "A_3"), (1, 2), "pin 3 A_3", False, ""),
        (("A", "A", "K"), (1, 2), "pin 3 K", False, ""),
        (("K", "K", "A"), (1, 3), None, False, ""),
        (("K", "K", "A"), (1, 2, 3), None, False, ""),
        (("1", "2", "3"), (1, 2), "pin names missing", False, ""),
        (("", "K", "A"), (1, 2), "pin names missing", False, ""),
        (("K", "A", "X"), (1, 2), "pin stems do not resolve", False, ""),
        (("K", "A"), (1,), "pin 2 A", False, ""),
        (("K", "A"), (1, 2), None, False, ""),
        (("A", "A", "A", "K", "K", "K"), (1, 2), "6 graph pins", False, ""),
        (("K", "K", "A"), (1, 2), "not fitted", True, ""),
        (("K", "K", "A"), (1, 2), "pin 3 A", False, "ESD Suppressors"),
    ],
)
def test_dead_protection_topology(names, connected, expected, dnp, description):
    value = "Clamp-27" if description else "TVS Clamp-27"
    parts = [
        ("D1", "Device:Clamp", value, [
            (str(i), name, "passive", i * 10, 0)
            for i, name in enumerate(names, 1)
        ], {"_dnp": dnp, "_description": description}),
    ]
    labels = []
    for i in connected:
        net = "GND" if i == 1 else f"DATA{i}"
        parts.append((f"J{i}", f"Connector:Peer{i}", "Peer",
                      [("1", net, "passive", i * 10, 0)], {}))
        labels.append((net, i * 10, 0))

    findings, coverage = analyze({"clamps.kicad_sch": design(parts, labels)})
    warnings = [row for row in findings if row["rule_id"] == "electrical.protection"]
    device_coverage, = [detail for _, family, detail in coverage
                        if family == "protection" and detail.startswith("Dead protection devices.")]
    if expected and expected.startswith(("pin 2 ", "pin 3 ")):
        warning, = warnings
        assert warning["severity"] == "warning"
        assert expected in warning["summary"]
        assert value in warning["summary"]
        assert "GND" in warning["summary"]
        assert "no PCB footprint for this part" in warning["summary"]
        if len(names) == 3:
            assert "DATA2" in warning["summary"]
            assert "return net (GND)" in warning["summary"]
        assert "Fired: D1 [clamps.kicad_sch]" in device_coverage
    else:
        assert not warnings
        assert "Fired: none" in device_coverage
        if expected:
            assert expected in device_coverage


@pytest.mark.parametrize("peer_name, expected", [
    ("DATA_P", "U1 pin 4 (DATA_P)"),
    ("", "unlabeled (peers: U1 pin 4)"),
])
def test_dead_protection_names_unlabeled_nets(peer_name, expected):
    parts = [
        ("D1", "Device:Clamp", "TVS Clamp", [
            ("1", "K", "passive", 10, 0),
            ("2", "K", "passive", 20, 0),
            ("3", "A", "passive", 30, 0),
        ], {}),
        ("J1", "Connector:Return", "Return", [("1", "GND", "passive", 10, 0)], {}),
        ("U1", "Interface:Peer", "Peer", [("4", peer_name, "bidirectional", 20, 0)], {}),
    ]
    findings, _ = analyze({"clamps.kicad_sch": design(parts, [("GND", 10, 0)])})
    warning, = [row for row in findings if row["rule_id"] == "electrical.protection"]
    assert expected in warning["summary"]


def power_marker(ref, library_id, value, x):
    return (ref, library_id, value, [("1", "", "power_in", x, 0)], {})


@pytest.mark.parametrize("with_pullup", [True, False])
def test_custom_power_marker_supplies_i2c_pullup(with_pullup):
    pin = [("1", "SDA", "bidirectional", 0, 0)]
    parts = [
        ("U1", "Generic:Controller", "controller", pin, {}),
        ("U2", "Generic:Sensor", "sensor", pin, {}),
        power_marker("#PWR01", "CustomLib:MY_3V3", "3V3", 20),
    ]
    if with_pullup:
        parts.append(resistor("R1", "4.7k", (0, 0), (20, 0)))
    files = {"board.kicad_sch": design(parts, [("I2C_SDA", 0, 0)])}
    graph = build(files)
    rail = next(part.pins[0].net for part in graph.parts if part.reference == "#PWR01")
    assert graph.names[rail] == {"3V3"}
    assert volts(next(iter(graph.names[rail]))) == 3.3
    assert {p.reference for p in graph.nets[rail]} == (
        {"#PWR01", "R1"} if with_pullup else {"#PWR01"}
    )
    assert any(f["rule_id"] == "electrical.pullup" for f in analyze(files)[0]) == (
        not with_pullup
    )


@pytest.mark.parametrize("library_id", ["CustomLib:Rail", "power:Rail"])
def test_same_power_value_joins_across_sheets(library_id):
    files = {
        "first.kicad_sch": design([power_marker("#PWR01", library_id, "3V3", 10)]),
        "second.kicad_sch": design([power_marker("#PWR02", library_id, "3V3", 20)]),
    }
    graph = build(files)
    assert len(graph.nets) == 1
    net, pins = next(iter(graph.nets.items()))
    assert graph.names[net] == {"3V3"}
    assert {p.reference for p in pins} == {"#PWR01", "#PWR02"}


@pytest.mark.parametrize(
    "library_prefix,value,count",
    [("power", "PWR_FLAG", 2), ("CustomLib", "PWR_FLAG", 2),
     ("CustomLib", "", 2), ("power", "", 20)],
)
def test_excluded_power_values_leave_nets_separate(library_prefix, value, count):
    parts = [
        power_marker(f"#PWR{i:02}", f"{library_prefix}:Rail{i}", value, 10 * i)
        for i in range(count)
    ]
    graph = build({"board.kicad_sch": design(parts)})
    assert len(graph.nets) == count
    assert all(len(pins) == 1 and not graph.names.get(net) for net, pins in graph.nets.items())


@pytest.mark.parametrize(
    "label,pin_name,expected",
    [
        ("VBUSR", "VDD", 5.0),
        ("VBUSA", "VDD", 5.0),
        ("VBUS__1", "VDD", 5.0),
        ("VBUS", "VDD", 5.0),
        ("VBUSCTRL", "VDD", None),
        ("USB_VBUS_PIN", "VDD", None),
        ("VBUS1", "VDD", None),
        ("VBUS2", "VDD", None),
        (None, "VBUSR", 5.0),
        (None, "VBUS__2", 5.0),
        ("GNDR", "VDD", 0.0),
        ("+3V3R", "VDD", 3.3),
        ("+5VR", "VDD", 5.0),
    ],
)
def test_voltage_evidence_through_analyze(label, pin_name, expected):
    parts = [
        ("U3", "Interface:Bridge", "CP2102-GMR_NRND",
         [("6", "VDD", "passive", 0, 0), ("7", "REGIN", "power_in", 10, 0)], {}),
        ("J1", "Connector:Source", "source", [("1", pin_name, "power_in", 0, 0)], {}),
    ]
    labels = [(label, 0, 0)] if label else []
    labels.append(("3V3", 10, 0))
    findings, coverage = analyze({"board.kicad_sch": design(parts, labels)})
    overvoltage = [f["summary"] for f in findings if f["rule_id"] == "electrical.overvoltage" and "pin 6 VDD" in f["summary"]]
    unknown = any("VDD net voltage is unknown" in row[2] for row in coverage)
    if expected == 5.0:
        assert len(overvoltage) == 1 and "on a 5 V net" in overvoltage[0]
    else:
        assert not overvoltage
    assert unknown == (expected is None)


def test_existing_named_supply_voltage():
    assert volts("S3_3V3") == 3.3
