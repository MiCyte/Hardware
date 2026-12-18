# The Hyphae Bus and HBI — a call on a wired chain (draft 0)

A **Hyphae Bus** is one chain of junctions on wired Ethernet, with one node at its head
that speaks for it to a MiCyte instance. **HBI**, Hyphae Bus Interfacing, is the
convention of what crosses that wire: how a station is addressed, what an Ethernet frame
carries, how a call finds its answer, how a new board is given its place, and what the
node at the head keeps while the instance cannot be reached.

It is the first transport of the hardware tree ([`hardware-tree.md`](hardware-tree.md)
§11, "the transport"), and a transport binding in the sense the call's own page asks for
([`standard/mpi/frame.md`](standard/mpi/frame.md) §12). It adds no new kind of call. What
travels is the frame that page already defines.

**Status: draft 0.** [`reference/hbi.py`](reference/hbi.py) reads and writes every octet
on this page, and [`vectors/hbi.json`](vectors/hbi.json) holds it. No firmware exists and
nothing here has been on a wire. A number on this page may still move; §14 lists what is
not decided, and §13 says what a firmware may rely on meanwhile.

## 1. The parts

| Part | Its node | What it is |
|---|---|---|
| the **devices branch** | `1-5` | the instance's hardware: the node devoted to it in every system tree |
| the **principal node** | `1-5-n` | the head of bus `n`, and its manager. The only part with a link beyond the bus |
| a **uni-mod** | `1-5-n-a` | a junction: the `a`-th one given a place on the chain |
| a **fab-mod** | `1-5-n-a-b` | a device behind a uni-mod that drives one machine |

- The principal node is what [`hardware-tree.md`](hardware-tree.md) §2 calls a network's
  manager. It has one bus port. It is the only node with a radio.
- A uni-mod has a bus port toward the head (**up**), a bus port away from it (**down**),
  and an off-ramp to what is behind it. It carries a frame along the chain or hands it
  down, by the rule of [`hardware-tree.md`](hardware-tree.md) §6.
- A node is on the bus in one of two ways, and from the bus the two look the same. It
  has an Ethernet controller of its own, or it is **carried**: the uni-mod it sits behind
  answers at its address and passes what it takes over whatever joins the two boards
  (§4). A fab-mod wired to its uni-mod's controller by a serial line is carried.
- A fab-mod speaks a machine's own language on one side (a printer's serial line over USB,
  a printer's network interface) and HBI on the other. The machine is not a node. It is
  what the fab-mod's home document is about.
- An ordinal is given in the order places are minted, not the order of the cable. The
  third board on the chain may be `1-5-1-7`. Nothing reads position from an id.

The first build is one bus with two to four uni-mods and one fab-mod behind each:

```
1-5                  devices
1-5-1                the principal node                       02:2c:00:00:00:00
1-5-1-1              uni-mod                                  02:2e:00:00:00:00
1-5-1-1-1              fab-mod, USB-A: an Ender 3             02:2f:00:00:00:00
1-5-1-2              uni-mod                                  02:2d:00:00:00:00
1-5-1-2-1              fab-mod, Ethernet: a QIDI Q2           02:2d:40:00:00:00
1-5-1-3              uni-mod                                  02:2d:80:00:00:00
1-5-1-4              uni-mod                                  02:2c:80:00:00:00
```

## 2. The principal node is a small instance

The principal node keeps a store and runs the same engine an instance runs. It is a
MiCyte instance cut down to what a bus needs, called a **node instance** here:

| An instance | A node instance |
|---|---|
| has people who sign in, pages and apps | has none: no page is served and nobody signs in to it |
| keeps a whole system tree | keeps one branch of its instance's tree, `1-5-n` and what is beneath it, and the documents its devices write to |
| mints nodes | mints nothing. Its instance mints, and tells it (§8) |
| answers calls from anyone it has seated | answers its own bus, and its instance |
| is always reachable, or is off | is always on, and its instance may be either |

- It is **seated** in its instance as a manager, at a sandbox of its own, and proves each
  call it makes with its seat's key ([`standard/mpi/frame.md`](standard/mpi/frame.md)
  §12, "a seat's own key"). The home of node `1-5-n` is that sandbox.
