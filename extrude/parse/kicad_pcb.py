"""Read the KiCad fields used by PCB comparison and electrical checks."""

import gc
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import isfinite
from threading import Lock

from kicad_tools.sexp import ParseError, SExp, parse_string

# Lily58 Pro_V2 is 8.9 MB; per-form parsing bounds memory while 32 MiB
# admits real keyboard-size boards with headroom.
MAX_BOARD_BYTES = 32 * 1024 * 1024
MAX_FORM_BYTES = 8 * 1024 * 1024
_PARSE_LOCK = Lock()


class BoardParseError(ValueError):
    """The input does not provide reliable PCB comparison evidence."""


@dataclass(frozen=True)
class UnnumberedPad:
    type: str
    net: str | None


@dataclass(frozen=True)
class Pad:
    number: str
    type: str
    shape: str
    position: tuple[float, float]
    size: tuple[float, float] | None
    drill: float | None
    layers: tuple[str, ...]


@dataclass(frozen=True)
class Footprint:
    reference: str | None
    uuid: str | None
    library: str
    position: tuple[float, float]
    rotation: float
    layer: str
    pads: dict[str, tuple[str | None, ...]]
    properties: tuple[tuple[str, str | None], ...] = ()
    unnumbered_pads: tuple[UnnumberedPad, ...] = ()
    pad_geometry: tuple[Pad, ...] = ()

    @property
    def copper_pad_numbers(self) -> frozenset[str]:
        return frozenset(pad.number for pad in self.pad_geometry)


@dataclass(frozen=True)
class Zone:
    net: str | None
    layers: tuple[str, ...]
    keepout: bool


@dataclass(frozen=True)
class Board:
    version: int
    footprints: tuple[Footprint, ...]
    zones: tuple[Zone, ...] = ()
    zones_skipped: int = 0


def _rows(node: SExp, name: str):
    return (item for item in node.children if item.name == name)


def _field(node: SExp, name: str) -> list:
    row = next(_rows(node, name), None)
    return row.values if row is not None else []


def _atom(value: object) -> str:
    if isinstance(value, (str, int, float)):
        return str(value)
    raise BoardParseError("A PCB field is malformed.")


def _string_field(node: SExp, key: str) -> str | None:
    values = _field(node, key)
    return _atom(values[0]) if values else None


def _net(pad: SExp, nets: dict[int, str]) -> str | None:
    rows = list(_rows(pad, "net"))
    if not rows:
        return None
    values = rows[0].values
    if len(rows) != 1 or len(values) not in {1, 2}:
        raise BoardParseError("A pad's net is malformed.")
    token = values[0]
    if not isinstance(token, int):
        if len(values) != 1:
            raise BoardParseError("A pad's net is malformed.")
        return _atom(token) or None
    if token == 0:
        if len(values) == 2 and values[1] != "":
            raise BoardParseError("A pad refers to a missing or inconsistent net.")
        return None
    name = _atom(values[1]) if len(values) > 1 else nets.get(token)
    if not name or (token in nets and nets[token] != name):
        raise BoardParseError("A pad refers to a missing or inconsistent net.")
    return name


def _fp_text(row: SExp) -> str | None:
    """Read footprint text after KiCad's optional locked modifier."""
    values = row.values
    if len(values) >= 2 and values[1] == "locked":
        return _atom(values[2]) if len(values) >= 3 else None
    return _atom(values[1]) if len(values) >= 2 else None


def _reference(node: SExp) -> str | None:
    for row in _rows(node, "property"):
        values = row.values
        if len(values) >= 2 and values[0] == "Reference":
            return _atom(values[1]) or None
    for row in _rows(node, "fp_text"):
        values = row.values
        if len(values) >= 2 and values[0] == "reference":
            return _fp_text(row) or None
    return None


_COPPER_LAYERS = {"*.Cu", "F.Cu", "B.Cu"}


def _pad_measurements(values):
    try:
        measures = tuple(float(_atom(value)) for value in values)
    except (ValueError, OverflowError) as exc:
        raise BoardParseError("A pad has malformed geometry.") from exc
    if not all(map(isfinite, measures)):
        raise BoardParseError("A pad has malformed geometry.")
    return measures


