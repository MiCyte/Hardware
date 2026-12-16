# Hardware

A draft standard for how a MiCyte instance names its hardware: **a device's id is its place
in the wiring, and a junction on the wire decides what to do with a frame by comparing
bits.**

This repository is where that draft is worked out. It holds the page, a reference
implementation in one file, and the vectors a second implementation is held to. When the
draft is settled it joins the rest of the MiCyte standard (the system tree, the call frame
and the MSS binary format it takes its bits from), and this repository stays as its
history.

**Status: a draft.** Ids can be read, written and routed. Nothing keeps them yet: no store
holds the branch, no call is addressed to a device, and no transport is specified. An
address on these pages may still move. What is undecided is listed in
[`hardware-tree.md`](hardware-tree.md) §11.

## The idea in one screen

An instance already keeps a tree of what it holds. Hardware gets a branch of it, to any
depth:

```
1                    the instance
1-5                  devices
1-5-1                a network: one wired highway, and the manager that fronts it
1-5-1-1              a junction on that highway
1-5-1-1-1              a camera behind it
1-5-1-2              a junction: a wall of screens, addressed as one
1-5-1-2-2              the second screen
1-5-1-3              a junction that fronts a network of its own
1-5-1-3-1-1              a sensor, two junctions down
```

Each ordinal is written as a short prefix-free code, and a node's **route key** is those
codes one after another:

| Node | Route key |
|---|---|
| `1-5-1` | `00101 1` |
| `1-5-1-2` | `00101 1 010` |
| `1-5-1-2-2` | `00101 1 010 010` |

A node's key begins with the key of every node above it and with no other node's. So a
junction holds one thing, its own key, and for a frame addressed to the key `D` it does one
of three things:

| When | The junction |
|---|---|
| `D` is its own key | takes the frame |
| `D` begins with its own key | sends it down its off-ramp |
| anything else | forwards it along the highway |

There is no table to keep and nothing to learn. A frame for the second screen passes the
first junction, goes down at the second, and is taken by the screen: three comparisons,
none longer than twelve bits.

Who a device is and what it writes are two facts. Its id is where it is wired. Its *home*
is the document its readings go to. Moving a camera to another junction gives it a new id,
and its log goes on.

On Ethernet the key is written into a locally assigned station address
(`1-5-1-3-2` is `02:2d:a0:00:00:00`), so an ordinary switch forwards by the same rule
without knowing it.

## What is here

| Path | What it is |
|---|---|
| [`hardware-tree.md`](hardware-tree.md) | the draft: the tree, what a node carries, the route key, what a junction does, minting, seats, the Ethernet binding, what is not decided, a worked example |
| [`leans-on.md`](leans-on.md) | the parts of the wider standard the draft uses, restated so it can be read alone: the system tree, a path in text and in bits, the gamma code, minting, seats |
| [`reference/hardware.py`](reference/hardware.py) | the reference: one file, Python 3.10 or later, nothing to install |
| [`vectors/hardware.json`](vectors/hardware.json) | a house on one cable: 14 nodes with their keys and addresses, what each does with a frame for every other, a key too long for an address, and every path, key and address that must be refused |
| [`check.py`](check.py) | holds the reference to the vectors |

## Check it

```
python3 check.py
```

It prints `the reference agrees with vectors/hardware.json on all 553 checks`, or the
first disagreements and a non-zero exit.

A second implementation, in C on a microcontroller or in anything else, is right when it
gives the answers in `vectors/hardware.json`. The file says how each case is to be read in
its `note` fields. The cases that must be *refused* matter as much as the ones that must be
answered.

`vectors/hardware.json` and the body of `reference/hardware.py` are the MiCyte core's own,
copied here unchanged. The reference's first section restates the core's path and gamma
primitives so the file runs alone.

## What is not here yet

- a store that keeps the branch, and the command that mints a network or a device;
- a call an instance sends *to* a device, addressed by its id;
- the transport: which frame type carries a call on Ethernet, how a sender is proved on a
  wire, which answer belongs to which call, and a frame longer than its unit;
- bulk data, such as a camera's footage, which is not a call;
- firmware for a junction;
- power, connectors and the board, which are not this standard's.

## Changing it

Open an issue to argue with the draft, or a pull request to change it. A change to a rule
changes the page, the reference and the vectors together, and `check.py` passes. Every
commit in a pull request carries a sign-off (`git commit -s`), the
[Developer Certificate of Origin](https://developercertificate.org).

The core software, its versioning and its wiki are in
[MiCyte/MiCyte](https://github.com/MiCyte/MiCyte).

## Licence

AGPL-3.0, the same as the core.
