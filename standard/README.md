# The standard these pages lean on — a copy

This directory is a **copy** of two parts of the MiCyte standard, as published with
[MiCyte 0.8.0](https://github.com/MiCyte/MiCyte/tree/v0.8.0/docs/standards) on 2026-12-30,
so that the pages of this repository can be read, and firmware written, with the pages
they cite beside them.

| Directory | What it is |
|---|---|
| [`mss/`](mss/README.md) | **MSS**, the binary document format every bit on these pages comes from: the gamma code, a document on the wire, a document in transport. With a reference decoder in JavaScript and vectors. |
| [`mpi/`](mpi/README.md) | **MPI**, the local network standard: the system tree, the library (MSL), the call frame, and how a thing is grounded, with vectors. |

**Nothing here is edited in this repository.** A change to one of these pages is made in
the core and copied again, whole. [`COPY.sha256`](COPY.sha256) lists every file, and the
check that runs on every push refuses a copy that has drifted:

```
cd standard && sha256sum -c --quiet COPY.sha256
```

Three things to know when reading the copy:

- **Where this copy and the core ever differ, the core is right.** The core is
  [MiCyte/MiCyte](https://github.com/MiCyte/MiCyte), and it may be ahead of this copy.
- **Some links lead out of the copy.** A page here that points at `../../wiki/…`, or
  names a file such as `micyte/core/mpi/frame.py`, points into the core's own repository.
  Those files are not copied.
- **`mpi/hardware-tree.md` is the hardware tree as the core holds it.** The page at the
  top of this repository, [`../hardware-tree.md`](../hardware-tree.md), is the same page
  where it is worked on, and is the one to change. The two say the same rules, and
  `mpi/vectors/hardware.json` is byte for byte the [`../vectors/hardware.json`](../vectors/hardware.json)
  this repository checks against.

What is worked out here: the tree kept in a file
([`../reference/tree.py`](../reference/tree.py)), which is not in a released version of
the core, and the Hyphae Bus ([`../hyphae-bus.md`](../hyphae-bus.md), version 1), whose
reference and vectors the core carries from MiCyte 0.8.0.
