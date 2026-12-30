# Hardware

Two standards for the hardware of a MiCyte instance.

- **The hardware tree**: how an instance names its hardware. **A device's id is its place
  in the wiring, and a junction on the wire decides what to do with a frame by comparing
  bits.** [`hardware-tree.md`](hardware-tree.md)
- **The Hyphae Bus**, and its convention **HBI** (Hyphae Bus Interfacing): the first wire
  those ids travel on. A chain of junctions (*uni-mods*) on wired Ethernet, with one
  *principal node* at its head that speaks for the bus to the instance and keeps what the
  devices say while the instance cannot be reached. Every board holds a key of its own,
  and what crosses the wire is signed or sealed. [`hyphae-bus.md`](hyphae-bus.md)

This repository is where the two are worked out. It holds each page, a reference
implementation, and the vectors a second implementation is held to. The standard they
lean on (the system tree, the call frame and the MSS binary format the bits come from) is
copied under [`standard/`](standard/README.md). The hardware tree is a page of that
standard already. The Hyphae Bus's page is kept here; from MiCyte 0.8.0 the core carries
its reference and its vectors, in the software of a principal node.

**Status.** The hardware tree's ids can be read, written and routed, and a wiring can be
kept in a file, changed and drawn (`reference/tree.py`). The Hyphae Bus is at version 1:
every octet that crosses it, each side's keys, and what each side believes are read,
written and checked (`reference/hbi.py`), and a conversation between a principal node
and three boards is played step by step (`reference/conversation.py`). Not built yet: the
core's store does not hold the branch, no call is addressed to a device's own node, no
firmware exists, and nothing here has been on a wire. Nobody outside has reviewed how the
bus uses its keys. What is undecided is listed in [`hardware-tree.md`](hardware-tree.md)
§11 and [`hyphae-bus.md`](hyphae-bus.md) §19.

**Writing firmware for a uni-mod or a fab-mod?** Read [`hyphae-bus.md`](hyphae-bus.md):
§16 is what a firmware must do, §18 is what version 1 fixes, §15 is what the keys prove
and what they do not, and [`vectors/hbi.json`](vectors/hbi.json) is what it is held to.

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
| [`hardware-tree.md`](hardware-tree.md) | the hardware tree: the tree, what a node carries, the route key, what a junction does, minting, seats, the Ethernet binding, what is not decided, a worked example |
| [`leans-on.md`](leans-on.md) | the parts of the wider standard the hardware tree uses, restated so it can be read alone: the system tree, a path in text and in bits, the gamma code, minting, seats |
| [`reference/hardware.py`](reference/hardware.py) | the reference: one file, Python 3.10 or later, nothing to install |
| [`vectors/hardware.json`](vectors/hardware.json) | a house on one cable: 14 nodes with their keys and addresses, what each does with a frame for every other, a key too long for an address, and every path, key and address that must be refused |
| [`check.py`](check.py) | holds the reference to the vectors |
| [`reference/tree.py`](reference/tree.py) | a hardware tree kept in one file: mint a network, wire a device, move it, retire it, draw the hierarchy, and say what each junction does with a frame |
| [`examples/house.json`](examples/house.json) | the worked example of the hardware tree's §12 as such a file |
| [`test_tree.py`](test_tree.py) | holds the tree to the page's minting rules, and its house to the vectors |
| [`hyphae-bus.md`](hyphae-bus.md) | the Hyphae Bus, version 1: the parts, the principal node, the wire, addresses, the unit an Ethernet frame carries, keys, a unit signed and a unit sealed, how a new board is given its place, a session, a call and its answer, who is calling, what the principal node keeps, a file in pieces, the line to a carried board, what is proved and what is not, what a firmware must do, the first build's parts, what version 1 fixes, what is not decided, a worked example |
| [`reference/hbi.py`](reference/hbi.py) | the HBI reference: one file, beside `hardware.py` and importing it. It needs the `cryptography` package |
| [`reference/conversation.py`](reference/conversation.py) | plays the conversation in the vectors against the reference: one function, which a second implementation mirrors with its own two sides |
| [`vectors/hbi.json`](vectors/hbi.json) | the four constructions against their own documents' examples; units and their octets; a frame cut into parts; hello, assign, join, welcome, confirm, beat, fetch and piece; units signed and sealed with published test keys; a session's keys; the line to a carried board; who a unit is from and who takes it; the first build's addresses; a conversation of 289 steps; and everything that must be refused |
| [`make_vectors.py`](make_vectors.py) | writes `vectors/hbi.json` from the reference. `--check` says whether the file is the one it would write |
| [`check_hbi.py`](check_hbi.py) | holds the HBI reference to its vectors, working each answer again from its parts |
| [`standard/`](standard/README.md) | a copy of the MSS and MPI pages these pages cite, with their vectors. Not edited here |

## Model a wiring

```
python3 reference/tree.py house.json init
python3 reference/tree.py house.json network "House cable" --home 1-4-2
python3 reference/tree.py house.json device 1-5-1 "Porch junction"
python3 reference/tree.py house.json device 1-5-1-1 "Porch camera" --type camera --home 1-4-2-3
python3 reference/tree.py house.json show
```

