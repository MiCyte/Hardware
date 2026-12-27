#!/usr/bin/env python3
"""Write ``vectors/hbi.json`` from the reference: ``python3 make_vectors.py``.

``python3 make_vectors.py --check`` writes nothing, and says whether the file on disk is
the one this would write.

Every key, secret and fresh value in the file is made by one rule, so that anyone can
make the same file: the SHA-256 of ``"micyte hbi test: "`` and the value's name, cut to
the octets it needs. THEY ARE PUBLISHED. They are for checking an implementation and must
never be put on a board.

The file is what a second implementation is held to. This script is how the file was
made. ``check_hbi.py``, which does not import it, is what holds the reference to the file.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "reference"))

import conversation  # noqa: E402  (the path above is how they are found)
import hardware  # noqa: E402
import hbi  # noqa: E402

OUT = HERE / "vectors" / "hbi.json"
RULE = "micyte hbi test: "


def value(name: str, octets: int = 32) -> bytes:
    return hashlib.sha256((RULE + name).encode()).digest()[:octets]


def fill(count: int) -> bytes:
    return bytes(i % 251 for i in range(count))


def padded(unit: hbi.Unit) -> str:
    return hbi.pack_unit(unit).hex()


KIND = {name: code for code, name in hbi.KINDS.items()}

# -- the published keys and values ------------------------------------------------------

KEY_NAMES = ("principal", "uni-mod", "fab-mod", "spare", "stranger", "another principal")
SEED = {name: value("key " + name) for name in KEY_NAMES}
PUBLIC = {name: hbi.public_key(seed) for name, seed in SEED.items()}

FRESH_NAMES = (
    "uni-mod start", "fab-mod start", "fab-mod start 2", "spare start", "spare start 2",
    "spare start 3", "stranger start",
    "uni-mod join 1 fresh", "uni-mod join 2 fresh",
    "fab-mod join 1 fresh", "fab-mod join 2 fresh", "fab-mod join 3 fresh",
    "fab-mod join 4 fresh", "fab-mod join 5 fresh", "fab-mod join 6 fresh",
    "fab-mod join 7 fresh",
    "spare join 1 fresh", "spare join 2 fresh",
)
SECRET_NAMES = (
    "uni-mod join 1 secret", "uni-mod join 2 secret",
    "fab-mod join 1 secret", "fab-mod join 2 secret", "fab-mod join 3 secret",
    "fab-mod join 4 secret", "fab-mod join 5 secret", "fab-mod join 6 secret",
    "fab-mod join 7 secret",
    "spare join 1 secret", "spare join 2 secret",
    "principal welcome 1 secret", "principal welcome 2 secret", "principal welcome 3 secret",
    "principal welcome 4 secret", "principal welcome 5 secret", "principal welcome 6 secret",
    "principal welcome 7 secret", "principal welcome 8 secret", "principal welcome 9 secret",
    "principal welcome 10 secret", "principal welcome 11 secret", "principal welcome 12 secret",
    "another principal welcome secret",
    "stranger secret",
)
VALUES = {name: value(name, 8) for name in FRESH_NAMES}
VALUES.update({name: value(name, 32) for name in SECRET_NAMES})

P, UNI, FAB, MOVED, SPARE_AT, HOME = "1-5-1", "1-5-1-1", "1-5-1-1-1", "1-5-1-3-1", "1-5-1-4", "1-4-2-3"
PA, UA, FA = (hardware.station_address(n) for n in (P, UNI, FAB))
GROUP = hardware.group_address(P)
UNI_SERIAL, FAB_SERIAL, SPARE_SERIAL = "e66138a1b2c3d4e5", "0102030405060708", "0a0b0c0d0e0f1011"
TEMPERATURE = "0d11580087028000e507"   # standard/mpi/frame.md §11, "temperature-at-address"
DONE = "72"                            # the same table, "status-0"
FILE = fill(1500)


def serial(text: str) -> bytes:
    return bytes.fromhex(text)


def beat(counter: int, state: int = hbi.OK, held: int = 0) -> str:
    return hbi.pack_beat(hbi.Beat(counter, state, held)).hex()


# -- the tables that say one function each ----------------------------------------------

def constants() -> dict:
    return {
        "ethertype": f"{hbi.ETHERTYPE:04x}",
        "version": hbi.VERSION,
        "kinds": KIND,
        "always_signed": [hbi.KINDS[k] for k in hbi.ALWAYS_SIGNED],
        "to_a_group": [hbi.KINDS[k] for k in hbi.TO_A_GROUP],
        "in_parts": [hbi.KINDS[k] for k in hbi.IN_PARTS],
        "station_kinds": {name: code for code, name in hbi.STATION_KINDS.items()},
        "states": {name: code for code, name in hbi.STATES.items()},
        "piece_states": {name: code for code, name in hbi.PIECE_STATES.items()},
        "unit_payload_max": hbi.UNIT_PAYLOAD_MAX,
        "sealed_max": hbi.SEALED_MAX,
        "group_max": hbi.GROUP_MAX,
        "piece_data_max": hbi.PIECE_DATA_MAX,
        "parts_max": hbi.PARTS_MAX,
        "label": hbi.LABEL.hex(),
        "session_label": hbi.SESSION_LABEL.hex(),
        "line_version": hbi.LINE_VERSION,
        "line_kinds": {"unit": hbi.LINE_UNIT, "greeting": hbi.LINE_GREETING},
        "seconds": {"hello_every": hbi.HELLO_EVERY, "beat_every": hbi.BEAT_EVERY,
                    "again_after": hbi.AGAIN_AFTER, "join_again_after": hbi.JOIN_AGAIN_AFTER,
                    "silent_after": hbi.SILENT_AFTER},
    }


def known_answers() -> dict:
    """What the constructions answer for the inputs their own documents give. Every
    answer below is written out from that document, and the reference has to give it
    before this file is made: the file never holds what a library merely happened to say.
    They hold an implementation's constructions before anything of this convention is asked."""

    def must(what: str, got: str, want: str) -> str:
        if got != want:
            raise SystemExit(f"{what}: the reference gives {got}, and its document says {want}")
        return want

    a = "77076d0a7318a57d3c16c17251b26645df4c2f87ebc0992ab177fba51db92c2a"
    a_public = "8520f0098930a754748b7ddcb43ef75a0dbf3a0d26381af4eba4a98eaa9b4e6a"
    b = "5dab087e624a8a4b79e17f8b83800ee66f3bb1292618b6fd1c2f8b27ff88e0eb"
    b_public = "de9edb7d7b7dc1b4d35b61c2ece435373f8343c85b78674dadfc7e146f882b4f"
    shared = "4a5d9d5ba4ce2de1728e3bf480350f25e07e21c947d19e3376f09b3c1e161742"
    ed = [
        ("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
         "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "",
         "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
         "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"),
        ("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",
         "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c", "72",
         "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da"
         "085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"),
        ("c5aa8df43f9f837bedb7442f31dcb7b166d38535076f094b85ce3a2e0b4458f7",
         "fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025", "af82",
         "6291d657deec24024827e69c3abe01a30ce548a284743a445e3680d7db5ac3ac"
         "18ff9b538d16f290ae67f760984dc6594a7c15e9716ed28dc027beceea1ec40a"),
    ]
    key = bytes(range(0x80, 0xa0))
    nonce = bytes.fromhex("070000004041424344454647")
    said = bytes.fromhex("50515253c0c1c2c3c4c5c6c7")
    plain = (b"Ladies and Gentlemen of the class of '99: If I could offer you only one tip "
             b"for the future, sunscreen would be it.")
    boxed = ("d31a8d34648e60db7b86afbc53ef7ec2a4aded51296e08fea9e2b5a736ee62d6"
             "3dbea45e8ca9671282fafb69da92728b1a71de0a9e060b2905d6a5b67ecd3b36"
             "92ddbd7f2d778b8c9803aee328091b58fab324e4fad675945585808b4831d7bc"
             "3ff4def08e4b7a9de576d26586cec64b6116" "1ae10b594f09e26a7e902ecbd0600691")
    okm = "3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf34007208d5b887185865"
    cobs = [("", "01"), ("00", "0101"), ("0000", "010101"), ("11220033", "0311220233"),
            ("11223344", "0511223344"), ("11000000", "0211010101")]
    run = bytes(range(1, 255))
    long_runs = [
        ("254 octets, none zero", run, b"\xff" + run),
        ("255 octets, none zero", bytes(range(1, 256)), b"\xff" + run + b"\x02\xff"),
        ("a zero, then 254 octets, none zero", b"\x00" + run, b"\x01\xff" + run),
        ("254 octets, none zero, then a zero", bytes(range(2, 256)) + b"\x00",
         b"\xff" + bytes(range(2, 256)) + b"\x01\x01"),
        ("253 octets, none zero, then a zero and a one", bytes(range(3, 256)) + b"\x00\x01",
         b"\xfe" + bytes(range(3, 256)) + b"\x02\x01"),
    ]
    return {
        "sha256": [{"of": "616263", "from": "FIPS 180-4, appendix B.1", "is": must(
            "SHA-256", hashlib.sha256(b"abc").hexdigest(),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")}],
        "ed25519": [
            {"seed": seed, "message": message, "from": f"RFC 8032 §7.1, test {n}",
             "public": must("Ed25519 public key", hbi.public_key(bytes.fromhex(seed)).hex(), public),
             "signature": must("Ed25519 signature", hbi.signature(
                 bytes.fromhex(seed), bytes.fromhex(message)).hex(), signature)}
            for n, (seed, public, message, signature) in enumerate(ed, 1)],
        "x25519": [
            {"secret": mine, "other_public": theirs, "from": f"RFC 7748 §6.1, {who}",
             "public": must("X25519 public key", hbi.exchange_public(bytes.fromhex(mine)).hex(), public),
             "shared": must("X25519", hbi.exchange(bytes.fromhex(mine), bytes.fromhex(theirs)).hex(),
                            shared)}
            for who, mine, public, theirs in (("Alice", a, a_public, b_public),
                                              ("Bob", b, b_public, a_public))],
        "chacha20_poly1305": [
            {"key": key.hex(), "nonce": nonce.hex(), "said": said.hex(), "plain": plain.hex(),
             "from": "RFC 8439 §2.8.2",
             "sealed": must("ChaCha20-Poly1305", hbi.aead_seal(key, nonce, plain, said).hex(), boxed)}],
        "hkdf_sha256": [
            {"secret": "0b" * 22, "salt": "000102030405060708090a0b0c", "info": "f0f1f2f3f4f5f6f7f8f9",
             "octets": 42, "from": "RFC 5869 appendix A.1",
             "is": must("HKDF", hbi.hkdf(bytes.fromhex("000102030405060708090a0b0c"),
                                         bytes.fromhex("0b" * 22),
                                         bytes.fromhex("f0f1f2f3f4f5f6f7f8f9"), 42).hex(), okm)}],
        "crc16": [{"of": b"123456789".hex(), "from": "CRC-16/CCITT-FALSE, its check value",
                   "is": must("CRC-16", f"{hbi.crc16(b'123456789'):04x}", "29b1")}],
        "cobs": [{"of": raw, "is": must("COBS", hbi.cobs(bytes.fromhex(raw)).hex(), want)}
                 for raw, want in cobs]
        + [{"of_is": name, "of_octets": len(raw), "of_sha256": hashlib.sha256(raw).hexdigest(),
            "is_octets": len(want), "is_begins": want[:2].hex(), "is_ends": want[-3:].hex(),
            "is_sha256": hashlib.sha256(bytes.fromhex(must("COBS", hbi.cobs(raw).hex(), want.hex()))
                                        ).hexdigest()}
           for name, raw, want in long_runs],
    }


def keys() -> dict:
    return {name: {"seed": SEED[name].hex(), "public": PUBLIC[name].hex(),
                   "fingerprint": hbi.fingerprint(PUBLIC[name])} for name in KEY_NAMES}


def values() -> dict:
    out = {name: {"octets": VALUES[name].hex()} for name in FRESH_NAMES}
    out.update({name: {"octets": VALUES[name].hex(),
                       "exchange_public": hbi.exchange_public(VALUES[name]).hex()}
                for name in SECRET_NAMES})
    return out


def units() -> tuple[list, list]:
    ok = [
        ("a payload of ten octets, padded", hbi.CALL, 7, 0, 1, bytes.fromhex(TEMPERATURE)),
        ("the highest call number", hbi.CALL, 65535, 0, 1, bytes.fromhex(TEMPERATURE)),
        ("a payload that needs no padding", hbi.CALL, 1, 0, 1, fill(38)),
        ("one octet more than the padding", hbi.CALL, 1, 0, 1, fill(39)),
        ("a full unit, the first of two parts", hbi.ANSWER, 2, 0, 2, fill(1492)),
        ("the last of 255 parts", hbi.CALL, 3, 254, 255, fill(5)),
        ("the highest kind", hbi.CONFIRM, 0, 0, 1, fill(136)),
        ("no payload", hbi.BEAT, 0, 0, 1, b""),
    ]
    good = [{"name": name, "kind": hbi.KINDS[kind], "call": call, "part": part, "parts": parts,
             "payload": payload.hex(), "octets": padded(hbi.Unit(kind, call, part, parts, payload))}
            for name, kind, call, part, parts, payload in ok]
    base = bytes.fromhex(padded(hbi.Unit(hbi.CALL, 7, 0, 1, bytes.fromhex(TEMPERATURE))))

    def changed(at: int, octets: bytes) -> str:
        return (base[:at] + octets + base[at + len(octets):]).hex()

    bad = [
        ("version 0", changed(0, b"\x00"), "draft 0 had no keys and is not read"),
        ("version 2", changed(0, b"\x02"), "a reader refuses a version it does not read"),
        ("kind 0", changed(1, b"\x00"), "not a kind"),
        ("kind 11", changed(1, b"\x0b"), "not a kind"),
        ("no parts", changed(5, b"\x00"), "a frame is one part or more"),
        ("part 1 of 1", changed(4, b"\x01"), "parts are numbered from 0"),
        ("a length past the end", changed(6, b"\x00\x3c"), "cut short"),
        ("a length above the most a unit carries", changed(6, b"\x05\xd5"), "cut short or too long"),
        ("padding that is not zero", changed(45, b"\x01"), "what follows the stated length is zeros"),
        ("seven octets", base[:7].hex(), "shorter than a header"),
        ("a beat in two parts", changed(1, b"\x05")[:8] + changed(4, b"\x00\x02")[8:12]
         + base[6:].hex(), "only a call and an answer are cut into parts"),
        ("a hello in two parts", changed(1, b"\x03")[:8] + changed(4, b"\x00\x02")[8:12]
         + base[6:].hex(), "only a call and an answer are cut into parts"),
        ("a piece in two parts", changed(1, b"\x09")[:8] + changed(4, b"\x00\x02")[8:12]
         + base[6:].hex(), "only a call and an answer are cut into parts"),
    ]
    return good, [{"name": n, "octets": o, "why": w} for n, o, w in bad]


def frames() -> tuple[list, list, list]:
    sizes = [("one part", hbi.CALL, 5, 10), ("exactly one full part", hbi.CALL, 5, hbi.SEALED_MAX),
             ("one octet into a second part", hbi.CALL, 5, hbi.SEALED_MAX + 1),
             ("three parts", hbi.ANSWER, 6, 4000),
             ("the longest frame carried", hbi.ANSWER, 6, hbi.SEALED_MAX * hbi.PARTS_MAX)]
    out = []
    for name, kind, call, octets in sizes:
        frame = fill(octets)
        cut = hbi.cut(kind, call, frame)
        out.append({
            "name": name, "kind": hbi.KINDS[kind], "call": call, "frame_octets": octets,
            "frame_is": "octet i is i mod 251",
            "frame_sha256": hashlib.sha256(frame).hexdigest(), "parts": len(cut),
            "last_payload_octets": len(cut[-1].payload),
            "first_part": [cut[0].call, cut[0].part, cut[0].parts, len(cut[0].payload)],
            "last_part": [cut[-1].call, cut[-1].part, cut[-1].parts, len(cut[-1].payload)],
            "part_is": "call, part, parts and payload octets of the unit as it is meant, before it is sealed",
        })
    full = hbi.SEALED_MAX
    runs = [
        ("a part is missing", [[6, 0, 3, full], [6, 1, 3, full]], "the count says three"),
        ("out of order", [[6, 1, 3, full], [6, 0, 3, full], [6, 2, 3, 1064]],
         "parts arrive in order on one wire; a receiver does not sort"),
        ("a part of another call", [[6, 0, 3, full], [9, 1, 3, full], [6, 2, 3, 1064]],
         "one frame's parts carry one number"),
        ("a middle part that is not full", [[6, 0, 3, full], [6, 1, 3, full - 1], [6, 2, 3, 1064]],
         "every part but the last is full"),
    ]
    refused_runs = [{"name": name, "kind": "answer", "given": given,
                     "given_is": "call, part, parts and payload octets of each unit handed over",
                     "why": why} for name, given, why in runs]
    refused_cuts = [
        {"name": "one octet more than the longest frame", "frame_octets": full * hbi.PARTS_MAX + 1},
        {"name": "no frame at all", "frame_octets": 0},
    ]
    return out, refused_runs, refused_cuts


PATHS = ["1", "1-5-1", "1-5-1-1", "1-5-1-2", "1-5-1-2-1", "1-5-1-4-1", "1-4-2", "1-4-2-3",
         "1-5-1-31", "1-5-2-3-1-1"]
REFUSED_PATHS = [("", "empty"), ("00485a", "a zero octet in front"),
                 ("90b5", "bits left over after the last ordinal"),
                 ("242d", "cut off in the last ordinal"),
                 ("094b", "the count says four ordinals and two follow"), ("01", "no count")]


def hellos() -> tuple[list, list]:
    cases = [
        ("a uni-mod at the head of the chain", UNI_SERIAL, hbi.UNI_MOD, (1, 0, 0), hbi.NOBODY,
         "uni-mod start", "uni-mod"),
        ("a fab-mod behind the first uni-mod", FAB_SERIAL, hbi.FAB_MOD, (1, 0, 0), UA,
         "fab-mod start", "fab-mod"),
        ("something else", SPARE_SERIAL, hbi.OTHER, (255, 255, 255), hbi.NOBODY,
         "spare start", "spare"),
    ]
    good = []
    for name, said, kind, firmware, behind, fresh, key in cases:
        hello = hbi.Hello(serial(said), kind, firmware, behind, VALUES[fresh], PUBLIC[key])
        good.append({"name": name, "serial": said, "station_kind": hbi.STATION_KINDS[kind],
                     "firmware": list(firmware), "behind": behind, "fresh": VALUES[fresh].hex(),
                     "key": PUBLIC[key].hex(), "body": hbi.pack_hello(hello).hex(),
                     "sent_from": hbi.unplaced_address(serial(said)), "sent_to": hbi.BROADCAST})
    body = bytes.fromhex(good[0]["body"])
    bad = [
        {"body": body[:-1].hex(), "why": "57 octets"},
        {"body": (body + b"\x00").hex(), "why": "59 octets"},
        {"body": (body[:8] + b"\x03" + body[9:]).hex(), "why": "3 is not a kind of station"},
        {"body": body[:18].hex(), "why": "a hello of draft 0: no fresh value and no key"},
    ]
    return good, bad


def assigns() -> tuple[list, list]:
    cases = [
        ("the first uni-mod: a junction writes nothing", UNI_SERIAL, "uni-mod start", UNI, None),
        ("the fab-mod behind it, and the log it writes", FAB_SERIAL, "fab-mod start", FAB, HOME),
        ("a device whose home is a sandbox", SPARE_SERIAL, "spare start", "1-5-1-2-1", "1-4-2"),
    ]
    good = []
    for name, said, fresh, node, home in cases:
        assign = hbi.Assign(serial(said), VALUES[fresh], hardware.parse_path(node),
                            hardware.parse_path(home) if home else None, PUBLIC["principal"])
        good.append({"name": name, "serial": said, "fresh": VALUES[fresh].hex(), "node": node,
                     "home": home, "key": PUBLIC["principal"].hex(),
                     "body": hbi.pack_assign(assign).hex(),
                     "sent_to": hbi.unplaced_address(serial(said)),
                     "address_from_then_on": hardware.station_address(node)})
    head = serial(UNI_SERIAL) + VALUES["uni-mod start"]
    key = PUBLIC["principal"]

    def body(node: bytes, home: bytes) -> str:
        return (head + bytes([len(node)]) + node + bytes([len(home)]) + home + key).hex()

    fab, source = hbi.pack_path(FAB), hbi.pack_path(HOME)
    bad = [
        ("the network's own node", body(hbi.pack_path("1-5-1"), b""), "a station is given a device node"),
        ("a node under another branch", body(hbi.pack_path("1-4-2"), b""), "not beneath 1-5"),
        ("a home beneath the devices branch", body(fab, hbi.pack_path("1-5-1-2")), "a home is beneath 1-4"),
        ("a home that is a version", body(fab, hbi.pack_path("1-4-2-3-1")),
         "a home is a sandbox or a source"),
        ("cut short", (head + bytes([len(fab)]) + fab + bytes([len(source) + 40]) + source + key).hex(),
         "the home's length passes the end"),
        ("an octet left over", body(fab, source) + "00", "the lengths do not add up"),
        ("no node", body(b"", source), "a place is a node"),
        ("a key too long for an address", body(hbi.pack_path("1-5-1-1024-1024-1024-1024"), b""),
         "reached through the node above; never given as a station's place"),
        ("no key", body(fab, source)[:-64], "an assign names the principal node's key"),
        ("an assign of draft 0", (serial(UNI_SERIAL) + bytes([len(fab)]) + fab + bytes([len(source)])
                                 + source).hex(), "no fresh value and no key"),
    ]
    return good, [{"name": n, "body": b, "why": w} for n, b, w in bad]


def beats() -> tuple[list, list]:
    cases = [(0, hbi.OK, 0), (1, hbi.BUSY, 3), (0xFFFFFFFF, hbi.FAULT, 0xFFFF)]
    good = [{"counter": c, "state": hbi.STATES[s], "held": h, "payload": beat(c, s, h)}
            for c, s, h in cases]
    bad = [{"payload": "00000001030000", "why": "3 is not a state"},
           {"payload": "000000010000", "why": "6 octets"},
           {"payload": "0000000100000000", "why": "8 octets"}]
    return good, bad


def joins_welcomes_confirms() -> dict:
    fresh, secret = VALUES["uni-mod join 1 fresh"], VALUES["uni-mod join 1 secret"]
    mine = VALUES["principal welcome 1 secret"]
    station, principal = hbi.exchange_public(secret), hbi.exchange_public(mine)
    floor = hbi.group_count(7, 0)
    join = hbi.pack_join(hbi.Join(fresh, station))
    welcome = hbi.pack_welcome(hbi.Welcome(fresh, principal, floor))
    confirm = hbi.pack_confirm(hbi.Confirm(fresh, station, principal))
    return {
        "joins": [{"fresh": fresh.hex(), "exchange": station.hex(), "body": join.hex()}],
        "refused_joins": [{"body": join[:-1].hex(), "why": "39 octets"},
                          {"body": (join + b"\x00").hex(), "why": "41 octets"}],
        "welcomes": [
            {"echo": fresh.hex(), "exchange": principal.hex(), "floor": floor, "body": welcome.hex()},
            {"echo": fresh.hex(), "exchange": principal.hex(), "floor": 2 ** 64 - 1,
             "body": hbi.pack_welcome(hbi.Welcome(fresh, principal, 2 ** 64 - 1)).hex()}],
        "refused_welcomes": [{"body": welcome[:-1].hex(), "why": "47 octets"},
                             {"body": (welcome + b"\x00").hex(), "why": "49 octets"}],
        "confirms": [{"fresh": fresh.hex(), "station_exchange": station.hex(),
                      "principal_exchange": principal.hex(), "body": confirm.hex()}],
        "refused_confirms": [{"body": confirm[:-1].hex(), "why": "71 octets"},
                             {"body": (confirm + b"\x00").hex(), "why": "73 octets"}],
    }


def group_counts() -> tuple[list, list]:
    cases = [(1, 0), (1, 1), (7, 0), (7, 1), (8, 1), (0xFFFFFFFF, 0xFFFFFFFF)]
    good = [{"start": a, "sent": b, "count": hbi.group_count(a, b),
             "octets": hbi.group_count(a, b).to_bytes(8, "big").hex()} for a, b in cases]
    bad = [{"start": 0, "sent": 1, "why": "a start is numbered from 1"},
           {"start": 2 ** 32, "sent": 0, "why": "a start is 32 bits"},
           {"start": 1, "sent": 2 ** 32, "why": "a count since a start is 32 bits"}]
    return good, bad


def fetches_pieces() -> dict:
    digest = hashlib.sha256(FILE).digest()
    asks = [(0, hbi.PIECE_DATA_MAX), (hbi.PIECE_DATA_MAX, hbi.PIECE_DATA_MAX), (1500, 1), (0, 1),
            (2 ** 64 - 1, hbi.PIECE_DATA_MAX)]
    fetches = [{"digest": digest.hex(), "offset": offset, "want": want,
                "payload": hbi.pack_fetch(hbi.Fetch(digest, offset, want)).hex()}
               for offset, want in asks]
    one = bytes.fromhex(fetches[0]["payload"])
    refused_fetches = [
        {"payload": one[:-1].hex(), "why": "41 octets"},
        {"payload": (one + b"\x00").hex(), "why": "43 octets"},
        {"payload": (one[:40] + b"\x00\x00").hex(), "why": "a fetch asks for at least one octet"},
        {"payload": (one[:40] + (hbi.PIECE_DATA_MAX + 1).to_bytes(2, "big")).hex(),
         "why": "more than one piece carries"},
    ]
    pieces_of = []
    for offset, want in asks[:4]:
        piece = hbi.piece_of(FILE, hbi.Fetch(digest, offset, want))
        payload = hbi.pack_piece(piece)
        pieces_of.append({
            "file_octets": len(FILE), "file_is": "octet i is i mod 251", "file_sha256": digest.hex(),
            "offset": offset, "want": want, "state": "here", "total": piece.total,
            "data_octets": len(piece.data), "data_sha256": hashlib.sha256(piece.data).hexdigest(),
            "payload_begins": payload[:17].hex(), "payload_octets": len(payload),
            "payload_sha256": hashlib.sha256(payload).hexdigest()})
    pieces = [{"state": hbi.PIECE_STATES[state], "offset": offset, "total": 0, "data": "",
               "payload": hbi.pack_piece(hbi.Piece(state, offset, 0, b"")).hex()}
              for state, offset in ((hbi.UNKNOWN, 0), (hbi.LATER, 1451), (hbi.NOT_YOURS, 0))]
    pieces.append({"state": "here", "offset": 4, "total": 7, "data": "040506",
                   "payload": hbi.pack_piece(hbi.Piece(hbi.HERE, 4, 7, bytes([4, 5, 6]))).hex()})
    pieces.append({"state": "here", "offset": 0, "total": 0, "data": "",
                   "payload": hbi.pack_piece(hbi.Piece(hbi.HERE, 0, 0, b"")).hex()})

    def raw(state: int, offset: int, total: int, data: bytes) -> str:
        return (bytes([state]) + offset.to_bytes(8, "big") + total.to_bytes(8, "big") + data).hex()

    refused_pieces = [
        {"payload": raw(4, 0, 0, b""), "why": "4 is not what a piece says"},
        {"payload": raw(hbi.UNKNOWN, 0, 9, b""), "why": "a file that is not here has no length"},
        {"payload": raw(hbi.LATER, 0, 0, b"\x01"), "why": "a file that is not here has no data"},
        {"payload": raw(hbi.HERE, 5, 7, bytes(3)), "why": "three octets from 5 run past a file of 7"},
        {"payload": raw(hbi.HERE, 9, 7, bytes(1)), "why": "an offset past the end carries nothing"},
        {"payload": raw(hbi.HERE, 0, 0, b"")[:-2], "why": "16 octets"},
    ]
    return {"fetches": fetches, "refused_fetches": refused_fetches, "pieces_of": pieces_of,
            "pieces": pieces, "refused_pieces": refused_pieces}


# -- a unit signed, a session, a unit sealed --------------------------------------------

def signed() -> tuple[list, list]:
    hello = hbi.pack_hello(hbi.Hello(serial(UNI_SERIAL), hbi.UNI_MOD, (1, 0, 0), hbi.NOBODY,
                                     VALUES["uni-mod start"], PUBLIC["uni-mod"]))
    unplaced = hbi.unplaced_address(serial(UNI_SERIAL))
    cases = [
        ("a hello", "uni-mod", hbi.BROADCAST, unplaced, hbi.Unit(hbi.HELLO, 0, 0, 1, hello)),
        ("a beat to the bus's group", "principal", GROUP, PA,
         hbi.Unit(hbi.BEAT, 0, 0, 1, hbi.pack_group(hbi.group_count(7, 1), bytes.fromhex(beat(0))))),
        ("a call to the group of one junction", "principal", hardware.group_address(UNI), PA,
         hbi.Unit(hbi.CALL, 1, 0, 1,
                  hbi.pack_group(hbi.group_count(7, 2), bytes.fromhex(TEMPERATURE)))),
        ("the most a unit for a group carries", "principal", GROUP, PA,
         hbi.Unit(hbi.CALL, 2, 0, 1, hbi.pack_group(hbi.group_count(7, 3), fill(hbi.GROUP_MAX)))),
    ]
    good = []
    for name, key, destination, source, unit in cases:
        sent = hbi.sign(SEED[key], destination, source, unit)
        head = hbi.pack_unit(sent, pad=False)[:8]
        message = hbi.LABEL + bytes.fromhex(destination.replace(":", "") + source.replace(":", "")) \
            + head + unit.payload
        long = len(unit.payload) > 200
        good.append({
            "name": name, "key": key, "destination": destination, "source": source,
            "kind": hbi.KINDS[unit.kind], "call": unit.call,
            **({"body_is": "the count 0000000700000003, then octet i is i mod 251",
                "body_octets": len(unit.payload),
                "body_sha256": hashlib.sha256(unit.payload).hexdigest()} if long
               else {"body": unit.payload.hex()}),
            "header": head.hex(),
            **({"signed_sha256": hashlib.sha256(message).hexdigest()} if long
               else {"signed": message.hex()}),
            "signed_is": "the label, the destination, the source, the header as sent, the body",
            "signature": sent.payload[-64:].hex(),
            **({"octets_sha256": hashlib.sha256(hbi.pack_unit(sent)).hexdigest(),
                "octets_count": len(hbi.pack_unit(sent))} if long
               else {"octets": padded(sent)}),
        })
    # what is refused, each made from the beat to the group
    name, key, destination, source, unit = cases[1]
    sent = hbi.sign(SEED[key], destination, source, unit)
    octets = hbi.pack_unit(sent)

    def flip(at: int) -> str:
        return (octets[:at] + bytes([octets[at] ^ 1]) + octets[at + 1:]).hex()

    other = hbi.sign(SEED["stranger"], destination, source, unit)
    unlabelled = hbi.Unit(unit.kind, unit.call, 0, 1, unit.payload + hbi.signature(
        SEED[key], bytes.fromhex(destination.replace(":", "") + source.replace(":", ""))
        + hbi.pack_unit(sent, pad=False)[:8] + unit.payload))
    as_draft = hbi.Unit(unit.kind, unit.call, 0, 1, unit.payload + hbi.signature(
        SEED[key], b"micyte.hbi.v0\x00"
        + bytes.fromhex(destination.replace(":", "") + source.replace(":", ""))
        + hbi.pack_unit(sent, pad=False)[:8] + unit.payload))
    no_header = hbi.Unit(unit.kind, unit.call, 0, 1, unit.payload + hbi.signature(
        SEED[key], hbi.LABEL + bytes.fromhex(destination.replace(":", "") + source.replace(":", ""))
        + unit.payload))
    base = {"key": PUBLIC[key].hex(), "destination": destination, "source": source}
    bad = [
        {"name": "one bit of the body changed", **base, "octets": flip(8 + 3),
         "why": "the signature covers the body"},
        {"name": "one bit of the signature changed", **base, "octets": flip(8 + len(unit.payload) + 5),
         "why": "not that key's signature"},
        {"name": "the call number changed", **base, "octets": flip(3),
         "why": "the signature covers the header"},
        {"name": "the kind changed to a call", **base, "octets": octets[:1].hex() + "01" + octets[2:].hex(),
         "why": "the signature covers the header"},
        {"name": "sent to another group", **{**base, "destination": hardware.group_address(UNI)},
         "octets": octets.hex(), "why": "the signature covers who the unit is to"},
        {"name": "sent from another station", **{**base, "source": UA},
         "octets": octets.hex(), "why": "the signature covers who the unit is from"},
        {"name": "signed by another key", **base, "octets": padded(other),
         "why": "not that key's signature"},
        {"name": "signed without the label", **base, "octets": padded(unlabelled),
         "why": "what is signed begins with the label"},
        {"name": "signed with another label", **base, "octets": padded(as_draft),
         "why": "what is signed begins with this version's label"},
        {"name": "signed without the header", **base, "octets": padded(no_header),
         "why": "the signature covers the header"},
        {"name": "shorter than a signature", **base,
         "octets": padded(hbi.Unit(unit.kind, unit.call, 0, 1, sent.payload[-63:])),
         "why": "a signed unit ends with 64 octets"},
    ]
    return good, bad


def sessions() -> tuple[list, list, dict]:
    cases = [
        ("the uni-mod's first", UA, "uni-mod", "uni-mod join 1 fresh", "uni-mod join 1 secret",
         "principal welcome 1 secret"),
        ("the fab-mod's first", FA, "fab-mod", "fab-mod join 1 fresh", "fab-mod join 1 secret",
         "principal welcome 2 secret"),
    ]
    out, made = [], {}
    for name, station, key, fresh, secret, mine in cases:
        shared = hbi.exchange(VALUES[secret], hbi.exchange_public(VALUES[mine]))
        info = hbi.SESSION_LABEL + bytes.fromhex(station.replace(":", "") + PA.replace(":", "")) \
            + PUBLIC[key] + PUBLIC["principal"] + hbi.exchange_public(VALUES[secret]) \
            + hbi.exchange_public(VALUES[mine])
        up, down = hbi.session_keys(
            shared, fresh=VALUES[fresh], station=station, principal=PA, station_key=PUBLIC[key],
            principal_key=PUBLIC["principal"], station_exchange=hbi.exchange_public(VALUES[secret]),
            principal_exchange=hbi.exchange_public(VALUES[mine]))
        made[name] = (up, down)
        out.append({
            "name": name, "station": station, "principal": PA,
            "station_key": PUBLIC[key].hex(), "principal_key": PUBLIC["principal"].hex(),
            "fresh": VALUES[fresh].hex(), "station_secret": VALUES[secret].hex(),
            "principal_secret": VALUES[mine].hex(),
            "station_exchange": hbi.exchange_public(VALUES[secret]).hex(),
            "principal_exchange": hbi.exchange_public(VALUES[mine]).hex(),
            "shared": shared.hex(), "salt": VALUES[fresh].hex(), "info": info.hex(),
            "info_is": "the session label, the station's address, the principal node's, the "
                       "station's key, the principal node's, the station's exchange key, the "
                       "principal node's",
            "up": up.hex(), "down": down.hex(),
        })
    small = [
        ("00" * 32, "the point 0"),
        ("01" + "00" * 31, "the point 1"),
        ("ecffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f", "p - 1"),
        ("edffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f", "p, which is 0"),
        ("eeffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff7f", "p + 1, which is 1"),
        ("e0eb7a7c3b41b8ae1656e3faf19fc46ada098deb9c32b1fd866205165f49b800", "a point of order 8"),
        ("5f9c95bca3508c24b1d0b1559c83ef5b04445cc4581c8e86d8224eddd09f1157", "the other point of order 8"),
    ]
    refused = [{"secret": VALUES["uni-mod join 1 secret"].hex(), "exchange": point,
                "why": f"{what}: whoever holds the secret, what is shared is all zeros"}
               for point, what in small]
    return out, refused, made


def sealed(made: dict) -> tuple[list, list]:
    up, down = made["the fab-mod's first"]
    cases = [
        ("a beat, the first unit of a session", "up", 0, PA, FA,
         hbi.Unit(hbi.BEAT, 0, 0, 1, bytes.fromhex(beat(0)))),
        ("a call of ten octets", "up", 1, PA, FA, hbi.Unit(hbi.CALL, 7, 0, 1, bytes.fromhex(TEMPERATURE))),
        ("its answer", "down", 0, FA, PA, hbi.Unit(hbi.ANSWER, 7, 0, 1, bytes.fromhex(DONE))),
        ("a count that fills four octets and one more", "down", 2 ** 32, FA, PA,
         hbi.Unit(hbi.BEAT, 0, 0, 1, bytes.fromhex(beat(1)))),
        ("the highest count", "down", 2 ** 64 - 1, FA, PA,
         hbi.Unit(hbi.BEAT, 0, 0, 1, bytes.fromhex(beat(2)))),
        ("a full part, the first of two", "down", 3, FA, PA,
         hbi.Unit(hbi.CALL, 2, 0, 2, fill(hbi.SEALED_MAX))),
    ]
    good = []
    for name, way, count, destination, source, unit in cases:
        key = up if way == "up" else down
        sent = hbi.seal(key, count, destination, source, unit)
        head = hbi.pack_unit(sent, pad=False)[:8]
        long = len(unit.payload) > 200
        good.append({
            "name": name, "session": "the fab-mod's first", "key_is": way, "key": key.hex(),
            "count": count, "destination": destination, "source": source,
            "kind": hbi.KINDS[unit.kind], "call": unit.call, "part": unit.part, "parts": unit.parts,
            **({"payload_is": "octet i is i mod 251", "payload_octets": len(unit.payload)} if long
               else {"payload": unit.payload.hex()}),
            "nonce": (bytes(4) + count.to_bytes(8, "big")).hex(),
            "said": (bytes.fromhex(destination.replace(":", "") + source.replace(":", "")) + head).hex(),
            "said_is": "the destination, the source, the header as sent",
            **({"octets_sha256": hashlib.sha256(hbi.pack_unit(sent)).hexdigest(),
                "octets_count": len(hbi.pack_unit(sent)), "octets_begin": hbi.pack_unit(sent)[:16].hex(),
                "octets_end": hbi.pack_unit(sent)[-16:].hex()} if long
               else {"octets": padded(sent)}),
        })
    name, way, count, destination, source, unit = cases[1]
    sent = hbi.seal(up, count, destination, source, unit)
    octets = hbi.pack_unit(sent)
    end = 8 + len(sent.payload)

    def flip(at: int) -> str:
        return (octets[:at] + bytes([octets[at] ^ 1]) + octets[at + 1:]).hex()

    little = hbi.Unit(unit.kind, unit.call, 0, 1, count.to_bytes(8, "big") + hbi.aead_seal(
        up, bytes(4) + count.to_bytes(8, "little"), unit.payload,
        bytes.fromhex(destination.replace(":", "") + source.replace(":", "")) + octets[:8]))
    bare = hbi.Unit(unit.kind, unit.call, 0, 1, count.to_bytes(8, "big") + hbi.aead_seal(
        up, bytes(4) + count.to_bytes(8, "big"), unit.payload, b""))
    no_source = hbi.Unit(unit.kind, unit.call, 0, 1, count.to_bytes(8, "big") + hbi.aead_seal(
        up, bytes(4) + count.to_bytes(8, "big"), unit.payload,
        bytes.fromhex(destination.replace(":", "")) + octets[:8]))
    base = {"key": up.hex(), "destination": destination, "source": source, "above": -1}
    bad = [
        {"name": "one bit of the tag changed", **base, "octets": flip(end - 1),
         "why": "the tag does not agree"},
        {"name": "one bit of the sealed payload changed", **base, "octets": flip(8 + 8 + 2),
         "why": "the tag does not agree"},
        {"name": "the count changed", **base, "octets": flip(8 + 7),
         "why": "the count is what the payload was sealed with"},
        {"name": "the call number changed", **base, "octets": flip(3), "why": "the header is covered"},
        {"name": "the kind changed to an answer", **base,
         "octets": octets[:1].hex() + "02" + octets[2:].hex(), "why": "the header is covered"},
        {"name": "sent to another station", **{**base, "destination": UA}, "octets": octets.hex(),
         "why": "who the unit is to is covered"},
        {"name": "sent from another station", **{**base, "source": UA}, "octets": octets.hex(),
         "why": "who the unit is from is covered"},
        {"name": "opened with the key of the other direction", **{**base, "key": down.hex()},
         "octets": octets.hex(), "why": "each direction has its own key"},
        {"name": "a count already taken", **{**base, "above": 1}, "octets": octets.hex(),
         "above_is": "the highest count already taken in that session and direction; -1 when "
                     "none has been",
         "why": "a count is above the last one taken, or the unit is one seen before"},
        {"name": "a count below one already taken", **{**base, "above": 5}, "octets": octets.hex(),
         "why": "a count is above the last one taken"},
        {"name": "the count put into the nonce low octet first", **base, "octets": padded(little),
         "why": "the nonce is four zero octets and the count, high octet first"},
        {"name": "sealed with nothing said beside it", **base, "octets": padded(bare),
         "why": "the addresses and the header are sealed in"},
        {"name": "sealed without the source", **base, "octets": padded(no_source),
         "why": "the addresses and the header are sealed in"},
        {"name": "shorter than a count and a tag", **base,
         "octets": padded(hbi.Unit(unit.kind, unit.call, 0, 1, sent.payload[:23])),
         "why": "a sealed unit is at least 24 octets"},
        {"name": "a join made to look sealed", **base,
         "octets": octets[:1].hex() + "06" + octets[2:].hex(), "why": "a join is signed, not sealed"},
    ]
    return good, bad


def forms() -> tuple[list, list, list]:
    good = []
    for kind in hbi.KINDS:
        for destination, to in ((FA, "one placed station"), (GROUP, "a group")):
            try:
                good.append({"kind": hbi.KINDS[kind], "to": to, "destination": destination,
                             "form": hbi.form(kind, destination)})
            except hbi.MpiFormatError:
                pass
    bad = [
        {"kind": "answer", "destination": GROUP, "why": "only a call and a beat are sent to a group"},
        {"kind": "fetch", "destination": GROUP, "why": "only a call and a beat are sent to a group"},
        {"kind": "piece", "destination": GROUP, "why": "only a call and a beat are sent to a group"},
        {"kind": "call", "destination": hbi.BROADCAST, "why": "nothing is sealed for everyone"},
        {"kind": "beat", "destination": hbi.unplaced_address(serial(UNI_SERIAL)),
         "why": "a station with no place has no session"},
    ]
    who = [{"kind": hbi.KINDS[kind], "station": hbi.sends("station", kind),
            "principal": hbi.sends("principal", kind)} for kind in hbi.KINDS]
    return good, bad, who


def line() -> dict:
    sent = hbi.seal(value("a line key"), 0, PA, FA, hbi.Unit(hbi.BEAT, 0, 0, 1, bytes.fromhex(beat(0))))
    zeros = hbi.Unit(hbi.CALL, 1, 0, 1, bytes(300))
    units = []
    for name, destination, source, unit in (
            ("a sealed beat from a carried board", PA, FA, sent),
            ("a unit with a long run of zeros in it", FA, PA, zeros)):
        frame = hbi.line_unit(destination, source, unit)
        units.append({"name": name, "destination": destination, "source": source,
                      "unit": hbi.pack_unit(unit, pad=False).hex(), "line": frame.hex()})
    for salt in range(1, 255):
        # 251 octets with no zero among them, chosen so the check has none either: what
        # follows the last zero of the frame is then exactly 254 octets.
        run = hbi.Unit(hbi.CALL, 1, 0, 1, bytes((i * salt) % 255 + 1 for i in range(251)))
        inner = bytes([hbi.LINE_UNIT]) + bytes.fromhex((FA + PA).replace(":", "")) \
            + hbi.pack_unit(run, pad=False)
        if 0 not in hbi.crc16(inner).to_bytes(2, "big"):
            break
    exact = hbi.line_unit(FA, PA, run)
    if exact[-256] != 0xFF:
        raise SystemExit("the line frame does not end with a full run")
    units.append({"name": "a frame that ends with a run of exactly 254 octets", "destination": FA,
                  "source": PA, "unit": hbi.pack_unit(run, pad=False).hex(), "line": exact.hex()})
    greetings = [{"name": name, "station": station, "line": hbi.line_greeting(station).hex()}
                 for name, station in (("a carried board with no place yet",
                                        hbi.unplaced_address(serial(FAB_SERIAL))),
                                       ("the same board, placed", FA),
                                       ("the uni-mod that carries it", UA),
                                       ("a side with no address", hbi.NOBODY))]
    good = bytes.fromhex(units[0]["line"])
    inner = bytes([hbi.LINE_GREETING, 2]) + bytes.fromhex(FA.replace(":", ""))
    other_version = hbi.cobs(inner + hbi.crc16(inner).to_bytes(2, "big")) + b"\x00"
    inner = bytes([3]) + bytes(8)
    other_kind = hbi.cobs(inner + hbi.crc16(inner).to_bytes(2, "big")) + b"\x00"
    inner = bytes([hbi.LINE_UNIT]) + bytes.fromhex((PA + FA).replace(":", "")) + hbi.pack_unit(sent)
    was_padded = hbi.cobs(inner + hbi.crc16(inner).to_bytes(2, "big")) + b"\x00"
    refused = [
        {"name": "one octet changed", "line": (good[:20] + bytes([good[20] ^ 1 or 2]) + good[21:]).hex(),
         "why": "the check does not agree"},
        {"name": "no zero at the end", "line": good[:-1].hex(), "why": "a line frame ends with a zero"},
        {"name": "a zero inside", "line": (good[:10] + b"\x00" + good[10:]).hex(),
         "why": "that is two frames, and neither is whole"},
        {"name": "cut short", "line": "05112200", "why": "a run says four octets follow, and two do"},
        {"name": "cut off after a whole run", "line": (good[:5] + b"\x00").hex(),
         "why": "the check does not agree"},
        {"name": "nothing", "line": "00", "why": "an empty frame"},
        {"name": "a greeting of another line version", "line": other_version.hex(),
         "why": "version 2 of the line is not read"},
        {"name": "another kind of line frame", "line": other_kind.hex(),
         "why": "3 is not a kind of line frame"},
        {"name": "a unit with Ethernet's padding", "line": was_padded.hex(),
         "why": "a unit on the line is not padded"},
        {"name": "an empty run written after a last run of 254 octets",
         "line": (exact[:-1] + b"\x01\x00").hex(),
         "why": "a line frame is spelled one way; the octets it would give are the frame above"},
    ]
    return {"units": units, "greetings": greetings, "refused": refused}


SENDERS = [(PA, "placed", P), ("02:2d:00:00:00:00", "placed", "1-5-1-2"),
           ("02:2d:40:00:00:00", "placed", "1-5-1-2-1"),
           (hbi.unplaced_address(serial(UNI_SERIAL)), "unplaced", None)]
REFUSED_SENDERS = [("03:2d:00:00:00:00", "a group never sends"),
                   ("00:1b:44:11:3a:b7", "a manufacturer's address is not a station of this convention"),
                   (hbi.BROADCAST, "nobody sends as everyone"),
                   ("0a:2d:00:00:00:00", "0a is assigned to nothing here")]
OTHER = hbi.unplaced_address(serial(FAB_SERIAL))
TAKES = [
    ("1-5-1-2", None, [], "02:2d:00:00:00:00", True, "its own station"),
    ("1-5-1-2", None, [], "02:2d:40:00:00:00", False,
     "for the fab-mod behind it: a switch delivers it, the uni-mod's controller does not take it"),
    ("1-5-1-2", None, [], "02:2e:00:00:00:00", False, "another junction's"),
    ("1-5-1-2", None, [], "03:2c:00:00:00:00", True, "the whole bus"),
    ("1-5-1-2", None, [], "03:2d:00:00:00:00", True, "itself and what is behind it"),
    ("1-5-1-2", None, [], "03:2d:40:00:00:00", False, "a group beneath it"),
    ("1-5-1-2-1", None, [], "03:2d:00:00:00:00", True, "the group of the junction it is behind"),
    ("1-5-1-2-1", None, [], "03:2e:00:00:00:00", False, "another junction's group"),
    ("1-5-1-2", None, [], hbi.BROADCAST, False, "a hello is the principal node's"),
    ("1-5-1", None, [], hbi.BROADCAST, True, "the principal node takes a hello"),
    ("1-5-1", None, [], "03:2c:00:00:00:00", True, "the principal node is of its own bus"),
    (None, UNI_SERIAL, [], hbi.unplaced_address(serial(UNI_SERIAL)), True,
     "an assign, to a station with no place"),
    (None, UNI_SERIAL, [], OTHER, False, "another board's assign"),
    (None, UNI_SERIAL, [], "03:2c:00:00:00:00", False, "a station with no place is of no group"),
    (None, UNI_SERIAL, [], hbi.BROADCAST, False, ""),
    ("1-5-1-2", None, ["1-5-1-2-1"], "02:2d:40:00:00:00", True,
     "a uni-mod that carries its fab-mod takes what is sent to it"),
    ("1-5-1-2", None, ["1-5-1-2-1"], "03:2d:40:00:00:00", True,
     "and what is sent to the carried node's own group"),
    ("1-5-1-2", None, ["1-5-1-2-1"], "02:2d:00:00:00:00", True, "and still its own"),
    ("1-5-1-2", None, ["1-5-1-2-1"], "02:2f:00:00:00:00", False,
     "another uni-mod's fab-mod is not carried here"),
    ("1-5-1-2", None, ["1-5-1-2-1"], hbi.BROADCAST, False,
     "carrying a node does not make a station the principal"),
]
REFUSED_TAKES = [("1-5-1-2", ["1-5-1-1-1"], "02:2f:00:00:00:00",
                  "a station carries only nodes beneath its own"),
                 ("1-5-1-2", ["1-5-1-2"], "02:2d:00:00:00:00", "a station does not carry itself")]
FIRST_BUILD = [("1-5-1", "principal node", "network"), ("1-5-1-1", "uni-mod 1", "uni-mod"),
               ("1-5-1-1-1", "fab-mod, USB-A (Ender 3)", "fab-mod"), ("1-5-1-2", "uni-mod 2", "uni-mod"),
               ("1-5-1-2-1", "fab-mod, Ethernet (QIDI Q2)", "fab-mod"), ("1-5-1-3", "uni-mod 3", "uni-mod"),
               ("1-5-1-4", "uni-mod 4", "uni-mod")]


# -- the conversation -------------------------------------------------------------------

def the_conversation() -> dict:
    parties = {
        "principal": {"node": P, "key": "principal", "start": 7, "most_waiting": 3},
        "boards": {
            "uni-mod": {"serial": UNI_SERIAL, "key": "uni-mod", "station_kind": "uni-mod",
                        "firmware": [1, 0, 0], "behind": hbi.NOBODY, "fresh": "uni-mod start"},
            "fab-mod": {"serial": FAB_SERIAL, "key": "fab-mod", "station_kind": "fab-mod",
                        "firmware": [1, 0, 0], "behind": UA, "fresh": "fab-mod start"},
            "spare": {"serial": SPARE_SERIAL, "key": "spare", "station_kind": "other",
                      "firmware": [1, 0, 0], "behind": hbi.NOBODY, "fresh": "spare start"},
        },
    }
    steps: list[dict] = []

    def step(op: str, note: str, **fields: object) -> int:
        steps.append({"n": len(steps) + 1, "op": op, **fields, "note": note})
        return len(steps)

    def take(by: str, frame: int, note: str, why: str | None = None) -> int:
        return step("take", note, by=by, frame=frame, **({"why": why} if why else {}))

    def unit(kind: int, payload: str, call: int = 0, part: int = 0, parts: int = 1) -> dict:
        return {"kind": hbi.KINDS[kind], "call": call, "part": part, "parts": parts, "payload": payload}

    def fp(key: str) -> str:
        return hbi.fingerprint(PUBLIC[key])

    def enters(board: str, said: str, node: str, home: str | None, join: str, welcome: str) -> dict:
        """A board from its first hello to a session that has carried a beat each way."""
        n = {}
        n["hello"] = step("hello", f"The {board} has no place. It says hello to everyone, signed "
                          "with its own key, which the hello shows.", board=board)
        take("principal", n["hello"], "The principal node shows it as waiting, by its serial and "
             "the fingerprint of its key.")
        n["assign"] = step("assign", "A person places it, choosing it by that fingerprint. The "
                           "principal node tells the board, and says back the board's fresh value.",
                           serial=said, fingerprint=fp(board), node=node, home=home)
        take(board, n["assign"], "The board has never had a place, so this assign tells it whose "
             "it is. It keeps the key, its node and its home.")
        n["join"] = step("join", "It asks for a session, from the address of its place.",
                         board=board, fresh=f"{join} fresh", secret=f"{join} secret")
        asked = take("principal", n["join"], "The join is signed by the key that board was placed with.")
        n["welcome"] = step("welcome", "The principal node answers with its own half and its "
                            "count as it stands.", answers=asked, secret=welcome)
        take(board, n["welcome"], "The board makes the session's two keys.")
        n["confirm"] = step("confirm", "It says which welcome it took. Only the board that holds "
                            "the key now can.", board=board)
        take("principal", n["confirm"], "The session begins.")
        n["beat"] = step("send", "The first unit of the session: a beat, sealed, with count 0.",
                         **{"from": board}, unit=unit(hbi.BEAT, beat(0)))
        take("principal", n["beat"], "It opens under the station's key of the session.")
        n["answer"] = step("send", "The principal node answers a beat with a beat, so the station "
                           "knows the session works both ways.", **{"from": "principal"}, to=node,
                           unit=unit(hbi.BEAT, beat(0)))
        take(board, n["answer"], "The station has a session.")
        return n

    # A. the uni-mod
    uni = enters("uni-mod", UNI_SERIAL, UNI, None, "uni-mod join 1", "principal welcome 1 secret")
    take("uni-mod", uni["assign"], "The same assign, said again.",
         "a placed board no longer answers at the address of a board with no place")
    take("principal", uni["confirm"], "The same confirm, said again.",
         "no welcome is waiting for it: the session it made has begun")
    # B. the fab-mod behind it. It is carried: its uni-mod's controller puts these frames on the
    # wire, from the fab-mod's addresses, and nothing in the octets shows it.
    fab = enters("fab-mod", FAB_SERIAL, FAB, HOME, "fab-mod join 1", "principal welcome 2 secret")

    # C. a call up, and its answer
    call = step("send", "The fab-mod reports a temperature: a call at its own home, ten octets, sealed.",
                **{"from": "fab-mod"}, unit=unit(hbi.CALL, TEMPERATURE, call=7))
    take("principal", call, "The source address says which device, and so which home.")
    answer = step("send", "Done, nothing read.", **{"from": "principal"}, to=FAB,
                  unit=unit(hbi.ANSWER, DONE, call=7))
    take("fab-mod", answer, "The answer carries the call's number.")

    # D. to a group
    group_beat = step("group", "The principal node's own beat goes to the whole bus: signed, "
                      "with its count. Start 7, the first unit to a group since.", kind="beat",
                      content=beat(0))
    take("uni-mod", group_beat, "A station takes a unit for a group only when it holds a session, "
         "and only with a count above the last it took.")
    take("fab-mod", group_beat, "")
    group_call = step("group", "A call to one junction and what is behind it. It is not answered, "
                      "and says the same thing however often it is sent.", kind="call", call=1,
                      content=TEMPERATURE, node=UNI)
    take("uni-mod", group_call, "")
    take("fab-mod", group_call, "The fab-mod is behind that junction.")

    # E. what is said twice is dropped
    take("uni-mod", group_beat, "The beat to the group, recorded and sent again.",
         "its count is not above the last one taken")
    take("fab-mod", answer, "The sealed answer, sent again.", "its count is not above the last one taken")
    take("principal", call, "The sealed call, sent again.", "its count is not above the last one taken")
    take("uni-mod", group_call, "The call to the group, sent again: the very count it took last.",
         "its count is not above the last one taken")
    take("uni-mod", answer, "The fab-mod's answer, handed to the uni-mod.", "it is for another station")
    take("principal", uni["hello"], "The uni-mod's hello, recorded and sent again while it is "
         "plainly at its place.", "a board that holds a session here has a place")

    # F. a stranger on the wire
    forged = step("signed", "Somebody else signs a beat for the bus's group, from the principal "
                  "node's address, with a count far above the true one.", key="stranger",
                  destination=GROUP, source=PA,
                  unit=unit(hbi.BEAT, hbi.pack_group(hbi.group_count(7, 99), bytes.fromhex(beat(0))).hex()))
    take("uni-mod", forged, "", "the signature is not its principal node's")
    theirs = hbi.pack_hello(hbi.Hello(serial(UNI_SERIAL), hbi.UNI_MOD, (1, 0, 0), hbi.NOBODY,
                                      VALUES["stranger start"], PUBLIC["stranger"]))
    forged = step("signed", "A hello that claims the uni-mod's serial under another key.",
                  key="stranger", destination=hbi.BROADCAST,
                  source=hbi.unplaced_address(serial(UNI_SERIAL)), unit=unit(hbi.HELLO, theirs.hex()))
    take("principal", forged, "", "that serial has a place here under another key")
    theirs = hbi.pack_assign(hbi.Assign(serial(UNI_SERIAL), VALUES["uni-mod start"],
                                        hardware.parse_path("1-5-1-2"), None, PUBLIC["stranger"]))
    forged = step("signed", "An assign sent to the uni-mod at its place.", key="stranger",
                  destination=UA, source=PA, unit=unit(hbi.ASSIGN, theirs.hex()))
    take("uni-mod", forged, "", "a placed board takes no assign")
    true = hbi.pack_assign(hbi.Assign(serial(UNI_SERIAL), VALUES["uni-mod start"],
                                      hardware.parse_path("1-5-1-2"), None, PUBLIC["principal"]))
    forged = step("signed", "The same with the principal node's own key, which nothing honest does.",
                  key="principal", destination=UA, source=PA, unit=unit(hbi.ASSIGN, true.hex()))
    take("uni-mod", forged, "Whoever signed it.", "a placed board takes no assign")
    theirs = hbi.pack_join(hbi.Join(VALUES["stranger start"],
                                    hbi.exchange_public(VALUES["stranger secret"])))
    forged = step("signed", "A join from the uni-mod's address, signed by somebody else.",
                  key="stranger", destination=PA, source=UA, unit=unit(hbi.JOIN, theirs.hex()))
    take("principal", forged, "", "the signature is not the key that board was placed with")
    forged = step("signed", "The same join from an address where no board is placed.",
                  key="stranger", destination=PA, source=hardware.station_address("1-5-1-2"),
                  unit=unit(hbi.JOIN, theirs.hex()))
    take("principal", forged, "", "no board is placed there")
    made_up = hbi.Unit(hbi.CALL, 9, 0, 1, (5).to_bytes(8, "big") + fill(10) + bytes([0xAA]) * 16)
    forged = step("wire", "Octets shaped like a sealed call to the fab-mod.",
                  frame={"destination": FA, "source": PA, "octets": padded(made_up)})
    take("fab-mod", forged, "", "it opens under no key of the session")
    forged = step("wire", "The same octets, as if one station sent them to another.",
                  frame={"destination": UA, "source": FA, "octets": padded(made_up)})
    take("uni-mod", forged, "", "a station takes a unit from its principal node and no other")
    draft = bytes.fromhex("000100070001000a" + TEMPERATURE) + bytes(28)
    forged = step("wire", "A unit of draft 0: no version 1, no seal.",
                  frame={"destination": PA, "source": FA, "octets": draft.hex()})
    take("principal", forged, "", "version 0 is not read")

    # G. a file in pieces
    digest = hashlib.sha256(FILE).digest()

    def fetch(offset: int, name: bytes = digest) -> str:
        return hbi.pack_fetch(hbi.Fetch(name, offset, hbi.PIECE_DATA_MAX)).hex()

    def piece(offset: int) -> str:
        return hbi.pack_piece(hbi.piece_of(FILE, hbi.Fetch(digest, offset, hbi.PIECE_DATA_MAX))).hex()

    for offset, note in ((0, "A full piece: with its header the unit is 1500 octets, the most "
                          "Ethernet carries."),
                         (hbi.PIECE_DATA_MAX, "The rest of the file: 49 octets."),
                         (1500, "Asked at the end, the answer is no data and the file's length.")):
        asked = step("send", f"The fab-mod asks for the file by its digest, from octet {offset}. "
                     "The file is 1500 octets, octet i being i mod 251.",
                     **{"from": "fab-mod"}, unit=unit(hbi.FETCH, fetch(offset)))
        take("principal", asked, "")
        sent = step("send", note, **{"from": "principal"}, to=FAB, unit=unit(hbi.PIECE, piece(offset)))
        take("fab-mod", sent, "")
    asked = step("send", "A digest the principal node has no file for.", **{"from": "fab-mod"},
                 unit=unit(hbi.FETCH, fetch(0, hashlib.sha256(b"no such file").digest())))
    take("principal", asked, "")
    sent = step("send", "Unknown: no length and no data.", **{"from": "principal"}, to=FAB,
                unit=unit(hbi.PIECE, hbi.pack_piece(hbi.Piece(hbi.UNKNOWN, 0, 0, b"")).hex()))
    take("fab-mod", sent, "")

    # H. a frame longer than one unit
    long = fill(1500)
    for part, octets in enumerate((long[:hbi.SEALED_MAX], long[hbi.SEALED_MAX:])):
        sent = step("send", f"A call of 1500 octets down to the fab-mod, part {part} of 2. Each "
                    "part is sealed by itself, with the next count.", **{"from": "principal"}, to=FAB,
                    unit=unit(hbi.CALL, octets.hex(), call=2, part=part, parts=2))
        take("fab-mod", sent, "")
    sent = step("send", "One answer, after the last part.", **{"from": "fab-mod"},
                unit=unit(hbi.ANSWER, DONE, call=2))
    take("principal", sent, "")

    # I. the principal node starts again
    step("restart", "The principal node loses power and starts again. Its key and every board's "
         "key and place are in its store. No session is. Its start is now 8.", start=8)
    lost = step("send", "The fab-mod does not know. Its beat is sealed in a session the principal "
                "node no longer holds.", **{"from": "fab-mod"}, unit=unit(hbi.BEAT, beat(1)))
    take("principal", lost, "", "that station has no session")
    group_beat = step("group", "The principal node's beat to the bus, with the new start in its count.",
                      kind="beat", content=beat(0))
    take("uni-mod", group_beat, "The count's start is above the one its session was made in: the "
         "station joins again.")
    take("fab-mod", group_beat, "")
    again = step("join", "The uni-mod asks again, with a new fresh value and a new secret.",
                 board="uni-mod", fresh="uni-mod join 2 fresh", secret="uni-mod join 2 secret")
    false = hbi.pack_welcome(hbi.Welcome(VALUES["uni-mod join 2 fresh"],
                                         hbi.exchange_public(VALUES["stranger secret"]), 0))
    forged = step("signed", "Somebody else answers first: a welcome that says back the right "
                  "fresh value, from the principal node's address.", key="stranger",
                  destination=UA, source=PA, unit=unit(hbi.WELCOME, false.hex()))
    take("uni-mod", forged, "", "the signature is not its principal node's")
    take("uni-mod", uni["welcome"], "The first welcome, recorded and sent again.",
         "it answers another join")
    asked = take("principal", again, "")
    welcome = step("welcome", "", answers=asked, secret="principal welcome 3 secret")
    take("uni-mod", welcome, "")
    confirm = step("confirm", "", board="uni-mod")
    take("principal", confirm, "")
    sent = step("send", "", **{"from": "uni-mod"}, unit=unit(hbi.BEAT, beat(0)))
    take("principal", sent, "")
    sent = step("send", "", **{"from": "principal"}, to=UNI, unit=unit(hbi.BEAT, beat(0)))
    take("uni-mod", sent, "")
    take("uni-mod", group_beat, "The beat it heard before it joined again, sent again. Its "
         "count is the very floor the welcome gave.", "its count is not above the floor")

    # J. a join recorded and sent again
    asked = take("principal", uni["join"], "The uni-mod's first join, recorded and sent again. It "
                 "is a true join of that station, and the principal node cannot tell it is old.")
    welcome = step("welcome", "So it answers. The welcome it makes waits for a confirm.",
                   answers=asked, secret="principal welcome 4 secret")
    take("uni-mod", welcome, "The station asked for nothing.",
         "no join of this station is waiting for a welcome")
    take("principal", uni["confirm"], "The first confirm, recorded and sent again. It names the "
         "first welcome, and no new one can be made without the station's key.",
         "it is not the confirm of the welcome that waits")
    sent = step("send", "The session in use was never touched.", **{"from": "uni-mod"},
                unit=unit(hbi.BEAT, beat(1)))
    take("principal", sent, "")
    sent = step("send", "", **{"from": "principal"}, to=UNI, unit=unit(hbi.BEAT, beat(1)))
    take("uni-mod", sent, "")

    # K. a confirm that is lost, and a station that is given up
    again = step("join", "The fab-mod joins again too.", board="fab-mod",
                 fresh="fab-mod join 2 fresh", secret="fab-mod join 2 secret")
    asked = take("principal", again, "")
    welcome = step("welcome", "", answers=asked, secret="principal welcome 5 secret")
    take("fab-mod", welcome, "")
    step("confirm", "Its confirm is sent, and lost on the way: nobody is handed this frame.",
         board="fab-mod")
    theirs = hbi.pack_confirm(hbi.Confirm(
        VALUES["fab-mod join 2 fresh"], hbi.exchange_public(VALUES["fab-mod join 2 secret"]),
        hbi.exchange_public(VALUES["principal welcome 5 secret"])))
    forged = step("signed", "Somebody else confirms for it. All three values crossed the wire in "
                  "the open, so the confirm says the right ones.", key="stranger", destination=PA,
                  source=FA, unit=unit(hbi.CONFIRM, theirs.hex()))
    take("principal", forged, "What it cannot be is signed by the board.",
         "the signature is not the key that board was placed with")
    sent = step("send", "Its beat arrives without it.", **{"from": "fab-mod"}, unit=unit(hbi.BEAT, beat(0)))
    take("principal", sent, "A welcome that is not confirmed is not a session.",
         "that station has no session")
    confirm = step("confirm", "A station sends its confirm again every two seconds, with a beat "
                   "after it, until the principal node has answered in the session. The octets "
                   "are the same.", board="fab-mod")
    take("principal", confirm, "")
    sent = step("send", "", **{"from": "fab-mod"}, unit=unit(hbi.BEAT, beat(1)))
    take("principal", sent, "")
    sent = step("send", "", **{"from": "principal"}, to=FAB, unit=unit(hbi.BEAT, beat(1)))
    take("fab-mod", sent, "")
    step("silent", "Thirty seconds pass with nothing from the fab-mod: a cable was out. The "
         "principal node holds its session over.", node=FAB)
    sent = step("send", "The cable is back. The fab-mod's beat is sealed in the session it still holds.",
                **{"from": "fab-mod"}, unit=unit(hbi.BEAT, beat(2)))
    take("principal", sent, "It is not answered, so after thirty seconds the fab-mod joins again.",
         "that station has no session")
    again = step("join", "", board="fab-mod", fresh="fab-mod join 3 fresh", secret="fab-mod join 3 secret")
    asked = take("principal", again, "")
    welcome = step("welcome", "", answers=asked, secret="principal welcome 6 secret")
    take("fab-mod", welcome, "")
    confirm = step("confirm", "", board="fab-mod")
    take("principal", confirm, "")

    # L. a board is moved
    step("forget_place", "A person at the fab-mod makes it forget its place, and wires it behind "
         "the third junction. It keeps its own key and its principal node's.", board="fab-mod",
         fresh="fab-mod start 2", behind=hardware.station_address("1-5-1-3"))
    hello = step("hello", "It says hello again, with a new fresh value, from behind that junction.",
                 board="fab-mod")
    hello_moved = hello
    take("principal", hello, "The principal node still holds its session.",
         "a board that holds a session here has a place")
    step("silent", "Thirty seconds without a beat from that place.", node=FAB)
    take("principal", hello, "Now the hello is shown: a board that had a place and says it has none.")
    take("fab-mod", fab["assign"], "Its first assign, recorded and sent again. It is truly the "
         "principal node's, and it says back the fresh value of a hello long gone.",
         "the assign does not say back this board's fresh value")
    again = hbi.unplaced_address(serial(FAB_SERIAL))
    true = hbi.pack_assign(hbi.Assign(serial(UNI_SERIAL), VALUES["fab-mod start 2"],
                                      hardware.parse_path(MOVED), None, PUBLIC["principal"]))
    forged = step("signed", "An assign with the principal node's key that names another board's "
                  "serial, which nothing honest sends.", key="principal", destination=again,
                  source=PA, unit=unit(hbi.ASSIGN, true.hex()))
    take("fab-mod", forged, "", "the assign is for another board")
    true = hbi.pack_assign(hbi.Assign(serial(FAB_SERIAL), VALUES["fab-mod start 2"],
                                      hardware.parse_path("1-5-2-1"), None, PUBLIC["principal"]))
    forged = step("signed", "And one that places it on another bus.", key="principal",
                  destination=again, source=PA, unit=unit(hbi.ASSIGN, true.hex()))
    take("fab-mod", forged, "", "a principal node places a board beneath itself and nowhere else")
    theirs = hbi.pack_assign(hbi.Assign(serial(FAB_SERIAL), VALUES["fab-mod start 2"],
                                        hardware.parse_path(MOVED), hardware.parse_path(HOME),
                                        PUBLIC["stranger"]))
    forged = step("signed", "Somebody else tries to place it first, under a key of their own.",
                  key="stranger", destination=hbi.unplaced_address(serial(FAB_SERIAL)), source=PA,
                  unit=unit(hbi.ASSIGN, theirs.hex()))
    take("fab-mod", forged, "The board knows whose it is.", "the assign is another principal node's")
    assign = step("assign", "The person places it behind the third junction.", serial=FAB_SERIAL,
                  fingerprint=fp("fab-mod"), node=MOVED, home=HOME)
    take("fab-mod", assign, "")
    take("fab-mod", fab["assign"], "Its first assign, recorded and sent again.",
         "a placed board no longer answers at the address of a board with no place")

    # M. the one moment a wire is trusted
    hello = step("hello", "A board that has never had a place.", board="spare")
    theirs = hbi.pack_hello(hbi.Hello(serial(SPARE_SERIAL), hbi.OTHER, (1, 0, 0), hbi.NOBODY,
                                      VALUES["stranger start"], PUBLIC["stranger"]))
    claim = step("signed", "Somebody else says hello with the same serial and a key of their own.",
                 key="stranger", destination=hbi.BROADCAST,
                 source=hbi.unplaced_address(serial(SPARE_SERIAL)), unit=unit(hbi.HELLO, theirs.hex()))
    take("principal", claim, "The serial has no place, so the principal node shows what it is told.")
    true = hbi.pack_hello(hbi.Hello(serial(SPARE_SERIAL), hbi.OTHER, (1, 0, 0), hbi.NOBODY,
                                    VALUES["spare start"], PUBLIC["spare"]))
    spare_at = hbi.unplaced_address(serial(SPARE_SERIAL))
    sent = hbi.pack_unit(hbi.sign(SEED["spare"], hbi.BROADCAST, spare_at, hbi.Unit(hbi.HELLO, 0, 0, 1, true)))
    changed = sent[:8 + 9] + bytes([sent[8 + 9] ^ 2]) + sent[8 + 10:]
    forged = step("wire", "The true board's hello with its firmware number changed on the way.",
                  frame={"destination": hbi.BROADCAST, "source": spare_at, "octets": changed.hex()})
    take("principal", forged, "", "a hello is signed by the key it shows")
    forged = step("signed", "The true board's hello, signed with its own key, from an address "
                  "that is not its serial's.", key="spare", destination=hbi.BROADCAST,
                  source=hbi.unplaced_address(serial(UNI_SERIAL)), unit=unit(hbi.HELLO, true.hex()))
    take("principal", forged, "", "a hello comes from the address its serial makes")
    take("principal", hello, "And shows the true board beside it. A person tells them apart by "
         "the fingerprint, which is why a board's fingerprint is on the board.")
    theirs = hbi.pack_assign(hbi.Assign(serial(SPARE_SERIAL), VALUES["spare start"],
                                        hardware.parse_path(SPARE_AT), None, PUBLIC["stranger"]))
    said = hbi.sign(SEED["stranger"], spare_at, PA, hbi.Unit(hbi.ASSIGN, 0, 0, 1, theirs))
    elsewhere = hbi.pack_assign(hbi.Assign(serial(SPARE_SERIAL), VALUES["spare start"],
                                           hardware.parse_path("1-5-1-3"), None, PUBLIC["stranger"]))
    changed = hbi.pack_unit(hbi.Unit(hbi.ASSIGN, 0, 0, 1, elsewhere + said.payload[-64:]))
    forged = step("wire", "An assign for the new board with its node changed on the way.",
                  frame={"destination": spare_at, "source": PA, "octets": changed.hex()})
    take("spare", forged, "A first assign is believed, and is still signed by the key it names.",
         "the signature is not the key the assign names")
    forged = step("signed", "An assign for it from a junction's address.", key="stranger",
                  destination=spare_at, source=UA, unit=unit(hbi.ASSIGN, theirs.hex()))
    take("spare", forged, "", "a principal node places a board beneath itself and nowhere else")
    forged = step("signed", "And somebody else places the new board before the person does.",
                  key="stranger", destination=hbi.unplaced_address(serial(SPARE_SERIAL)), source=PA,
                  unit=unit(hbi.ASSIGN, theirs.hex()))
    take("spare", forged, "A board that has never had a place believes the first assign it is "
         "given. This is the one moment the wire has to be trusted (hyphae-bus.md §15).")
    assign = step("assign", "The person places the true board, by its fingerprint.",
                  serial=SPARE_SERIAL, fingerprint=fp("spare"), node=SPARE_AT, home=None)
    take("spare", assign, "The board is already somebody else's. It never joins, and the person "
         "sees a placed board that stays silent.",
         "a placed board no longer answers at the address of a board with no place")
    step("reset", "The person resets the board, at the board: it forgets its principal node as well.",
         board="spare", fresh="spare start 2")
    hello = step("hello", "", board="spare")
    take("principal", hello, "")
    assign = step("assign", "", serial=SPARE_SERIAL, fingerprint=fp("spare"), node=SPARE_AT, home=None)
    take("spare", assign, "Now it is this principal node's.")
    take("principal", claim, "The other claim to that serial, sent again. The serial has a place "
         "now, under the key the person chose.", "that serial has a place here under another key")
    step("send", "The spare has not joined, so the principal node has nothing to seal for it.",
         **{"from": "principal"}, to=SPARE_AT, unit=unit(hbi.BEAT, beat(0)),
         why="that station has no session")
    step("send", "And the spare seals nothing until it has a session.", **{"from": "spare"},
         unit=unit(hbi.BEAT, beat(0)), why="a station with no session sends nothing but a join")
    group_beat = step("group", "The principal node's next beat to the bus.", kind="beat", content=beat(1))
    take("spare", group_beat, "The spare is placed and has not joined yet.",
         "a station with no session takes a welcome and nothing else")
    take("uni-mod", group_beat, "")

    # N. a board that was wiped
    step("retire", "The uni-mod's board is wiped and makes a new key. A person retires its place, "
         "and the principal node forgets the key it had.", serial=UNI_SERIAL)
    sent = step("send", "The old board's session went with its place.", **{"from": "uni-mod"},
                unit=unit(hbi.BEAT, beat(2)))
    take("principal", sent, "", "no board is placed there")
    theirs = hbi.pack_hello(hbi.Hello(serial(UNI_SERIAL), hbi.UNI_MOD, (1, 0, 1), hbi.NOBODY,
                                      VALUES["stranger start"], PUBLIC["stranger"]))
    hello = step("signed", "A hello with that serial under another key was refused while the "
                 "place stood. Now it is a new board's.", key="stranger", destination=hbi.BROADCAST,
                 source=hbi.unplaced_address(serial(UNI_SERIAL)), unit=unit(hbi.HELLO, theirs.hex()))
    take("principal", hello, "It waits, to be placed by its fingerprint like any other.")

    # O. a welcome that arrives late
    again = step("join", "The fab-mod asks for a session at its new place.", board="fab-mod",
                 fresh="fab-mod join 4 fresh", secret="fab-mod join 4 secret")
    asked = take("principal", again, "")
    welcome = step("welcome", "", answers=asked, secret="principal welcome 7 secret")
    take("fab-mod", welcome, "")
    confirm = step("confirm", "", board="fab-mod")
    take("principal", confirm, "")
    again = step("join", "It asks again: thirty seconds went by with nothing sealed for it.",
                 board="fab-mod", fresh="fab-mod join 5 fresh", secret="fab-mod join 5 secret")
    asked = take("principal", again, "")
    late = step("welcome", "The welcome gives the principal node's count as it stands.",
                answers=asked, secret="principal welcome 8 secret")
    false = hbi.pack_welcome(hbi.Welcome(VALUES["fab-mod join 5 fresh"],
                                         hbi.exchange_public(VALUES["principal welcome 8 secret"]),
                                         hbi.group_count(8, 2)))
    forged = step("signed", "A welcome for that join signed with the principal node's own key and "
                  "sent to the bus's group, which nothing honest does.", key="principal",
                  destination=GROUP, source=PA, unit=unit(hbi.WELCOME, false.hex()))
    take("fab-mod", forged, "", "a welcome is sent to one station")
    after = step("group", "The next beat to the bus is sent after that welcome.", kind="beat",
                 content=beat(2))
    take("fab-mod", after, "The welcome is held back on the way and the beat arrives first. The "
         "session in use is still in use, so the beat is taken.")
    take("fab-mod", late, "The welcome arrives. Its floor is below the count the station has "
         "taken, and a floor only rises: the station keeps the higher.")
    take("fab-mod", after, "So the beat, sent again, is dropped as it would have been.",
         "its count is not above the last one taken")
    confirm = step("confirm", "", board="fab-mod")
    take("principal", confirm, "")
    sent = step("send", "", **{"from": "fab-mod"}, unit=unit(hbi.BEAT, beat(0)))
    take("principal", sent, "")
    sent = step("send", "", **{"from": "principal"}, to=MOVED, unit=unit(hbi.BEAT, beat(0)))
    take("fab-mod", sent, "")
    step("confirm", "The principal node has answered in the session, so the station has nothing "
         "left to confirm.", board="fab-mod", why="no welcome is waiting to be confirmed")

    # P. the boards that wait
    def claims(said: str) -> int:
        body = hbi.pack_hello(hbi.Hello(serial(said), hbi.OTHER, (1, 0, 0), hbi.NOBODY,
                                        VALUES["stranger start"], PUBLIC["stranger"]))
        return step("signed", "", key="stranger", destination=hbi.BROADCAST,
                    source=hbi.unplaced_address(serial(said)), unit=unit(hbi.HELLO, body.hex()))

    step("waiting", "What the principal node shows a person: each waiting board by its serial "
         "and its fingerprint. This principal node shows three at most.")
    first, second, third, fourth = (said * 8 for said in ("a1", "a2", "a3", "a4"))
    one = claims(first)
    take("principal", one, "")
    take("principal", claims(second), "")
    step("waiting", "Three wait.")
    take("principal", claims(third), "A fourth says hello. The list is full, so the board heard "
         "from longest ago goes: nothing on the wire makes the principal node keep more.")
    step("waiting", "")
    take("principal", one, "The first of them says hello again, and is now the one heard from last.")
    take("principal", claims(fourth), "")
    step("waiting", "So it is the second that went.")
    step("gone", "Thirty seconds pass with no hello from the third: it is shown no longer.",
         serial=third, fingerprint=fp("stranger"))
    step("waiting", "")
    step("assign", "A person tries to place one of them where the fab-mod is.", serial=first,
         fingerprint=fp("stranger"), node=MOVED, home=None, why="another board is placed there")
    step("assign", "Or on another bus.", serial=first, fingerprint=fp("stranger"), node="1-5-2-1",
         home=None, why="a principal node places a board beneath itself and nowhere else")
    step("assign", "Or at the principal node's own node.", serial=first, fingerprint=fp("stranger"),
         node=P, home=None, why="a station is given a device node, not the network's")
    step("waiting", "Nothing was placed, and the board still waits.")
    body = hbi.pack_hello(hbi.Hello(serial(third), hbi.OTHER, (1, 0, 0), hbi.NOBODY,
                                    VALUES["stranger start"], PUBLIC["stranger"]))
    forged = step("signed", "A hello sent to the principal node alone.", key="stranger",
                  destination=PA, source=hbi.unplaced_address(serial(third)),
                  unit=unit(hbi.HELLO, body.hex()))
    take("principal", forged, "", "a board with no place says hello to everyone and nothing else")

    # Q. a board handed to another bus
    again = step("join", "The spare joins the bus it was placed on.", board="spare",
                 fresh="spare join 1 fresh", secret="spare join 1 secret")
    asked = take("principal", again, "")
    welcome = step("welcome", "", answers=asked, secret="principal welcome 9 secret")
    take("spare", welcome, "")
    confirm = step("confirm", "", board="spare")
    take("principal", confirm, "")
    group_beat = step("group", "", kind="beat", content=beat(3))
    take("spare", group_beat, "The count it has taken is of this principal node's eighth start.")
    step("reset", "A person resets it, at the board, to hand it to another bus. It keeps its own "
         "key and nothing else: not its place, not its principal node's key, not the count it had "
         "taken.", board="spare", fresh="spare start 3")
    step("retire", "And retires the place it had here.", serial=SPARE_SERIAL)
    step("join", "A board with no place has no principal node to ask.", board="spare",
         fresh="spare join 2 fresh", secret="spare join 2 secret",
         why="a board with no place has no principal node")
    spare_at = hbi.unplaced_address(serial(SPARE_SERIAL))
    theirs = hbi.pack_assign(hbi.Assign(serial(SPARE_SERIAL), VALUES["spare start 3"],
                                        hardware.parse_path("1-5-1-2"), None,
                                        PUBLIC["another principal"]))
    placed = step("signed", "On the other bus its principal node places it. That node is 1-5-1 of "
                  "another instance, so its address is the same and its key is not.",
                  key="another principal", destination=spare_at, source=PA,
                  unit=unit(hbi.ASSIGN, theirs.hex()))
    forged = step("signed", "The same assign, sent to everyone.", key="another principal",
                  destination=hbi.BROADCAST, source=PA, unit=unit(hbi.ASSIGN, theirs.hex()))
    take("spare", forged, "A board with no place takes an assign at its own address and nowhere else.",
         "a board with no place takes its own assign and nothing else")
    take("spare", placed, "The board was reset, so it believes this assign as it believed its first.")
    again = step("join", "", board="spare", fresh="spare join 2 fresh", secret="spare join 2 secret")
    other = hardware.station_address("1-5-1-2")
    theirs = hbi.pack_welcome(hbi.Welcome(
        VALUES["spare join 2 fresh"],
        hbi.exchange_public(VALUES["another principal welcome secret"]), hbi.group_count(1, 0)))
    welcome = step("signed", "That principal node has started once and has sent nothing to a "
                   "group: its count stands far below the one the board took on the old bus.",
                   key="another principal", destination=other, source=PA,
                   unit=unit(hbi.WELCOME, theirs.hex()))
    take("spare", welcome, "")
    theirs = hbi.pack_group(hbi.group_count(1, 1), bytes.fromhex(beat(0)))
    group_beat = step("signed", "Its first beat to its bus.", key="another principal",
                      destination=GROUP, source=PA, unit=unit(hbi.BEAT, theirs.hex()))
    take("spare", group_beat, "The board takes it: a count is one principal node's, and a board "
         "that was reset holds none.")

    # R. a true key, used as nothing honest uses it
    moved_at = hardware.station_address(MOVED)
    forged = step("signed", "A beat for the bus signed with the principal node's own key, from a "
                  "junction's address.", key="principal", destination=GROUP, source=UA,
                  unit=unit(hbi.BEAT, hbi.pack_group(hbi.group_count(8, 1000), bytes.fromhex(beat(9))).hex()))
    take("fab-mod", forged, "A station takes a unit from its principal node's address and no "
         "other, whatever it is signed with.", "a station takes a unit from its principal node and no other")
    theirs = hbi.pack_join(hbi.Join(VALUES["fab-mod join 4 fresh"],
                                    hbi.exchange_public(VALUES["fab-mod join 4 secret"])))
    forged = step("signed", "A join signed with the fab-mod's own key and sent to a junction.",
                  key="fab-mod", destination=UA, source=moved_at, unit=unit(hbi.JOIN, theirs.hex()))
    take("principal", forged, "", "a station sends to its principal node and nowhere else")
    forged = step("signed", "A join signed with the principal node's own key and sent to the fab-mod.",
                  key="principal", destination=moved_at, source=PA, unit=unit(hbi.JOIN, theirs.hex()))
    take("fab-mod", forged, "A unit of a kind its sender does not send is dropped, whatever it "
         "is signed with.", "a join is not the principal node's to send")
    mine, yours = VALUES["fab-mod join 5 secret"], VALUES["principal welcome 8 secret"]
    up, _ = hbi.session_keys(
        hbi.exchange(mine, hbi.exchange_public(yours)), fresh=VALUES["fab-mod join 5 fresh"],
        station=moved_at, principal=PA, station_key=PUBLIC["fab-mod"],
        principal_key=PUBLIC["principal"], station_exchange=hbi.exchange_public(mine),
        principal_exchange=hbi.exchange_public(yours))
    piece = hbi.seal(up, 1000, PA, moved_at,
                     hbi.Unit(hbi.PIECE, 0, 0, 1, hbi.pack_piece(hbi.Piece(hbi.UNKNOWN, 0, 0, b""))))
    forged = step("wire", "A piece sealed under the fab-mod's own key of its session, with a count "
                  "the principal node has not seen.",
                  frame={"destination": PA, "source": moved_at, "octets": padded(piece)})
    take("principal", forged, "It would open. A station sends no piece, so it is dropped.",
         "a piece is not a placed station's to send")
    other = step("group", "A call to another junction's group.", kind="call", call=2,
                 content=TEMPERATURE, node="1-5-1-2")
    take("fab-mod", other, "The fab-mod is not beneath that junction.", "the unit is for another station")

    # S. what a side does not send
    step("send", "The principal node asks for no file.", **{"from": "principal"}, to=MOVED,
         unit=unit(hbi.FETCH, hbi.pack_fetch(hbi.Fetch(hashlib.sha256(FILE).digest(), 0, 100)).hex()),
         why="a fetch is not the principal node's to send")
    step("send", "A station gives out no piece.", **{"from": "fab-mod"},
         unit=unit(hbi.PIECE, hbi.pack_piece(hbi.Piece(hbi.UNKNOWN, 0, 0, b"")).hex()),
         why="a piece is not a station's to send")
    step("send", "Neither side seals a kind that is signed.", **{"from": "fab-mod"},
         unit=unit(hbi.JOIN, theirs.hex()), why="a join is signed, not sealed")
    step("hello", "A placed board says no hello.", board="fab-mod", why="a placed board says no hello")
    step("group", "Only a call and a beat are sent to a group.", kind="answer", content=DONE,
         why="only a call and a beat are sent to a group")
    step("group", "And only to a group of the principal node's own bus.", kind="beat",
         content=beat(4), node="1-5-2-1", why="the group is not of this bus")
    step("send", "No board is at the place the uni-mod had.", **{"from": "principal"}, to=UNI,
         unit=unit(hbi.BEAT, beat(0)), why="no board is placed there")
    step("restart", "A start is numbered above the last.", start=8,
         why="a start is numbered above the last")
    last = step("group", "The principal node's next beat to the bus. A unit it did not send used "
                "no count: this one follows the last it sent.", kind="beat", content=beat(4))
    take("fab-mod", last, "")

    # T. a hello recorded while its board was at its place
    step("silent", "The fab-mod is switched off. Thirty seconds pass, and the principal node "
         "holds its session over.", node=MOVED)
    take("principal", hello_moved, "Somebody sends the hello it said before it was moved, recorded "
         "then. The board holds no session, so the principal node shows what it is told: a "
         "board that has a place looks as if it were waiting.")
    step("waiting", "A person places only a board they have just put on the bus. This one they "
         "leave.")
    again = step("join", "The fab-mod is switched on again, at its place.", board="fab-mod",
                 fresh="fab-mod join 6 fresh", secret="fab-mod join 6 secret")
    asked = take("principal", again, "")
    welcome = step("welcome", "", answers=asked, secret="principal welcome 10 secret")
    take("fab-mod", welcome, "")
    confirm = step("confirm", "", board="fab-mod")
    take("principal", confirm, "The board is plainly at its place.")
    step("waiting", "So the hello that said it had none is shown no longer.")

    # U. an exchange key that shares nothing
    zeros = hbi.pack_join(hbi.Join(VALUES["fab-mod join 4 fresh"], bytes(32)))
    forged = step("signed", "A join signed with the fab-mod's own key whose exchange key is all "
                  "zeros. Whatever the other secret is, the two share nothing but zeros.",
                  key="fab-mod", destination=PA, source=moved_at, unit=unit(hbi.JOIN, zeros.hex()))
    asked = take("principal", forged, "It is a true join of that station.")
    step("welcome", "The principal node makes no session of it, and sends nothing. A library "
         "that hands back zeros here without complaint must be checked by its caller.",
         answers=asked, secret="principal welcome 11 secret", why="the two exchange keys share nothing")
    again = step("join", "The fab-mod asks again.", board="fab-mod", fresh="fab-mod join 7 fresh",
                 secret="fab-mod join 7 secret")
    false = hbi.pack_welcome(hbi.Welcome(VALUES["fab-mod join 7 fresh"], bytes(32),
                                         hbi.group_count(8, 6)))
    forged = step("signed", "A welcome for that join signed with the principal node's own key, "
                  "with an exchange key of all zeros.", key="principal", destination=moved_at,
                  source=PA, unit=unit(hbi.WELCOME, false.hex()))
    take("fab-mod", forged, "The station makes no session of it either, and still waits for a "
         "welcome.", "the two exchange keys share nothing")
    asked = take("principal", again, "")
    welcome = step("welcome", "", answers=asked, secret="principal welcome 12 secret")
    take("fab-mod", welcome, "")
    confirm = step("confirm", "", board="fab-mod")
    take("principal", confirm, "")

    played = conversation.play(parties, steps, SEED, VALUES)
    for said, record in zip(steps, played, strict=True):
        if ("why" in said) != ("refused" in record):
            raise SystemExit(f"step {said['n']}: the script and the reference disagree: {record}")
        note = said.pop("note")
        why = said.pop("why", None)
        said.update(record)
        if why:
            said["why"] = why
        if note:
            said["note"] = note
    return {"parties": parties, "steps": steps}


# -- the file ---------------------------------------------------------------------------

def build() -> dict:
    good_units, bad_units = units()
    cut, refused_runs, refused_cuts = frames()
    good_hellos, bad_hellos = hellos()
    good_assigns, bad_assigns = assigns()
    good_beats, bad_beats = beats()
    counts, bad_counts = group_counts()
    good_signed, bad_signed = signed()
    made_sessions, refused_exchanges, made = sessions()
    good_sealed, bad_sealed = sealed(made)
    good_forms, bad_forms, who = forms()
    return {
        "note": "HBI version 1. Hex is lower case, octets in wire order. `octets` is an Ethernet "
                "payload: a unit and the zeros that bring it to 46. A second implementation gives "
                "every answer here and refuses every case under a `refused_` key or marked "
                "`refused`. `why`, `note` and every key ending `_is` are for the reader and are "
                "not compared. THE KEYS AND SECRETS IN THIS FILE ARE PUBLISHED: each is the "
                "SHA-256 of 'micyte hbi test: ' and its name. Never put one on a board.",
        **constants(),
        "known_answers": known_answers(),
        "keys": keys(),
        "values": values(),
        "units": good_units, "refused_units": bad_units,
        "frames": cut, "refused_runs": refused_runs, "refused_cuts": refused_cuts,
        "paths": [{"path": p, "packed": hbi.pack_path(p).hex()} for p in PATHS],
        "refused_paths": [{"packed": p, "why": w} for p, w in REFUSED_PATHS],
        "unplaced": [{"serial": s, "address": hbi.unplaced_address(serial(s))}
                     for s in (UNI_SERIAL, FAB_SERIAL, SPARE_SERIAL, "0000000000000000")],
        "hellos": good_hellos, "refused_hellos": bad_hellos,
        "assigns": good_assigns, "refused_assigns": bad_assigns,
        "beats": good_beats, "refused_beats": bad_beats,
        **joins_welcomes_confirms(),
        "group_counts": counts, "refused_group_counts": bad_counts,
        **fetches_pieces(),
        "signed": good_signed, "refused_signed": bad_signed,
        "sessions": made_sessions, "refused_exchanges": refused_exchanges,
        "sealed": good_sealed, "refused_sealed": bad_sealed,
        "forms": good_forms, "refused_forms": bad_forms, "who_sends": who,
        "line": line(),
        "senders": [{"source": s, "is": i, "node": n} for s, i, n in SENDERS],
        "refused_senders": [{"source": s, "why": w} for s, w in REFUSED_SENDERS],
        "takes": [{"own": o, "serial": s, "carries": c, "destination": d, "takes": t, "note": n}
                  for o, s, c, d, t, n in TAKES],
        "refused_takes": [{"own": o, "carries": c, "destination": d, "why": w}
                          for o, c, d, w in REFUSED_TAKES],
        "first_build": [{"node": n, "title": t, "is": i, "route_key": hardware.route_key(n),
                         "station": hardware.station_address(n), "group": hardware.group_address(n)}
                        for n, t, i in FIRST_BUILD],
        "conversation": the_conversation(),
    }


def main() -> int:
    text = json.dumps(build(), indent=1, ensure_ascii=False) + "\n"
    if "--check" in sys.argv[1:]:
        if OUT.read_text(encoding="utf-8") == text:
            print("vectors/hbi.json is the file this would write")
            return 0
        print("vectors/hbi.json is NOT the file this would write")
        return 1
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(HERE)}: {len(text)} octets")
    return 0


if __name__ == "__main__":
    sys.exit(main())
