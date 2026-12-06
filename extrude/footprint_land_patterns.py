"""Sourced limits for the supported footprint land patterns."""

import re
from dataclasses import dataclass
from math import dist


@dataclass(frozen=True)
class LandPattern:
    package: str
    pins: int | tuple[int, ...]
    source: str
    grid_pitch_mm: float | None = None
    same_side_mm: float | None = None
    pitch_tol_mm: float = 0.05
    row_span_mm: float | None = None
    row_span_tol_mm: float = 0.05
    chip_centre_band: tuple[float, float] | None = None
    checked_v1: bool = True
    exposed_pad: str | None = None
    body_mm: tuple[float, float] | None = None
    mpn_table: tuple[tuple[str, str], ...] = ()


LAND_PATTERNS = {
    "0201": LandPattern(
        "0201", 2,
        "Body 0.6×0.3; InnovChip IPC-7351 B pad 0.30×0.30, gap 0.20",
        checked_v1=False,
    ),
    "0402": LandPattern(
        "0402", 2,
        "KiCad stock centres 0.96; OLIMEX centres 1.016; InnovChip B pad 0.55×0.50, gap 0.40",
        chip_centre_band=(0.9, 1.3),
    ),
    "0603": LandPattern(
        "0603", 2,
        "KiCad stock centres 1.55–1.65; OLIMEX centres 1.778; KEMET IPC-7351 B C 0.75 / Y 1.05 / X 1.00",
        chip_centre_band=(1.5, 2.1),
    ),
    "0805": LandPattern(
        "0805", 2,
        "KiCad stock centres 1.90; OLIMEX centres 2.032; KEMET B C 0.89 / Y 1.24 / X 1.56",
        chip_centre_band=(1.8, 2.4),
    ),
    "1206": LandPattern(
        "1206", 2,
        "OLIMEX R/C_1206_5MIL_DWS centres 2.794 (measured Dec 4, ESP32-PoE Rev C R43/R45/C24); KiCad stock centres 2.925 (R) / 2.950 (C); OLIMEX _ISO variant centres 3.556; KEMET B C 1.49 / Y 1.42 / X 1.96",
        chip_centre_band=(2.7, 4.0),
    ),
    "1210": LandPattern(
        "1210", 2,
        "Body 3.2×2.5; KEMET B C 1.49 / Y 1.42 / X 2.91",
        checked_v1=False,
    ),
    "SOT-23-3": LandPattern(
        "SOT-23-3", 3,
        "Microchip MIC1551 C04-091 (e 0.95, e1 1.90); Flux/Diodes land pattern C=2.0; OLIMEX row 2.21; same-side tolerance ±0.15 (Dec 4 amendment — HackRF One Q1–Q5 measure 1.778, a production land pattern)",
        grid_pitch_mm=0.95, same_side_mm=1.90, pitch_tol_mm=0.15, row_span_mm=2.0, row_span_tol_mm=0.3,
    ),
    "SOT-23-5/6": LandPattern(
        "SOT-23-5/6", (5, 6),
        "Same grid pitch as -3; nest U14 pitch 0.95; row span uncalibrated",
        grid_pitch_mm=0.95,
    ),
    "SOT-23-8": LandPattern(
        "SOT-23-8", 8,
        "mbedded.ninja: SOT-23-8 pitch 0.65",
        grid_pitch_mm=0.65, checked_v1=False,
    ),
    "SOT-223": LandPattern(
        "SOT-223", 4,
        "InnovChip IPC-7351 B pad 1.20×2.00, pitch 2.30, gap 3.00",
        grid_pitch_mm=2.30, checked_v1=False,
    ),
    "SOT-323": LandPattern(
        "SOT-323", 3,
        "InnovChip B pad 0.50×0.60, pitch 0.65, gap 1.30",
        grid_pitch_mm=0.65, checked_v1=False,
    ),
    "SOT-363": LandPattern(
        "SOT-363", 6,
        "InnovChip B pad 0.35×0.55, pitch 0.65, gap 1.30",
        grid_pitch_mm=0.65, checked_v1=False,
    ),
    "SOT-563-6": LandPattern(
        "SOT-563-6", 6,
        "OLIMEX U1: pitch 0.50, row span 1.50, pads 0.70×0.25",
        grid_pitch_mm=0.50, row_span_mm=1.5, row_span_tol_mm=0.2, mpn_table=(("TPS62A02ADRLR", "TI TPS62A02 datasheet, DRL package"),),
    ),
    "SOIC-8": LandPattern(
        "SOIC-8", 8,
        "JEDEC MS-012 narrow; AlvaTrails/INA219: pads 1.55×0.6, row spacing 5.4",
        grid_pitch_mm=1.27, row_span_mm=5.4, row_span_tol_mm=0.3, checked_v1=False,
    ),
    "SOIC-16": LandPattern(
        "SOIC-16", 16,
        "JEDEC MS-012; InnovChip B pad 0.60×1.55, body 6.00",
        grid_pitch_mm=1.27, checked_v1=False,
    ),
    "TSSOP-8": LandPattern(
        "TSSOP-8", 8,
        "InnovChip B pad 0.35×1.30, pitch 0.65, body 4.40",
        grid_pitch_mm=0.65, checked_v1=False,
    ),
    "TSSOP-14": LandPattern(
        "TSSOP-14", 14,
        "InnovChip B pad 0.30×1.25, pitch 0.65, body 5.00",
        grid_pitch_mm=0.65, checked_v1=False,
    ),
    "QFN-32": LandPattern(
        "QFN-32 5×5 0.5mm", 33,
        "OLIMEX U4: pitch 0.50, rows ±2.45, pads 0.25×0.80, EP 3.6×3.6",
        grid_pitch_mm=0.50, row_span_mm=4.9, row_span_tol_mm=0.2, exposed_pad="33", body_mm=(5.0, 5.0), mpn_table=(("LAN8710A-EZC-ABC", "Microchip LAN8710A datasheet, 32-pin QFN package drawing"),),
    ),
    "QFN-16": LandPattern(
        "QFN-16 3×3 0.5mm", 17,
        "Nest U2/U3: pitch 0.50, pads 0.25×0.825, EP 1.68×1.68",
        grid_pitch_mm=0.50, exposed_pad="17", body_mm=(3.0, 3.0),
    ),
    "MSOP-10": LandPattern(
        "MSOP-10 3×3 0.5mm", 10,
        "OLIMEX U5: pitch 0.50, rows ±2.40, pads 0.25×1.00",
        grid_pitch_mm=0.50, row_span_mm=4.8, row_span_tol_mm=0.3, body_mm=(3.0, 3.0), mpn_table=(("CH340X", "WCH CH340 datasheet"),),
    ),
}