- Its link to the instance is not HBI. It is whatever carries a signed call between the
  two. Today that is the call over HTTP that the package's local host answers on one
  machine; an instance a hosting service runs does not accept a call yet
  ([`standard/mpi/README.md`](standard/mpi/README.md), "Status"). The design is that it
  does, and by the same road, so that a phone or a browser reaches the machines when the
  desk computer is off.
- It keeps what its devices say and what they are told (§9), so nothing is lost while
  the instance is unreachable.
- It MUST NOT pass a bus frame to its other link, or a frame from that link onto the bus.
  It is a party on both sides, never a bridge.

Why not a full instance: a bus needs no people, no pages and no tree of its own, and a
node that held them would have to be administered. Why not less: it has to decide a call,
keep documents and sign, and those are the engine's.

## 3. The wire

- **Ethernet.** A unit (§5) is the payload of one Ethernet II frame. 100 Mbit/s full
  duplex is the least a port offers.
- **Frame type `88b5`.** It is the first of the two types IEEE 802 sets aside for local
  experiment. A station MUST drop a frame of any other type that reaches its controller.
- **A bus is closed.** Every station on it is of this convention. A Hyphae Bus MUST NOT
  be joined to an office or home network: `88b5` promises nothing to equipment outside
  the convention, and this draft has no keys on the wire (§10). When a frame type is
  assigned to this convention the rule may be relaxed; until then the closed wire is the
  protection.
- **A chain.** The principal node's port goes to the first uni-mod's up port, each
  uni-mod's down port to the next one's up port, and the last down port is left open.
  A ring, or two down ports joined, MUST NOT be built: nothing here breaks a loop.
- **Order of delivery.** Between two stations a chain delivers frames in the order they
  were sent, or not at all. §6 relies on it.
- **Power is not the bus.** It arrives on its own two-conductor cable. Connectors, the
  cable and the board are the build's, not this convention's (§12).

## 4. Addresses

A station's address is its place, by the rule of [`hardware-tree.md`](hardware-tree.md)
§10. Nothing is looked up.

| Address | Is | Made from |
|---|---|---|
| `02:` and a route key | one placed station | its node |
| `03:` and a route key | a node and everything beneath it | that node |
| `06:` and five octets | a station that has no place yet | its board's serial (§8) |
| `ff:ff:ff:ff:ff:ff` | everyone | used for one thing: a hello (§8) |

- The **bus's own group** is `03:` and the principal node's key, `03:2c:00:00:00:00` for
  `1-5-1`. Every placed station of the bus is in it.
- A placed station takes a unit sent to its own station address, and to the group of its
  own node or of any node above it. It takes nothing else.
- A fab-mod with an Ethernet controller of its own takes what is sent to it, and the
  uni-mod's controller does not.
- A **carried** node has an address like any other, and the uni-mod's controller stands
  for it: it takes what the carried node would take, and sends the node's units from the
  node's address, never from its own. Nothing else on the bus can tell, and nothing else
  needs to. What joins the two boards is theirs (§14).
- A station MUST send from its own address, or from that of a node it carries, and from
  no other. A unit from an address that is not `02:` or `06:` is not a station's, and is
  dropped.
- A node whose key is longer than forty bits has no station address. It is reached
  through the node above it, and is never given to a station as its place.

## 5. The unit

```
Ethernet frame := destination(6) source(6) 88b5 unit zeros…
unit           := ver(1) kind(1) call(2) part(1) parts(1) length(2) payload(length)
```

Every field is whole octets, big-endian. `ver` is `00`.

| Kind | Is | Payload |
|---:|---|---|
| 1 | a **call** | a call frame, packed (§6) |
| 2 | an **answer** | an answer frame, packed (§6) |
| 3 | a **hello** | 18 octets (§8) |
| 4 | an **assign** | a serial, a node and a home (§8) |
| 5 | a **beat** | 7 octets (§9) |

- `length` is the payload's octets, at most 1492. Ethernet's least payload is 46 octets,
  so a short unit is followed by zeros. A reader takes `length` octets and MUST refuse a
  unit whose remaining octets are not all zero.
- A reader MUST refuse: another version, a kind it does not name, `parts` of zero, a
  `part` not below `parts`, a length past the end, and a hello, assign or beat in more
  than one part.
- Kinds, like every code of the standard, are appended to and never renumbered.

## 6. A call and its answer

The payload of a call or an answer is the frame of
[`standard/mpi/frame.md`](standard/mpi/frame.md) §4 and §6 in its packed form (§9 there):
the bits with a `1` in front, as a big-endian integer. A reading is 5 to 17 octets.

