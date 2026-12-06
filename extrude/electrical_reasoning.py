"""Whole-design topology checks. No chip catalogue and no inferred clean bill.

Numerical limits come from explicit fields, named supply/reference nets,
protocol specifications, or curated datasheet limits. Unknown silicon
capabilities remain not checked.
"""

import csv
import io
import json
import posixpath
import re

from extrude.bom_lifecycle import FAMILY as BOM_LIFECYCLE, analyze_bom, live_coverage
from extrude.electrical_graph import Part, _is_dnp_value, build
from extrude.footprint_land_patterns import (
    geometry_checks, geometry_skip_reason, lookup_mpn, parse_package_name,
)
from extrude.workspace_checks import evidence

FAMILIES = (
    "usb",
    "usb_shield",
    "usb_shield_pcb",
    "divider",
    "capacitor",
    "ldo",
    "overvoltage",
    "regulator",
    "clock",
    "clock_load",
    "assembly",
    "footprint",
    "switch",
    "pullup",
    "protection",
    "polarity",
    "models",
    "undriven",
    "firmware",
    "ground_plane",
)


VBUS_NAME = re.compile(r"(?i)\+?VBUS(?:_.*|[A-Z])?")
_GROUND_NAME = re.compile(r"(?i)(GND[A-Z]*|AGND|DGND|VSS)")

PANASONIC_MPN_VOLTAGE_CODES = {
    "0J": 6.3,  # FN series catalog, R.voltage code table.
    "1A": 10,  # FN series catalog, R.voltage code table.
    "1C": 16,  # FN series catalog, R.voltage code table.
    "1E": 25,  # FN series catalog, R.voltage code table.
    "1V": 35,  # FN series catalog, R.voltage code table.
    "1H": 50,  # FN series catalog, R.voltage code table.
    "1J": 63,  # FN series catalog, R.voltage code table.
    "1K": 80,  # FN series catalog, R.voltage code table.
    "2A": 100,  # FN series catalog, R.voltage code table.
    "J": 6.3,  # FN series catalog, omission footnote (0J).
    "A": 10,  # FN series catalog, omission footnote (1A).
    "C": 16,  # FN series catalog, omission footnote (1C).
    "E": 25,  # FN series catalog, omission footnote (1E).
    "V": 35,  # FN series catalog, omission footnote (1V).
    "H": 50,  # FN series catalog, omission footnote (1H).
    "K": 80,  # FN series catalog, omission footnote (1K).
}
_PANASONIC_CAPACITOR_MPN = re.compile(
    r"(?<![\w-])EEE-?[A-Z]{1,3}([0-9][A-Z]|[A-Z])[0-9]{3}[A-Z0-9]+(?![\w-])"
)


REVISION_SUFFIX_RE = re.compile(
    r"(?:-revision-[A-Za-z0-9]+|-rev[A-Za-z0-9]*|_rev[A-Za-z0-9]*"
    r"|_Rev[_A-Za-z0-9]*|_revision-[A-Za-z0-9]+|-v[0-9]+)$"
)


# A board covering less than half the schematic inventory is likely a partial design.
MIN_ASSEMBLY_REFERENCE_FRACTION = 0.5


CRYSTAL_LOAD_CL = {
    # Normalised MPN -> required load capacitance in farads.
    "ABM712.000MHZD2YT": 18e-12,  # Abracon ABM7 datasheet, 18 pF standard CL.
}

# TI SPRS717 §6.2.2.1 load formula, assuming 3 pF stray in the 2–5 pF range.
CRYSTAL_STRAY_CAPACITANCE = 3e-12

# Silicon Labs CP2102 datasheet, per specs/2026-11-23-c2-m3-pin-overvoltage.md.
# CP2102N has a separate datasheet and is intentionally excluded.
PIN_SUPPLY_LIMITS = {"CP2102": {"VDD": (3.0, 3.6, 4.2)}}


def _normalise_mpn(value):
    return re.sub(r"[-\s]+", "", value.upper())


def _designator(ref):
    """Reference without an optional lowercase sheet prefix."""
    return re.sub(r"^[a-z]+", "", ref or "")


def resistance(value):
    value = value.strip().replace("Ω", "").replace("ohm", "")
    m = re.fullmatch(
        r"(\d+(?:\.\d+)?)\s*([RrKkMm]?)(\d*)(?:[Rr])?(?:\s*(?:\(\s*)?(?:±|\+/-)?\s*\d+(?:\.\d+)?\s*%(?:\s*\))?)?",
        value,
    )
    if not m:
        return None
    a, scale, b = m.groups()
    return (
        float(a + ("." + b if b else ""))
        * {"": 1, "r": 1, "R": 1, "k": 1000, "K": 1000, "m": 1e-3, "M": 1e6}[scale]
    )


def inductance(value):
    """Return henries from an explicit inductor value with optional tolerance."""
    match = re.fullmatch(
        r"(?i)\s*(\d+(?:\.\d+)?)\s*([numµμ]?)H"
        r"(?:\s*(?:\(\s*)?(?:±|\+/-)?\s*\d+(?:\.\d+)?\s*%(?:\s*\))?)?\s*",
        value,
    )
    if not match:
        return None
    amount, prefix = match.groups()
    exponent = {"n": -9, "u": -6, "µ": -6, "μ": -6, "m": -3, "": 0}
    return float(f"{amount}e{exponent[prefix.lower()]}")


def capacitance(value):
    """Return farads from a capacitor value with optional rating and tolerance."""
    match = re.fullmatch(
        r"(?i)\s*(\d+(?:\.\d+)?)\s*(?:([µunp])F?|(m)F)"
        r"(?:\s*/?\s*\d+(?:\.\d+)?\s*V)?"
        r"(?:\s*(?:\(\s*)?(?:±|\+/-)?\s*\d+(?:\.\d+)?\s*%(?:\s*\))?)?\s*",
        value,
    )
    if not match:
        return None
    amount, small_unit, milli = match.groups()
    exponent = {"µ": -6, "μ": -6, "u": -6, "n": -9, "p": -12, "m": -3}
    return float(f"{amount}e{exponent[(small_unit or milli).lower()]}")


def _capacitor_dielectric(footprint):
    library, _, name = footprint.rpartition(":")
    if name.startswith("CP_") or library == "Capacitor_Tantalum_SMD":
        return "polarized"
    if library in {"Capacitor_SMD", "Capacitor_THT"} and name.startswith("C_"):
        return "ceramic"
    return "unknown"


def volts(text):
    m = re.search(r"(?i)(\d+(?:\.\d+)?)\s*V(\d*)", text)
    return float(m[1] + ("." + m[2] if m[2] else "")) if m else None


def _capacitor_voltage_rating(part):
    properties = [
        (re.sub(r"[^a-z]", "", key.lower()), value)
        for key, value in part.properties.items()
    ]
    mpns = [
        value for key, value in properties
        if key in {"mpn", "partnumber", "manufacturerpartnumber"}
    ]
    for value in [part.value, *mpns]:
        match = _PANASONIC_CAPACITOR_MPN.search(value)
        if match:
            return PANASONIC_MPN_VOLTAGE_CODES.get(match[1])
    voltages = [
        value for key, value in properties
        if key in {"voltage", "voltagerating", "ratedvoltage"}
    ]
    return volts(" ".join([part.value, *voltages]))


def output_voltage(description):
    """Only an explicitly described output, never input/absolute maximum."""
    patterns = (
        r"(?i)(\d+(?:\.\d+)?\s*V\d*)\s+(?:fixed\s+)?output",
        r"(?i)(?:fixed\s+)?output\s+(\d+(?:\.\d+)?\s*V\d*)",
    )
    for pattern in patterns:
        match = re.search(pattern, description)
        if match:
            return volts(match[1])
    return None


UART_LINK_PINS = {("ATSAM4S", "USART0"): {"RX": "PA21", "TX": "PA22"}}
_RESET_PINS = {"EN", "RESET_N", "RESET", "RST", "CHIP_PU"}


def fitted_on_board(part):
    return (
        part.fitted
        and not part.reference.startswith("#")
        and part.properties.get("_on_board", "True") == "True"
    )


def _firmware_binding_inputs(files):
    from extrude.parse.workspace_firmware import read_pin_bindings, read_uart_gates

    issues = []
    bindings = []
    gates = []
    define_names = {}
    for path, data in files.items():
        if path.endswith((".c", ".h")):
            bindings.extend(read_pin_bindings(data, path, issues=issues, define_names=define_names))
            gates.extend(read_uart_gates(data, path))

    return bindings, gates, issues, define_names


def _firmware_crosscheck(files, graph, footprints, board_path, emit):
    bindings, gates, issues, define_names = _firmware_binding_inputs(files)
    if not bindings and not gates:
        return issues + ["No literal pin binding or firmware-required ESP32 UART gate"]
    if not footprints:
        return issues + ["Firmware bindings require a paired PCB"]

    parts = [part for part in graph.parts
             if fitted_on_board(part) and part.reference in footprints]
    names = {}
    for part in parts:
        for pin in part.pins:
            names.setdefault(pin.name.split("/")[0], []).append((part, pin))

    members = {}
    for footprint in footprints.values():
        for number, nets in footprint.pads.items():
            for net in nets:
                if net:
                    members.setdefault(net, set()).add((footprint.reference, number))

    def candidates(tokens, *, excluding=None, on=None):
        return [(part, pin) for token in sorted(tokens) for part, pin in names.get(token, ())
                if part is not excluding and (on is None or part is on)]

    def net(endpoint):
        part, pin = endpoint
        nets = set(footprints[part.reference].pads.get(pin.number, ()))
        return next(iter(nets)) if len(nets) == 1 else None

    def connected(endpoint):
        return len(members.get(net(endpoint), ())) > 1

    def describe(endpoint):
        part, pin = endpoint
        signal = net(endpoint)
        wiring = signal if connected(endpoint) else f"unconnected ({signal})" if signal else "unconnected"
        return f"{part.reference} {pin.name.split('/')[0]} (pin {pin.number}, {wiring})"

    for binding in bindings:
        path = binding["path"]
        line = binding["line"]
        define = define_names[path, line]
        locator = f"{path}:{line} {define}"
        role = binding["role"]
        if role == "COMM":
            issues.append(f"{locator}: COMM bindings have no supported cross-check")
            continue
        mcu = candidates({binding["sam_pin"]})
        if len(mcu) != 1:
            issues.append(f"{locator}: MCU pin is missing or ambiguous")
            continue
        gpio = binding["gpio"]
        expected = "reset/enable" if role == "RESET" else f"GPIO{gpio}"
        peer = candidates(_RESET_PINS if role == "RESET" else {f"IO{gpio}", f"GPIO{gpio}"},
                          excluding=mcu[0][0])
        if len(peer) != 1:
            issues.append(f"{locator}: peer {expected} pin is missing or ambiguous")
            continue
        a, b = mcu[0], peer[0]
        if net(a) == net(b) and connected(a) and connected(b):
            continue
        detail = ""
        if role == "RESET":
            actual = [describe((b[0], pin)) for pin in b[0].pins
                      if pin is not b[1] and net(a) and net(a) == net((b[0], pin))]
            if actual:
                detail = " Actual wiring reaches " + ", ".join(actual) + "."
        emit("firmware", a[0],
             f"{locator} expects {expected}: {describe(a)} must reach {describe(b)}.{detail}",
             (a[1],), other=[(path, f"line {line} {define}"),
                             (board_path, f"{describe(a)}; {describe(b)}")])

    usarts = {gate[0] for gate in gates}
    if len(usarts) != 1:
        return issues + ["ESP32 UART firmware gate absent or ambiguous"]
    usart, path, comment = gates[0]
    supported = [(part, mapping) for (prefix, peripheral), mapping in UART_LINK_PINS.items()
                 for part in parts if peripheral == usart and part.value.startswith(prefix)]
    if len(supported) != 1:
        return issues + [f"{path}: {usart} MCU is unsupported or ambiguous"]
    mcu, mapping = supported[0]
    esp = [part for part in parts if part is not mcu and candidates({"RXD0"}, on=part)
           and candidates({"TXD0"}, on=part)]
    if len(esp) != 1:
        return issues + [f"{path}: {usart} ESP peer is missing or ambiguous"]
    pin_sets = [candidates({mapping["RX"]}, on=mcu), candidates({"TXD0"}, on=esp[0]),
                candidates({mapping["TX"]}, on=mcu), candidates({"RXD0"}, on=esp[0])]
    if any(len(group) != 1 for group in pin_sets):
        return issues + [f"{path}: {usart} UART pins are missing or ambiguous"]
    rx, tx_peer, tx, rx_peer = (group[0] for group in pin_sets)
    pairs = [(rx, tx_peer), (tx, rx_peer)]
    if all(net(a) == net(b) and connected(a) and connected(b) for a, b in pairs):
        return issues
    detail = ""
    endpoints = (rx, tx_peer, tx, rx_peer)
    branches = [members.get(net(q), set()) - {(q[0].reference, q[1].number)} for q in endpoints]
    if all(len(branch) == 1 for branch in branches):
        connector_pads = [next(iter(branch)) for branch in branches]
        refs = {ref for ref, _ in connector_pads}
        if len(refs) == 1:
            ref = connector_pads[0][0]
            footprint = footprints[ref]
            if footprint.library.split(":")[0].lower().startswith("connector"):
                detail = f" The only meeting point is {ref}, pins " + ", ".join(
                    sorted({pad for _, pad in connector_pads}, key=lambda p: (len(p), p))) + "."
    wiring = "; ".join(f"{describe(a)} must reach {describe(b)}" for a, b in pairs)
    emit("firmware", mcu, f"{path}: {comment}. UART cross-connection mismatch: {wiring}.{detail}",
         (rx[1], tx[1]), other=[(path, comment), (board_path, wiring)])
    return issues