MPN_PACKAGES = {
    mpn: (pattern, source)
    for pattern in LAND_PATTERNS.values()
    for mpn, source in pattern.mpn_table
}
_MPN_KEYS = {"mpn", "partnumber", "manufacturerpartnumber"}
_CHIP = re.compile(r"^[RCL]_(0201|0402|0603|0805|1206|1210)(?![a-z0-9])", re.I)
_PACKAGE = re.compile(
    r"^(?:(?:[VWUT]?QFN|MSOP|SOIC|TSSOP)[-_]?\d+"
    r"|SOT[-_]?(?:23(?:[-_][3568])?|223|323|363|563[-_]6))(?![a-z0-9])",
    re.I,
)
_PITCH = re.compile(r"(?:^|[_-])P(?:ITCH[_-]?)?(\d+(?:\.\d+)?)MM(?:$|[_-])", re.I)
_BODY = re.compile(r"(?:^|[_-])(\d+(?:\.\d+)?)X(\d+(?:\.\d+)?)(?:X[\d.]+)?MM(?:$|[_-])", re.I)


@dataclass(frozen=True)
class PackageName:
    token: str
    body_mm: tuple[float, float] | None = None
    pitch_mm: float | None = None

    @property
    def pattern(self) -> LandPattern | None:
        return LAND_PATTERNS.get(self.token)

    def agrees_with(self, expected: LandPattern) -> bool:
        return (
            self.pattern == expected
            and (expected.body_mm is None or self.body_mm == expected.body_mm)
            and (self.pitch_mm is None or self.pitch_mm == expected.grid_pitch_mm)
        )

    def describe(self) -> str:
        body = f" {self.body_mm[0]:g}×{self.body_mm[1]:g} mm" if self.body_mm else ""
        pitch = f", {self.pitch_mm:g} mm pitch" if self.pitch_mm is not None else ""
        return f"{self.token}{body}{pitch}"


