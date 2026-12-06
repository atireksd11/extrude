import csv
from dataclasses import FrozenInstanceError
from io import StringIO

import pytest

from extrude.bom_lifecycle import normalize_footprint
from extrude.bom_lifecycle_table import TABLE, lookup
from extrude.electrical_reasoning import analyze, capacitance, resistance


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.delenv("EXTRUDE_BOM_LIVE", raising=False)


def bom(*rows, dnp_file=None):
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(("Designator", "Value", "Footprint", "MPN", "DNP", "Quantity", "Unit Price",
                     "Price Source", "Price Read Date"))
    for row in rows:
        writer.writerow((*row, *("",) * (9 - len(row))))
    files = {"fab/bom.csv": output.getvalue().encode()}
    if dnp_file:
        files["fab/dnp.csv"] = dnp_file
    findings, coverage = analyze(files)
    return ([finding for finding in findings if finding["rule_id"].startswith("bom.lifecycle.")],
            "\n".join(detail for _, family, detail in coverage if family == "bom.lifecycle"))


@pytest.mark.parametrize(("row", "kind", "terms"), [
    (("R99", "10k", "0603", "", "no", 1), "missing_mpn", ("REVIEW", "R99")),
    (("R98", "1k", "0603", "CRCW060310K0FKEA", "no", 1), "mpn_value_mismatch", ("R98", "10.0 kΩ")),
    (("C97", "100nF", "0402", "GRM155R71H103KA88D", "no", 1), "mpn_value_mismatch", ("C97", "10 nF")),
    (("U96", "", "DIP-40", "Z84C0006PEG", "no", 1), "lifecycle_eol",
     ("BLOCKED", "U96", "EOL", "2024-06-14", "no verified successor — redesign required")),
    (("U95", "", "LQFP-32", "FT232BM", "no", 1), "lifecycle_obsolete",
     ("BLOCKED", "U95", "Obsolete", "FT232R series")),
    (("U93", "", "TQFP-32", "ATMEGA328P-AU", "no", 1), "lifecycle_nrnd",
     ("REVIEW", "U93", "NRND", "ATMEGA328PB-AU",
      "not a drop-in — signature, pin and crystal differences; engineering review required")),
], ids=["M-B1", "M-B2", "M-B3", "M-B4", "M-B5", "M-B9"])
def test_mutant_verdict(row, kind, terms):
    findings, _ = bom(row)
    assert [finding["rule_id"] for finding in findings] == [f"bom.lifecycle.{kind}"]
    summary = findings[0]["summary"]
    assert all(term in summary for term in terms)
    assert "2026-12-05" in summary


def test_mutant_b6_dnp_cost():
    findings, coverage = bom(
        ("U1", "", "TQFP-32", "ATMEGA328P-AU", "no", 1, "2.03", "reference quote", "2026-06-23"),
        ("U2", "", "LQFP-32", "FT232BM", "yes", 10, "1.80", "fixture quote", "2026-06-23"),
    )
    assert all("U2" not in finding["summary"] for finding in findings)
    assert "COMPLETE: $2.03 USD" in coverage
    assert "DNP/excluded U2 — would-be cost $18.00" in coverage
    assert "source reference quote; read 2026-06-23" in coverage


def test_mutant_b7_duplicate_designators():
    findings, _ = bom(
        ("R90", "10k", "0603", "CRCW060310K0FKEA", "no", 1),
        ("R91", "1k", "0603", "CRCW060310K0FKEA", "no", 1),
    )
    conflicts = [row for row in findings if row["rule_id"] == "bom.lifecycle.duplicate_mpn_conflict"]
    assert len(conflicts) == 1
    assert "R90" in conflicts[0]["summary"] and "R91" in conflicts[0]["summary"]


def test_mutant_b8_unknown_counted():
    findings, coverage = bom(("U94", "", "", "SOME-MADE-UP-9999", "no", 1))
    assert not findings
    assert "Not checked: lifecycle unknown for 1 fitted BOM line(s): U94 (SOME-MADE-UP-9999)" in coverage


@pytest.mark.parametrize("row", [
    ("R1", "10k", "0603", "CRCW060310K0FKEA", "no", 1, "0.01"),
    ("C1", "10nF", "0402", "GRM155R71H103KA88D", "no", 1, "0.01"),
], ids=["G-B2", "G-B3"])
def test_guards_active_pass(row):
    findings, _ = bom(row)
    assert not findings