_BOM_FILE = re.compile(r"(?i)bom[^/]*\.(csv|tsv)$")
_EXCLUSION_FILE = re.compile(r"(?i)(?:hand-solder|hand_solder|dnp)[^/]*\.(csv|tsv)")


def _reference_column_refs(data, path):
    """Read the assembly reference column, or return None if absent."""
    rows = list(csv.DictReader(
        io.StringIO(data.decode("utf-8-sig", errors="replace")),
        delimiter="\t" if path.lower().endswith(".tsv") else ",",
        strict=True,
    ))
    if not rows:
        return None
    col = next(
        (
            k for k in rows[0]
            if k and k.lower() in {"designator", "reference", "references", "ref", "refs"}
        ),
        None,
    )
    if col is None:
        return None
    refs = set(re.findall(
        r"\b[A-Z]+\d+\b", " ".join(row.get(col, "") or "" for row in rows)
    ))
    return refs, col


def _exclusion_refs(files, bom_path, assembly_refs):
    directory = posixpath.dirname(bom_path)
    excluded_refs = {}
    consulted = {}
    coverage_notes = []
    for path in sorted(files):
        if (
            posixpath.dirname(path) != directory
            or not _EXCLUSION_FILE.fullmatch(posixpath.basename(path))
        ):
            continue
        try:
            parsed = _reference_column_refs(files[path], path)
        except csv.Error:
            parsed = None
        if parsed is None:
            coverage_notes.append(
                f"exclusion list {path} unreadable or has no reference column — consulted for nothing"
            )
            continue
        refs, _ = parsed
        if not refs or len(refs & assembly_refs) / len(refs) < 0.8:
            coverage_notes.append(f"exclusion list {path} scope ambiguous")
            continue
        consulted[path] = len(refs)
        for ref in refs:
            excluded_refs.setdefault(ref, path)
    return excluded_refs, consulted, coverage_notes


def _ground_plane(board, path, emit):
    def ground_net(net):
        return bool(net and _GROUND_NAME.fullmatch(net.rsplit("/", 1)[-1]))

    copper = [zone for zone in board.zones
              if not zone.keepout and any(layer.endswith(".Cu") for layer in zone.layers)]
    ground_count = sum(ground_net(zone.net) for zone in copper)
    has_ground_net = any(ground_net(zone.net) for zone in board.zones) or any(
        ground_net(net)
        for footprint in board.footprints
        for nets in footprint.pads.values()
        for net in nets
    )
    layers = sorted({layer for zone in copper for layer in zone.layers if layer.endswith(".Cu")})
    basename = posixpath.basename(path)
    consequence = (
        "A ground pour can provide a low-impedance return path and shielding. "
        "Route a GND pour or justify the trace-only ground."
    )
    message = None
    if not copper:
        message = (
            f"No copper zones on {basename}: this board has no copper pour at all — no ground plane. "
            f"0 copper zones across {len(board.footprints)} footprints. {consequence}"
        )
    elif not ground_count and has_ground_net:
        nets = sorted({zone.net or "(no net)" for zone in copper})
        names = ", ".join(nets[:5])
        if len(nets) > 5:
            names += f" and {len(nets) - 5} more"
        message = (
            f"No copper zone is tied to GND on {basename}: {len(copper)} copper "
            f"zone(s) on {names}, none on a ground net. {consequence}"
        )
    if message:
        emit("ground_plane", Part("", "", "", "", path, {}, True, True), message,
             separator="", other=[(path, "board copper zones")])
    detail = (
        f"Copper zones: {len(copper)} on {', '.join(layers) or 'no copper layers'} "
        f"({ground_count} on GND); {len(board.zones) + board.zones_skipped} zone forms, "
        f"{board.zones_skipped} skipped as unparseable; {len(board.zones)} parsed for {path}"
    )
    if not has_ground_net:
        detail += "; no ground net on this board matches the predicate (has_ground_net=false)"
    return detail + "."


def _is_protection_device(part):
    return re.search(
        r"(?i)(ESD|TVS|transient.{0,20}suppress|surge.{0,20}protect)",
        part.symbol + " " + part.value + " " + part.properties.get("_symbol_description", ""),
    ) is not None


def _pin_stem(name):
    return name.rstrip("_0123456789")


def _dead_protection_devices(parts, peers, names, ground, board_path, board_references, emit):
    def net_name(part, pin):
        labels = names(pin.net)
        if labels:
            return ", ".join(labels)
        other_pins = sorted(
            (peer for peer in peers(pin)
             if (peer.path, peer.reference) != (part.path, part.reference)),
            key=lambda peer: (peer.reference, peer.number, peer.path),
        )

        def describe(peer):
            label = f"{peer.reference} pin {peer.number}"
            return f"{label} ({peer.name})" if peer.name else label

        named = [
            peer for peer in other_pins
            if _pin_stem(peer.name) and peer.name != "~"
        ]
        if named:
            return describe(max(named, key=lambda peer: (
                peer.kind not in {"passive", "unspecified"},
                len(_pin_stem(peer.name)),
            )))
        peer_list = ", ".join(map(describe, other_pins))
        return f"unlabeled (peers: {peer_list})" if peer_list else "unlabeled (no peer pins)"

    judged, skipped, fired = [], [], []
    for part in parts:
        if not _is_protection_device(part):
            continue
        locator = f"{part.reference} [{part.path}]"
        pins = part.pins
        if not part.fitted:
            skipped.append(f"{locator} (not fitted)")
            continue
        if len(pins) not in {2, 3}:
            skipped.append(f"{locator} ({len(pins)} graph pins, expected 2 or 3)")
            continue
        if len(pins) == 3:
            stems = [_pin_stem(pin.name) for pin in pins]
            if not all(stems) or len(set(stems)) != 2:
                reason = "pin names missing" if not all(stems) else "pin stems do not resolve a common terminal"
                skipped.append(f"{locator} ({reason})")
                continue
            terminals = [pin for pin, stem in zip(pins, stems) if stems.count(stem) == 1]
        else:
            terminals = pins

        judged.append(locator)
        floating = [pin for pin in terminals if len(peers(pin)) == 1]
        if not floating:
            continue
        fired.append(locator)
        terminal_text = ", ".join(f"pin {pin.number} {pin.name}".strip() for pin in floating)
        if len(pins) == 3:
            channels = [pin for pin in pins if pin is not floating[0]]
            channel_names = [net_name(part, pin) for pin in channels]
            return_net = next((name for pin, name in zip(channels, channel_names) if ground(pin.net)), "GND")
            message = (
                f"{part.value} has a floating common terminal ({terminal_text}). "
                f"Channel nets: {' and '.join(channel_names)}. No channel can conduct. "
                f"Connect the common terminal (pin {floating[0].number}) to the return net ({return_net})."
            )
        else:
            other_nets = [
                f"pin {pin.number} on {net_name(part, pin)}"
                for pin in pins if pin is not floating[0]
            ]
            message = (
                f"{part.value} cannot conduct with an unconnected terminal (floating: {terminal_text}). "
                f"Other terminal: {'; '.join(other_nets)}. Connect the floating terminal(s) to complete the protection path."
            )
        if board_path is None or (board_references is not None and part.reference not in board_references):
            message += " (no PCB footprint for this part — schematic-level defect)"
        emit("protection", part, message, floating)

    if judged or skipped:
        return (
            f"Judged: {', '.join(judged) or 'none'}. "
            f"Skipped: {', '.join(skipped) or 'none'}. "
            f"Fired: {', '.join(fired) or 'none'}."
        )
    return ""


def _record_ground_plane(board, board_path, emit, coverage):
    coverage.append(("", "ground_plane", _ground_plane(board, board_path, emit)))


def _board_parse_coverage(board_path, exc):
    return [
        _not_checked(board_path, "clock", f"PCB footprint inventory could not be parsed: {exc}"),
        _not_checked("", "ground_plane", f"{board_path} could not be parsed: {exc}"),
    ]


def _design_emitter(findings, coverage, seen):
    def emit(family, part, message, pins=(), other=(), *, separator=": "):
        if len(findings) >= 500:
            item = (
                "",
                "graph",
                "Not checked: electrical finding limit of 500 reached.",
            )
            if item not in coverage:
                coverage.append(item)
            return
        key = (family, part.path, part.reference, message)
        if key in seen:
            return
        seen.add(key)
        findings.append(
            dict(
                rule_id="electrical." + family,
                domain="schematic",
                status="verified",
                severity="warning",
                summary=f"{part.reference}{separator}{message}",
                lifecycle="present_at_head",
                sources=[
                    (
                        part.path,
                        f"{part.reference} ({part.value}) "
                        + ", ".join(f"pin {p.number} {p.name}" for p in pins),
                    ),
                    *other,
                ],
            )
        )

    return emit


