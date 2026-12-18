"""HBI, Hyphae Bus Interfacing: the reference, in one file (draft 0).

What crosses a Hyphae Bus, read and written: the unit an Ethernet frame carries, a frame
cut into parts and put back together, the address of a station that has not been given
its place, and the three payloads the bus adds to a call and its answer (hello, assign,
beat). ``hyphae-bus.md`` is the text. ``vectors/hbi.json`` holds this file to it, and a
second implementation (firmware in C) is right when it gives the same answers.

Python 3.10 or later, nothing to install. It imports ``hardware`` (the same directory)
for paths, route keys and station addresses, and adds nothing to them.

Everything here is bytes and integers. No socket is opened: putting a unit on a wire is
the firmware's, or the principal node's.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Iterable

import hardware
from hardware import MpiFormatError

# -- constants on the wire: appended to, never renumbered -------------------------------

#: The Ethernet frame type of an HBI unit: IEEE 802's first local experimental type. It
#: marks a wire that is closed to equipment outside this convention (hyphae-bus.md §3).
ETHERTYPE = 0x88B5

VERSION = 0

CALL = 1      # a call, as its packed frame (leans-on.md §5)
ANSWER = 2    # the answer to the call of the same number
HELLO = 3     # a station with no place says it is here
ASSIGN = 4    # the principal node gives a station its place and its home
BEAT = 5      # a station, or the principal node, says it is still here
KINDS = {CALL: "call", ANSWER: "answer", HELLO: "hello", ASSIGN: "assign", BEAT: "beat"}

HEADER_OCTETS = 8
#: The most payload one unit carries: an Ethernet payload of 1500 less the header.
UNIT_PAYLOAD_MAX = 1500 - HEADER_OCTETS
#: The least an Ethernet payload may be. A shorter unit is followed by zeros.
ETHERNET_PAYLOAD_MIN = 46
PARTS_MAX = 255

#: First octet of a station that has no place yet: assigned by its owner, for one
#: station, and never the ``02`` of a placed one.
UNPLACED_OCTET = 0x06
BROADCAST = "ff:ff:ff:ff:ff:ff"

SERIAL_OCTETS = 8

# what a station is, as it says in its hello
OTHER, UNI_MOD, FAB_MOD = 0, 1, 2
STATION_KINDS = {OTHER: "other", UNI_MOD: "uni-mod", FAB_MOD: "fab-mod"}

# what a station says of itself in a beat
OK, BUSY, FAULT = 0, 1, 2
STATES = {OK: "ok", BUSY: "busy", FAULT: "fault"}


# -- the unit ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Unit:
    """One HBI unit: what one Ethernet frame of type ``ETHERTYPE`` carries."""

    kind: int
    call: int          # the caller's number for this call; its answer carries the same
    part: int          # which part of the frame this is, from 0
    parts: int         # how many parts the frame was cut into, 1 or more
    payload: bytes


def pack_unit(unit: Unit) -> bytes:
    """The octets of a unit, padded with zeros to Ethernet's least payload."""
    if unit.kind not in KINDS:
        raise MpiFormatError(f"{unit.kind} is not a kind of unit")
    if not 0 <= unit.call <= 0xFFFF:
        raise MpiFormatError("a call number is 0 to 65535")
    if not 1 <= unit.parts <= PARTS_MAX:
        raise MpiFormatError(f"a frame is cut into 1 to {PARTS_MAX} parts")
    if not 0 <= unit.part < unit.parts:
        raise MpiFormatError("a part is numbered from 0 to one less than the count")
    if len(unit.payload) > UNIT_PAYLOAD_MAX:
        raise MpiFormatError(f"a unit carries at most {UNIT_PAYLOAD_MAX} octets")
    if unit.kind in (HELLO, ASSIGN, BEAT) and unit.parts != 1:
        raise MpiFormatError("a hello, an assign and a beat are one part")
    out = bytes([VERSION, unit.kind]) + unit.call.to_bytes(2, "big") \
        + bytes([unit.part, unit.parts]) + len(unit.payload).to_bytes(2, "big") + unit.payload
    return out + bytes(max(0, ETHERNET_PAYLOAD_MIN - len(out)))