- **Which answer belongs to which call.** The caller chooses `call`, a number it is not
  still waiting on. The answer carries the same number, with source and destination
  exchanged. A caller matches an answer by the station it came from and its number.
- **Every call is answered**, by the station it was sent to, with one answer. A caller
  that hears none within two seconds MAY send the same call again with the same number.
  A receiver that sees a number it has already answered for that station sends the same
  answer again and performs nothing twice. It need remember only the last call of each
  station it hears from.
- **A frame longer than one unit** is cut into parts of 1492 octets, the last one
  shorter or full. Each part is a unit with the same kind and number, `part` counting
  from 0 and `parts` the count. The parts are sent in order, and the answer follows the
  last. A receiver that sees a part out of order, or a part of another call from the same
  station before the last arrives, drops what it holds of that frame. At most 255 parts:
  380,460 octets.
- A call sent to a group address is not answered, and MUST be one that says the same
  thing however often it is sent.

## 7. Who is calling, and where a call is made

The bus has no keys (§10), so it is the case
[`standard/mpi/frame.md`](standard/mpi/frame.md) §12 names: the manager fronting the bus
is the proven sender, and relays for what is behind it.

**Up, from a device.** A device calls at its own home. Its frame leaves `actor` and
`node` at `0`: the sender, at the sender's own node.

1. The device sends the call to the principal node's station address.
2. The principal node reads who sent it from the source address, which is the device's
   place, and looks up that node's home.
3. It decides the call as its instance would, performs it on the copy of the home
   document it keeps, and answers.
4. It passes the call on to its instance as its own, signed with its own key, naming the
   device's home as the actor. The instance accepts an actor only below the sender, and
   the home is below the principal node's sandbox. A device whose home is that sandbox
   itself is relayed with no actor: the principal node calls as itself.

The device is answered from the principal node's copy, before the instance has seen the
call. If the instance later answers the relayed call with anything but *done*, the two
copies are out of step: the principal node stops passing that home's calls on, shows the
home as faulted, and keeps what it has. How the pair is put right is not decided (§14).

A device with no home makes no call. A device MUST NOT name another actor or another
node: on this bus the source address is the only word about who is calling, and the
principal node refuses a frame that says otherwise.

**Down, to a device.** The instance calls at the device's home, in a frame that names
that node (`node := 1 path`). The principal node finds the device whose home it is and
sends the frame to that station, unchanged. The device knows its home (§8), performs the
call on what it holds of that document, and answers.

- A device that takes calls has a home no other device shares, so that a call at the
  home names one station. Devices that only report may share a home.
- A device is told to do something by a write to its home document: a row that says what
  to do, in the shape the device's type gives. Nothing on the bus is a command that is
  not a call. What rows a fab-mod reads is its type's to say, not this page's.
- No frame names a node beneath `1-5`. A call *at a device's own node* is still not
  decided ([`hardware-tree.md`](hardware-tree.md) §11), and this bus does not need it:
  the address on the Ethernet frame says which device, and the frame says which document.

## 8. A new board is given its place

Only the instance mints beneath `1-5`. A board does not name itself, and does not learn
its place from where it is plugged in.

1. **The board says it is here.** A station with no place uses the address `06:` and the
   first five octets of the SHA-256 of its serial. Every five seconds it sends a
   **hello** to everyone:

   ```
   hello := serial(8) kind(1) firmware(3) behind(6)
   ```

   `serial` is the board's own, eight octets, the one its microcontroller was made with.
   `kind` is `1` for a uni-mod, `2` for a fab-mod, `0` for anything else. `firmware` is
   three numbers. `behind` is the station address of the uni-mod it is wired behind when
   it knows it, and zeros when it does not. A uni-mod says hello for a board it carries,
   from that board's `06:` address, with its own station as `behind`.
2. **The principal node tells its instance**, which shows the board as waiting.
3. **A person places it**: mints the node, with its title, its type and its home. This
   is the act that decides the id, and it is the instance's
   ([`reference/tree.py`](reference/tree.py) is that act on a file).
4. **The principal node tells the board**, at its `06:` address:

   ```
   assign := serial(8) n(1) node(n) h(1) home(h)
   ```

   `node` and `home` are paths without their root, packed like any bits of the standard:
   `g(count)`, then `g(ordinal - 1)` for each, a `1` in front, as a big-endian integer.
   `h` is `0` for a device that writes nothing.