def _footprint_geometry(footprint, part, board_path, emit, coverage):
    reference = footprint.reference
    if not reference:
        return
    board_only = part is None
    if board_only:
        part = Part(reference, footprint.library, "", footprint.library, board_path, {}, True, False)

    def skip(reason):
        coverage.append((board_path, "footprint", f"Not checked: {reference}: {reason}."))

    package = parse_package_name(footprint.library)
    match = lookup_mpn(part.properties)
    pattern = package.pattern if package else None
    mismatch = bool(match and pattern and pattern.checked_v1
                    and not package.agrees_with(match[1]))
    if pattern and not package.agrees_with(pattern) and not (match and match[1] == pattern):
        pattern = None
    if pattern is None or not pattern.checked_v1:
        reason = "package absent from the calibrated table"
        if package and package.token == "SOIC-8":
            reason = "SOIC-8 calibration gate unmet on the pinned revisions"
        elif pattern is not None:
            reason = f"{pattern.package} has no calibration instance"
        skip(reason)
    elif pattern.chip_centre_band is not None and reference.upper().startswith("J"):
        skip("jumper")
    else:
        reason = geometry_skip_reason(pattern, footprint.pad_geometry)
        if reason:
            skip(reason)
        measurements = list(geometry_checks(pattern, footprint.pad_geometry))
        if measurements:
            details = "; ".join(f"{measured} vs {limit}" for measured, limit in measurements)
            # A known MPN and a measured footprint can establish the same mismatch.
            if mismatch:
                mpn, expected, source = match
                details += (f"; {mpn} requires {expected.package}, footprint name "
                            f"declares {package.describe()} ({source})")
                mismatch = False
            emit(
                "footprint", part,
                f"{footprint.library} has {details} ({pattern.source}). "
                f"Assign or correct the {pattern.package} land pattern.",
                other=[(board_path, footprint.library)],
            )
    if mismatch:
        mpn, expected, source = match
        emit(
            "footprint", part,
            f"{mpn} requires {expected.package}, footprint name declares "
            f"{package.describe()} ({source}). Assign the datasheet package.",
            other=[(board_path, footprint.library)],
        )
    elif not board_only and match is None:
        skip("MPN absent from the datasheet table")
    elif match and package is None:
        skip("footprint name could not be resolved for the MPN check")


def _footprint_coverage(board_path, coverage):
    coverage.append((board_path, "footprint",
                     "Not checked: fine IPC pad dimensions and gaps, pin-1 and polarity, and BGA."))


