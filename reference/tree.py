#!/usr/bin/env python3
"""A hardware tree kept in one file: mint a network, wire a device, move it, retire it, draw
the hierarchy, and say what every junction does with a frame.

``hardware-tree.md`` is the draft this follows; ``hardware.py`` beside this file answers
every question about an id (its key, its addresses, a junction's decision). This file is the
part the draft lists as not yet built in the core: something that KEEPS the branch. It keeps
it as JSON so a design can be tried, drawn and argued with before any store or firmware
exists. It is a model, and the file is the whole of it.

    python3 reference/tree.py house.json init
    python3 reference/tree.py house.json network "House cable" --home 1-4-2
    python3 reference/tree.py house.json device 1-5-1 "Porch junction"
    python3 reference/tree.py house.json device 1-5-1-1 "Porch camera" --type camera --home 1-4-2-3
    python3 reference/tree.py house.json show
    python3 reference/tree.py house.json route 1-5-1-1-1
    python3 reference/tree.py house.json move 1-5-1-1-1 1-5-1-2
    python3 reference/tree.py house.json retire 1-5-1-1

The rules it holds a tree to (``hardware-tree.md`` §3 and §8):

* an ordinal is allocated, one past the highest ever used under its parent, and never reused;
* a node is retired, never removed, and what is beneath a retired node is not live;
* a device that is moved is a new node, and so is everything wired beneath it; the old nodes
  are retired and each new one keeps the title, type and home of the one it was;
* a node carries a title, a type and a home, and nothing else; a home is a node beneath
  ``1-4`` (a sandbox or a source), written here as its path and never looked up.

Python 3.10 or later, nothing to install. Pure functions take a tree and give a tree; only
``main`` reads or writes the file.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path as FilePath

sys.path.insert(0, str(FilePath(__file__).resolve().parent))

import hardware  # noqa: E402  (found beside this file, as check.py finds it)

SCHEMA = "micyte.hardware.tree.draft-1"

Path = tuple[int, ...]

#: The branch itself. A place, not a node: nothing is addressed to it.
BRANCH: Path = (*hardware.ROOT, hardware.DEVICES)

#: The branch a home is beneath: the instance's sandboxes (``leans-on.md`` §1).
SANDBOXES = 4


class TreeError(ValueError):
    """The file is not a hardware tree, or the change asked for would not leave one."""


@dataclass(frozen=True)
class Node:
    """One node beneath ``1-5``. ``type`` and ``home`` may be empty; ``retired`` is the time
    the node was retired, in seconds, or ``None`` while it is in use."""

    path: Path
    title: str = ""
    type: str = ""
    home: str = ""
    retired: int | None = None


@dataclass(frozen=True)
class Tree:
    """Nodes in path order. ``instance`` is whose tree it is, as text, or empty."""

    nodes: tuple[Node, ...] = ()
    instance: str = ""

    def node(self, path: Iterable[int]) -> Node | None:
        wanted = tuple(path)
        return next((n for n in self.nodes if n.path == wanted), None)

    def children(self, path: Iterable[int]) -> tuple[Node, ...]:
        """The nodes minted directly under ``path``, retired ones included."""
        above = tuple(path)
        return tuple(n for n in self.nodes if n.path[:-1] == above)

    def beneath(self, path: Iterable[int]) -> tuple[Node, ...]:
        """Every node under ``path`` at any depth, in path order."""
        above = tuple(path)
        return tuple(n for n in self.nodes
                     if len(n.path) > len(above) and n.path[:len(above)] == above)

    def live(self, path: Iterable[int]) -> bool:
        """Whether the node is there and neither it nor any node above it is retired."""
        wanted = tuple(path)
        if self.node(wanted) is None:
            return False
        return all(found is not None and found.retired is None
                   for found in (self.node(wanted[:depth])
                                 for depth in range(len(BRANCH) + 1, len(wanted) + 1)))


def _said(path: Iterable[int]) -> str:
    return hardware.format_path(tuple(path))


def home_path(text: str) -> str:
    """``text`` as a home, or refused: a sandbox ``1-4-s`` or a source ``1-4-s-r``. Empty is
    a device that writes nothing."""
    said = str(text or "").strip()
    if not said:
        return ""
    try:
        path = hardware.parse_path(said)
    except hardware.MpiFormatError as exc:
        raise TreeError(f"the home {said!r}: {exc}") from None
    if path[:2] != (*hardware.ROOT, SANDBOXES) or len(path) not in (3, 4):
        raise TreeError(f"the home {said!r} is not a sandbox (1-4-s) or a source (1-4-s-r)")
    return hardware.format_path(path)


def check(tree: Tree) -> Tree:
    """``tree``, refused unless it is one: every path a device path, written once, under a
    node that is there, with a home that is a sandbox or a source."""
    seen: set[Path] = set()
    for item in sorted(tree.nodes, key=lambda each: each.path):
        try:
            path = hardware.device(item.path)
        except hardware.MpiFormatError as exc:
            raise TreeError(str(exc)) from None
        if path in seen:
            raise TreeError(f"the node {_said(path)} is written twice")
        if len(path) > len(BRANCH) + 1 and path[:-1] not in seen:
            raise TreeError(f"{_said(path)} has no node above it")
        home_path(item.home)
        seen.add(path)
    return Tree(tuple(sorted(tree.nodes, key=lambda each: each.path)), tree.instance)


def next_ordinal(tree: Tree, parent: Iterable[int]) -> int:
    """One past the highest ordinal ever used under ``parent``. Retired children count."""
    return max((child.path[-1] for child in tree.children(parent)), default=0) + 1


def mint(tree: Tree, parent: str | Iterable[int], *, title: str, type: str = "",
         home: str = "") -> tuple[Tree, Node]:
    """A new node under ``parent``: a network under ``1-5``, a device under a network or
    under another device. Refused under a node that is retired or is not there."""
    above = hardware.parse_path(parent) if isinstance(parent, str) else tuple(parent)
    if above != BRANCH and not tree.live(above):
        raise TreeError(f"{_said(above)} is not a node to wire something under")
    if not str(title or "").strip():
        raise TreeError("a node has a title")
    made = Node(path=(*above, next_ordinal(tree, above)), title=str(title).strip(),
                type=str(type or "").strip(), home=home_path(home))
    return check(Tree((*tree.nodes, made), tree.instance)), made


def retire(tree: Tree, path: str | Iterable[int], *, at: int) -> Tree:
    """The node marked retired at ``at``. It keeps its place in the file and its ordinal,
    and what is beneath it is no longer live. Retiring twice changes nothing."""
    wanted = hardware.device(path)
    found = tree.node(wanted)
    if found is None:
        raise TreeError(f"{_said(wanted)} is not a node")
    if found.retired is not None:
        return tree
    return check(Tree(tuple(dataclasses.replace(n, retired=int(at)) if n.path == wanted else n
                            for n in tree.nodes), tree.instance))


def move(tree: Tree, path: str | Iterable[int], parent: str | Iterable[int], *,
         at: int) -> tuple[Tree, tuple[tuple[Path, Path], ...]]:
    """The device at ``path`` wired under ``parent`` instead, with what is wired beneath it.

    Each is a new node: an id is a place, and every one of them is somewhere else now. The
    new nodes keep the title, type and home of the ones they were, in the order those were
    minted; a node already retired is not carried. The old node is retired, which takes
    what was beneath it out of use with it. Answers the tree and each ``(old, new)`` pair.
    """
    wanted = hardware.device(path)
    above = hardware.parse_path(parent) if isinstance(parent, str) else tuple(parent)
    if hardware.kind_of(wanted) != "device":
        raise TreeError(f"{_said(wanted)} is a network: a highway is not moved, it is retired "
                        "and another is minted")
    if not tree.live(wanted):
        raise TreeError(f"{_said(wanted)} is not a device in use")
    if above == BRANCH:
        raise TreeError("a device is wired under a network or under another device")
    if above[:len(wanted)] == wanted:
        raise TreeError(f"{_said(wanted)} cannot be wired beneath itself")
    if above == wanted[:-1]:
        raise TreeError(f"{_said(wanted)} is already wired under {_said(above)}")
    moved = tree.node(wanted)
    out, new_root = mint(tree, above, title=moved.title, type=moved.type, home=moved.home)
    pairs: list[tuple[Path, Path]] = [(wanted, new_root.path)]
    placed: dict[Path, Path] = {wanted: new_root.path}
    for old in tree.beneath(wanted):
        if not tree.live(old.path):
            continue
        out, made = mint(out, placed[old.path[:-1]], title=old.title, type=old.type,
                         home=old.home)
        placed[old.path] = made.path
        pairs.append((old.path, made.path))
    return retire(out, wanted, at=at), tuple(pairs)


def describe(tree: Tree, path: str | Iterable[int], *, title: str | None = None,
             type: str | None = None, home: str | None = None) -> Tree:
    """The node with another title, type or home. None of them is addressed by, so nothing
    is re-pointed. A retired node keeps what it had."""
    wanted = hardware.device(path)
    found = tree.node(wanted)
    if found is None:
        raise TreeError(f"{_said(wanted)} is not a node")
    if found.retired is not None:
        raise TreeError(f"{_said(wanted)} is retired and keeps what it had")
    if title is not None and not title.strip():
        raise TreeError("a node has a title")
    changed = dataclasses.replace(
        found,
        title=found.title if title is None else title.strip(),
        type=found.type if type is None else type.strip(),
        home=found.home if home is None else home_path(home))
    return check(Tree(tuple(changed if n.path == wanted else n for n in tree.nodes),
                      tree.instance))


def highway(tree: Tree, destination: str | Iterable[int]) -> tuple[tuple[Path, str], ...]:
    """What each node that sees a frame for ``destination`` does with it, in the order the
    frame meets them: the junctions of a stretch of wire in ordinal order until one takes it
    or sends it down, then the stretch beneath that one. Retired nodes are not on the wire.
    """
    wanted = hardware.device(destination)
    if not tree.live(wanted):
        raise TreeError(f"{_said(wanted)} is not a node in use")
    key = hardware.route_key(wanted)
    steps: list[tuple[Path, str]] = []
    manager = hardware.network_of(wanted)
    verdict = hardware.decide(hardware.route_key(manager), key)
    steps.append((manager, verdict))
    stretch = manager
    while verdict == hardware.DOWN:
        verdict = hardware.PASS
        for junction in tree.children(stretch):
            if junction.retired is not None:
                continue
            verdict = hardware.decide(hardware.route_key(junction.path), key)
            steps.append((junction.path, verdict))
            if verdict != hardware.PASS:
                stretch = junction.path
                break
    return tuple(steps)


def draw(tree: Tree, *, retired: bool = False) -> str:
    """The hierarchy as text: each node's id, title, type, route key, station address and
    home. Retired nodes are left out unless asked for."""
    lines = [f"{_said(BRANCH)}  devices" + (f" of {tree.instance}" if tree.instance else "")]
    shown = [n for n in tree.nodes if retired or tree.live(n.path)]
    if not shown:
        return lines[0] + "\n  (no network yet)"
    width = max(len(_said(n.path)) + 2 * (len(n.path) - len(BRANCH) - 1) for n in shown)
    titles = max(len(n.title) for n in shown)
    keys = max(len(hardware.route_key(n.path)) for n in shown)
    for item in shown:
        indent = "  " * (len(item.path) - len(BRANCH) - 1)
        key = hardware.route_key(item.path)
        station = (hardware.station_address(item.path) if hardware.fits_a_station(item.path)
                   else "via " + _said(hardware.station_of(item.path)))
        parts = [f"{indent}{_said(item.path)}".ljust(width), item.title.ljust(titles),
                 key.ljust(keys), station]
        if item.type:
            parts.append(item.type)
        if item.home:
            parts.append(f"writes to {item.home}")
        if not tree.live(item.path):
            parts.append("retired")
        lines.append("  ".join(parts).rstrip())
    return "\n".join(lines)


# --- the file -------------------------------------------------------------------------------


def to_json(tree: Tree) -> str:
    nodes = []
    for item in tree.nodes:
        row: dict[str, object] = {"path": _said(item.path), "title": item.title}
        if item.type:
            row["type"] = item.type
        if item.home:
            row["home"] = item.home
        if item.retired is not None:
            row["retired"] = item.retired
        nodes.append(row)
    return json.dumps({"schema": SCHEMA, "instance": tree.instance, "nodes": nodes},
                      indent=2, ensure_ascii=False) + "\n"


def from_json(text: str) -> Tree:
    try:
        said = json.loads(text)
    except ValueError as exc:
        raise TreeError(f"the file is not JSON: {exc}") from None
    if not isinstance(said, dict) or said.get("schema") != SCHEMA:
        raise TreeError(f"the file is not a hardware tree ({SCHEMA})")
    nodes = []
    for row in said.get("nodes") or ():
        if not isinstance(row, dict) or set(row) - {"path", "title", "type", "home", "retired"}:
            raise TreeError(f"a node carries a path, a title, a type, a home and when it was "
                            f"retired, and nothing else: {row!r}")
        try:
            path = hardware.device(str(row.get("path") or ""))
        except hardware.MpiFormatError as exc:
            raise TreeError(str(exc)) from None
        when = row.get("retired")
        if when is not None and (isinstance(when, bool) or not isinstance(when, int)):
            raise TreeError(f"{_said(path)}: retired is a whole number of seconds")
        nodes.append(Node(path=path, title=str(row.get("title") or ""),
                          type=str(row.get("type") or ""), home=str(row.get("home") or ""),
                          retired=when))
    return check(Tree(tuple(nodes), str(said.get("instance") or "")))


def _write(file: FilePath, tree: Tree) -> None:
    """The whole file replaced at once, so a crash leaves the old tree or the new one."""
    scratch = file.with_name(file.name + ".writing")
    scratch.write_text(to_json(tree), encoding="utf-8")
    scratch.replace(file)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="A hardware tree kept in one file (hardware-tree.md).")
    parser.add_argument("file", type=FilePath, help="the tree's file, such as house.json")
    verbs = parser.add_subparsers(dest="verb", required=True)
    verb = verbs.add_parser("init", help="begin an empty tree")
    verb.add_argument("--instance", default="", help="whose tree it is, as text")
    for name, what in (("network", "mint a network under 1-5"),
                       ("device", "wire a device under a network or a device")):
        verb = verbs.add_parser(name, help=what)
        if name == "device":
            verb.add_argument("under", help="the node it is wired under, such as 1-5-1")
        verb.add_argument("title")
        verb.add_argument("--type", default="", help="what kind of device it is")
        verb.add_argument("--home", default="", help="the sandbox or source it writes to")
    verb = verbs.add_parser("move", help="wire a device, and what is beneath it, elsewhere")
    verb.add_argument("path")
    verb.add_argument("under")
    verb = verbs.add_parser("retire", help="take a node out of use; it keeps its id")
    verb.add_argument("path")
    verb = verbs.add_parser("describe", help="change a node's title, type or home")
    verb.add_argument("path")
    verb.add_argument("--title")
    verb.add_argument("--type")
    verb.add_argument("--home")
    verb = verbs.add_parser("show", help="draw the hierarchy")
    verb.add_argument("--retired", action="store_true", help="retired nodes too")
    verb = verbs.add_parser("route", help="what each junction does with a frame for a node")
    verb.add_argument("path")
    args = parser.parse_args(argv)

    try:
        if args.verb == "init":
            if args.file.exists():
                raise TreeError(f"{args.file} is already there; nothing is begun over a tree")
            _write(args.file, Tree(instance=args.instance.strip()))
            print(f"{args.file}: an empty tree")
            return 0
        try:
            tree = from_json(args.file.read_text(encoding="utf-8"))
        except OSError as exc:
            raise TreeError(f"{args.file} cannot be read ({exc.strerror}); begin one with init") \
                from None
        now = int(time.time())
        if args.verb in ("network", "device"):
            parent = BRANCH if args.verb == "network" else hardware.device(args.under)
            tree, made = mint(tree, parent, title=args.title, type=args.type, home=args.home)
            _write(args.file, tree)
            print(f"{_said(made.path)}  {made.title}  key {hardware.route_key(made.path)}")
        elif args.verb == "move":
            tree, pairs = move(tree, args.path, args.under, at=now)
            _write(args.file, tree)
            for old, new in pairs:
                print(f"{_said(old)} is now {_said(new)}")
        elif args.verb == "retire":
            tree = retire(tree, args.path, at=now)
            _write(args.file, tree)
            print(f"{_said(hardware.device(args.path))} is retired and keeps its id")
        elif args.verb == "describe":
            tree = describe(tree, args.path, title=args.title, type=args.type, home=args.home)
            _write(args.file, tree)
            now_is = tree.node(hardware.device(args.path))
            print("  ".join(part for part in (
                _said(now_is.path), now_is.title, now_is.type,
                f"writes to {now_is.home}" if now_is.home else "") if part))
        elif args.verb == "show":
            print(draw(tree, retired=args.retired))
        elif args.verb == "route":
            for path, verdict in highway(tree, args.path):
                node = tree.node(path)
                print(f"{_said(path).ljust(14)} {verdict.ljust(5)} {node.title}")
    except (TreeError, hardware.MpiFormatError) as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