5. **The board keeps both** where a power cut does not reach, answers from then on at
   `02:` and its key, and stops saying hello.

- A board takes an assign only at its own `06:` address and only when the serial in it
  is its own.
- A placed board that is given a new place by the same road is a moved device: a new
  node ([`hardware-tree.md`](hardware-tree.md) §8). The principal node sends an assign to
  a placed board at its `02:` address.
- A board that is wiped goes back to `06:` and hello. The node it held is retired by a
  person, not by the board's silence.
- Until it has a place a board takes no call and makes none.

## 9. What the principal node keeps

**A beat.** Every ten seconds each placed station sends the principal node a beat, and
the principal node sends one to the bus's group:

```
beat := counter(4) state(1) held(2)
```

`counter` goes up by one each beat and starts again at 0 when the sender restarts.
`state` is `0` ok, `1` busy, `2` fault. `held` is how many calls the sender has made that
are not yet answered. A beat is not answered. A node that has sent none for thirty
seconds is shown as silent. A device that hears none from the principal node for thirty
seconds keeps working and keeps what it would have sent, as far as it has room.

**The queue.** The principal node is where the bus waits for the instance:

- It keeps each device's home document, so a device's call is decided and answered on
  the bus whether or not the instance can be reached.
- It keeps every call it has accepted from a device until its instance has answered it,
  and passes them on in the order it took them, skipping none.
- A call from the instance for a device that is silent is answered *later* (status 7),
  and the instance sends it again. The principal node does not hold a call for a device
  that is not there to take it.
- What it keeps survives a power cut. When its store is full it answers a device's call
  *full* (status 6), and the device keeps the reading or loses it by its own rule.

What this is for: a printer's last hour is on the principal node when the desk computer
wakes, and, once a hosted instance accepts calls (§2), a print asked for from a phone
reaches the printer without the desk computer at all.

## 10. What is proved, and what is not

- The principal node is proved to its instance by its seat's key, call by call.
- A device is not proved to anyone. On the bus it is the station at an address, and the
  address is its place. Whoever can plug a board into the chain can speak as a place.
- So: the wire is closed (§3); the principal node accepts from a device only calls at
  that device's own home; a device's grant is its home and nothing else; and nothing a
  device says is passed on as the principal node's own word about anything but that home.
- A key of a device's own, and a frame signed on the wire, are not in this draft (§14).

## 11. What a firmware must do

For a uni-mod and a fab-mod alike. A firmware is right when it gives the answers in
[`vectors/hbi.json`](vectors/hbi.json) and [`vectors/hardware.json`](vectors/hardware.json),
and refuses what they say is refused.

1. **No radio.** A uni-mod and a fab-mod have no wireless link of any kind, switched off
   or otherwise. The principal node is the only node with one.
2. **Its place is given.** Node and home come from an assign, are kept across a power
   cut, and are never compiled in, set by a switch or worked out from a port.
3. **One address.** It sends from its own address and takes only what §4 says is its.
4. **It refuses by the vectors.** A unit, a path, a hello, an assign or a beat that a
   vector refuses is dropped whole. A firmware never repairs what it was sent.
5. **Bounded memory.** It holds one frame being received per station it hears from, of a
   size it chooses and states. A frame longer than that is answered *malformed* (status
   5) and dropped. Nothing on the wire makes it allocate.
6. **One answer per call**, the same one for the same number (§6).
7. **It says when it is not well.** A fault is a beat with state `2`, not silence.
8. **It restarts by itself** when it stops making progress, and comes back with its
   place.
9. **A uni-mod passes what is not its own, unchanged**, between its ports, and delivers
   down only what is for a node beneath it. Whether its controller or a switch beside it
   does the passing is the board's choice. What crosses is the same either way.
10. **A fab-mod's machine never reaches the bus.** A frame from the machine's side is not
    carried to the chain, and a bus frame is not carried to the machine. The fab-mod is a
    party on both sides, as the principal node is on its two.
11. **The version it speaks is in every unit.** A unit of another version is dropped.

## 12. The first build's parts (not part of the convention)

The parts are the designer's list for the first build. The "used as" column is this
page's reading of that list and is to be corrected where it is wrong. Another board that
gives the answers in the vectors is as right as this one.