def _analyze_design(
    files, paths=None, inventory_complete=True, instance_paths=None, root_schematics=(), bom_mpns=None
):
    """Pure entry point used by production and pinned-repository evaluation."""
    paths = set(paths or files)
    g = build(files, instance_paths=instance_paths)
    findings = []
    coverage = []
    seen = set()
    emit = _design_emitter(findings, coverage, seen)

    def peers(pin):
        return g.nets.get(pin.net, [])

    def names(net):
        return sorted(g.names.get(net, set()))

    def ground(net):
        return any(
            _GROUND_NAME.fullmatch(n)
            for n in [*names(net), *(p.name for p in g.nets.get(net, []))]
        )

    def voltage(net):
        if ground(net):
            return 0.0
        candidates = [volts(n) for n in names(net)]
        candidates += [
            volts(p.name)
            for p in g.nets.get(net, [])
            if p.kind in {"power_in", "power_out"}
        ]
        vals = {v for v in candidates if v is not None}
        if len(vals) == 1:
            return vals.pop()
        if any(VBUS_NAME.fullmatch(n) for n in names(net)) or any(
            VBUS_NAME.fullmatch(p.name) for p in g.nets.get(net, [])
        ):
            return 5.0
        return None

    board_references = None
    board_by_reference = {}
    board_path = next((p for p in files if p.endswith(".kicad_pcb")), None)
    if board_path and g.parts:
        from extrude.parse.kicad_pcb import parse_board

        try:
            board = parse_board(files[board_path])
            board_footprints = board.footprints
            _record_ground_plane(board, board_path, emit, coverage)
            board_by_reference = {p.reference: p for p in board_footprints}
            board_references = set(board_by_reference)
            electrical_board_refs = {p.reference for p in board_footprints if p.pads}
            _footprint_coverage(board_path, coverage)
        except ValueError as exc:
            coverage.extend(_board_parse_coverage(board_path, exc))
    if board_references is not None:
        physical = [p for p in g.parts if not p.reference.startswith("#")
                    and p.properties.get("_on_board", "True") == "True"]
        fitted_physical = [p for p in physical if p.fitted]
        present = len({p.reference for p in fitted_physical if p.reference in board_references})
        total = len(fitted_physical)
        if total > 0 and present / total < MIN_ASSEMBLY_REFERENCE_FRACTION:
            root = root_schematics[0] if len(root_schematics) == 1 else board_path
            coverage.append((
                board_path,
                "assembly",
                f"Not checked: {root} schematic covers more hardware than the paired board "
                f"({present} of {total} fitted references present on {board_path}); "
                "split/multi-board design — assembly comparison skipped.",
            ))
        else:
            for part in physical:
                if part.fitted and part.reference not in board_references:
                    emit("assembly", part,
                         f"is in the schematic{' and marked for BOM inclusion' if part.in_bom else ''} but has no footprint on the paired board — {part.value or 'this component'} cannot be assembled, so its circuit function is absent. Restore the footprint or reconcile the schematic and assembly intent.",
                         other=[(board_path, "footprint inventory: reference absent")])
            # Missing library definitions must not become false PCB-only accusations.
            if not g.issues and inventory_complete:
                schematic_refs = {p.reference for p in g.parts}
                from extrude.electrical_graph import Part
                skipped_refs = []
                for ref in sorted(electrical_board_refs - schematic_refs - {None, ""}):
                    if "**" in ref:
                        skipped_refs.append(ref)
                        continue
                    emit("assembly", Part(ref, "", "", "", board_path, {}, True, True),
                         "has a PCB footprint but no symbol in the paired schematic — its connectivity and BOM intent are unrepresented. Reconcile the board and schematic.")
                if skipped_refs:
                    coverage.append((
                        board_path,
                        "assembly",
                        f"Skipped {len(skipped_refs)} placeholder footprint(s) ({', '.join(skipped_refs)}): "
                        "un-annotated, no schematic symbol expected.",
                    ))
            coverage.append((board_path, "assembly", "Compared paired schematic and PCB component inventories."))
    byref = {(p.path, p.reference): p for p in g.parts}
    resistors = [
        p
        for p in g.parts
        if _designator(p.reference).startswith("R")
        and len(p.pins) == 2
        and p.fitted
        and resistance(p.value) is not None
        and resistance(p.value) > 0
    ]

    resistor_keys = {(p.path, p.reference) for p in resistors}

    def opposite(part, net):
        return next((p.net for p in part.pins if p.net != net), None)

    def supply(net):
        return (voltage(net) or 0) > 0 or any(
            re.fullmatch(r"(?i)(VCC|VDD|VDDA|VDDIO|VCCIO|VCCA|VSYS)", n)
            for n in [
                *names(net),
                *(
                    p.name
                    for p in g.nets.get(net, [])
                    if p.kind in {"power_in", "power_out"}
                ),
            ]
        )

    def pullup(net):
        return any(
            any(p.net == net for p in r.pins) and supply(opposite(r, net))
            for r in resistors
        )

    active_kinds = {
        "input", "output", "bidirectional", "tri_state", "open_collector", "open_emitter",
    }

    def bus_devices(net):
        return {
            (pin.path, pin.reference)
            for pin in g.nets.get(net, [])
            if pin.kind in active_kinds
        }

    footprint_units = {}
    if g.parts:
        firmware_issues = _firmware_crosscheck(files, g, board_by_reference, board_path, emit)
        coverage.append(("", "firmware", " | ".join(firmware_issues)
                         or "Checked explicit firmware pin bindings against paired PCB nets."))

    for part in g.parts:
        if (
            part.fitted
            and not part.reference.startswith("#")
            and part.properties.get("_on_board", "True") == "True"
            and part.reference in board_by_reference
        ):
            footprint_units.setdefault(part.reference, []).append(part)
    passive_value = {"R": resistance, "C": capacitance, "L": inductance}

    for part in g.parts:
        if part.reference.startswith("#"):
            continue
        pins = part.pins
        units = footprint_units.get(part.reference)
        if units and units[0] is part:
            footprint = board_by_reference[part.reference]
            _footprint_geometry(footprint, part, board_path, emit, coverage)
            copper_numbers = footprint.copper_pad_numbers
            pad_count = len(copper_numbers)
            parse_value = passive_value.get(_designator(part.reference)[:1])
            symbol_pins = [pin for unit in units for pin in unit.pins]
            if (
                parse_value is not None
                and len(symbol_pins) == 2
                and parse_value(part.value) is not None
                and pad_count >= 4
                and pad_count >= 2 * len(symbol_pins)
            ):
                unused = sorted(
                    number for number, nets in footprint.pads.items()
                    if number in copper_numbers and all(net is None for net in nets)
                )
                if len(unused) >= 2:
                    numbers = ", ".join(unused)
                    emit(
                        "footprint", part,
                        f"is a 2-pin {part.value} in a {footprint.library} footprint "
                        f"with {pad_count} pads; pads {numbers} have no net. A plain "
                        f"2-pin part does not need a {pad_count}-pad package — check the "
                        "footprint assignment (wrong package, or a multi-function part was intended).",
                        symbol_pins, [(board_path, f"{footprint.library}, no-net pads {numbers}")],
                        separator=" ",
                    )
            if pad_count:
                connected = {}
                for pin in symbol_pins:
                    name = pin.name.upper()
                    if (
                        pin.kind not in {"no_connect", "shield"}
                        and name not in {"NC", "DNC", "N/C"}
                        and not re.fullmatch(r"SH(?:IELD(?:__\d+)?|\d+)?", name)
                        and (names(pin.net) or any(
                            (peer.reference, peer.number) != (pin.reference, pin.number)
                            for peer in peers(pin)
                        ))
                    ):
                        connected.setdefault(pin.number, pin)
                if len(connected) > pad_count:
                    excess = [connected[number] for number in sorted(connected.keys() - copper_numbers)]
                    missing = ", ".join(f"{pin.number} {pin.name}".strip() for pin in excess)
                    emit(
                        "footprint", part,
                        f"symbol has {len(connected)} connected pins but its {footprint.library} "
                        f"footprint has only {pad_count} pads. Pins {missing} have no pad — "
                        "check the footprint assignment (wrong package, or pins were meant to be unconnected).",
                        excess, [(board_path, footprint.library)], separator=" ",
                    )
        # Connector identities and pin functions are read from the embedded symbol.
        usb_c = {"CC1", "CC2"} <= {p.name for p in pins}
        usb = (
            "USB" in part.symbol.upper()
            and any(p.name in {"D+", "D-", "DP", "DM"} for p in pins)
        ) or usb_c
        if usb:
            for p in pins:
                if p.name in {"CC1", "CC2"}:
                    rd = [
                        r
                        for r in resistors
                        if any(q.net == p.net for q in r.pins)
                        and ground(opposite(r, p.net))
                        and 4080 <= resistance(r.value) <= 6120
                    ]
                    if not rd:
                        attached = ", ".join(
                            f"{q.reference} {q.name}"
                            for q in peers(p)
                            if q.reference != part.reference
                        )
                        emit(
                            "usb",
                            part,
                            f'{p.name} has no independent 5.1kΩ Rd to GND for a USB-C sink; connected to {attached or "no load"}. Fit separate Rd resistors and remove non-CC connections.',
                            [p],
                        )
                if p.name in {"D+", "D-", "DP", "DM"}:
                    uart = [
                        q
                        for q in peers(p)
                        if re.search(
                            r"(?i)(U[0-9]?TXD|U[0-9]?RXD|UART|TXD[0-9]?|RXD[0-9]?)",
                            q.name,
                        )
                    ]
                    # A USB/UART bridge's USB pins are fine; its UART pins aren't.
                    for q in uart:
                        emit(
                            "usb",
                            part,
                            f"{p.name} routes to {q.reference} pin {q.number} {q.name}, a UART function rather than a USB data pin. Route the pair to documented native USB D+/D- pins or a USB bridge.",
                            [p, q],
                        )
            data = [p for p in pins if p.name in {"D+", "D-", "DP", "DM"}]
            protected = any(
                _is_protection_device(byref[q.path, q.reference])
                for p in data
                for q in peers(p)
                if q.reference != part.reference
            )
            if data and not protected:
                # Absence is a protection review, not proof of electrical failure.
                emit(
                    "protection",
                    part,
                    "D+/D- have no identifiable external ESD protection in this schematic. Add a suitable low-capacitance ESD array or document integrated protection.",
                    data,
                )
                findings[-1]["status"] = "suggestion"
            if part.fitted:
                shield = [
                    p
                    for p in pins
                    if p.name.upper() in {"SHIELD", "SH", "S"}
                    or re.fullmatch(r"SHIELD(__\d+)?|SH\d+", p.name.upper())
                ]
                unconnected = [p for p in shield if len(peers(p)) == 1]
                if unconnected:
                    numbers = ", ".join(p.number for p in unconnected)
                    connector = "USB-C" if usb_c else "USB"
                    emit(
                        "usb_shield",
                        part,
                        f"{connector} shield pins {numbers} are unconnected — "
                        "the connector shell has no ground path. Provide an intentional "
                        "chassis/ground termination (direct GND, or an RC termination).",
                        unconnected,
                    )
                elif usb_c and not shield:
                    coverage.append((
                        part.path,
                        "usb_shield",
                        f"Not checked: {part.reference} USB-C connector has no shield pin "
                        "in its symbol; shield termination cannot be evaluated from the schematic.",
                    ))
            if part.fitted and board_references is not None:
                footprint = board_by_reference.get(part.reference)
                if footprint is None:
                    coverage.append((
                        board_path,
                        "usb_shield_pcb",
                        f"Not checked: {part.reference} USB connector has no paired PCB footprint; "
                        "shield-tab termination cannot be evaluated from the board.",
                    ))
                else:
                    floating = sum(
                        pad.type == "thru_hole"
                        and (pad.net is None or pad.net.startswith("unconnected-"))
                        for pad in footprint.unnumbered_pads
                    )
                    if floating:
                        connector = "USB-C" if usb_c else "USB"
                        tabs = "tab has" if floating == 1 else "tabs have"
                        emit(
                            "usb_shield_pcb",
                            part,
                            f"{connector} connector shell has no ground path on the PCB — "
                            f"{floating} thru-hole shield {tabs} no net. Provide an intentional "
                            "chassis/ground termination (direct GND, or an RC termination).",
                            other=[(board_path, f"{part.reference}: {floating} floating thru-hole shield tabs")],
                        )
        if (
            part.reference.startswith("J")
            and re.search(r"(?i)(TRRS|Jack|Connector)", part.symbol)
            and re.search(r"(?i)(Resistor|\bR_\d)", part.footprint)
        ):
            emit(
                "assembly",
                part,
                f"connector symbol has resistor footprint {part.footprint}; its pads/mechanics cannot implement this jack. Assign the connector footprint.",
                pins,
            )
        # Regulator symbol/value discrepancies are evidence, not guessed MPN limits.
        if (
            "Regulator" in part.symbol
            and part.value not in part.symbol
            and re.split(r"[-_0-9]", part.value)[0].upper()
            != re.split(r"[-_0-9]", part.symbol.split(":")[-1])[0].upper()
        ):
            emit(
                "assembly",
                part,
                f'symbol {part.symbol} ({part.properties.get("_symbol_description", "output unspecified")}) disagrees with fitted Value {part.value}; output voltage and pin compatibility are not established. Use the fitted regulator symbol and verify its documented output.',
                pins,
            )
        if part.reference.startswith("C") and len(pins) == 2 and part.fitted:
            rating = _capacitor_voltage_rating(part)
            if rating is None:
                coverage.append((
                    part.path,
                    "capacitor",
                    f"Not checked: {part.reference} capacitor voltage rating could not be determined from its value",
                ))
            a, b = (voltage(p.net) for p in pins)
            if rating and a is not None and b is not None and abs(a - b) > 0.7 * rating:
                emit(
                    "capacitor",
                    part,
                    f"{part.value} sees {abs(a-b):g}V ({100*abs(a-b)/rating:.1f}% of {rating:g}V rating), above the 70% derating limit. Select a higher voltage rating.",
                    pins,
                )
        if (
            "Regulator" in part.symbol
            and part.value not in part.symbol
            and re.split(r"[-_0-9]", part.value)[0].upper()
            != re.split(r"[-_0-9]", part.symbol.split(":")[-1])[0].upper()
        ):
            declared = output_voltage(part.properties.get("_symbol_description", ""))
            outputs = [p for p in pins if p.kind == "power_out"]
            for p in outputs:
                nominal = voltage(p.net)
                if declared and nominal and abs(declared - nominal) > 0.05:
                    emit(
                        "assembly",
                        part,
                        f"symbol specifies {declared:g}V output but fitted Value is {part.value} and output pin {p.number} {p.name} is on a {nominal:g}V net. The symbol and intended fitted output disagree. Select the fitted part symbol and verify its output and pinout.",
                        [p],
                    )
        is_crystal = "Crystal" in part.symbol
        if is_crystal and (part.dnp or _is_dnp_value(part.value)):
            coverage.append(
                (
                    part.path,
                    "clock",
                    f"Not checked: {part.reference} is marked not fitted; internal-clock "
                    "configuration assumed - crystal and load capacitors not judged.",
                )
            )
        elif is_crystal:
            if board_references is not None and part.reference not in board_references:
                emit(
                    "clock",
                    part,
                    "crystal is present in the schematic but its footprint is absent from the paired PCB. Add the crystal footprint or document the alternative clock source.",
                    pins,
                    [(board_path, part.reference)],
                )
            caps = [
                c
                for c in g.parts
                if c.reference.startswith("C")
                and any(ground(q.net) for q in c.pins)
                and any(
                    p.net == q.net and not ground(p.net) for p in pins for q in c.pins
                )
            ]
            absent = [
                c.reference
                for c in caps
                if not c.fitted or not re.search(r"\d", c.value)
            ]
            if not part.in_bom or not part.fitted or not part.footprint:
                emit(
                    "clock",
                    part,
                    f'crystal assembly is incomplete: BOM included={part.in_bom}, fitted={part.fitted}, footprint={part.footprint or "missing"}; missing/unvalued/DNP load capacitors: {", ".join(absent) or ("not both present" if len(caps)<2 else "none")}. Fit the crystal and specified load capacitors, or document an internal-clock configuration.',
                    pins,
                )
            elif absent or len(caps) < 2:
                coverage.append(
                    (
                        part.path,
                        "clock",
                        f"Not checked: {part.reference} has optional/unvalued external load capacitors; integrated load capacitance must be checked in the oscillator documentation before a defect verdict.",
                    )
                )
            elif len(caps) == 2:
                cl = CRYSTAL_LOAD_CL.get(_normalise_mpn(part.value))
                if cl is None:
                    coverage.append(
                        (
                            part.path,
                            "clock_load",
                            f"Not checked: {part.reference} crystal load capacitance cannot be evaluated — load capacitance (CL) is not known for {part.value}; add the part to the crystal load-capacitance table with a datasheet reference.",
                        )
                    )
                else:
                    c1, c2 = (capacitance(cap.value) for cap in caps)
                    if c1 is None or c2 is None or c1 + c2 == 0:
                        coverage.append(
                            (
                                part.path,
                                "clock_load",
                                f"Not checked: {part.reference} crystal load capacitance cannot be evaluated from the fitted capacitor values.",
                            )
                        )
                    else:
                        series = c1 * c2 / (c1 + c2)
                        effective = series + CRYSTAL_STRAY_CAPACITANCE
                        if effective < 0.8 * cl:
                            cap_values = " + ".join(
                                f"{cap.reference} {cap.value}"
                                for cap in sorted(caps, key=lambda cap: cap.reference)
                            )
                            suggested = 2 * (cl - CRYSTAL_STRAY_CAPACITANCE)
                            emit(
                                "clock_load",
                                part,
                                f"{part.value}: fitted load capacitors {cap_values} give an effective load of "
                                f"~{effective * 1e12:g} pF (series {series * 1e12:g} pF + "
                                f"{CRYSTAL_STRAY_CAPACITANCE * 1e12:g} pF stray) against the crystal's "
                                f"specified {cl * 1e12:g} pF load capacitance — the crystal is underloaded "
                                "and will run off-frequency, with reduced start-up margin. "
                                f"Fit ~{suggested * 1e12:g} pF load capacitors (2 × (CL − stray)) "
                                "or a crystal specified for the fitted capacitance.",
                                pins,
                                separator=" ",
                            )
            else:
                coverage.append(
                    (
                        part.path,
                        "clock_load",
                        f"Not checked: {part.reference} has {len(caps)} load capacitors on its nets; the two-capacitor load calculation does not apply.",
                    )
                )
        roles = {p.name.upper(): p for p in pins}
        if {"B", "E", "C"} <= roles.keys():
            b, e = roles["B"], roles["E"]
            drivers = []
            for r in resistors:
                if any(p.net == e.net for p in r.pins):
                    drivers += [
                        p
                        for p in g.nets.get(opposite(r, e.net), [])
                        if p.kind in {"output", "bidirectional"}
                    ]
            if (
                ground(b.net)
                and drivers
                and "NPN" in part.properties.get("_symbol_description", "").upper()
            ):
                emit(
                    "switch",
                    part,
                    f'base B is grounded while emitter E is driven through a resistor by {", ".join(p.reference+" "+p.name for p in drivers)}. This reverses the usual low-side switch drive and cannot forward-bias an NPN base-emitter junction from a positive GPIO. Connect emitter to GND and drive base through the resistor after verifying transistor polarity.',
                    [b, e, *drivers],
                )
        for p in pins:
            signal = "/".join([p.name, *names(p.net)])
            net_names = "/".join(names(p.net))
            spi = re.search(r"(?i)(?:SPI|I2S|(?:^|[_/ -])(?:SCK|MOSI|MISO)(?:$|[_/ -]))", signal)
            protocol = re.search(r"(?i)(I2C|SMBUS|DDC|(?:^|[_/ -])SDA(?:$|[_/ -])|(?:^|[_/ -])SCL(?:$|[_/ -]))", net_names)
            open_drain = any(q.kind == "open_collector" for q in peers(p))
            if (protocol or open_drain) and not spi and re.search(
                r"(?i)(SDA|SCL|DATA|CLK|CLOCK)", signal
            ) and not pullup(p.net):
                # Only one report per physical net.
                key = ("pullup", p.net)
                if key not in seen:
                    seen.add(key)
                    devices = bus_devices(p.net)
                    if len(devices) < 2:
                        refs = ", ".join(ref for _, ref in sorted(devices)) or "none"
                        coverage.append(
                            (
                                part.path,
                                "pullup",
                                f"Not checked: {net_names or p.name} is not an on-board I2C bus "
                                f"({len(devices)} active device(s): {refs}); "
                                "pull-ups, if needed, live on the connected module.",
                            )
                        )
                        continue
                    emit(
                        "pullup",
                        part,
                        f"{p.name} ({signal}) has no external pull-up to a known supply. I2C/DDC open-drain signaling requires pull-ups; fit them or document pull-ups on the connected module.",
                        [p],
                    )
                    findings[-1]["status"] = "suggestion"
        # Reset/strap requirements are explicit semantics, not GPIO numbers.
        for p in pins:
            if p.kind == "input" and re.fullmatch(
                r"(?i)(?:~\{)?(?:N?RST|RESET_N|NRESET|BOOT)(?:\})?", p.name
            ):
                if not pullup(p.net) and part.properties.get(
                    "InternalPullup", ""
                ).lower() not in {"yes", "true", "1"}:
                    coverage.append(
                        (
                            part.path,
                            "pullup",
                            f"Not checked: {part.reference} pin {p.number} {p.name} has no external pull-up; datasheet/internal pull-up and strap polarity are required before a verdict.",
                        )
                    )
        # Shunt-reference/comparator polarity needs sourced operating limits.
        # Never substitute a familiar chip's threshold for absent metadata.
        if {"REF", "K", "A"} <= roles.keys():
            ref, k, a = roles["REF"], roles["K"], roles["A"]
            threshold = volts(part.properties.get("ReferenceVoltage", ""))
            healthy = volts(part.properties.get("HealthyVoltage", ""))
            low = volts(part.properties.get("LowVoltage", ""))
            active = part.properties.get("EnableActiveHigh", "").lower()
            branches = [r for r in resistors if any(p.net == ref.net for p in r.pins)]
            lower = [r for r in branches if ground(opposite(r, ref.net))]
            upper = [r for r in branches if not ground(opposite(r, ref.net))]
            if (
                all(v is not None for v in (threshold, healthy, low))
                and len(lower) == len(upper) == 1
                and ground(a.net)
                and active in {"yes", "true", "1", "no", "false", "0"}
            ):
                ratio = resistance(lower[0].value) / (
                    resistance(lower[0].value) + resistance(upper[0].value)
                )
                healthy_high = healthy * ratio < threshold
                low_high = low * ratio < threshold
                enabled_high = active in {"yes", "true", "1"}
                if healthy_high != enabled_high or low_high == enabled_high:
                    emit(
                        "polarity",
                        part,
                        f'REF divider ratio {ratio:.4g} with {threshold:g}V reference makes K {"released/high" if healthy_high else "sinking/low"} at healthy {healthy:g}V and {"released/high" if low_high else "sinking/low"} at low {low:g}V. This inverts the declared enable polarity. Reverse the sense/enable logic and verify sink and enable thresholds.',
                        [ref, k, a],
                        [
                            (
                                part.path,
                                "ReferenceVoltage, HealthyVoltage, LowVoltage, EnableActiveHigh",
                            )
                        ],
                    )
            else:
                coverage.append(
                    (
                        part.path,
                        "polarity",
                        f"Not checked: {part.reference} REF/K/A polarity requires ReferenceVoltage, HealthyVoltage, LowVoltage and EnableActiveHigh metadata plus a resolved divider. No cutoff verdict is inferred.",
                    )
                )
        # Functional clock/reference checks use pin names, never component IDs.
        for p in pins:
            if (
                p.name.upper() in {"SCKI", "MCLK", "MCLK_IN", "CLKIN"}
                and p.kind == "input"
                and len(peers(p)) == 1
            ):
                emit(
                    "clock",
                    part,
                    f"pin {p.number} {p.name} clock input is floating; there is no clock source connected. Connect the required clock or document an internal-clock mode.",
                    [p],
                )
            if (
                p.name.upper() in {"VREF", "REFIN", "VREF_IN"}
                and p.kind == "power_in"
                and len(peers(p)) == 1
            ):
                emit(
                    "clock",
                    part,
                    f"pin {p.number} {p.name} reference is floating with no reference source or bypass network. Connect the reference circuit required by the datasheet.",
                    [p],
                )
        # Read literal I2S pin assignments, retaining source lines and refusing
        # ambiguous declarations. This does not execute or preprocess firmware.
        audio_roles = {
            "LRCK": "ws_io_num",
            "LRCLK": "ws_io_num",
            "WS": "ws_io_num",
            "BCK": "bck_io_num",
            "BCLK": "bck_io_num",
        }
        for source, data in files.items():
            if not source.endswith((".ino", ".c", ".cpp", ".h")):
                continue
            text = data.decode("utf-8-sig", errors="replace")
            text = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)
            for p in pins:
                role = audio_roles.get(p.name.upper())
                if not role:
                    continue
                values = re.findall(
                    r"\." + role + r"\s*=\s*(?:GPIO_NUM_)?(\d+)\s*[,}]", text
                )
                gpios = [
                    (q, re.search(r"(?:GPIO|IO)(\d+)(?:/|$)", q.name))
                    for q in peers(p)
                    if q.reference != part.reference
                ]
                gpios = [(q, m[1]) for q, m in gpios if m]
                if len(values) == len(gpios) == 1 and values[0] != gpios[0][1]:
                    q, actual = gpios[0]
                    emit(
                        "firmware",
                        part,
                        f"{p.name} connects to {q.reference} {q.name} (GPIO{actual}), but firmware {role} selects GPIO{values[0]}. Set {role} to {actual} or correct the wiring.",
                        [p, q],
                        [(source, role)],
                    )
            clocks = [
                p for p in pins if p.name.upper() in {"LRCK", "LRCLK", "BCK", "BCLK"}
            ]
            if (
                len(clocks) >= 2
                and "I2S_MODE_SLAVE" in text
                and "I2S_MODE_MASTER" not in text
            ):
                if all(not any(q.kind == "output" for q in peers(p)) for p in clocks):
                    emit(
                        "clock",
                        part,
                        "BCK/LRCK have no established clock master: firmware explicitly configures I2S_MODE_SLAVE and the schematic shows no output-type clock driver. Configure and verify one clock master and its source.",
                        clocks,
                        [(source, "I2S_MODE_SLAVE")],
                    )
                    findings[-1]["status"] = "suggestion"
        # ADC divider limits use an explicitly connected reference/supply pin.
        for p in pins:
            if "ADC" not in p.name.upper() or "REF" in p.name.upper():
                continue
            branches = [r for r in resistors if any(q.net == p.net for q in r.pins)]
            lows = [r for r in branches if ground(opposite(r, p.net))]
            highs = [r for r in branches if (voltage(opposite(r, p.net)) or 0) > 0]
            refs = [
                voltage(q.net)
                for q in pins
                if re.search(r"(?i)(ADC.?VREF|VREF|3V3|VDDA)", q.name)
            ]
            refs += [
                volts(part.properties.get(k, ""))
                for k in ("ADCReferenceVoltage", "PinMaxVoltage")
            ]
            refs = [v for v in refs if v is not None and v > 0]
            if len(lows) == len(highs) == 1 and refs:
                lo, hi = lows[0], highs[0]
                source = opposite(hi, p.net)
                vin = voltage(source)
                if any("VBUS" in n.upper() for n in names(source)) or any(
                    VBUS_NAME.fullmatch(q.name) for q in g.nets.get(source, [])
                ):
                    vin = 5.25
                out = (
                    vin
                    * resistance(lo.value)
                    / (resistance(lo.value) + resistance(hi.value))
                )
                if out > min(refs):
                    emit(
                        "divider",
                        part,
                        f"pin {p.number} {p.name} divider {hi.reference}={hi.value}/{lo.reference}={lo.value} produces {out:.2f}V at {vin:g}V input, above the declared {min(refs):g}V ADC reference/supply. Change the divider ratio and check pin absolute maximum in the datasheet.",
                        [p],
                        [(hi.path, hi.reference), (lo.path, lo.reference)],
                    )
    # Trace series resistors; pull resistors to supplies establish bias, not a
    # protocol master. Passive connector pins and bidirectional pins are unknown
    # possible external sources, so report uncertainty rather than an absence.
    if g.issues or not inventory_complete:
        coverage.append(("", "undriven", "Not checked: incomplete schematic graph cannot establish absence of a driver."))
    for net, connected in ([] if g.issues or not inventory_complete else g.nets.items()):
        label = "/".join(names(net))
        loads = [p for p in connected if p.kind == "input"]
        bus_signal = re.search(r"(?i)(SPI|MOSI|MISO|(?:^|[_/ -])(?:SCK|SCLK|CS|DC)(?:$|[_/ -]))", label)
        if not loads or (len(loads) < 2 and not bus_signal) or ground(net) or supply(net):
            continue
        reached, pending, terminals = set(), [net], []
        biased = False
        while pending and len(reached) < 256:
            current = pending.pop()
            if current in reached:
                continue
            reached.add(current)
            for pin in g.nets.get(current, []):
                owner = byref[(pin.path, pin.reference)]
                if (pin.path, pin.reference) in resistor_keys:
                    other = opposite(owner, current)
                    if other is not None:
                        if ground(other) or supply(other):
                            biased = True
                        else:
                            pending.append(other)
                else:
                    terminals.append(pin)
        if biased and not bus_signal:
            continue  # Static enable/strap/divider levels can be resistor driven.
        if pending or not terminals or any(p.kind != "input" for p in terminals):
            continue
        # Standalone multi-input nets and named bus control inputs are supported;
        # isolated generic inputs need design intent (NC/optional pins).
        part = byref[(loads[0].path, loads[0].reference)]
        emit("undriven", part,
             f"net {label or '(unnamed)'} has only input loads and no driver/master: "
             + ", ".join(f"{p.reference} pin {p.number} {p.name}" for p in terminals)
             + ". These inputs have no signal source. Connect a driver/master or document the external source.",
             loads, [(p.path, f"{p.reference} pin {p.number} {p.name}") for p in terminals])
    bom_parts = {part.reference.upper(): part for part in g.parts}
    # BOM absence is only asserted for a recognized, explicit reference column.
    for path, data in files.items():
        if not _BOM_FILE.search(path):
            continue
        try:
            parsed = _reference_column_refs(data, path)
        except csv.Error as exc:
            coverage.append(_not_checked(path, "assembly", exc))
            continue
        if parsed is None:
            continue
        refs, col = parsed
        assembly_refs = {
            p.reference for p in g.parts if not p.reference.startswith("#")
        }
        if not refs or len(refs & assembly_refs) / len(refs) < 0.8:
            coverage.append(
                (path, "assembly", "Not checked: BOM assembly scope is ambiguous.")
            )
            continue
        if board_references is not None:
            from extrude.electrical_graph import Part
            for ref in sorted(refs - assembly_refs - board_references):
                emit("assembly", Part(ref, "", "", "", path, {}, True, True),
                     "is listed in the scoped BOM but has no footprint on the paired board — the listed component cannot be assembled. Reconcile the BOM and PCB.",
                     other=[(board_path, "footprint inventory: reference absent")])
        excluded_refs, consulted, notes = _exclusion_refs(files, path, assembly_refs)
        if bom_mpns is not None:
            bom_findings, bom_coverage, mpns = analyze_bom(
                path, data, bom_parts, excluded_refs,
                {"resistance": resistance, "capacitance": capacitance},
            )
            findings.extend(bom_findings)
            coverage.extend(bom_coverage)
            bom_mpns.update(mpns)
        coverage.extend((path, "assembly", note) for note in notes)
        suppressed = {source: set() for source in consulted}
        for part in g.parts:
            if (
                not part.reference.startswith("#")
                and part.in_bom
                and part.fitted
                and part.reference not in refs
            ):
                if part.reference in excluded_refs:
                    suppressed[excluded_refs[part.reference]].add(part.reference)
                    continue
                emit(
                    "assembly",
                    part,
                    f"is omitted from {path} reference column {col}. Add its fitted part or explicitly mark the assembly exclusion.",
                    other=[(path, col)],
                )
        if consulted:
            details = ", ".join(
                f"{source} ({count} refs, {len(suppressed[source])} suppressed)"
                for source, count in consulted.items()
            )
            coverage.append((path, "assembly", f"assembly exclusions consulted: {details}"))
    # The inventory contains files, so infer library directories from their parents.
    model_files = {
        path: data
        for path, data in files.items()
        if not g.parts and path.endswith((".kicad_pcb", ".kicad_mod"))
    }
    if model_files:
        project_dirs = sorted({
            posixpath.dirname(path) for path in paths if path.endswith(".kicad_pro")
        })
        library_roots = set()
        paths_by_lowercase = {}
        for path in sorted(paths):
            paths_by_lowercase.setdefault(path.lower(), path)
            directory = posixpath.dirname(path)
            while directory:
                parent, _, name = directory.rpartition("/")
                if name == "kicad-packages3D" or name.endswith(".pretty"):
                    library_roots.add(parent)
                directory = parent
        library_dirs = sorted(library_roots)
    for path, data in model_files.items():
        containing_dir = posixpath.dirname(path)
        candidate_dirs = [
            *project_dirs,
            *(posixpath.dirname(root) for root in root_schematics),
            containing_dir,
        ]
        ancestor = containing_dir
        while ancestor:
            ancestor = ancestor.rpartition("/")[0]
            candidate_dirs.append(ancestor)
        candidate_dirs.extend(library_dirs)
        text = data.decode("utf-8-sig", errors="replace")
        for model in re.findall(r'\(model\s+"([^"]+\.(?:step|stp))"', text, re.I):
            colon_prefix = re.match(r"^:[A-Za-z0-9_]+:", model)
            kiprjmod = model.startswith("${KIPRJMOD}/")
            if colon_prefix:
                relative = model[colon_prefix.end():]
            elif "$" in model and not kiprjmod:
                coverage.append(
                    (path, "models", "Not checked: external library model " + model)
                )
                continue
            else:
                relative = model.removeprefix("${KIPRJMOD}/")
                if relative.startswith("/") or re.match(r"^[A-Za-z]:", relative):
                    coverage.append(
                        (path, "models", "Not checked: absolute external model " + model)
                    )
                    continue
            bases = candidate_dirs if kiprjmod or colon_prefix else [containing_dir]
            targets = [posixpath.normpath(posixpath.join(base, relative)) for base in bases]
            if any(target in paths for target in targets):
                continue
            for target in targets:
                actual_path = paths_by_lowercase.get(target.lower())
                if actual_path is not None:
                    coverage.append(
                        (path, "models", f"model {model} resolves as {actual_path} with different case")
                    )
                    break
            else:
                if colon_prefix:
                    coverage.append(
                        (path, "models", "Not checked: external library model " + model)
                    )
                    continue
                target = targets[0]
                # PCB model blocks carry no ref directly; locate containing footprint.
                prefix = text[: text.find('(model "' + model)]
                refs = re.findall(
                    r'\((?:fp_text reference|property "Reference")\s+(?:locked\s+)?"([^"]+)"', prefix
                )
                ref = refs[-1] if refs else "model"
                from extrude.electrical_graph import Part

                emit(
                    "models",
                    Part(ref, "", "", "", path, {}, True, True),
                    f"referenced 3D STEP file {model} does not resolve at {target}. Correct the path/case or include the model.",
                    other=[(path, model)],
                )
    bulk_by_net = {}
    for part in g.parts:
        if not (part.fitted and _designator(part.reference).startswith("C") and len(part.pins) == 2):
            continue
        if (capacitance(part.value) or 0) < 1e-6:
            continue
        a, b = (pin.net for pin in part.pins)
        if a != b and ground(b):
            bulk_by_net.setdefault(a, []).append(part)
        if a != b and ground(a):
            bulk_by_net.setdefault(b, []).append(part)

    for part in g.parts:
        identifier = f"{part.value} {part.symbol}"
        if "1117" not in identifier or re.search(r"LDL1117|TLV1117LV", identifier, re.I):
            continue
        outputs = {}
        for pin in part.pins:
            if re.fullmatch(r"VO|VOUT|OUTPUT(?:_\d+)?|OUT", pin.name, re.I):
                outputs.setdefault(pin.net, pin)
        device = f"{part.reference} {part.value}"
        if not outputs:
            coverage.append((
                part.path, "ldo",
                f"Not checked: {device} has no identifiable output pin (VO/VOUT/OUTPUT); "
                "LDO output capacitance cannot be evaluated.",
            ))
        emitted = False
        for net, pin in outputs.items():
            net_name = "/".join(names(net)) or f"unnamed ({pin.name})"
            rail = f"{part.value} output {net_name}"
            caps = sorted(bulk_by_net.get(net, []), key=lambda cap: (cap.reference, cap.path))
            if not caps:
                coverage.append((
                    part.path, "ldo",
                    f"Not checked: {part.reference} {rail} has no fitted bulk (≥1 µF) output "
                    "capacitor in this schematic; output capacitance cannot be evaluated.",
                ))
                continue
            dielectrics = [_capacitor_dielectric(cap.footprint) for cap in caps]
            unknown = ", ".join(cap.reference for cap, dielectric in zip(caps, dielectrics)
                                if dielectric == "unknown")
            if unknown:
                coverage.append((
                    part.path, "ldo",
                    f"Not checked: {part.reference} {rail} has a bulk output capacitor of "
                    f"unknown dielectric ({unknown}); ceramic-only cannot be established.",
                ))
                continue
            if emitted or "polarized" in dielectrics:
                continue
            cap_list = ", ".join(f"{cap.reference} {cap.value}" for cap in caps)
            emit(
                "ldo", part,
                f"{rail}: fitted bulk output capacitance is ceramic-only ({cap_list}) — "
                "the 1117 family needs tantalum/electrolytic output capacitance with ESR in the "
                "0.3–22 Ω window (AMS1117: 22 µF solid tantalum; LM1117: ≥10 µF tantalum, "
                "ESR 0.3–22 Ω). Ceramic MLCC ESR is a few mΩ, below the window, and the loop "
                "can oscillate. Fit a tantalum or aluminium electrolytic bulk capacitor on "
                "this rail, or add series resistance, or use an LDO designed for ceramics.",
                (pin,),
                other=[(cap.path, f"{cap.reference} {cap.value} ({cap.footprint})") for cap in caps],
                separator=" ",
            )
            emitted = True

    def regulator_net_parts(net):
        return [
            part for key in dict.fromkeys((pin.path, pin.reference) for pin in g.nets.get(net, ()))
            if (part := byref.get(key)) is not None and fitted_on_board(part)
        ]

    def regulator_net_name(pin):
        # A paired pad supplies a display name; ties are determined by the schematic graph.
        aliases = names(pin.net)
        footprint = board_by_reference.get(pin.reference)
        if footprint:
            nets = set(footprint.pads.get(pin.number, ())) - {None, ""}
            if len(nets) == 1:
                (pcb_net,) = nets
                if not aliases or pcb_net.lstrip("/") in aliases or pcb_net in aliases:
                    return pcb_net
        return ", ".join(aliases) or "(unnamed net)"

    for part in g.parts:
        if not fitted_on_board(part):
            continue
        family = part.value.upper().split("-", 1)[0]
        limits = PIN_SUPPLY_LIMITS.get(family)
        if limits is None:
            if family.startswith("CP2102"):
                coverage.append((
                    part.path, "overvoltage",
                    f"Not checked: {part.reference} {part.value} supply limits are not tabulated; "
                    "pin voltages not judged.",
                ))
        else:
            for pin in part.pins:
                pin_name = pin.name.upper()
                if pin_name in limits:
                    op_min, op_max, abs_max = limits[pin_name]
                    v = voltage(pin.net)
                    if v is None:
                        coverage.append((
                            part.path, "overvoltage",
                            f"Not checked: {part.reference} {pin.name} net voltage is unknown; "
                            "overvoltage cannot be judged.",
                        ))
                    elif v > op_max:
                        emit(
                            "overvoltage", part,
                            f"pin {pin.number} {pin.name} is on a {v:g} V net; "
                            f"{family} {pin.name} is rated {op_min:g}–{op_max:g} V "
                            f"(absolute maximum {abs_max:g} V). Move the pin to a {op_max:g} V rail "
                            "or fit a regulator; verify against the datasheet.",
                            [pin],
                        )
                elif pin_name == "REGIN" and len(peers(pin)) == 1:
                    op_max = limits["VDD"][1]
                    emit(
                        "overvoltage", part,
                        f"pin {pin.number} REGIN is floating; tie REGIN to the {op_max:g} V rail "
                        "when VDD is externally powered to disable the internal regulator, per the datasheet.",
                        [pin],
                    )

        outputs = [pin for pin in part.pins if pin.name.upper() == "VDDOUT"]
        pll_pins = [pin for pin in part.pins if pin.name.upper() == "VDDPLL"]
        if not outputs or not pll_pins:
            continue
        core_pins = [pin for pin in part.pins if pin.name.upper() == "VDDCORE"]
        ties = [
            (pll, [pin for pin in (*outputs, *core_pins) if pin.net == pll.net])
            for pll in pll_pins
        ]
        ties = [(pll, tied) for pll, tied in ties if tied]
        if not ties:
            coverage.append((
                part.path, "regulator",
                f"Not checked: {part.reference} VDDPLL is on a separate net from VDDOUT/VDDCORE; "
                "the filter element's values are not judged.",
            ))
            continue

        details = []
        evidence_pins = []
        other_sources = []
        for pll, tied in ties:
            rail = regulator_net_name(pll)
            tied_names = []
            for name in ("VDDOUT", "VDDCORE"):
                numbers = sorted(
                    (pin.number for pin in tied if pin.name.upper() == name),
                    key=lambda number: (len(number), number),
                )
                if numbers:
                    label = "pin" if len(numbers) == 1 else "pins"
                    tied_names.append(f"{name} {label} {', '.join(numbers)}")
            details.append(
                f"pin {pll.number} VDDPLL is tied directly to the core rail {rail} "
                f"(shared with {' and '.join(tied_names)}) with no series filter element."
            )
            evidence_pins.extend([pll, *tied])

        details.append(
            "VDDPLL needs a decoupling/filtering RLC circuit (AT03463 SAM4S Schematic Checklist); "
            "without it, ripple can keep the 48 MHz PLL from locking and USB from working. "
            "Route VDDPLL from the core rail through a ferrite bead or inductor, "
            "with decoupling on the PLL side."
        )
        for pll in {pin.net: pin for pin, _ in ties}.values():
            rail = regulator_net_name(pll)
            for peer in peers(pll):
                candidate = byref.get((peer.path, peer.reference))
                if not candidate or candidate is part or not fitted_on_board(candidate):
                    continue
                if peer.name.upper() == "DVDD" or "Camera" in candidate.symbol:
                    details.append(
                        f"{candidate.reference} pin {peer.number} (camera DVDD) "
                        "also loads this regulator output."
                    )
                    other_sources.append((candidate.path, f"{candidate.reference} pin {peer.number}"))
                if not candidate.reference.startswith("L") or len(candidate.pins) != 2:
                    continue
                if inductance(candidate.value) is None:
                    continue
                far_pin = next((pin for pin in candidate.pins if pin.net != pll.net), None)
                if far_pin is None:
                    continue
                far_parts = [
                    p for p in regulator_net_parts(far_pin.net) if p is not candidate
                ]
                if any(not re.match(r"[CRL]\d", _designator(p.reference)) for p in far_parts):
                    continue
                passive_refs = []
                for passive in far_parts:
                    passive_refs.append(passive.reference)
                    if _designator(passive.reference).startswith("R"):
                        beyond = opposite(passive, far_pin.net)
                        passive_refs.extend(
                            p.reference for p in regulator_net_parts(beyond)
                            if _designator(p.reference).startswith("C")
                            and ground(opposite(p, beyond))
                        )
                refs = ", ".join(dict.fromkeys(passive_refs))
                value = re.sub(r"(?i)[uμ]h", "µH", candidate.value)
                details.append(
                    f"{candidate.reference} ({value}) is not in series between the core rail "
                    f"and VDDPLL — it connects {rail} to a capacitor-only net "
                    f"{regulator_net_name(far_pin)}" + (f" ({refs})." if refs else ".")
                )
                other_sources.append((candidate.path, f"{candidate.reference} ({candidate.value})"))
        emit("regulator", part, " ".join(dict.fromkeys(details)), evidence_pins, other_sources)

    if g.parts:
        coverage.append(
            (
                "",
                "graph",
                f"Analyzed {len(g.parts)} placed symbols and {len(g.nets)} nets from embedded geometry; no kicad-cli used.",
            )
        )
    for path, issue in g.issues:
        coverage.append((path, "graph", issue))
    for family in FAMILIES:
        if family in {"usb_shield_pcb", "overvoltage", "regulator", "firmware", "ground_plane"}:
            continue
        if not g.parts and family != "models":
            continue
        if family == "assembly" and board_references is not None:
            continue
        coverage.append(
            (
                "",
                family,
                "Not checked: full operating limits, module internals and design intent are not inferred. Findings cover only supported explicit topology and metadata.",
            )
        )
    protection_detail = _dead_protection_devices(
        g.parts, peers, names, ground, board_path, board_references, emit
    )
    if protection_detail:
        coverage.append(("", "protection", "Dead protection devices. " + protection_detail))
    return findings, coverage, bool(g.parts)