def test_guard_b4_complete_and_partial():
    row = ("R1", "10k", "0603", "CRCW060310K0FKEA", "no", 3, "")
    _, partial = bom(row)
    assert "PARTIAL: $0.00 USD; 1 unpriced fitted line(s): R1" in partial
    _, complete = bom((*row[:-1], ".02"))
    assert "COMPLETE: $0.06 USD" in complete


def test_guard_b5_no_credentials(monkeypatch):
    monkeypatch.setenv("EXTRUDE_BOM_LIVE", "1")
    monkeypatch.delenv("NEXAR_CLIENT_ID", raising=False)
    monkeypatch.delenv("NEXAR_CLIENT_SECRET", raising=False)
    findings, coverage = bom(("R1", "10k", "0603", "CRCW060310K0FKEA", "no", 1))
    assert not findings
    assert "Not checked: live enrichment" in coverage
    assert "NEXAR_CLIENT_SECRET is missing" in coverage


def test_exact_frozen_table():
    assert len(TABLE) == 5
    assert lookup(" ft232bm-reel ") is TABLE["FT232BM"]
    assert lookup(" atmega328p-au ").status == "NRND"
    assert lookup("ATMEGA328PAU").status == "unknown"
    assert lookup("ATMEGA328P-AU-REEL").status == "unknown"
    assert all(entry.read_date == "2026-12-05" and entry.source for entry in TABLE.values())
    assert [str(price) for _, price in lookup("ATMEGA328P-AU").reference_price.breaks_usd] == ["2.03", "1.93"]
    with pytest.raises(FrozenInstanceError):
        lookup("FT232BM").status = "Active"


@pytest.mark.parametrize(("parse", "text", "expected"), [
    (resistance, "10 kΩ ±1%", 10000), (resistance, "4k7", 4700),
    (capacitance, "10000pF", 1e-8), (capacitance, "10nF 50V", 1e-8),
    (resistance, "unknown", None), (capacitance, "5V", None),
])
def test_existing_value_parsers(parse, text, expected):
    assert parse(text) == expected


def test_footprint_normalizer_and_coverage():
    assert normalize_footprint("Resistor_SMD:R_0603_1608Metric") == "0603"
    assert normalize_footprint("Custom:similar-looking-0603") is None
    findings, coverage = bom(("R1", "10k", "Custom:similar-looking-0603", "CRCW060310K0FKEA", "no", 1))
    assert not findings and "Not checked: R1 footprint is unmapped" in coverage
    findings, _ = bom(("R1", "10k", "0402", "CRCW060310K0FKEA", "no", 1))
    assert findings[0]["rule_id"] == "bom.lifecycle.mpn_footprint_mismatch"


@pytest.mark.parametrize(("mpn", "value", "package", "expected"), [
    ("CRCW060310K0FKEA", "10.5k", "0603", False),
    ("CRCW060310K0FKEA", "10.501k", "0603", True),
    ("GRM155R71H103KA88D", "11nF", "0402", False),
    ("GRM155R71H103KA88D", "11.01nF", "0402", True),
])
def test_guard_band(mpn, value, package, expected):
    findings, _ = bom(("X1", value, package, mpn, "no", 1))
    assert bool(findings) is expected


def test_existing_dnp_exclusion_list():
    findings, coverage = bom(
        ("U2", "", "LQFP-32", "FT232BM", "no", 1, "1.80"),
        dnp_file=b"Designator\nU2\n",
    )
    assert not findings
    assert "DNP/excluded U2 — would-be cost $1.80" in coverage
    assert "COMPLETE: $0.00 USD" in coverage


def test_native_dnp_with_existing_assembly():
    from test_electrical_reasoning import design

    schematic = design([("U2", "Test:Device", "FT232BM", [], {"_dnp": True})])
    findings, coverage = analyze({
        "board.kicad_sch": schematic,
        "fab/bom.csv": b"Designator,Value,Footprint,MPN,Quantity,Unit Price\nU2,FT232BM,LQFP-32,FT232BM,1,1.80\n",
    })
    assert not [finding for finding in findings if finding["domain"] == "bom"]
    assert any("DNP/excluded U2" in detail for _, _, detail in coverage)