| Part | Used as |
|---|---|
| ix Industrial, type A | the bus connector. Type A is the keying used for Ethernet |
| W55RP20 | a uni-mod's controller: a microcontroller and a wired Ethernet controller in one package |
| LX-SG401 | read as the small Ethernet switch that joins the up port, the down port and the controller. Not confirmed from a datasheet |
| RP2350 board with a USB-A port | the fab-mod for a printer driven over a USB serial line (an Ender 3). The port faces the printer, so the board is carried by its uni-mod |
| RP2350 board with an Ethernet port | the fab-mod for a printer with a network interface (a QIDI Q2). Read as: the port faces the printer, and the board is carried |
| a two-conductor cable | power, beside the bus cable |

Three things to check on the bench before anything is built on them, because this page
leans on each:

- that the controller sends and receives an Ethernet frame of type `88b5` whole, with an
  address it is given rather than the one it was made with;
- that it takes a frame sent to a `03:` group address, and can be told which groups;
- that whatever passes frames between a uni-mod's up and down ports passes these, and
  keeps their order.

## 13. What may be relied on now

A firmware begun today is not wasted by the open items of §14 if it keeps to these:

- the unit's eight-octet header and its kinds;
- addresses made from places, `02:`, `03:`, `06:`;
- a call and an answer as the packed frame, matched by number;
- hello, assign and beat, octet for octet;
- the rules of §11.

Each is in the vectors. A change to any of them changes the version octet.

## 14. Not decided

- **A job file.** A print is megabytes, and a call is not. How a file the instance keeps
  reaches a fab-mod is open: in parts as calls at the fab-mod's home, or by a link the
  principal node grants between two stations. The second is the hardware tree's "bulk
  data" ([`hardware-tree.md`](hardware-tree.md) §11).
- **What a fab-mod reads and writes.** The rows of a printer's home document: a job, its
  state, a temperature, an order to stop. It is a document type of the library, one per
  kind of machine, and none is written yet.
- **The line to a carried board.** What a uni-mod's controller and a fab-mod say to each
  other when they are joined by something other than Ethernet. Carrying the unit itself,
  octet for octet, with its length in front, keeps one parser in both firmwares; this
  page does not require it.
- **Keys on the wire.** A device seated with a key of its own, signing what it sends
  ([`hardware-tree.md`](hardware-tree.md) §9).
- **A call at a device's own node**, and a `read` of what a device is: its firmware, its
  state, its serial, without a home document standing in for it.
- **A frame type of its own**, and with it a bus that may share a wire.
- **Firmware delivered over the bus.**
- **Time.** A device has no clock, and a row that needs a stamp is stamped by the
  principal node. Whether a device is ever told the time is open.
- **Two copies out of step.** What a person does when the instance refuses a call the
  principal node has already answered *done* (§7).
- **More than one chain**: a uni-mod whose off-ramp is a bus of its own, which the tree
  allows and the first build does not use.
- **A name for the node instance.** The word is this page's, and may change.

## 15. A worked example

The Ender 3's fab-mod, `1-5-1-1-1`, writes to the source `1-4-2-3`. It reports a nozzle
temperature, and the instance is off.

1. The fab-mod builds a call frame: `edit`, its own node, one datum, the temperature. It
   is ten octets, `0d11580087028000e507`
   ([`standard/mpi/frame.md`](standard/mpi/frame.md) §11).
2. One Ethernet frame leaves from `02:2f:00:00:00:00` for `02:2c:00:00:00:00`, type
   `88b5`, with the unit `00 01 0007 00 01 000a` and the ten octets, then 28 zeros. This
   fab-mod is carried, so it is its uni-mod's controller that puts the frame on the wire,
   from the fab-mod's address.
3. The frame is for the key `001011`. A uni-mod between here and the head, such as
   `1-5-1-2` with the key `001011010`, finds that it is not its own key and does not
   begin with it: **pass**, up the chain.
4. The principal node reads the source as node `1-5-1-1-1`, finds its home `1-4-2-3`,
   performs the edit on the copy it keeps, and answers `00 02 0007 00 01 0001 72`:
   done, nothing read.
5. It puts the call in its queue. The instance is off, so the call waits.
6. An hour later the instance is reachable. The principal node sends the call as its own,
   signed, naming the seat at `1-4-2-3` as the actor, after every call it took before it.

The fab-mod made one call and heard one answer. It never knew the instance was off.