def _not_checked(path, family, reason):
    detail = str(reason).removeprefix("Not checked: ").rstrip(".")
    return path, family, f"Not checked: {detail} — other files still analysed."


def _revision_base(path):
    """Strip supported revision suffixes from each path segment's stem."""
    return "/".join(
        REVISION_SUFFIX_RE.sub("", stem) + extension
        for stem, extension in map(posixpath.splitext, path.split("/"))
    )


def _dedupe_findings(findings):
    """Keep the first finding and union the sources of matching copies."""
    survivors = []
    by_key = {}
    for finding in findings:
        sources = finding["sources"]
        if not all(locator for _, locator in sources):
            survivors.append(finding)
            continue
        key = (
            finding["rule_id"],
            finding["summary"],
            finding["severity"],
            finding["status"],
            finding["domain"],
            finding.get("lifecycle"),
            json.dumps(finding.get("before"), sort_keys=True),
            json.dumps(finding.get("after"), sort_keys=True),
            json.dumps(finding.get("related"), sort_keys=True),
            tuple(sorted(locator for _, locator in sources)),
            tuple(sorted(_revision_base(path) for path, _ in sources)),
        )
        if key not in by_key:
            by_key[key] = len(survivors)
            survivors.append(finding)
            continue
        index = by_key[key]
        first = survivors[index]
        # collect() hashes repo, SHA, path and locator into the evidence ID.
        # Repo and SHA are shared by every source in this analyze() call.
        merged = list(dict.fromkeys([*first["sources"], *sources]))
        survivors[index] = {**first, "sources": merged}
    return survivors


