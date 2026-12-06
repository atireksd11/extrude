import pytest

from extrude.electrical_reasoning import analyze
from extrude.footprint_land_patterns import LAND_PATTERNS, MPN_PACKAGES, geometry_checks, parse_package_name
from extrude.parse.kicad_pcb import parse_board
from test_electrical_reasoning import design


def _pair(distance):
    return [(-distance / 2, 0), (distance / 2, 0)]


def _two_rows(span, count, pitch):
    return [(side * span / 2, (i - (count - 1) / 2) * pitch)
            for side in (-1, 1) for i in range(count)]


def _qfn(span, pitch):
    sides = _two_rows(span, 8, pitch)
    return [*sides, *((y, x) for x, y in sides), (0, 0)]


QFN = "Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm"
SOT563 = "Package_TO_SOT_SMD:SOT-563-6"
SYNTHETICS = [
    ("S1", "R_0603_1608Metric", _pair(3.556), "3.556 mm vs [1.5, 2.1] mm", {}),
    ("S2", "R_1206_3216Metric", _pair(1.778), "1.778 mm vs [2.7, 4.0] mm", {}),
    ("S3", QFN, _qfn(4.9, 0.4), "pitch 0.40 mm vs 0.50 ± 0.05 mm", {}),
    ("S4", "SOT-23", [(1, -0.475), (1, 0.475), (-1, 0)], "pitch 0.95 mm vs 1.90 ± 0.15 mm", {}),
    ("S5", QFN, _qfn(3.9, 0.5), "row span 3.90 mm vs 4.9 ± 0.2 mm", {}),
    ("S6", SOT563, _two_rows(1.5, 3, 0.5), None, {"MPN": "TPS62A02ADRLR"}),
    ("S7", "Custom:Unidentified", _pair(9), None, {}),
    ("S8", "R_0603_1608Metric", _pair(1.65), None, {"MPN": "unknown"}),
    ("S9", "MSOP-10_Pitch-0.5mm_3.00x3.00x1.00mm", _two_rows(4.8, 5, 0.65),
     "pitch 0.65 mm vs 0.50 ± 0.05 mm", {}),
    ("S10", "C_0402_1005Metric", _pair(1.65), "1.650 mm vs [0.9, 1.3] mm", {}),
]


def _board(library, centres, ref, paste=False):
    pads = [
        f'(pad "{i}" smd rect (at {x} {y}) (size 0.5 0.3) (layers "F.Cu"))'
        for i, (x, y) in enumerate(centres, 1)
    ]
    if paste:
        pads.extend(
            f'(pad "Paste" smd rect (at {x} {y}) (size 0.5 0.3) (layers "F.Paste"))'
            for x, y in centres
        )
    return (f'(kicad_pcb (version 20250114) (footprint "{library}" (at 1 2 90) (layer "F.Cu") '
            f'(property "Reference" "{ref}") {" ".join(pads)}))').encode()


@pytest.mark.parametrize("case,library,centres,expected,properties", SYNTHETICS,
                         ids=[case[0] for case in SYNTHETICS])
def test_calibrated_geometry_and_reasoning(case, library, centres, expected, properties):
    ref = "U1"
    data = _board(library, centres, ref, paste=case == "S6")
    footprint, = parse_board(data).footprints
    package = parse_package_name(library)
    if package is not None:
        measurements = [" vs ".join(result) for result in
                        geometry_checks(package.pattern, footprint.pad_geometry)]
        if expected:
            measurement, = measurements
            assert expected in measurement
        else:
            assert not measurements
    pins = [(str(i), "Signal", "passive", i * 10, 0) for i in range(1, len(centres) + 1)]
    schematic = design([(ref, "Test:Part", "Test part", pins, properties)],
                       labels=[(f"NET{i}", i * 10, 0) for i in range(1, len(centres) + 1)])
    findings, coverage = analyze({"test.kicad_sch": schematic, "test.kicad_pcb": data})
    rows = [row["summary"] for row in findings if row["rule_id"] == "electrical.footprint"]
    detail = [d for _, family, d in coverage if family == "footprint"]
    if expected:
        summary, = rows
        assert expected in summary
        assert package.pattern.source in summary
        assert "Assign" in summary
    else:
        assert not rows
        reason = {"S6": "fine IPC", "S7": "package absent", "S8": "MPN absent"}[case]
        assert any(d.startswith("Not checked:") and reason in d for d in detail)


@pytest.mark.parametrize("name,package", [
    ("R_0603_1608Metric", "0603"), ("C_0402_1005Metric", "0402"),
    ("SOT-23-5", "SOT-23-5/6"), ("SOT23", "SOT-23-3"),
    ("SOT-563-6", "SOT-563-6"), ("R_0603_5MIL_DWS", "0603"),
    ("VQFN-16-1EP_3x3mm_P0.5mm_EP1.68x1.68mm_ThermalVias", "QFN-16"),
    ("QFN32_EP(33)_5.00x5.00x0.90mm_Pitch_0.50mm", "QFN-32"),
    ("MSOP-10_Pitch-0.5mm_3.00x3.00x1.00mm", "MSOP-10"),
])
def test_calibration_name_tokens(name, package):
    assert parse_package_name(f"LIBRARY:{name}").token == package


def test_table_scope():
    assert len(LAND_PATTERNS) == 20
    assert all(pattern.source for pattern in LAND_PATTERNS.values())
    assert {name for name, pattern in LAND_PATTERNS.items() if not pattern.checked_v1} == {
        "0201", "1210", "SOT-23-8", "SOT-223", "SOT-323", "SOT-363", "SOIC-8",
        "SOIC-16", "TSSOP-8", "TSSOP-14",
    }
    assert set(MPN_PACKAGES) == {"LAN8710A-EZC-ABC", "CH340X", "TPS62A02ADRLR"}
    assert parse_package_name("CUSTOM:Anything") is None
    assert parse_package_name("Diode:SOD-123") is None


def test_jumper_size_class_is_explicitly_skipped():
    findings, coverage = analyze({"test.kicad_pcb": _board("R_0603", _pair(1.2954), "JP1")})
    assert not [row for row in findings if row["rule_id"] == "electrical.footprint"]
    assert ("test.kicad_pcb", "footprint", "Not checked: JP1: jumper.") in coverage


@pytest.mark.parametrize("library,span,pitch,measured", [
    ("QFN-32-1EP_4x4mm_P0.5mm", 3.9, 0.50, "row span 3.90"),
    ("QFN-32-1EP_5x5mm_P0.4mm", 4.9, 0.40, "pitch 0.40"),
])
def test_mpn_mismatch_reports_once_with_geometry(library, span, pitch, measured):
    schematic = design([("U1", "Test:Part", "Ethernet PHY", [], {
        "Manufacturer Part Number": "lan8710a-ezc-abc",
    })])
    findings, _ = analyze({"test.kicad_sch": schematic,
                           "test.kicad_pcb": _board(library, _qfn(span, pitch), "U1")})
    row, = [row for row in findings if row["rule_id"] == "electrical.footprint"]
    assert measured in row["summary"]
    assert "Microchip LAN8710A datasheet, 32-pin QFN package drawing" in row["summary"]
