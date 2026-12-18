#!/usr/bin/env python3
"""Hold the HBI reference to its vectors: ``python3 check_hbi.py``.

Every unit and its octets, every unit that must be refused, a frame cut into parts and
put back together, a path as octets, the address of a station with no place, every hello,
assign and beat, who a unit is from, and whether a station takes it, for itself or for a
board it carries. A second implementation is held to the same file: read
``vectors/hbi.json`` and compare.

Exits 0 when everything agrees and 1 with the first disagreements when anything does not.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "reference"))

import hardware  # noqa: E402  (the path above is how it is found)
import hbi  # noqa: E402

V = json.loads((HERE / "vectors" / "hbi.json").read_text(encoding="utf-8"))
KIND = {name: code for code, name in hbi.KINDS.items()}
STATION_KIND = {name: code for code, name in hbi.STATION_KINDS.items()}
STATE = {name: code for code, name in hbi.STATES.items()}

wrong: list[str] = []
checked = 0


def short(value: object) -> str:
    text = repr(value)
    return text if len(text) <= 90 else text[:90] + "…"


def same(what: str, got: object, want: object) -> None:
    global checked
    checked += 1
    if got != want:
        wrong.append(f"{what}: got {short(got)}, the vectors say {short(want)}")


def answer(what: str, want: object, call, *args: object, **kwargs: object) -> None:
    """``same``, for a call that must answer: a refusal is a disagreement, not a crash."""
    try:
        got = call(*args, **kwargs)
    except hbi.MpiFormatError as refusal:
        got = f"refused ({refusal})"
    same(what, got, want)


def refused(what: str, call, *args: object, **kwargs: object) -> None:
    global checked
    checked += 1
    try:
        got = call(*args, **kwargs)
    except hbi.MpiFormatError:
        return
    wrong.append(f"{what}: answered {short(got)}, and the vectors say it is refused")


def fill(count: int) -> bytes:
    return bytes(i % 251 for i in range(count))


def path(text: str | None):
    return hardware.parse_path(text) if text else None


# constants
same("ethertype", f"{hbi.ETHERTYPE:04x}", V["ethertype"])
same("version", hbi.VERSION, V["version"])
same("kinds", KIND, V["kinds"])
same("station kinds", STATION_KIND, V["station_kinds"])
same("states", STATE, V["states"])
same("unit payload max", hbi.UNIT_PAYLOAD_MAX, V["unit_payload_max"])
same("parts max", hbi.PARTS_MAX, V["parts_max"])

# units, both ways
for case in V["units"]:
    unit = hbi.Unit(KIND[case["kind"]], case["call"], case["part"], case["parts"],
                    bytes.fromhex(case["payload"]))
    same(f"unit {case['name']!r} packed", hbi.pack_unit(unit).hex(), case["octets"])
    answer(f"unit {case['name']!r} read", unit, hbi.unpack_unit, bytes.fromhex(case["octets"]))
for case in V["refused_units"]:
    refused(f"unit {case['name']!r}", hbi.unpack_unit, bytes.fromhex(case["octets"]))

# a frame in parts
for case in V["frames"]:
    frame = fill(case["frame_octets"])
    same(f"frame {case['name']!r} sha256", hashlib.sha256(frame).hexdigest(), case["frame_sha256"])
    units = hbi.cut(KIND[case["kind"]], case["call"], frame)
    same(f"frame {case['name']!r} parts", len(units), case["parts"])
    same(f"frame {case['name']!r} last part", len(units[-1].payload), case["last_payload_octets"])
    same(f"frame {case['name']!r} first header", hbi.pack_unit(units[0])[:8].hex(),
         case["first_unit_header"])
    same(f"frame {case['name']!r} last header", hbi.pack_unit(units[-1])[:8].hex(),
         case["last_unit_header"])
    same(f"frame {case['name']!r} joined", hbi.join(units), frame)
three = hbi.cut(hbi.ANSWER, 6, fill(4000))
other = hbi.cut(hbi.ANSWER, 9, fill(4000))
JOINS = {
    "a part is missing": three[:2],
    "out of order": [three[1], three[0], three[2]],
    "a part of another call": [three[0], other[1], three[2]],
    "a middle part that is not full": [
        three[0], hbi.Unit(hbi.ANSWER, 6, 1, 3, three[1].payload[:-1]), three[2]],
}
for case in V["refused_joins"]:
    units = JOINS[case["name"]]
    same(f"join {case['name']!r} as given",
         [[u.call, u.part, u.parts, len(u.payload)] for u in units], case["given"])
    refused(f"join {case['name']!r}", hbi.join, units)
for case in V["refused_cuts"]:
    refused(f"cut {case['name']!r}", hbi.cut, hbi.CALL, 1, fill(case["frame_octets"]))

# a path as octets
for case in V["paths"]:
    same(f"path {case['path']} packed", hbi.pack_path(case["path"]).hex(), case["packed"])
    same(f"path {case['packed']} read", hbi.unpack_path(bytes.fromhex(case["packed"])),
         hardware.parse_path(case["path"]))
for case in V["refused_paths"]:
    refused(f"packed path {case['packed']!r}", hbi.unpack_path, bytes.fromhex(case["packed"]))

# a station with no place
for case in V["unplaced"]:
    same(f"unplaced {case['serial']}", hbi.unplaced_address(bytes.fromhex(case["serial"])),
         case["address"])

# hello, assign, beat
for case in V["hellos"]:
    hello = hbi.Hello(bytes.fromhex(case["serial"]), STATION_KIND[case["station_kind"]],
                      tuple(case["firmware"]), case["behind"])
    same(f"hello {case['name']!r} packed", hbi.pack_hello(hello).hex(), case["payload"])
    same(f"hello {case['name']!r} read", hbi.unpack_hello(bytes.fromhex(case["payload"])), hello)
    same(f"hello {case['name']!r} from", hbi.unplaced_address(hello.serial), case["sent_from"])
    same(f"hello {case['name']!r} to", hbi.BROADCAST, case["sent_to"])
for case in V["refused_hellos"]:
    refused(f"hello {case['why']!r}", hbi.unpack_hello, bytes.fromhex(case["payload"]))
for case in V["assigns"]:
    assign = hbi.Assign(bytes.fromhex(case["serial"]), path(case["node"]), path(case["home"]))
    same(f"assign {case['name']!r} packed", hbi.pack_assign(assign).hex(), case["payload"])
    same(f"assign {case['name']!r} read", hbi.unpack_assign(bytes.fromhex(case["payload"])), assign)
    same(f"assign {case['name']!r} to", hbi.unplaced_address(assign.serial), case["sent_to"])
    same(f"assign {case['name']!r} then", hardware.station_address(assign.node),
         case["address_from_then_on"])
for case in V["refused_assigns"]:
    refused(f"assign {case['name']!r}", hbi.unpack_assign, bytes.fromhex(case["payload"]))
for case in V["beats"]:
    beat = hbi.Beat(case["counter"], STATE[case["state"]], case["held"])
    same(f"beat {case['counter']} packed", hbi.pack_beat(beat).hex(), case["payload"])
    same(f"beat {case['counter']} read", hbi.unpack_beat(bytes.fromhex(case["payload"])), beat)
for case in V["refused_beats"]:
    refused(f"beat {case['why']!r}", hbi.unpack_beat, bytes.fromhex(case["payload"]))

# who a unit is from, and who takes it
for case in V["senders"]:
    answer(f"sender {case['source']}", (case["is"], path(case["node"])), hbi.sender, case["source"])
for case in V["refused_senders"]:
    refused(f"sender {case['source']}", hbi.sender, case["source"])
for case in V["takes"]:
    serial = bytes.fromhex(case["serial"]) if case["serial"] else None
    carrying = f" carrying {case['carries']}" if case["carries"] else ""
    answer(f"{case['own'] or 'a station with no place'}{carrying} takes {case['destination']}",
           case["takes"], hbi.takes, case["own"], case["destination"], serial=serial,
           carries=case["carries"])
for case in V["refused_takes"]:
    refused(f"{case['own']} carrying {case['carries']}", hbi.takes, case["own"],
            case["destination"], carries=case["carries"])

# the first build, held to the hardware tree's own reference
for row in V["first_build"]:
    same(f"{row['node']} key", hardware.route_key(row["node"]), row["route_key"])
    same(f"{row['node']} station", hardware.station_address(row["node"]), row["station"])
    same(f"{row['node']} group", hardware.group_address(row["node"]), row["group"])

if wrong:
    print(f"{len(wrong)} of {checked} checks disagree with vectors/hbi.json:")
    for line in wrong[:20]:
        print("  " + line)
    sys.exit(1)
print(f"the reference agrees with vectors/hbi.json on all {checked} checks")