def _pad_geometry(node, number, layers, copper):
    at = _field(node, "at")
    size = _field(node, "size")
    drill = _field(node, "drill")
    if drill and drill[0] == "oval":
        drill = drill[1:]
    if ((at or copper) and len(at) not in {2, 3}
            or (size or (copper and not drill)) and len(size) != 2
            or len(drill) > 2):
        raise BoardParseError("A pad has missing or malformed geometry.")
    position = _pad_measurements(at)[:2]
    dimensions = _pad_measurements(size) or None
    holes = _pad_measurements(drill)
    if not position:
        return None
    return Pad(number, _atom(node.get_value(1)), _atom(node.get_value(2)),
               position, dimensions, holes[0] if holes else None, layers)


def _pad_priority(pad: Pad):
    return (pad.size[0] * pad.size[1] if pad.size else 0, pad.type == "smd")


def _footprint(node: SExp, nets: dict[int, str]) -> Footprint:
    coords = _field(node, "at")
    layer = _string_field(node, "layer")
    library = node.get_first_atom()
    if len(coords) not in {2, 3} or not layer or library is None:
        raise BoardParseError("A footprint is missing its placement or layer.")
    try:
        x, y, rotation = (float(_atom(value)) for value in [*coords, 0][:3])
    except (ValueError, OverflowError) as exc:
        raise BoardParseError("A footprint has invalid placement coordinates.") from exc
    if not all(map(isfinite, (x, y, rotation))):
        raise BoardParseError("A footprint has invalid placement coordinates.")
    pads = defaultdict(list)
    unnumbered_pads = []
    copper_pads = {}
    for pad in _rows(node, "pad"):
        number = pad.get_value(0)
        if number is None:
            raise BoardParseError("A footprint contains a pad without a number field.")
        number = _atom(number)
        layers = tuple(_atom(layer) for layer in _field(pad, "layers"))
        copper = not _COPPER_LAYERS.isdisjoint(layers)
        geometry = _pad_geometry(pad, number, layers, copper)
        if number:
            pads[number].append(_net(pad, nets))
            if copper and (number not in copper_pads
                           or _pad_priority(geometry) > _pad_priority(copper_pads[number])):
                copper_pads[number] = geometry
        else:
            unnumbered_pads.append(UnnumberedPad(type=_atom(pad.get_value(1)), net=_net(pad, nets)))
    return Footprint(
        _reference(node), _string_field(node, "uuid") or _string_field(node, "tstamp"),
        _atom(library), (x, y), rotation % 360, layer,
        {number: tuple(sorted(values, key=lambda value: (value is not None, value or "")))
         for number, values in pads.items()},
        tuple(sorted((_atom(row.values[0]), _atom(row.values[1]))
                     for row in _rows(node, "property") if len(row.values) >= 2))
        + tuple(("Value", _fp_text(row)) for row in _rows(node, "fp_text")
                if len(row.values) >= 2 and row.values[0] == "value"),
        unnumbered_pads=tuple(unnumbered_pads),
        pad_geometry=tuple(copper_pads.values()),
    )