def unpack_unit(octets: bytes) -> Unit:
    """Read a unit. Octets after its stated length are Ethernet's padding and are
    ignored only when every one of them is zero."""
    if len(octets) < HEADER_OCTETS:
        raise MpiFormatError("a unit is cut short")
    if octets[0] != VERSION:
        raise MpiFormatError(f"version {octets[0]} is not read here")
    kind, call = octets[1], int.from_bytes(octets[2:4], "big")
    part, parts = octets[4], octets[5]
    length = int.from_bytes(octets[6:8], "big")
    if kind not in KINDS:
        raise MpiFormatError(f"{kind} is not a kind of unit")
    if parts < 1 or part >= parts:
        raise MpiFormatError("a part is numbered from 0 to one less than the count")
    if length > UNIT_PAYLOAD_MAX or HEADER_OCTETS + length > len(octets):
        raise MpiFormatError("a unit is cut short")
    if any(octets[HEADER_OCTETS + length:]):
        raise MpiFormatError("octets after a unit's length are not zero")
    if kind in (HELLO, ASSIGN, BEAT) and parts != 1:
        raise MpiFormatError("a hello, an assign and a beat are one part")
    return Unit(kind, call, part, parts, bytes(octets[HEADER_OCTETS:HEADER_OCTETS + length]))


def cut(kind: int, call: int, frame: bytes) -> list[Unit]:
    """A call or an answer as the units that carry it, in order."""
    if kind not in (CALL, ANSWER):
        raise MpiFormatError("only a call and an answer are cut into parts")
    if not frame:
        raise MpiFormatError("a call and an answer carry a frame")
    pieces = [frame[i:i + UNIT_PAYLOAD_MAX] for i in range(0, len(frame), UNIT_PAYLOAD_MAX)]
    if len(pieces) > PARTS_MAX:
        raise MpiFormatError(f"a frame longer than {PARTS_MAX} parts is not carried")
    return [Unit(kind, call, index, len(pieces), piece) for index, piece in enumerate(pieces)]


def join(units: Iterable[Unit]) -> bytes:
    """The frame a run of units carries. They are one frame's, whole and in order."""
    units = list(units)
    if not units:
        raise MpiFormatError("no unit")
    first = units[0]
    if first.kind not in (CALL, ANSWER):
        raise MpiFormatError("only a call and an answer are cut into parts")
    if len(units) != first.parts:
        raise MpiFormatError("a part is missing")
    for index, unit in enumerate(units):
        if (unit.kind, unit.call, unit.parts) != (first.kind, first.call, first.parts):
            raise MpiFormatError("the parts are not one frame's")
        if unit.part != index:
            raise MpiFormatError("the parts are out of order")
        if index < len(units) - 1 and len(unit.payload) != UNIT_PAYLOAD_MAX:
            raise MpiFormatError("every part but the last is full")
    frame = b"".join(unit.payload for unit in units)
    if not frame:
        raise MpiFormatError("a call and an answer carry a frame")
    return frame


# -- a path as octets -------------------------------------------------------------------