STDLIB_HEADERS = frozenset("""
    assert.h complex.h ctype.h errno.h fenv.h float.h inttypes.h iso646.h
    limits.h locale.h math.h setjmp.h signal.h stdalign.h stdarg.h stdatomic.h
    stdbool.h stddef.h stdint.h stdio.h stdlib.h stdnoreturn.h
    string.h tgmath.h threads.h time.h uchar.h wchar.h wctype.h strings.h
""".split())
FRAMEWORK_DIR_PREFIXES = frozenset(
    "argtable3 driver esphome eth_phy freertos linenoise lwip mbedtls ping rom soc".split()
)
FRAMEWORK_HEADERS_EXACT = frozenset("""
    Arduino.h esphome.h sdkconfig.h mdns.h cJSON.h nvs.h nvs_flash.h
    cmd_system.h iperf.h tcpip_adapter.h catch.hpp unity.h
""".split())
FRAMEWORK_BASENAME_PREFIXES = frozenset({"sdmmc_"})
FRAMEWORK_HEADERS_PATHS = {"usb/usb_helpers.h", "usb/usb_host.h"}


def _framework_header(path):
    first = path.split("/", 1)[0]
    basename = posixpath.basename(path)
    return (("/" in path and first in FRAMEWORK_DIR_PREFIXES) or first.startswith("esp_")
            or basename.startswith("esp_") or basename in FRAMEWORK_HEADERS_EXACT
            or any(basename.startswith(prefix) for prefix in FRAMEWORK_BASENAME_PREFIXES)
            or path in FRAMEWORK_HEADERS_PATHS)