def _forms(text: str, root="kicad_pcb", *, recover_zone=False):
    """Yield immediate child spans, without building trees for unused geometry."""
    header = re.match(rf"\s*\(\s*{root}(?=[\s()])", text)
    if header is None:
        raise BoardParseError("Expected a native KiCad PCB file.")
    depth = 1
    quoted = escaped = False
    start = None
    pending_zone = None
    comment_end = 0
    for index in range(header.end(), len(text)):
        if index < comment_end:
            continue
        char = text[index]
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
            continue
        # KiCad 5 treats semicolons as atom content. A hash at the
        # first non-blank position on a line starts a comment.
        if char == "#":
            line_start = text.rfind("\n", 0, index) + 1
            if not text[line_start:index].strip(" \t\r"):
                line_end = text.find("\n", index)
                comment_end = len(text) if line_end == -1 else line_end
                continue
        if depth == 0:
            if not char.isspace():
                raise BoardParseError("Unexpected text after the KiCad board.")
        elif char == "(":
            if depth == 1:
                if pending_zone is not None:
                    yield pending_zone
                    pending_zone = None
                start = index
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 1:
                end = index + 1
                # Count encoded bytes, including replacement characters, not code points.
                if end - start > MAX_FORM_BYTES or len(text[start:end].encode("utf-8")) > MAX_FORM_BYTES:
                    raise BoardParseError("A PCB form exceeds the 8 MiB limit.")
                name = re.match(r"\(\s*([^\s()]+)", text[start:end])
                form = (name.group(1) if name else "", start, end)
                if recover_zone and form[0] == "zone":
                    pending_zone = form
                else:
                    yield form
                start = None
            elif depth == 0 and pending_zone is not None:
                yield pending_zone
                pending_zone = None
        elif char == '"':
            if depth == 1:
                raise BoardParseError("Could not read the KiCad board syntax: unexpected atom.")
            quoted = True
        elif depth == 1 and not char.isspace():
            raise BoardParseError("Could not read the KiCad board syntax: unexpected atom.")
    if depth != 0 or quoted:
        # A missing zone delimiter can consume the board's closing parenthesis.
        if pending_zone is not None:
            start = pending_zone[1]
        if recover_zone and start is not None and re.match(r"\(\s*zone(?=[\s()])", text[start:]):
            yield from _recover_zone_tail(text, start)
            return
        raise BoardParseError("Could not read the KiCad board syntax.")


def _recover_zone_tail(text: str, start: int):
    """Recover a following KiCad-indented sibling only if its tail parses."""
    line_start = text.rfind("\n", 0, start) + 1
    indent = text[line_start:start]
    if indent and not indent.strip():
        siblings = re.finditer(
            rf"^{re.escape(indent)}(?=\((?:footprint|module|net|version|zone)(?=[\s()]))",
            text[line_start + len(indent):],
            re.MULTILINE,
        )
        for sibling in siblings:
            offset = start + sibling.end()
            tail = "(kicad_pcb " + text[offset:]
            try:
                forms = list(_forms(tail))
            except BoardParseError:
                continue
            if len(text[start:offset].encode("utf-8")) > MAX_FORM_BYTES:
                raise BoardParseError("A PCB form exceeds the 8 MiB limit.")
            yield "malformed_zone", start, offset
            for name, a, b in forms:
                yield name, offset + a - len("(kicad_pcb "), offset + b - len("(kicad_pcb ")
            return
    if len(text[start:].encode("utf-8")) > MAX_FORM_BYTES:
        raise BoardParseError("A PCB form exceeds the 8 MiB limit.")
    yield "malformed_zone", start, len(text)


def _parse_form(text: str) -> SExp:
    # Upstream pauses process-wide GC. Restore it even if a parse fails.
    with _PARSE_LOCK:
        enabled = gc.isenabled()
        try:
            return parse_string(text)
        finally:
            if enabled:
                gc.enable()


def _zone(row: SExp, nets: dict[int, str]) -> Zone:
    net_row = next(_rows(row, "net"), None)
    net = None
    if net_row is not None:
        values = net_row.values
        if len(values) != 1 or not isinstance(values[0], (int, str)):
            raise BoardParseError("A zone's net is malformed.")
        token = values[0]
        if token != 0:
            net = (nets.get(token) if isinstance(token, int) else token) or None
    layers = tuple(dict.fromkeys(
        _atom(layer)
        for field in row.children if field.name in {"layer", "layers"}
        for layer in field.values
    ))
    return Zone(net, layers, next(_rows(row, "keepout"), None) is not None)


