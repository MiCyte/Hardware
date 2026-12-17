#!/usr/bin/env python3
"""Hold ``reference/tree.py`` to the draft's rules: ``python3 -m unittest test_tree``.

The house is the worked example of ``hardware-tree.md`` §12, built here verb by verb, so
the tree a reader sees on the page is the tree these tests wire.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "reference"))

import hardware  # noqa: E402
import tree as model  # noqa: E402

P = hardware.parse_path


def house() -> model.Tree:
    """The worked example: one cable through a house, twelve nodes."""
    built = model.Tree(instance="example")
    for under, title, kind, home in (
        ("1-5", "House cable", "", "1-4-2"),
        ("1-5-1", "Porch junction", "", ""),
        ("1-5-1-1", "Porch camera", "camera", "1-4-2-3"),
        ("1-5-1-1", "Recorder", "", "1-4-2-3"),
        ("1-5-1", "Screen wall", "display", ""),
        ("1-5-1-2", "Screen 1", "display", ""),
        ("1-5-1-2", "Screen 2", "display", ""),
        ("1-5-1-2", "Screen 3", "display", ""),
        ("1-5-1", "Garden line", "", ""),
        ("1-5-1-3", "Shed junction", "", ""),
        ("1-5-1-3-1", "Soil sensor", "sensor", "1-4-2-4"),
        ("1-5-1-3", "Gate junction", "", ""),
    ):
        built, _made = model.mint(built, under, title=title, type=kind, home=home)
    return built


class AnIdIsAllocated(unittest.TestCase):
    def test_the_house_is_the_worked_example(self) -> None:
        self.assertEqual(
            [hardware.format_path(n.path) for n in house().nodes],
            ["1-5-1", "1-5-1-1", "1-5-1-1-1", "1-5-1-1-2", "1-5-1-2", "1-5-1-2-1",
             "1-5-1-2-2", "1-5-1-2-3", "1-5-1-3", "1-5-1-3-1", "1-5-1-3-1-1", "1-5-1-3-2"])

    def test_the_house_agrees_with_the_vectors(self) -> None:
        """Every node of the model that the vectors also hold has the key and the station
        address the vectors give it: the model adds keeping, and no second answer."""
        vectors = {row["path"]: row for row in json.loads(
            (HERE / "vectors" / "hardware.json").read_text(encoding="utf-8"))["nodes"]}
        held = [n for n in house().nodes if hardware.format_path(n.path) in vectors]
        self.assertEqual(len(held), 12)
        for node in held:
            row = vectors[hardware.format_path(node.path)]
            self.assertEqual((hardware.route_key(node.path), hardware.station_address(node.path)),
                             (row["route_key"], row["station"]))

    def test_an_ordinal_is_one_past_the_highest_ever_used_and_never_reused(self) -> None:
        tree = model.retire(house(), "1-5-1-2-3", at=10)
        tree, made = model.mint(tree, "1-5-1-2", title="Screen 4")
        self.assertEqual(made.path, P("1-5-1-2-4"))
        self.assertEqual(tree.node(P("1-5-1-2-3")).retired, 10)

    def test_nothing_is_wired_under_what_is_retired_or_not_there(self) -> None:
        tree = model.retire(house(), "1-5-1-3", at=10)
        for under in ("1-5-1-3", "1-5-1-3-1", "1-5-1-9", "1-5-2"):
            with self.subTest(under=under), self.assertRaises(model.TreeError):
                model.mint(tree, under, title="x")
        with self.assertRaises(model.TreeError):
            model.mint(tree, "1-5-1", title="  ")

    def test_a_home_is_a_sandbox_or_a_source(self) -> None:
        for home in ("1-4", "1-5-1", "1-4-2-3-1", "1-3-2", "garden"):
            with self.subTest(home=home), self.assertRaises(model.TreeError):
                model.mint(house(), "1-5-1", title="x", home=home)
        for home in ("", "1-4-2", "1-4-2-3"):
            _tree, made = model.mint(house(), "1-5-1", title="x", home=home)
            self.assertEqual(made.home, home)


class RetiredNeverRemoved(unittest.TestCase):
    def test_a_retired_node_keeps_its_row_and_takes_what_is_beneath_it_out_of_use(self) -> None:
        before = house()
        tree = model.retire(before, "1-5-1-3", at=7)
        self.assertEqual(len(tree.nodes), len(before.nodes))
        self.assertEqual([tree.live(P(p)) for p in ("1-5-1-3", "1-5-1-3-1", "1-5-1-3-1-1",
                                                    "1-5-1-2")], [False, False, False, True])
        self.assertIs(model.retire(tree, "1-5-1-3", at=99), tree, "retiring twice changes nothing")
        self.assertNotIn("Garden line", model.draw(tree))
        self.assertIn("retired", model.draw(tree, retired=True))

    def test_a_retired_node_keeps_what_it_had(self) -> None:
        with self.assertRaises(model.TreeError):
            model.describe(model.retire(house(), "1-5-1-2", at=7), "1-5-1-2", title="Other")


class AMovedDeviceIsANewNode(unittest.TestCase):
    def test_the_device_and_what_is_beneath_it_are_new_nodes_with_the_same_homes(self) -> None:
        before = house()
        tree, pairs = model.move(before, "1-5-1-1", "1-5-1-3-2", at=20)
        self.assertEqual([(hardware.format_path(a), hardware.format_path(b)) for a, b in pairs],
                         [("1-5-1-1", "1-5-1-3-2-1"), ("1-5-1-1-1", "1-5-1-3-2-1-1"),
                          ("1-5-1-1-2", "1-5-1-3-2-1-2")])
        for old, new in pairs:
            was, now = before.node(old), tree.node(new)
            self.assertEqual((now.title, now.type, now.home), (was.title, was.type, was.home))
            self.assertFalse(tree.live(old))
            self.assertTrue(tree.live(new))
        self.assertEqual(tree.node(P("1-5-1-1")).retired, 20)
        self.assertEqual(len(tree.nodes), len(before.nodes) + 3, "nothing is removed")

    def test_the_old_ordinal_is_not_given_to_the_next_device(self) -> None:
        tree, _pairs = model.move(house(), "1-5-1-1", "1-5-1-3-2", at=20)
        _tree, made = model.mint(tree, "1-5-1", title="New junction")
        self.assertEqual(made.path, P("1-5-1-4"))

    def test_what_was_already_retired_is_not_carried(self) -> None:
        tree = model.retire(house(), "1-5-1-1-1", at=5)
        _tree, pairs = model.move(tree, "1-5-1-1", "1-5-1-2", at=20)
        self.assertEqual([hardware.format_path(new) for _old, new in pairs],
                         ["1-5-1-2-4", "1-5-1-2-4-1"])

    def test_moves_that_are_refused(self) -> None:
        tree = house()
        for path, under in (("1-5-1", "1-5-1-2"),        # a highway is not moved
                            ("1-5-1-3", "1-5-1-3-1"),    # beneath itself
                            ("1-5-1-3", "1-5-1"),        # where it already is
                            ("1-5-1-1", "1-5"),          # a device is not a network
                            ("1-5-1-1", "1-5-1-9"),      # under nothing
                            ("1-5-1-8", "1-5-1-2")):     # nothing to move
            with self.subTest(path=path, under=under), \
                    self.assertRaises((model.TreeError, hardware.MpiFormatError)):
                model.move(tree, path, under, at=1)


class AFrameMeetsTheJunctionsInOrder(unittest.TestCase):
    def test_the_second_screen_is_three_comparisons_on_the_highway(self) -> None:
        """§12: pass at the first junction, down at the wall, and the screen takes it."""
        steps = [(hardware.format_path(path), verdict)
                 for path, verdict in model.highway(house(), "1-5-1-2-2")]
        self.assertEqual(steps, [("1-5-1", "down"), ("1-5-1-1", "pass"), ("1-5-1-2", "down"),
                                 ("1-5-1-2-1", "pass"), ("1-5-1-2-2", "mine")])

    def test_every_live_node_is_reached_and_by_nobody_else(self) -> None:
        tree = house()
        for node in tree.nodes:
            steps = model.highway(tree, node.path)
            self.assertEqual(steps[-1], (node.path, "mine"))
            self.assertEqual([path for path, verdict in steps if verdict == "mine"], [node.path])

    def test_a_retired_junction_is_not_on_the_wire(self) -> None:
        tree = model.retire(house(), "1-5-1-1", at=3)
        self.assertNotIn(P("1-5-1-1"), [path for path, _v in model.highway(tree, "1-5-1-2-2")])
        with self.assertRaises(model.TreeError):
            model.highway(tree, "1-5-1-1-1")


class TheFileIsTheTree(unittest.TestCase):
    def test_a_tree_survives_its_file(self) -> None:
        tree, _pairs = model.move(house(), "1-5-1-1", "1-5-1-3-2", at=20)
        self.assertEqual(model.from_json(model.to_json(tree)), tree)

    def test_the_example_file_is_the_house(self) -> None:
        kept = model.from_json((HERE / "examples" / "house.json").read_text(encoding="utf-8"))
        self.assertEqual(kept, house())

    def test_files_that_are_refused(self) -> None:
        good = json.loads(model.to_json(house()))
        cases = {
            "another schema": {**good, "schema": "something-else"},
            "a node twice": {**good, "nodes": good["nodes"] + [good["nodes"][3]]},
            "no node above": {**good, "nodes": [n for n in good["nodes"] if n["path"] != "1-5-1-3"]},
            "not a device path": {**good, "nodes": good["nodes"] + [{"path": "1-4-2", "title": "x"}]},
            "a part the draft does not give a node":
                {**good, "nodes": [{**good["nodes"][0], "serial": "A1"}] + good["nodes"][1:]},
            "a home that is no sandbox":
                {**good, "nodes": [{**good["nodes"][0], "home": "1-5-1"}] + good["nodes"][1:]},
        }
        for name, said in cases.items():
            with self.subTest(name), self.assertRaises(model.TreeError):
                model.from_json(json.dumps(said))
        with self.assertRaises(model.TreeError):
            model.from_json("not json")

    def test_the_command_line_keeps_a_file_and_refuses_in_words(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "t.json"
            run = lambda *words: model.main([str(file), *words])  # noqa: E731
            self.assertEqual(run("show"), 1, "no file yet")
            self.assertEqual(run("init", "--instance", "example"), 0)
            self.assertEqual(run("init"), 1, "nothing is begun over a tree")
            self.assertEqual(run("network", "House cable", "--home", "1-4-2"), 0)
            self.assertEqual(run("device", "1-5-1", "Porch junction"), 0)
            self.assertEqual(run("device", "1-5-1-1", "Porch camera", "--type", "camera"), 0)
            self.assertEqual(run("device", "1-5-1", "Screen wall"), 0)
            self.assertEqual(run("device", "1-5-7", "Nowhere"), 1)
            before = file.read_bytes()
            self.assertEqual(run("move", "1-5-1-1", "1-5-1-1-1"), 1)
            self.assertEqual(file.read_bytes(), before, "a refusal writes nothing")
            self.assertEqual(run("move", "1-5-1-1", "1-5-1-2"), 0)
            self.assertEqual(run("retire", "1-5-1-2-1-1"), 0)
            self.assertEqual(run("describe", "1-5-1-2", "--title", "Wall"), 0)
            self.assertEqual(run("route", "1-5-1-2-1"), 0)
            kept = model.from_json(file.read_text(encoding="utf-8"))
            self.assertEqual([(hardware.format_path(n.path), n.title, kept.live(n.path))
                              for n in kept.nodes],
                             [("1-5-1", "House cable", True), ("1-5-1-1", "Porch junction", False),
                              ("1-5-1-1-1", "Porch camera", False), ("1-5-1-2", "Wall", True),
                              ("1-5-1-2-1", "Porch junction", True),
                              ("1-5-1-2-1-1", "Porch camera", False)])


if __name__ == "__main__":
    unittest.main()