def _macro_family(name):
    segments = name.split("_")
    return tuple(segments[:2]) if len(segments) >= 2 else None


def _firmware_compile_check(files, paths):
    from collections import Counter, defaultdict
    from pathlib import PurePosixPath

    from extrude.parse.workspace_firmware import (
        is_generated_firmware,
        read_compile_surface,
        read_uart_gates,
    )

    generated = {path for path in files if path.endswith((".c", ".h", ".def"))
                 and is_generated_firmware(path)}
    generated_detail = f"{len(generated)} generated firmware files excluded."
    surfaces = {path: read_compile_surface(files[path], path) for path in sorted(files)
                if path.endswith((".c", ".h")) and path not in generated}
    if not surfaces:
        return [], f"Compile surface: no C firmware files; {generated_detail}"
    project = {p for p, s in surfaces.items() if not s["is_vendored"]
               and not any(str(parent / "VENDORED.md") in paths for parent in PurePosixPath(p).parents)}
    names = defaultdict(list)
    for path in sorted(paths):
        names[posixpath.basename(path)].append(path)

    def resolve(path, target):
        nearby = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
        if nearby in paths:
            return nearby
        if target in paths:
            return target
        return next((p for p in names[posixpath.basename(target)] if p.endswith("/" + target)), None)

    definitions = defaultdict(dict)
    counts = Counter()
    for path, surface in surfaces.items():
        project_definition = path in project and not _framework_header(path)
        for kind in ("defines", "enum_members", "typedef_names"):
            counts[kind] += len(surface[kind])
            for name in surface[kind]:
                definitions[name][path] = project_definition

    edges = defaultdict(set)
    missing = defaultdict(list)
    include_skip = set()
    def_files = set()
    for path, surface in surfaces.items():
        for target, line, conditional in surface["includes"]:
            resolved = resolve(path, target)
            if resolved and resolved.endswith(".def") and resolved in files and resolved not in generated:
                def_files.add(resolved)
            if path not in project:
                continue
            if resolved in project:
                edges[resolved].add(path)
            is_framework = _framework_header(target)
            if is_framework:
                include_skip.add(path)
            if conditional:
                counts["conditional"] += 1
            elif posixpath.basename(target) in STDLIB_HEADERS:
                counts["stdlib"] += 1
            elif is_framework:
                counts["framework"] += 1
            elif resolved:
                counts["resolved"] += 1
            else:
                missing[target].append((path, line))
                counts["missing"] += 1

    mreg_status = []
    for path in sorted(def_files):
        surface = read_compile_surface(files[path], path)
        declarations = surface["mreg_defines"]
        counts["def_defines"] += len(surface["defines"])
        counts["mreg"] += len(declarations)
        status = ("declaring" if surface["mreg_declaring"] else
                  "non-declaring" if "__MREG__" in surface["defines"] else "no __MREG__")
        mreg_status.append(f"{path}: {status} ({len(declarations)})")
        project_definition = (
            not surface["is_vendored"]
            and not any(str(parent / "VENDORED.md") in paths for parent in PurePosixPath(path).parents)
            and not _framework_header(path)
        )
        for name in surface["defines"] + declarations:
            definitions[name][path] = project_definition

    findings = []

    def warn(summary, sources):
        findings.append(dict(
            rule_id="electrical.firmware", domain="schematic", status="verified",
            severity="warning", summary=summary, lifecycle="present_at_head", sources=sources,
        ))

    for target, sites in sorted(missing.items()):
        direct = {p for p, _ in sites}
        reached = set(direct)
        pending = list(direct)
        while pending:
            upstream = edges[pending.pop()] - reached
            reached.update(upstream)
            pending.extend(upstream)
        stem = posixpath.basename(target).split(".", 1)[0]
        namespace = re.match(r"[A-Za-z]+", stem)
        corroboration = {}
        if namespace:
            prefix = namespace[0].upper()
            for path in sorted(reached - direct):
                for name, line in surfaces[path]["used_macros"]:
                    if name not in definitions and re.match(prefix + r"(?:[0-9]+)?_", name):
                        corroboration.setdefault(name, (path, line))
        site_text = ", ".join(f"{p}:{line}" for p, line in sites)
        summary = f'Missing firmware header "{target}", quoted at {site_text}.'
        if corroboration:
            summary += " Undefined identifiers in transitively dependent firmware: " + ", ".join(sorted(corroboration)) + "."
        sources = [(p, f"line {line}: quoted include {target}") for p, line in sites]
        sources.extend((p, f"line {line}: {name}") for name, (p, line) in sorted(corroboration.items()))
        warn(summary, sources)

    submodules = re.findall(r"(?m)^\s*path\s*=\s*(.+?)\s*$",
                           files.get(".gitmodules", b"").decode("utf-8-sig", errors="replace"))
    skips = []
    for module in sorted(set(submodules)):
        module = posixpath.normpath(module.strip('"'))
        if any(p.startswith(module + "/") for p in paths):
            continue
        matches = defaultdict(set)
        for path in project:
            for target, line, _ in surfaces[path]["includes"] + surfaces[path]["system_includes"]:
                candidates = (target, posixpath.join(posixpath.dirname(path), target))
                if any(posixpath.normpath(p).startswith(module + "/") for p in candidates):
                    matches["a"].add(f"{path}:{line}")
                elif target.split("/", 1)[0] == posixpath.basename(module):
                    matches["b"].add(f"{path}:{line}")
        for rule, sites in sorted(matches.items()):
            skips.append(f"Arm B skipped for absent submodule {module}, rule ({rule}), at " + ", ".join(sorted(sites)))

    if not skips:
        families = {}
        for name in sorted(definitions, key=lambda name: (len(name), name)):
            project_path = next((path for path, is_project in definitions[name].items()
                                 if is_project), None)
            if project_path is not None:
                families.setdefault(_macro_family(name), (name, project_path))
        checked = set()
        for path in sorted(project - include_skip):
            for name, line in surfaces[path]["used_macros"]:
                if name in checked:
                    continue
                checked.add(name)
                family = _macro_family(name)
                if name in definitions or family is None or family not in families:
                    continue
                peer, peer_path = families[family]
                warn(f"Undefined firmware macro {name} at {path}:{line}; defined family member {peer} in {peer_path}.",
                     [(path, f"line {line}: {name}"), (peer_path, f"definition of {peer}")])
        counts["checked"] = len(checked)
    detail = (
        f"Compile surface: {len(surfaces)} C firmware files scanned, quoted includes "
        f"{counts['resolved']} resolved, {counts['missing']} missing, {counts['conditional']} conditional, "
        f"{counts['stdlib']} stdlib-skipped, {counts['framework']} framework-skipped; "
        f"{counts['checked']} macros checked, {counts['enum_members']} enum members, "
        f"{counts['typedef_names']} typedef names; {len(def_files)} included .def files, "
        f"{counts['def_defines']} defines and {counts['mreg']} declaring __MREG__ names; {generated_detail}"
    )
    second_firmware = []
    if (any(read_uart_gates(files[path], path) for path in project)
            and not any(_framework_header(target)
                        for path in project
                        for target, _, _ in surfaces[path]["includes"] + surfaces[path]["system_includes"])
            and not any(path.endswith(".ino") for path in paths)):
        second_firmware.append("Second firmware: no ESP32 firmware source identified for the documented link.")
    return findings, " | ".join([detail, *mreg_status, *skips, *second_firmware])