def parse_package_name(library: str) -> PackageName | None:
    name = library.rsplit(":", 1)[-1]
    chip = _CHIP.match(name)
    if chip:
        return PackageName(chip[1])
    package = _PACKAGE.match(name)
    if not package:
        return None
    token = re.sub(r"[_-]", "", package[0].upper())
    token = re.sub(r"^[VWUT](?=QFN)", "", token)
    family, number = re.fullmatch(r"([A-Z]+)(\d+)", token).groups()
    if family == "SOT":
        token = {
            "23": "SOT-23-3", "233": "SOT-23-3", "235": "SOT-23-5/6",
            "236": "SOT-23-5/6", "238": "SOT-23-8", "5636": "SOT-563-6",
        }.get(number, f"SOT-{number}")
    else:
        token = f"{family}-{number}"
    body = _BODY.search(name)
    pitch = _PITCH.search(name)
    if token in {"QFN-32", "QFN-16", "MSOP-10"} and (body is None or pitch is None):
        return None
    return PackageName(
        token,
        (float(body[1]), float(body[2])) if body else None,
        float(pitch[1]) if pitch else None,
    )


def lookup_mpn(properties):
    for key, value in properties.items():
        if re.sub(r"[^a-z]", "", key.lower()) in _MPN_KEYS:
            mpn = value.strip().upper()
            if mpn in MPN_PACKAGES:
                pattern, source = MPN_PACKAGES[mpn]
                return mpn, pattern, source
    return None


def _rows_and_span(centres, four_sides):
    """Return projected row centres and the largest opposite-row span."""
    projections = []
    spans = []
    for axis in range(2):
        lines = sorted({centre[axis] for centre in centres})
        if len(lines) < 2 or (not four_sides and len(lines) != 2):
            continue
        rows = [sorted(p[1 - axis] for p in centres if p[axis] == line)
                for line in (lines[0], lines[-1])]
        if four_sides and min(map(len, rows)) < 2:
            continue
        projections.extend(rows)
        spans.append(lines[-1] - lines[0])
        if not four_sides:
            break
    return projections, max(spans, default=None)


def geometry_checks(pattern: LandPattern, pads):
    """Yield a measurement and a limit for each out-of-range dimension."""
    centres = {pad.position for pad in pads if pad.number != pattern.exposed_pad}
    if pattern.chip_centre_band is not None:
        if len(pads) == len(centres) == 2:
            measured = dist(*centres)
            low, high = pattern.chip_centre_band
            if not low <= measured <= high:
                yield f"pad-centre distance {measured:.3f} mm", f"[{low}, {high}] mm"
        return

    expected = pattern.same_side_mm or pattern.grid_pitch_mm
    rows, span = _rows_and_span(centres, pattern.exposed_pad is not None)
    pitch_errors = []
    for row in rows:
        limit = expected
        # Five-lead SOT-23 leaves the centre position empty on its two-pad row.
        if pattern.pins == (5, 6) and len(centres) == 5 and len(row) == 2:
            limit *= 2
        pitch_errors.extend((b - a, limit) for a, b in zip(row, row[1:])
                            if abs(b - a - limit) > pattern.pitch_tol_mm + 1e-9)
    if pitch_errors:
        measured, limit = max(pitch_errors, key=lambda pair: abs(pair[0] - pair[1]))
        yield f"pad pitch {measured:.2f} mm", f"{limit:.2f} ± {pattern.pitch_tol_mm:.2f} mm"
    if (span is not None and pattern.row_span_mm is not None
            and abs(span - pattern.row_span_mm) > pattern.row_span_tol_mm + 1e-9):
        yield (
            f"row span {span:.2f} mm",
            f"{pattern.row_span_mm:g} ± {pattern.row_span_tol_mm:g} mm",
        )


def geometry_skip_reason(pattern: LandPattern, pads):
    centres = {pad.position for pad in pads if pad.number != pattern.exposed_pad}
    if pattern.chip_centre_band is not None:
        return None if len(pads) == len(centres) == 2 else "two distinct chip pad centres required"
    rows, span = _rows_and_span(centres, pattern.exposed_pad is not None)
    if not any(len(row) >= 2 for row in rows):
        return "signal pad rows could not be established"
    if pattern.row_span_mm is None:
        return "row span has no calibrated limit"
    if span is None:
        return "opposite signal pad rows could not be established"
    return None
