#!/usr/bin/env python3
"""Hold the reference to the vectors: ``python3 check.py``.

Every node's route key, addresses and parent, every junction's decision about every
destination, every long key, and every path, key and address that must be refused. A second
implementation is held to the same file: read ``vectors/hardware.json`` and compare.

Exits 0 when everything agrees and 1 with the first disagreements when anything does not.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "reference"))

import hardware  # noqa: E402  (the path above is how it is found)

wrong: list[str] = []
checked = 0


def same(what: str, got: object, want: object) -> None:
    global checked
    checked += 1
    if got != want:
        wrong.append(f"{what}: got {got!r}, the vectors say {want!r}")


def refused(what: str, call, *args: object) -> None:
    global checked
    checked += 1
    try:
        got = call(*args)
    except hardware.MpiFormatError:
        return
    wrong.append(f"{what}: answered {got!r}, and the vectors say it is refused")


def main() -> int:
    vectors = json.loads((HERE / "vectors" / "hardware.json").read_text(encoding="utf-8"))

    same("the branch", f"1-{hardware.DEVICES}", vectors["branch"])
    same("the instance's route key", hardware.route_key("1"), vectors["instance_route_key"])
    same("the bits a station address has for a key", hardware.STATION_KEY_BITS,
         vectors["station_key_bits"])

    for node in vectors["nodes"]:
        path = node["path"]
        same(f"{path} names", hardware.kind_of(path), node["names"])
        same(f"{path} rank", hardware.rank(path), node["rank"])
        same(f"{path} answers to", hardware.format_path(hardware.above(path)), node["answers_to"])
        same(f"{path} route key", hardware.route_key(path), node["route_key"])
        same(f"{path} key read back", hardware.format_path(hardware.path_of_key(node["route_key"])), path)
        same(f"{path} station", hardware.station_address(path), node["station"])
        same(f"{path} group", hardware.group_address(path), node["group"])
        for kind in ("station", "group"):
            got_kind, got_path = hardware.path_of_address(node[kind])
            same(f"{node[kind]} read back", (got_kind, hardware.format_path(got_path)), (kind, path))

    # A node's key begins with the key of every node above it, and with no other node's.
    keys = {node["path"]: node["route_key"] for node in vectors["nodes"]}
    for a, key_a in keys.items():
        for b, key_b in keys.items():
            same(f"{a}'s key begins {b}'s", key_b.startswith(key_a),
                 b == a or b.startswith(a + "-"))

    for row in vectors["decisions"]:
        for answer in ("mine", "down", "pass"):
            for destination in row[answer]:
                same(f"{row['own']} seeing a frame for {destination}",
                     hardware.decide_paths(row["own"], destination), answer)

    for long in vectors["long_keys"]:
        path = long["path"]
        same(f"{path} key length", len(hardware.route_key(path)), long["route_key_bits"])
        same(f"{path} fits a station", hardware.fits_a_station(path), False)
        refused(f"{path} station address", hardware.station_address, path)
        station = hardware.station_of(path)
        same(f"{path} is reached through", hardware.format_path(station), long["station_of"])
        same(f"{long['station_of']} station", hardware.station_address(station), long["station"])

    for case in vectors["paths_refused"]:
        refused(f"the path {case['path']} ({case['name']})", hardware.device, case["path"])
    for case in vectors["keys_refused"]:
        refused(f"the key {case['key']} ({case['name']})", hardware.path_of_key, case["key"])
    for case in vectors["addresses_refused"]:
        if "address" in case:      # an address that reads as no node
            refused(f"the address {case['address']} ({case['name']})",
                    hardware.path_of_address, case["address"])
        else:                      # a node no address can be written for
            refused(f"a station address for {case['path']} ({case['name']})",
                    hardware.station_address, case["path"])
            refused(f"a group address for {case['path']} ({case['name']})",
                    hardware.group_address, case["path"])

    if wrong:
        print(f"{len(wrong)} of {checked} checks disagree with vectors/hardware.json:")
        for line in wrong[:20]:
            print("  " + line)
        return 1
    print(f"the reference agrees with vectors/hardware.json on all {checked} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