def analyze(files, paths=None):
    """Keep independent boards/variants isolated; traverse each hierarchy once.

    Repeated sheet instances are explicitly unsupported rather than shorted
    together. BOM association is only automatic for a single root design.
    """
    from extrude.parse.kicad_schematic import parse_schematic
    from extrude.kicad_snapshot import relative_dependency

    paths = set(paths or files)
    findings, compile_detail = _firmware_compile_check(files, paths)
    coverage = []
    sheets = {}
    children = {}
    for path, data in files.items():
        if path.endswith(".def") or path == ".gitmodules":
            continue  # Compile context has no separate coverage row.
        # Keep usable ASCII facts, but disclose that damaged text is unverified.
        text = data.decode("utf-8-sig", errors="replace")
        if text.encode("utf-8") != data.removeprefix(b"\xef\xbb\xbf"):
            coverage.append(_not_checked(
                path, "text", "invalid UTF-8 bytes were replaced; affected text cannot be verified"
            ))
        if not path.endswith(".kicad_sch"):
            continue
        try:
            sheet = parse_schematic(data)
            dependencies = [
                (uuid, relative_dependency(path, name)) for uuid, name in sheet.sheets
            ]
        except (ValueError, OSError, RecursionError) as exc:
            coverage.append(_not_checked(path, "graph", exc))
            continue
        sheets[path] = sheet
        children[path] = dependencies
    childpaths = {p for dependencies in children.values() for _, p in dependencies}
    roots = sorted(set(sheets) - childpaths)
    visited = set()
    has_schematic_parts = False
    bom_mpns = set()
    for root in roots:
        selected = set()
        repeated = set()
        instance_paths = {}

        def visit(p, stack, instance_path):
            if p in stack:
                raise ValueError("Not checked: cyclic sheet placement " + p)
            if p in selected:
                repeated.add(p)
                return
            if p not in sheets:
                coverage.append(
                    (root, "graph", "Not checked: missing child sheet " + p)
                )
                return
            selected.add(p)
            if instance_path:
                instance_paths[p] = instance_path
            for uuid, child in children[p]:
                child_instance_path = f"{instance_path}/{uuid}" if instance_path else ""
                visit(child, stack + (p,), child_instance_path)

        try:
            root_uuid = sheets[root].uuid
            visit(root, (), f"/{root_uuid}" if root_uuid else "")
        except (ValueError, OSError, RecursionError) as exc:
            coverage.append(_not_checked(root, "graph", exc))
            continue
        for p in repeated:
            selected.discard(p)
            instance_paths.pop(p, None)
            coverage.append(
                (
                    p,
                    "graph",
                    "Not checked: repeated sheet instances require placement-specific references. This sheet is excluded; other sheets are analyzed.",
                )
            )
        visited.update(selected)
        inputs = {
            p: data
            for p, data in files.items()
            if p in selected or not p.endswith(".kicad_sch")
        }
        if len(roots) > 1:
            inputs = {
                p: d
                for p, d in inputs.items()
                if not _BOM_FILE.search(p)
            }
            coverage.append(
                (
                    root,
                    "assembly",
                    "Not checked: multiple independent designs require explicit BOM scope.",
                )
            )
        # Model checks are repo-wide and are emitted once below.
        inputs = {
            p: d
            for p, d in inputs.items()
            if not p.endswith((".kicad_pcb", ".kicad_mod"))
        }
        paired_board = root.removesuffix(".kicad_sch") + ".kicad_pcb"
        if paired_board in files:
            inputs[paired_board] = files[paired_board]
        complete = not repeated and all(child in sheets for p in selected for _, child in children[p])
        try:
            f, c, has_parts = _analyze_design(
                inputs, paths, inventory_complete=complete, instance_paths=instance_paths,
                root_schematics=(root,), bom_mpns=bom_mpns,
            )
        except (ValueError, OSError, RecursionError) as exc:
            coverage.append(_not_checked(root, "graph", exc))
            continue
        findings.extend(f)
        coverage.extend(c)
        has_schematic_parts |= has_parts
    if not has_schematic_parts:
        board_path = next((p for p in files if p.endswith(".kicad_pcb")), None)
        if board_path:
            from extrude.parse.kicad_pcb import parse_board

            try:
                board = parse_board(files[board_path])
                emit = _design_emitter(findings, coverage, set())
                _record_ground_plane(board, board_path, emit, coverage)
                _footprint_coverage(board_path, coverage)
                for footprint in board.footprints:
                    _footprint_geometry(footprint, None, board_path, emit, coverage)
            except ValueError as exc:
                coverage.extend(_board_parse_coverage(board_path, exc))
            coverage.extend([
                (board_path, "graph",
                 "Not checked: no native .kicad_sch schematic — legacy .sch unsupported; schematic-side checks not run."),
                (board_path, "assembly",
                 "Not checked: no schematic parts — pin count, MPN↔footprint and assembly comparison not run."),
            ])
            bindings, gates, _, _ = _firmware_binding_inputs(files)
            if bindings or gates:
                coverage.append((
                    board_path, "firmware cross-check",
                    "Not checked: no schematic parts — firmware pin binding and UART cross-checks not run.",
                ))
    bom_paths = sorted(path for path in files if _BOM_FILE.search(path))
    if not sheets and not any(path.endswith(".kicad_sch") for path in files):
        for path in bom_paths:
            try:
                parsed = _reference_column_refs(files[path], path)
            except csv.Error:
                parsed = None
            exclusions, _, _ = _exclusion_refs(files, path, parsed[0]) if parsed else ({}, {}, [])
            bom_findings, bom_coverage, mpns = analyze_bom(
                path, files[path], {}, exclusions, {"resistance": resistance, "capacitance": capacitance},
            )
            findings.extend(bom_findings)
            coverage.extend(bom_coverage)
            bom_mpns.update(mpns)
    elif bom_paths:
        checked = {path for path, family, _ in coverage if family == BOM_LIFECYCLE}
        coverage.extend((path, BOM_LIFECYCLE, "Not checked: BOM scope could not be verified.")
                        for path in bom_paths if path not in checked)
    if bom_paths:
        coverage.extend(live_coverage(bom_mpns))
    # Shared footprints can belong to any root. A paired board has a known root.
    board_roots = {root.removesuffix(".kicad_sch") + ".kicad_pcb": (root,) for root in roots}
    for path, data in files.items():
        if not path.endswith((".kicad_pcb", ".kicad_mod")):
            continue
        try:
            f, c, _ = _analyze_design(
                {path: data}, paths, root_schematics=board_roots.get(path, roots)
            )
        except (ValueError, OSError, RecursionError) as exc:
            coverage.append(_not_checked(path, "models", exc))
            continue
        findings.extend(f)
        coverage.extend(c)
    for path in sorted(set(sheets) - visited):
        coverage.append(_not_checked(path, "graph", "cyclic or unreachable schematic hierarchy"))
    firmware = list(dict.fromkeys(detail for _, family, detail in coverage if family == "firmware"))
    coverage = [row for row in coverage if row[1] != "firmware"]
    detail = " | ".join(firmware)
    coverage.append(("", "firmware", " | ".join(filter(None, (detail, compile_detail)))))
    ground_plane = list(dict.fromkeys(detail for _, family, detail in coverage if family == "ground_plane"))
    coverage = [row for row in coverage if row[1] != "ground_plane"]
    coverage.append(("", "ground_plane", " | ".join(ground_plane)
                     or "Not checked: no paired PCB with schematic parts."))
    device_rows = [
        row for row in coverage
        if row[1] == "protection" and row[2].startswith("Dead protection devices. ")
    ]
    coverage = [row for row in coverage if row not in device_rows]
    device_details = dict.fromkeys(row[2].removeprefix("Dead protection devices. ") for row in device_rows)
    coverage.append(("", "protection", "Dead protection devices. "
                     + (" | ".join(device_details) or "No identifiable protection parts.")))
    findings = _dedupe_findings(findings)
    return findings, list(dict.fromkeys(coverage))


def collect(repo, sha):
    from extrude import github_history as git

    inventory = git.inventory(repo, sha, limit=10000)
    if inventory["next_offset"] is not None:
        raise ValueError("Not checked: electrical inventory exceeds 10,000 files.")
    paths = {r["path"] for r in inventory["files"] if r["type"] == "blob"}
    bom_dirs = {posixpath.dirname(p) for p in paths if _BOM_FILE.search(p)}
    firmware_context = {p for p in paths if p.endswith(".def") or p == ".gitmodules"}
    exclusions = {
        p for p in paths
        if posixpath.dirname(p) in bom_dirs and _EXCLUSION_FILE.fullmatch(posixpath.basename(p))
    }
    candidates = sorted(
        p
        for p in paths
        if p.endswith(
            (".kicad_sch", ".kicad_pcb", ".kicad_mod", ".ino", ".c", ".cpp", ".h")
        )
        or _BOM_FILE.search(p)
    )
    if len(candidates) > 256:
        raise ValueError("Not checked: electrical input exceeds 256 files.")
    files = {}
    skipped = []
    total = 0
    # Read the original inputs first so optional lists cannot displace them.
    ordered = candidates + sorted(exclusions.difference(candidates)) + sorted(firmware_context)
    for index, path in enumerate(ordered):
        if index >= 256:
            skipped.append(_not_checked(path, "input", "electrical input exceeds 256 files"))
            continue
        try:
            limit = 32 * 1024 * 1024 if path.endswith(".kicad_pcb") else 8 * 1024 * 1024
            data = git.regular_blob(repo, sha, path, max_bytes=limit)
            if data is None:
                raise ValueError("input disappeared from the selected revision")
        except (ValueError, git.GitHubError, OSError) as exc:
            # BlobUnavailable is a ValueError. A bad blob must not erase peers.
            if path in exclusions:
                files[path] = b""
            elif path not in firmware_context:
                skipped.append(_not_checked(path, "input", exc))
            continue
        if total + len(data) > 64 * 1024 * 1024:
            skipped.append(_not_checked(path, "input", "electrical inputs exceed 64 MiB"))
            continue
        total += len(data)
        files[path] = data
    findings, coverage = analyze(files, paths)
    coverage = skipped + coverage
    for path in sorted(p for p in paths if p.endswith(".sch")):
        coverage.append(
            (
                path,
                "graph",
                "Not checked: legacy schematic geometry is unsupported; use a native .kicad_sch with embedded symbol definitions.",
            )
        )
    for row in findings:
        row["evidence"] = [
            evidence(repo, sha, path, locator) for path, locator in row.pop("sources")
        ]
    return findings, [
        dict(
            path=p,
            domain="bom" if f == BOM_LIFECYCLE else "schematic",
            check=f if f == BOM_LIFECYCLE else "Electrical " + f,
            tool=("Octopart" if "live enrichment" in d or d.startswith("Octopart enrichment")
                  else "offline BOM" if f == BOM_LIFECYCLE else "offline net graph"),
            outcome="unavailable" if d.startswith("Not checked:") else "ran",
            detail=d,
        )
        for p, f, d in coverage
    ]
