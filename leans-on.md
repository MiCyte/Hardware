# What the hardware tree leans on

[`hardware-tree.md`](hardware-tree.md) is one page of a larger standard: the way a MiCyte
instance addresses what it holds (its *system tree*), the frame a call is written in, and
the binary document format the bits come from (MSS). Those pages are copied whole under
[`standard/`](standard/README.md). This page restates the parts the hardware tree uses,
and only those, so the draft can be read and implemented without them. When the draft is
settled it joins the rest and this page goes away.

Nothing here is new. Where this page and the standard it restates ever differ, the standard
is right and this page is the mistake.

## 1. The system tree

A MiCyte instance keeps a tree of its own. A node's id is its path: the ordinal of each
node on the way down from the root, so `1-4-2` is the second child of the fourth child of
the root.

| Path | Names |
|---|---|
| `1` | the root: the instance itself |
| `1-1`, `1-2`, `1-3` | what every such tree has: what it keeps about itself, its classes, its objects |
| `1-4` | **sandboxes**: the instance's stores. `1-4-s` is a sandbox, `1-4-s-r` a document of it that others address (a *source*), `1-4-s-r-v` a fixed version of that source |
| `1-5` | **devices**: the hardware. The subject of this repository |

`1-4` and `1-5` are fixed places: the root's fourth and fifth child in every system tree,
because their ordinals are written into every id beneath them.

Among instances, a node is named by the instance's own id (its *msn*, itself a path in the
registrar's tree) followed by the node's path without its root: the node `1-5-1` of the
instance `3-2-3-17-99-1-1-1-1-1` is `3-2-3-17-99-1-1-1-1-1-5-1`.

## 2. A path in text and in bits

**Text.** Ordinals joined by `-`, each in decimal with no leading zero. One spelling per
path. An ordinal starts at 1 and is at most 2^32.

**Bits.** A path is `g(count)`, then `g(ordinal - 1)` for each ordinal.

`g` is the gamma code the binary document format uses for every integer. For a value `v`
of zero or more:

```
g(v) := the binary numeral of v + 1, preceded by one '0' for each of its bits but the first
```

| v | g(v) | so the ordinal |
|---:|---|---:|
| 0 | `1` | 1 |
| 1 | `010` | 2 |
| 2 | `011` | 3 |
| 3 | `00100` | 4 |
| 4 | `00101` | 5 |
| 6 | `00111` | 7 |
| 7 | `0001000` | 8 |
| 30 | `000011111` | 31 |

A reader counts the zeros, and then reads that many bits and one more: the code says how
long it is before it says what it is. So **no code is the start of another**, and a run of
codes can be read with nothing between them. That one property is what the route key is
built on ([`hardware-tree.md`](hardware-tree.md) §5).

No bit pattern spells an ordinal of zero: the shortest code, a single `1`, is the ordinal 1.

## 3. Minting

An address given out beneath `1-4` stays good because of how its nodes are numbered:

- **Allocated, never derived.** A new child's ordinal is one past the highest ever used
  under its parent.
- **Never reused.** A gap is a deletion, not a vacancy: handing an ordinal out again would
  re-point everything that named what used to be there.
- **Retired, never removed.** A node no longer used stays in the tree, marked retired, so
  the highest ordinal ever used is always present.
- **Only the instance writes there.** Whatever edits a tree for its owner refuses the
  branch and every node beneath it.

## 4. Seats

A **seat** is a party that calls *as itself* and is associated with a node. Beneath `1-4`
there are three ranks: the instance at `1`, a *manager* at a sandbox (`1-4-s`: a controller
such as a thermostat), and a *module* at the one document it writes (`1-4-s-r`: a
thermometer and its log). A party answers to the seat above it.

A seat records who the party is and how its calls are proved: a key of its own, or the bus
its manager answers for. Nothing writes until it is seated, and only the instance seats a
party.

Hardware that nests deeper than three ranks without being an instance is what the devices
branch is for.

## 5. Calls, transports and types

- A **call** is one verb at one node, written as a frame of bits. Today a frame names the
  instance or a node beneath `1-4`. A frame addressed to a device node is not specified
  ([`hardware-tree.md`](hardware-tree.md) §11).
- A frame does not know what carries it. A **transport binding** must say who the sender is
  and how that is proved, which answer belongs to which call, and how a frame longer than
  the transport's unit is carried. On a bus with no keys, the manager fronting the bus is
  the proven sender and relays for what is behind it.
- A device's **type** is a document type of the instance's library: the same vocabulary
  that says what shape a document has says what kind of thing a device is.