def parse_board(data: bytes) -> Board:
    if len(data) > MAX_BOARD_BYTES:
        raise BoardParseError("Board exceeds the 32 MiB comparison limit.")
    try:
        text = data.decode("utf-8-sig", errors="replace")
        version = None
        nets = {}
        footprint_spans = []
        zone_spans = []
        zones_skipped = 0
        for name, start, end in _forms(text, recover_zone=True):
            if name == "zone":
                zone_spans.append((start, end))
                continue
            if name == "malformed_zone":
                zones_skipped += 1
                continue
            if name in {"footprint", "module"}:
                # Nets can follow footprints: retain offsets, never their trees.
                footprint_spans.append((start, end))
                continue
            if name not in {"version", "net"}:
                continue
            row = _parse_form(text[start:end])
            if name == "version":
                if version is None:
                    version = row.values
            else:
                values = row.values
                if len(values) != 2 or not isinstance(values[0], int):
                    raise BoardParseError("The board contains a malformed net definition.")
                code, value = values
                net_name = _atom(value)
                if code in nets and nets[code] != net_name:
                    raise BoardParseError("The board contains conflicting net definitions.")
                nets[code] = net_name
            del row
        if version is None or len(version) != 1 or not isinstance(version[0], int):
            raise BoardParseError("The board is missing its KiCad format version.")
        footprints = []
        for start, end in footprint_spans:
            row = _parse_form(text[start:end])
            footprints.append(_footprint(row, nets))
            del row
        zones = []
        for start, end in zone_spans:
            try:
                zone_text = text[start:end]
                # Skip geometry before building an S-expression tree.
                metadata = [zone_text[a:b] for name, a, b in _forms(zone_text, "zone")
                            if name in {"net", "layer", "layers", "keepout"}]
                zones.append(_zone(_parse_form("(zone " + " ".join(metadata) + ")"), nets))
            except (ParseError, ValueError, RecursionError):
                zones_skipped += 1
        return Board(version[0], tuple(footprints), tuple(zones), zones_skipped)
    except BoardParseError:
        raise
    except (ParseError, ValueError, RecursionError) as exc:
        raise BoardParseError("Could not read the KiCad board syntax.") from exc


def _pairs(before: tuple[Footprint, ...], after: tuple[Footprint, ...]):
    left = dict(enumerate(before))
    right = dict(enumerate(after))
    for key in ("uuid", "reference"):
        left_counts = Counter(getattr(item, key) for item in left.values())
        right_counts = Counter(getattr(item, key) for item in right.values())
        by_key = {getattr(item, key): index for index, item in right.items()
                  if right_counts[getattr(item, key)] == 1}
        for index, item in list(left.items()):
            value = getattr(item, key)
            if value and left_counts[value] == 1 and value in by_key:
                yield left.pop(index), right.pop(by_key[value])
    yield from ((item, None) for item in left.values())
    yield from ((None, item) for item in right.values())


def _identity(item: Footprint) -> str:
    return item.reference or item.uuid or item.library


def _placement(item: Footprint) -> dict:
    return {"x_mm": item.position[0], "y_mm": item.position[1], "rotation_deg": item.rotation,
            "layer": item.layer, "library": item.library}


def compare_boards(before: Board | None, after: Board | None) -> list[dict]:
    rows = []
    for old, new in _pairs(before.footprints if before else (), after.footprints if after else ()):
        if old is None or new is None:
            item = new if new is not None else old
            rows.append({"kind": "footprint_added" if new else "footprint_removed", "reference": _identity(item),
                         "before": _placement(old) if old else None, "after": _placement(new) if new else None})
            continue
        reference = _identity(new)
        for field in ("reference", "position", "rotation", "layer", "library"):
            a, b = getattr(old, field), getattr(new, field)
            if a != b:
                rows.append({"kind": field + "_changed", "reference": reference, "before": a, "after": b})
        for pad in sorted(old.pads.keys() | new.pads.keys()):
            a, b = old.pads.get(pad), new.pads.get(pad)
            if a == b:
                continue
            if a is None or b is None:
                kind = "pad_added" if a is None else "pad_removed"
            else:
                kind = "pad_net_changed" if len(a) == len(b) == 1 else "pad_assignments_changed"
                if len(a) == len(b) == 1 and a[0] is not None and b[0] is None:
                    kind = "pad_disconnected"
            rows.append({"kind": kind, "reference": reference, "pad": pad, "before": a, "after": b})
    return rows