def pack_path(path: str | Iterable[int]) -> bytes:
    """A path without its root, as the standard packs any run of bits: ``g(count)`` and
    ``g(ordinal - 1)`` for each, a ``1`` in front, read as a big-endian integer."""
    ordinals = hardware.parse_path(path) if isinstance(path, str) else hardware.check_path(path)
    rest = ordinals[1:]
    bits = hardware.g(len(rest)) + "".join(hardware.g(o - 1) for o in rest)
    whole = "1" + bits
    return int(whole, 2).to_bytes((len(whole) + 7) // 8, "big")


def unpack_path(octets: bytes) -> tuple[int, ...]:
    """The path a packed path spells, with its root. One spelling only: zeros in front
    are refused, because a length says how long the path is."""
    if not octets or octets[0] == 0:
        raise MpiFormatError("a packed path begins with its first octet")
    whole = bin(int.from_bytes(octets, "big"))[2:]
    reader = hardware.Reader(whole[1:])
    count = reader.g("a path's count")
    if count > reader.left:
        raise MpiFormatError("cut off in a path")
    rest = tuple(reader.g("an ordinal") + 1 for _ in range(count))
    if reader.left:
        raise MpiFormatError("bits are left over after a path")
    return hardware.check_path(hardware.ROOT + rest)


def _serial(serial: bytes) -> bytes:
    if len(serial) != SERIAL_OCTETS:
        raise MpiFormatError(f"a serial is {SERIAL_OCTETS} octets")
    return bytes(serial)


def _address_octets(address: str) -> bytes:
    parts = address.split(":") if isinstance(address, str) else []
    if len(parts) != 6 or any(len(p) != 2 or p.strip("0123456789abcdef") for p in parts):
        raise MpiFormatError("a station address is six octets in lower-case hex, joined by ':'")
    return bytes(int(p, 16) for p in parts)


def _address_text(octets: bytes) -> str:
    return ":".join(f"{o:02x}" for o in octets)


# -- a station with no place ------------------------------------------------------------

def unplaced_address(serial: bytes) -> str:
    """The address a station uses until it is given its place: ``06`` and the first five
    octets of the SHA-256 of its serial. Made by rule, so the principal node can say
    which board a hello came from, and never the address of a placed station."""
    return _address_text(bytes([UNPLACED_OCTET]) + hashlib.sha256(_serial(serial)).digest()[:5])


# -- hello ------------------------------------------------------------------------------

@dataclass(frozen=True)
class Hello:
    serial: bytes                     # the board's own, 8 octets
    station_kind: int                 # OTHER, UNI_MOD or FAB_MOD
    firmware: tuple[int, int, int]
    behind: str                       # the station it is wired behind, or all zeros


NOBODY = "00:00:00:00:00:00"


def pack_hello(hello: Hello) -> bytes:
    if hello.station_kind not in STATION_KINDS:
        raise MpiFormatError(f"{hello.station_kind} is not a kind of station")
    if len(hello.firmware) != 3 or any(not 0 <= n <= 255 for n in hello.firmware):
        raise MpiFormatError("a firmware version is three numbers of 0 to 255")
    return _serial(hello.serial) + bytes([hello.station_kind, *hello.firmware]) \
        + _address_octets(hello.behind)


def unpack_hello(payload: bytes) -> Hello:
    if len(payload) != SERIAL_OCTETS + 4 + 6:
        raise MpiFormatError("a hello is 18 octets")
    kind = payload[8]
    if kind not in STATION_KINDS:
        raise MpiFormatError(f"{kind} is not a kind of station")
    return Hello(payload[:8], kind, (payload[9], payload[10], payload[11]),
                 _address_text(payload[12:18]))


# -- assign -----------------------------------------------------------------------------

@dataclass(frozen=True)
class Assign:
    serial: bytes                     # whose place this is
    node: tuple[int, ...]             # the device node it is given
    home: tuple[int, ...] | None      # the node beneath 1-4 it writes to, or none


def _home(path: Iterable[int]) -> tuple[int, ...]:
    ordinals = hardware.check_path(path)
    if len(ordinals) not in (3, 4) or ordinals[1] != 4:
        raise MpiFormatError("a home is a sandbox (1-4-s) or a source of one (1-4-s-r)")
    return ordinals


def pack_assign(assign: Assign) -> bytes:
    node = hardware.device(assign.node)
    if hardware.kind_of(node) != "device":
        raise MpiFormatError("a station is given a device node, not the network's")
    if not hardware.fits_a_station(node):
        raise MpiFormatError("a place whose key does not fit a station address is not given")
    packed_node = pack_path(node)
    packed_home = pack_path(_home(assign.home)) if assign.home is not None else b""
    return _serial(assign.serial) + bytes([len(packed_node)]) + packed_node \
        + bytes([len(packed_home)]) + packed_home


def unpack_assign(payload: bytes) -> Assign:
    if len(payload) < SERIAL_OCTETS + 2:
        raise MpiFormatError("an assign is cut short")
    serial, at = payload[:SERIAL_OCTETS], SERIAL_OCTETS
    node_length = payload[at]
    at += 1
    if node_length == 0 or at + node_length + 1 > len(payload):
        raise MpiFormatError("an assign is cut short")
    node = hardware.device(unpack_path(payload[at:at + node_length]))
    if hardware.kind_of(node) != "device" or not hardware.fits_a_station(node):
        raise MpiFormatError("a station is given a device node whose key fits an address")
    at += node_length
    home_length = payload[at]
    at += 1
    if at + home_length != len(payload):
        raise MpiFormatError("an assign is the wrong length")
    home = _home(unpack_path(payload[at:at + home_length])) if home_length else None
    return Assign(serial, node, home)


# -- beat -------------------------------------------------------------------------------

@dataclass(frozen=True)
class Beat:
    counter: int       # one more than the sender's last beat; 0 after a restart
    state: int         # OK, BUSY or FAULT
    held: int          # calls the sender holds that have not been answered


def pack_beat(beat: Beat) -> bytes:
    if beat.state not in STATES:
        raise MpiFormatError(f"{beat.state} is not a state")
    if not 0 <= beat.counter <= 0xFFFFFFFF or not 0 <= beat.held <= 0xFFFF:
        raise MpiFormatError("a beat's counter or count is out of range")
    return beat.counter.to_bytes(4, "big") + bytes([beat.state]) + beat.held.to_bytes(2, "big")


def unpack_beat(payload: bytes) -> Beat:
    if len(payload) != 7:
        raise MpiFormatError("a beat is 7 octets")
    if payload[4] not in STATES:
        raise MpiFormatError(f"{payload[4]} is not a state")
    return Beat(int.from_bytes(payload[:4], "big"), payload[4],
                int.from_bytes(payload[5:7], "big"))


# -- who a unit is from, and whether a station takes it ---------------------------------

def sender(source: str) -> tuple[str, tuple[int, ...] | None]:
    """``("placed", node)`` or ``("unplaced", None)`` for a source address. Any other
    address is not a station of this convention and its unit is dropped."""
    first = _address_octets(source)[0]
    if first == UNPLACED_OCTET:
        return "unplaced", None
    if first == hardware.STATION_OCTET:
        kind, node = hardware.path_of_address(source)
        if kind == "station":
            return "placed", node
    raise MpiFormatError(f"{source} is not a station of this convention")


def takes(own: str | Iterable[int] | None, destination: str, *, serial: bytes | None = None,
          carries: Iterable[str | Iterable[int]] = ()) -> bool:
    """Whether a station takes a unit sent to ``destination``.

    ``own`` is the station's node, or ``None`` while it has no place; an unplaced station
    passes its ``serial`` and takes only what is sent to its unplaced address.
    A placed station takes what is sent to its own station address, and to the group
    address of its own node or of any node above it. Nobody but the principal node takes
    a broadcast: the one unit sent that way is a hello, and it is the principal's.

    ``carries`` names the nodes the station stands on the bus for: boards beneath it that
    have no Ethernet of their own. It takes for each what that node would take. For a
    carried board with no place yet, ask again with ``own=None`` and that board's serial.
    """
    if own is None:
        return serial is not None and destination == unplaced_address(serial)
    node = hardware.check_path(hardware.parse_path(own) if isinstance(own, str) else own)
    for carried in carries:
        below = hardware.device(carried)
        if below[:len(node)] != node or len(below) == len(node):
            raise MpiFormatError("a station carries only nodes beneath its own")
        if takes(below, destination):
            return True
    if destination == BROADCAST:
        return hardware.kind_of(node) == "network"
    first = _address_octets(destination)[0]
    if first == hardware.STATION_OCTET:
        return destination == hardware.station_address(node)
    if first == hardware.GROUP_OCTET:
        _, group = hardware.path_of_address(destination)
        return node[:len(group)] == group
    return False