`show` draws the hierarchy with each node's route key, its station address, its type and
where it writes. This is `examples/house.json`:

```
1-5  devices of example
1-5-1              House cable     001011        02:2c:00:00:00:00  writes to 1-4-2
  1-5-1-1          Porch junction  0010111       02:2e:00:00:00:00
    1-5-1-1-1      Porch camera    00101111      02:2f:00:00:00:00  camera  writes to 1-4-2-3
    1-5-1-1-2      Recorder        0010111010    02:2e:80:00:00:00  writes to 1-4-2-3
  1-5-1-2          Screen wall     001011010     02:2d:00:00:00:00  display
    1-5-1-2-1      Screen 1        0010110101    02:2d:40:00:00:00  display
    1-5-1-2-2      Screen 2        001011010010  02:2d:20:00:00:00  display
    1-5-1-2-3      Screen 3        001011010011  02:2d:30:00:00:00  display
  1-5-1-3          Garden line     001011011     02:2d:80:00:00:00
    1-5-1-3-1      Shed junction   0010110111    02:2d:c0:00:00:00
      1-5-1-3-1-1  Soil sensor     00101101111   02:2d:e0:00:00:00  sensor  writes to 1-4-2-4
    1-5-1-3-2      Gate junction   001011011010  02:2d:a0:00:00:00
```

The other verbs:

| Verb | What it does |
|---|---|
| `route 1-5-1-2-2` | what each junction that sees a frame for that node does with it, in the order the frame meets them |
| `move 1-5-1-1 1-5-1-3-2` | wires a device, and what is beneath it, somewhere else: each gets a new id and keeps its title, type and home; the old ids are retired |
| `retire 1-5-1-3` | takes a node, and what is beneath it, out of use; the id is kept and never given out again |
| `describe 1-5-1-2 --title "Wall"` | changes a title, a type or a home; nothing is addressed by them |
| `show --retired` | the hierarchy with retired nodes too |

A home is written as the path of a sandbox (`1-4-s`) or a source (`1-4-s-r`) of the
instance. The file does not look it up. A command that is refused says why, exits 1 and
writes nothing.

## Check it

```
python3 check.py
```

It prints `the reference agrees with vectors/hardware.json on all 553 checks`, or the
first disagreements and a non-zero exit. `python3 check_hbi.py` does the same for the
Hyphae Bus (913 checks against `vectors/hbi.json`), `python3 make_vectors.py --check`
says the vector file is the one the reference writes, and `python3 -m unittest test_tree`
holds the tree model to the minting rules. All four run on every push and pull request,
with a step that refuses a copy of the standard that has drifted from its manifest.

The two bus checks need one package, for Ed25519, X25519, ChaCha20-Poly1305 and HKDF:

```
python3 -m pip install cryptography
```

**The keys in `vectors/hbi.json` are published.** Each is the SHA-256 of a name the file
gives. They are there so a firmware can check its own signing and sealing against known
answers. Never put one on a board.

A second implementation, in C on a microcontroller or in anything else, is right when it
gives the answers in `vectors/hardware.json` and `vectors/hbi.json`. Each file says how
its cases are to be read in its `note` fields. The cases that must be *refused* matter as
much as the ones that must be answered.

`vectors/hardware.json` and the body of `reference/hardware.py` are the MiCyte core's own,
copied here unchanged. `reference/tree.py`, `reference/hbi.py` and `vectors/hbi.json` are
worked out here first. From MiCyte 0.8.0 the core carries the last two unchanged (the
reference's body is `micyte/adapters/hbi/wire.py`); `reference/tree.py` is not in a
released version of the core. The reference's first section restates the core's path
and gamma primitives so the file runs alone.

## What is not here yet

- the branch in the core's own store, and a device seated there;
- a call an instance sends *to* a device, addressed by its id;
- a transport other than the Hyphae Bus, and the bus on a wire it shares;
- bulk data between two devices, such as a camera's footage. A file from the principal
  node to one device, such as a print's job, is here ([`hyphae-bus.md`](hyphae-bus.md) §13);
- what a machine's own document holds: the rows a printer's fab-mod reads and writes;
- firmware for a junction, and a principal node that has run on a board (its software is
  in MiCyte 0.8.0, `python -m micyte.adapters.hbi`);
- a review, by someone outside, of how the bus uses its keys;
- power, connectors and the board, which are not this standard's.

## Changing it

Open an issue to argue with a page, or a pull request to change it. A change to a rule
changes the page, the reference and the vectors together, and the checks pass. The bus's
vectors are changed by changing `make_vectors.py` and running it, never by hand. A flaw
in how the bus uses its keys is welcome as an issue like any other: nothing runs on this
version yet, so saying it in the open puts nothing at risk. Every
commit in a pull request carries a sign-off (`git commit -s`), the
[Developer Certificate of Origin](https://developercertificate.org).

The core software, its versioning and its wiki are in
[MiCyte/MiCyte](https://github.com/MiCyte/MiCyte).

## Licence

AGPL-3.0, the same as the core.
