# The Hyphae Bus and HBI — a call on a wired chain (version 1)

A **Hyphae Bus** is one chain of junctions on wired Ethernet, with one node at its head
that speaks for it to a MiCyte instance. **HBI**, Hyphae Bus Interfacing, is the
convention of what crosses that wire: how a station is addressed, what an Ethernet frame
carries, how each side proves it is who it says, how a call finds its answer, how a new
board is given its place, and what the node at the head keeps while the instance cannot
be reached.

It is the first transport of the hardware tree ([`hardware-tree.md`](hardware-tree.md)
§11, "the transport"), and a transport binding in the sense the call's own page asks for
([`standard/mpi/frame.md`](standard/mpi/frame.md) §12). It adds no new kind of call. What
travels is the frame that page already defines.

**Status: version 1.** [`reference/hbi.py`](reference/hbi.py) reads and writes every octet
on this page, and [`vectors/hbi.json`](vectors/hbi.json) holds it to 913 checks, among
them a conversation of 289 steps between a principal node and three boards
([`reference/conversation.py`](reference/conversation.py)). The reference covers what
crosses the wire and who is believed. What the principal node does with a call once it
has it (§11, §12) is its software's, which is in the package from MiCyte 0.8.0
(`micyte.adapters.hbi`). No firmware exists and nothing here has been on a wire. Nobody
outside has reviewed how the keys are used: §15 says what that means for a build. §18
lists what version 1 fixes and §19 what it leaves open.

Draft 0 had no keys on the wire. A unit of draft 0 is not read by version 1.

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
  answers at its address and passes what it takes over a serial line (§14). A carried
  board still holds its own key. Its uni-mod carries its units and cannot read them.
- A fab-mod speaks a machine's own language on one side (a printer's serial line over USB,
  a printer's network interface) and HBI on the other. The machine is not a node. It is
  what the fab-mod's home document is about.
- An ordinal is given in the order places are minted, not the order of the cable. The
  third board on the chain may be `1-5-1-7`. Nothing reads position from an id.

The first build is one bus with two to four uni-mods, and a fab-mod behind each one that
has a machine:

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
MiCyte instance cut down to what a bus needs, called a **node instance**:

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
- It holds a second key for its bus (§6). The two are never the same key.
- Its link to the instance is not HBI. It is whatever carries a signed call between the
  two. Today that is the call over HTTP that the package's local host answers on one
  machine; an instance a hosting service runs does not accept a call yet
  ([`standard/mpi/README.md`](standard/mpi/README.md), "Status"). The design is that it
  does, and by the same road, so that a phone or a browser reaches the machines when the
  desk computer is off.
- It keeps what its devices say and what they are told (§12), so nothing is lost while
  the instance is unreachable.
- It MUST NOT pass a bus frame to its other link, or a frame from that link onto the bus.
  It is a party on both sides, never a bridge.
- Its software is the MiCyte package with a bus adapter and with what a bus does not need
  left off. It is one code base with the instance, not a second one. It is in the
  package from MiCyte 0.8.0 (`micyte.adapters.hbi`).

Why not a full instance: a bus needs no people, no pages and no tree of its own, and a
node that held them would have to be administered. Why not less: it has to decide a call,
keep documents and sign, and those are the engine's. So it is a computer that runs the
package, not a microcontroller: in the first build, a Raspberry Pi 4 Model B (§17).

## 3. The wire

- **Ethernet.** A unit (§5) is the payload of one Ethernet II frame. 100 Mbit/s full
  duplex is the least a port offers.
- **Frame type `88b5`.** It is the first of the two types IEEE 802 sets aside for local
  experiment. A station MUST drop a frame of any other type that reaches its controller.
- **A bus is closed.** Every station on it is of this convention. A Hyphae Bus MUST NOT
  be joined to an office or home network. `88b5` promises nothing to equipment outside
  the convention. The keys of version 1 prove and hide what crosses (§7); they do not
  make the wire one to share, and the moment a new board is placed still trusts it (§15).
- **A chain.** The principal node's port goes to the first uni-mod's up port, each
  uni-mod's down port to the next one's up port, and the last down port is left open.
  A ring, or two down ports joined, MUST NOT be built: nothing here breaks a loop.
- **Order of delivery.** Between two stations a chain delivers frames in the order they
  were sent, or not at all. §7 and §10 rely on it.
- **Power is not the bus.** It arrives on its own two-conductor cable. Connectors, the
  cable and the board are the build's, not this convention's (§17).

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
- **Everything is to or from the principal node.** A station sends to its principal
  node's station address and to no other. It takes a unit from that address and from no
  other. Only the principal node sends to a group. Two stations do not speak to each
  other in version 1 (§19).
- A placed station takes a unit sent to its own station address, and to the group of its
  own node or of any node above it. It takes nothing else, and it no longer answers at
  the `06:` address it had.
- A fab-mod with an Ethernet controller of its own takes what is sent to it, and the
  uni-mod's controller does not.
- A **carried** node has an address like any other, and the uni-mod's controller stands
  for it: it takes what the carried node would take, and sends the node's units from the
  node's address, never from its own. Nothing else on the bus can tell, and nothing else
  needs to.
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

Every field is whole octets, big-endian. `ver` is `01`.

| Kind | Is | From | To | Sent | Before it is signed or sealed |
|---:|---|---|---|---|---|
| 1 | a **call** | either | the other | sealed | a call frame, packed (§10) |
| | | the principal node | a group | signed | the count, then the frame (§10) |
| 2 | an **answer** | either | the other | sealed | an answer frame, packed (§10) |
| 3 | a **hello** | a board with no place | everyone | signed | 58 octets (§8) |
| 4 | an **assign** | the principal node | a board with no place | signed | 50 octets and two paths (§8) |
| 5 | a **beat** | either | the other | sealed | 7 octets (§12) |
| | | the principal node | a group | signed | the count, then 7 octets (§12) |
| 6 | a **join** | a placed station | the principal node | signed | 40 octets (§9) |
| 7 | a **welcome** | the principal node | that station | signed | 48 octets (§9) |
| 8 | a **fetch** | a placed station | the principal node | sealed | 42 octets (§13) |
| 9 | a **piece** | the principal node | that station | sealed | 17 octets and the data (§13) |
| 10 | a **confirm** | a placed station | the principal node | signed | 72 octets (§9) |

- `length` is the payload's octets as sent, at most 1492. Ethernet's least payload is 46
  octets, so a short unit is followed by zeros. A reader takes `length` octets and MUST
  refuse a unit whose remaining octets are not all zero.
- A reader MUST refuse: another version, a kind it does not name, `parts` of zero, a
  `part` not below `parts`, a length past the end, and anything but a call or an answer
  in more than one part.
- A unit of a kind its sender does not send (the table's "From") is dropped, whatever
  it opens under.
- No unit crosses the bus as plain octets. Each is signed or sealed (§7), and the table
  says which.
- Kinds, like every code of the standard, are appended to and never renumbered.

## 6. Keys

Each board holds one key, and the principal node holds one for its bus.

- **The key** is an Ed25519 key (RFC 8032: the plain form, SHA-512 inside, no context).
  It signs. It never seals and never exchanges.
- **A board makes its own**, the first time it starts, from a source of randomness that
  may be used for keys (§16, and §17 for where the first build falls short). It is kept
  where a power cut does not reach and it never leaves the board. A board that is wiped
  makes a new key, and is a new board to its principal node.
- **The principal node's bus key** is in its store. It is not its seat's key (§2): one
  proves it to its bus, the other to its instance, and neither signs anything the other
  could be taken for.
- **A fingerprint** is how a person compares a key: the first eight octets of the SHA-256
  of the public key, as four groups of four hex digits, `4550-1008-ab38-e09b`. A board
  shows its fingerprint where a person at the board can read it, on its own serial
  console at the least.
- **Four constructions, named by their documents**, and no others: Ed25519 (RFC 8032),
  X25519 (RFC 7748), ChaCha20-Poly1305 with a 96-bit nonce (RFC 8439) and HKDF with
  SHA-256 (RFC 5869). Some libraries offer a variant under a similar name as their
  default (another hash inside the signature, a longer nonce). `known_answers` in the
  vectors holds each construction to its own document's example, and an implementation
  gives those before it is asked anything else.
- **Every signature begins with a label**: the fourteen octets `micyte.hbi.v1` and a
  zero. A key used on this bus signs nothing that could be read as anything else.

## 7. A unit signed, and a unit sealed

**Signed.** What is said before a session exists, or to a group, which has none.

```
payload   := body signature(64)
signature := Ed25519( "micyte.hbi.v1" 00  destination(6)  source(6)  header(8)  body )
```

`header` is the unit's own eight octets as sent, so `length` counts the signature. A
signed unit is one part. The signature covers who the frame is to and who it is from: the
same octets sent to another address, or from one, are not signed.

**Sealed.** Everything in a session (§9), between one station and its principal node.

```
payload := count(8) sealed(n) tag(16)
sealed, tag := ChaCha20-Poly1305( key, nonce, plain, said )
nonce       := 00 00 00 00  count(8)
said        := destination(6)  source(6)  header(8)
```

- `header` is as sent: `length` is `8 + n + 16`. The addresses and the header are not
  hidden. They are sealed in: change one and the unit does not open.
- **Two keys a session.** The station seals with one and the principal node with the
  other (§9). A unit never opens under the key of the direction it did not come from.
- **`count`** starts at 0 in each direction of each session and goes up by one with every
  unit that side seals. A receiver takes a unit only when its count is **above** the
  highest it has taken in that session and direction, and checks that before it opens
  anything. A unit sent twice, or one that arrives after a later one, is dropped.
- **Room.** A sealed unit carries at most 1468 octets, and a unit signed for a group at
  most 1420.
- **A refused unit is dropped and nothing is said.** No answer tells a stranger on the
  wire why.

## 8. A new board is given its place

Only the instance mints beneath `1-5`. A board does not name itself, and does not learn
its place from where it is plugged in.

1. **The board says it is here.** A station with no place uses the address `06:` and the
   first five octets of the SHA-256 of its serial. Every five seconds it sends a
   **hello** to everyone, signed with its own key:

   ```
   hello := serial(8) kind(1) firmware(3) behind(6) fresh(8) key(32)
   ```

   `serial` is the board's own, eight octets, the one its microcontroller was made with.
   `kind` is `1` for a uni-mod, `2` for a fab-mod, `0` for anything else. `firmware` is
   three numbers. `behind` is the station address of the uni-mod it is wired behind when
   it knows it (§14), and zeros when it does not. `fresh` is eight octets the board
   chose when it started. `key` is its public key, which is the key the hello is signed
   with. A carried board signs its own hello, and its uni-mod puts it on the wire.
2. **The principal node checks the hello and tells its instance**, which shows the board
   as waiting: its serial, what it is, and its fingerprint. A hello that is not signed by
   the key it shows, or does not come from the address its serial makes, is dropped.
3. **A person places it**: reads the fingerprint on the board, finds the same one
   waiting, and mints the node, with its title, its type and its home. This is the act
   that decides the id, and it is the instance's
   ([`reference/tree.py`](reference/tree.py) is that act on a file). It is also the act
   that makes that key the board's: from here on the principal node believes that serial
   under that key and no other.
4. **The principal node tells the board**, at its `06:` address, signed with the bus key:

   ```
   assign := serial(8) fresh(8) n(1) node(n) h(1) home(h) key(32)
   ```

   `fresh` says back the fresh value of the board's hello. `node` and `home` are paths
   without their root, packed like any bits of the standard: `g(count)`, then
   `g(ordinal - 1)` for each, a `1` in front, as a big-endian integer. `h` is `0` for a
   device that writes nothing. `key` is the principal node's public bus key.
5. **The board keeps its node, its home and that key** where a power cut does not reach,
   answers from then on at `02:` and its route key, and stops saying hello.

What a board checks before it takes an assign: it was sent to the board's own `06:`
address; it is signed by the key it names; the serial is the board's own; `fresh` is the
value of the board's hello; it comes from a principal node's address, and the node it
gives is beneath that principal node.

- **A board that has never had a place believes the first assign it is given.** That is
  how it learns whose it is, and §15 says what it costs.
- **A board that has had one believes only its own principal node.** It keeps that key
  when it forgets its place, and an assign that names another key is dropped.
- **Two boards that claim one serial** under two keys are both shown, each with its
  fingerprint. The person picks. When one is placed the other claim is dropped.
- **A board is placed beneath the principal node of its own bus**, at a device node
  whose key fits a station address, where no other board is. The principal node gives
  no other place.
- **The principal node shows as many waiting boards as it chooses and states.** When its
  list is full, the board it heard from longest ago goes. A board that has said no hello
  for thirty seconds is shown no longer. Nothing on the wire makes the principal node
  keep more than it chose.
- **A serial that has a place** is believed under its own key only. A hello that claims
  it under another key is dropped.
- **A placed board takes no assign.** To move one, a person at the board makes it forget
  its place. It says hello again and is placed like a new board: a new node
  ([`hardware-tree.md`](hardware-tree.md) §8). The node it held is retired by a person,
  not by the board's silence.
- **A hello from a board the principal node holds a session with is dropped**: that
  board is plainly at its place. A hello that was waiting when its board begins a session
  is shown no longer.
- **A board that is wiped** makes a new key and says hello. A person retires the place
  the serial had, and only then is the new key's hello shown.
- **A board handed to another bus** is reset by a person at the board. It keeps its own
  key and nothing else: not its place, not its principal node's key, not the count it had
  taken (§12).
- Until it has a place a board takes no call and makes none.

## 9. A session

A placed station and its principal node make a **session** before anything else is said
between them. It is three signed units.

```
join    := fresh(8) exchange(32)                              station → principal node
welcome := echo(8) exchange(32) floor(8)                      principal node → station
confirm := fresh(8) exchange(32) exchange(32)                 station → principal node
```

1. **Join.** The station chooses eight fresh octets and an X25519 secret, both for this
   join alone, and sends the secret's public half. Signed with the board's key.
2. **Welcome.** The principal node checks the join against the key that board was placed
   with, makes an X25519 secret of its own for this welcome alone, and answers. `echo` is
   the join's fresh value. `floor` is its count for groups as it stands (§12). Signed
   with the bus key.
3. **The keys.** Each side computes what the two secrets share and makes the session's
   two keys from it:

   ```
   shared := X25519( own secret, the other's exchange key )
   keys   := HKDF-SHA-256( salt = fresh, secret = shared, info, 64 octets )
   info   := "micyte.hbi.v1 session" 00  station's address(6)  principal node's address(6)
             station's key(32)  principal node's key(32)
             station's exchange key(32)  principal node's exchange key(32)
   ```

   The first 32 octets seal what the station sends, and the last 32 what the principal
   node sends. A `shared` of all zeros is refused.
4. **Confirm.** The station says back the three values the session was made from: the
   join's fresh value, its own exchange key, and the principal node's. Signed with the
   board's key. The principal node begins the session when it takes the confirm of the
   welcome it is waiting on, and not before.
5. **A beat each way.** The station seals a beat at once (§12), and the principal node
   answers it with one. Both now know the session works in both directions.

Why three: a join is signed before the principal node has said anything, so by itself
it only shows that the board signed it once. A join recorded last week can be sent again.
The confirm covers the principal node's half, which is new every time, so only a board
that holds its key now can make it.

When a station joins:

- when it starts and has a place;
- when a unit the principal node signed for a group shows a start above the one the
  session was made in (§12): the principal node has started again and holds no session;
- when it has taken nothing sealed from the principal node for thirty seconds;
- when it has joined and has no welcome after five seconds: again, with a new fresh
  value and a new secret.

What each side keeps to:

- **A station sends its confirm again every two seconds**, with a beat after it, until
  it has taken a sealed unit in the new session. The confirm's octets are the same each
  time.
- **The session in use stays in use** at the principal node until a confirm is taken.
  A welcome that is not confirmed is not a session: nothing opens under it.
- **A welcome that does not say back the join that is waiting is dropped**, and so is a
  welcome when no join is waiting.
- **A session is never written down.** Neither side keeps its keys or its counts where a
  power cut does not reach. After a restart there is no session, and a new one is made.
- **The secrets of a join and a welcome are thrown away** as soon as the keys are made.
- **Silence ends it.** A side that has taken nothing sealed from the other for thirty
  seconds holds the session over. The station joins again when it can.

## 10. A call and its answer

The payload of a call or an answer, before it is sealed, is the frame of
[`standard/mpi/frame.md`](standard/mpi/frame.md) §4 and §6 in its packed form (§9 there):
the bits with a `1` in front, as a big-endian integer. A reading is 5 to 17 octets.

- **Which answer belongs to which call.** The caller chooses `call`, a number it is not
  still waiting on. The answer carries the same number, with source and destination
  exchanged. A caller matches an answer by the station it came from and its number.
- **Every call is answered**, by the station it was sent to, with one answer. A caller
  that hears none within two seconds MAY send the same call again with the same number:
  sealed again, with its next count. The same octets sent twice would be dropped (§7).
- **Nothing is performed twice.** A receiver remembers, for each station it hears from,
  the last call it performed: its number, the SHA-256 of its frame, and the answer it
  gave. A call with that number and that digest is answered with that answer again,
  sealed anew, and is not performed. The memory outlives a session: a call sent again
  after a new join is the same call. The principal node keeps it in its store, with its
  queue (§12).
- **A station's numbers begin where it chooses.** Each time it starts, a station takes
  its first call number at random and counts up from there, so that a new call is not
  taken for the last call of an earlier run.
- **A frame longer than one unit** is cut into parts of 1468 octets, the last one
  shorter or full. Each part is a unit with the same kind and number, `part` counting
  from 0 and `parts` the count, and each is sealed by itself with the next count. The
  parts are sent in order, and the answer follows the last. A receiver that sees a part
  out of order, or a part of another call from the same station before the last arrives,
  drops what it holds of that frame. At most 255 parts: 374,340 octets.
- **A call to a group** is the principal node's alone. It is signed (§7), one part, and
  carries the principal node's count in front of the frame (§12). It is not answered,
  and MUST be one that says the same thing however often it is sent. A station takes it
  only while it holds a session, and only when its count is above the last it took.
- **Nothing on this bus is an emergency stop.** A unit can be lost, and a station with
  no session takes no call. A machine that must be stopped has a switch.

## 11. Who is calling, and where a call is made

On this bus a station is proved by its session (§9). To the instance, the principal node
is still the proven sender: it is the case
[`standard/mpi/frame.md`](standard/mpi/frame.md) §12 names, the manager fronting the bus,
and it relays for what is behind it.

**Up, from a device.** A device calls at its own home. Its frame leaves `actor` and
`node` at `0`: the sender, at the sender's own node.

1. The device sends the call to the principal node's station address, sealed.
2. The principal node opens it under that station's session. The source address is the
   device's place, the session says the board at that place sent it, and the place gives
   the home.
3. It decides the call as its instance would, performs it on the copy of the home
   document it keeps, and answers.
4. It passes the call on to its instance as its own, signed with its seat's key, naming
   the device's home as the actor. The instance accepts an actor only below the sender,
   and the home is below the principal node's sandbox. A device whose home is that
   sandbox itself is relayed with no actor: the principal node calls as itself.

The device is answered from the principal node's copy, before the instance has seen the
call. If the instance later answers the relayed call with anything but *done*, the two
copies are out of step: the principal node stops passing that home's calls on, shows the
home as faulted, and keeps what it has. How the pair is put right is not decided (§19).

A device with no home makes no call. A device MUST NOT name another actor or another
node: the session is the only word about who is calling, and the principal node refuses
a frame that says otherwise.

**Down, to a device.** The instance calls at the device's home, in a frame that names
that node (`node := 1 path`). The principal node finds the device whose home it is and
sends the frame to that station, sealed. The device knows its home (§8), performs the
call on what it holds of that document, and answers.

- A device that takes calls has a home no other device shares, so that a call at the
  home names one station. Devices that only report may share a home.
- A device is told to do something by a write to its home document: a row that says what
  to do, in the shape the device's type gives. Nothing on the bus is a command that is
  not a call. What rows a fab-mod reads is its type's to say, not this page's.
- No frame names a node beneath `1-5`. A call *at a device's own node* is still not
  decided ([`hardware-tree.md`](hardware-tree.md) §11), and this bus does not need it:
  the address on the Ethernet frame says which device, and the frame says which document.

## 12. What the principal node keeps

**The seconds.**

| Seconds | What |
|---:|---|
| 5 | a board with no place says hello this often |
| 10 | a station in its session sends a beat this often, and the principal node sends one to its bus |
| 2 | a call, a fetch or a confirm that was not answered is sent again after this long |
| 5 | a join that was not welcomed is made again, new, after this long |
| 30 | nothing from the other side for this long: a session is over, and a waiting board is shown no longer |

**A beat.**

```
beat := counter(4) state(1) held(2)
```

`state` is `0` ok, `1` busy, `2` fault. `held` is how many calls the sender has made that
are not yet answered.

- **Every ten seconds each station with a session seals a beat** to the principal node.
  `counter` goes up by one each beat and starts again at 0 with each session.
- **The principal node answers each with a sealed beat** to that station, carrying the
  same counter. `held` is the calls it has made to that station.
- **Every ten seconds the principal node signs a beat for the bus's group.** Its
  `counter` starts again at 0 when the principal node starts.
- A station that has sent no beat for thirty seconds is shown as silent, and its session
  is over (§9). A device that takes nothing from the principal node for thirty seconds
  keeps working and keeps what it would have sent, as far as it has room.

**Its count for groups.** Every unit the principal node signs for a group begins with
eight octets:

```
count := start(4) sent(4)
```

- `start` is how many times the principal node has started its bus. It is in its store,
  goes up by one at each start, and is written before anything is sent. It is 1 or more.
- `sent` is how many units it has signed for a group since that start. The first is 1.
- So the count only ever rises, across a power cut too, at the cost of one write a start.
- A welcome's `floor` is the count as it stands. A station takes a unit for a group only
  when its count is above the highest it has taken, beginning from that floor.
- **A floor only rises.** A welcome that was held back on the way says a count the
  station has already passed. The station keeps the higher, and no unit for a group is
  taken twice.
- A count whose `start` is above the start of the welcome the session was made by says
  the principal node has started again. The station joins again (§9).
- A unit the principal node does not send uses no count.
- A count is one principal node's. A board that is reset (§8) holds none.
- A store put back from an older copy has an older start. A station that is still
  running takes nothing for a group from it until the start passes the one the station
  saw, or the station restarts. A start is never set back.

**What it holds of its bus**, in its store: its bus key; its start; and for each placed
board its serial, its key, its node and its home. A session is not in the store.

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

## 13. A file in pieces

A print is megabytes, and a call is not. A file reaches a station in pieces, asked for
by the station, in its session.

```
fetch := digest(32) offset(8) want(2)                  station → principal node
piece := state(1) offset(8) total(8) data              principal node → station
```

- **A file's only name is its digest**: the SHA-256 of the whole of it. A station learns
  a digest from a row of its home document, which is its type's to say.
- `want` is 1 to 1451 octets, the most one piece carries. `offset` is the first octet
  wanted.
- `state` is `0` here, `1` unknown, `2` later, `3` not yours. A piece of a file that is
  here says back the fetch's `offset`, gives the file's whole length as `total`, and
  carries the octets from `offset`: as many as were wanted, or as many as are left.
  Asked at or past the end, it carries none, and that is how a reader learns the length.
  A piece of a file that is not here carries no length and no data.
- *Later* says the principal node knows the file and does not hold it yet. *Not yours*
  says it holds the file and no row of that station's home names it.
- **A station asks for one piece at a time**, and asks again after two seconds when none
  comes. Each fetch and each piece is a sealed unit of its own.
- **A board that keeps the file** checks its digest before it uses a single octet of it.
  A board that feeds its machine as the pieces arrive relies on the session for each
  piece and checks the digest at the end. What it does when the end does not agree is
  its type's to say.
- How the principal node comes by the file is its link's to its instance, not this
  page's.

## 14. The line to a carried board

A board with no Ethernet of its own is joined to its uni-mod by a serial line: any line
that carries octets both ways, in order. Its speed and its pins are the build's.

```
line frame := COBS( what(1) body check(2) )  00
```

- **COBS** is consistent overhead byte stuffing (Cheshire and Baker, 1999). What it
  gives holds no zero, so the single `00` after it ends the frame, and a side that joins
  the line midway waits for one. A frame is spelled one way: after a last run of 254
  octets nothing more is written, and a frame that writes an empty run there is dropped.
- **`check`** is CRC-16/CCITT-FALSE over `what` and `body`: polynomial `1021`, begun at
  `ffff`, nothing reflected, high octet first. It catches a line's noise. It proves
  nothing: what proves a unit is the unit's own signature or seal.
- **`what` is `1`, a unit**: `destination(6) source(6) unit`, the unit exactly as it
  crosses the bus, without Ethernet's zeros after it. The uni-mod puts on the bus what
  the carried board hands it, and hands the board what the bus sends to the board's
  addresses, octet for octet. One parser serves both firmwares.
- **`what` is `2`, a greeting**: `version(1) station(6)`. The line's version is `1`.
  Each side sends one when it starts and whenever its address changes: the uni-mod its
  own station address, the carried board the address it answers at (its `06:` one until
  it is placed), and zeros from a side that has none yet. That is how the uni-mod knows
  which addresses to stand for, and how the carried board knows what to say in its
  hello's `behind`.
- **The carried board holds its own key** and signs and seals its own units. Its uni-mod
  reads the addresses to carry them and cannot open them. A uni-mod is not trusted with
  what its fab-mod says.
- A line frame that is refused is dropped. Nothing on the line is answered but by a unit.

## 15. What is proved, and what is not

What is proved:

- **A board, to its principal node.** A session is made only by the board that holds,
  now, the key a person saw when they placed it.
- **The principal node, to a board.** A welcome is signed with the key the board was
  given when it was placed, and says back the join the board has just made.
- **Every unit in a session.** It is sealed under a key only the two hold, tied to both
  addresses, its header and a count that only rises. One that was changed, one from
  elsewhere, one sent twice and one sent late are all dropped. What it says is hidden.
- **Every unit to a group.** It is signed by the principal node and counted. It is not
  hidden.
- **What crossed before stays closed.** A session's keys are made from secrets that are
  thrown away, so a key read off a board later opens nothing that was sent earlier.
- **A board's key is worth its home and no more.** The principal node accepts from a
  device only calls at that device's own home (§11). A device's grant is its home, and
  nothing a device says is passed on as the principal node's own word about anything
  else.
- **The principal node, to its instance**, by its seat's key, call by call, as before.

What is not:

- **The first assign.** A board that has never had a place believes the first assign it
  is given. Anyone on the wire at that moment can claim it, and then speak to it as its
  principal node. So a board is placed on a wire the person trusts at that moment. A
  board that was placed and never joins is the sign that somebody else got there first:
  it is reset at the board and placed again. A build that cannot trust its wire even
  then gives the board its principal node's key before it is wired in.
- **A hello is a claim.** The principal node shows what it is told. The person comparing
  the fingerprint with the one on the board is what makes a key that board's. A board
  placed without looking is placed on trust.
- **A hello can be recorded and sent again.** While its board holds a session it is
  dropped. While its board is off, it makes a board that has a place look as if it were
  waiting. If a person places it, the principal node's record of that board moves, and
  the true board finds no session at its place until a person at the board makes it
  forget that place. A person places only a board they have just put on the bus.
- **Stopping the bus.** Someone on the wire can flood it or cut it. They can also keep a
  station out of its session, by sending one of its old joins again each time it joins:
  the welcome that waits is then the wrong one, and the station's confirm is dropped.
  What they cannot do is speak as a station, read one, or make one act.
- **Who talks to whom.** The addresses, the kind, the number and the length of every
  unit are in the open, and so is all of a hello, an assign, a join, a welcome, a
  confirm and a unit to a group.
- **A key is as safe as its board.** A microcontroller keeps its key in its own memory.
  Whoever holds the board and its debug port can read it. A person who loses a board
  retires its place.
- **The principal node is the whole bus.** Whoever holds its store holds the bus key and
  can speak as the principal node to every board.
- **A uni-mod's key, in the first build.** Its microcontroller has no source of
  randomness made for keys (§17). Until §19 settles where one comes from, what a uni-mod
  proves is as good as the generator its firmware seeds. A fab-mod behind it holds its
  own key and is not weakened by it.
- **A device, to the instance.** The principal node relays for it (§11). A signature of
  a device's own that reaches the instance is not in version 1 (§19).
- **Nobody outside has reviewed this.** The four constructions are standard. How they
  are put together here is this page's own, and it has been checked by its authors: by
  the reference, by the vectors, and by planting faults in the reference to see that
  the vectors catch them. A bus MUST NOT be trusted with a machine that moves while
  nobody is watching until someone who does this for a living has read §6 to §9 and the
  count of §12.

## 16. What a firmware must do

For a uni-mod and a fab-mod alike. A firmware is right when it gives the answers in
[`vectors/hbi.json`](vectors/hbi.json) and [`vectors/hardware.json`](vectors/hardware.json),
and refuses what they say is refused.

1. **No radio.** A uni-mod and a fab-mod have no wireless link of any kind, switched off
   or otherwise. The principal node is the only node with one.
2. **Its place is given.** Node and home come from an assign, are kept across a power
   cut, and are never compiled in, set by a switch or worked out from a port.
3. **Its key is its own.** Made on the board, by the rule of 4, kept across a power cut,
   never sent, never shown but as a fingerprint.
4. **Every secret and every fresh value is new.** It comes from a source of randomness
   its maker says may be used for keys, or from a generator that was seeded from one and
   cannot give a value twice, across a power cut too. A value used twice is the one way
   a sealed unit can be opened by somebody else.
5. **A session is never written down** (§9). After a restart the board joins again.
6. **One address, and its own kinds.** It sends from its own address, sends only the
   kinds §5 gives a station, and takes only what §4 says is its.
7. **It refuses by the vectors.** A unit, a path, a line frame, a signature or a seal
   that a vector refuses is dropped whole. A firmware never repairs what it was sent,
   and never says why it dropped something.
8. **It uses a library for the four constructions**, one that takes the same time
   whatever the key is, and holds it to `known_answers` first. It writes none of them
   itself.
9. **Bounded memory.** It holds one frame being received per station it hears from, of a
   size it chooses and states. A frame longer than that is answered *malformed* (status
   5) and dropped. Nothing on the wire makes it allocate.
10. **One answer per call**, and the same one when the call is sent again. Nothing is
    performed twice (§10).
11. **It says when it is not well.** A fault is a beat with state `2`, not silence.
12. **It restarts by itself** when it stops making progress, and comes back with its
    place and its key.
13. **A uni-mod passes what is not its own, unchanged**, between its ports, and delivers
    down only what is for a node beneath it. Whether its controller or a switch beside it
    does the passing is the board's choice. What crosses is the same either way.
14. **A fab-mod's machine never reaches the bus.** A frame from the machine's side is not
    carried to the chain, and a bus frame is not carried to the machine. The fab-mod is a
    party on both sides, as the principal node is on its two.
15. **The version it speaks is in every unit.** A unit of another version is dropped.

## 17. The first build's parts (not part of the convention)

These are the first build's parts. Another board that gives the answers in the vectors
is as right as this one.

| Part | Used as |
|---|---|
| Raspberry Pi 4 Model B | the principal node. It runs the node instance (§2) |
| ix Industrial, type A | the bus connector. Type A is the keying used for Ethernet |
| W55RP20 | a uni-mod's controller: a microcontroller and a wired Ethernet controller in one package |
| LX-SG401 | the small Ethernet switch on a uni-mod that joins the up port, the down port and the controller |
| RP2350 board with a USB-A port | the fab-mod for a printer driven over a USB serial line (an Ender 3). The port faces the printer, so the board is carried by its uni-mod |
| RP2350 board with an Ethernet port | the fab-mod for a printer with a network interface (a QIDI Q2). The port faces the printer, so the board is carried by its uni-mod |
| a two-conductor cable | power, beside the bus cable |

Two things the parts decide for a uni-mod's firmware. The W55RP20 is an RP2040
microcontroller and a W5500 Ethernet controller in one package.

- **A uni-mod answers at more than one address**: its own, each board it carries, and
  the groups of each (§4). A controller that filters on its one address is run with that
  filter off, and the firmware applies §4 itself.
- **The RP2040 has no random number generator made for keys.** What it offers is a bit
  at a time from a ring oscillator, which its own documents do not vouch for. A
  fab-mod's RP2350 has a generator made for the purpose. So rule 4 of §16 is met by a
  fab-mod as it comes and is not met by a uni-mod as it comes. A uni-mod on a bench may
  seed a generator from many of those bits, its serial and the time each bit took. That
  is enough to try a bus, and it is not enough to trust a uni-mod's key. §19 lists what
  would be.

The principal node, on a Raspberry Pi 4 Model B:

- **Its one Ethernet port is the bus port**, by a cable that ends in ix Industrial
  type A. It carries no internet protocol: the node's software opens it for frames of
  type `88b5` alone, sets its address to the principal node's `02:` address, and takes
  what is sent to that address and to everyone.
- **Its wireless link is the link to its instance.** It is the radio §1 allows.
- **Nothing is passed between the two** (§2). The node's operating system does not
  forward, and the software is a party on each side.
- **Its store** is where the bus key, the start and the queue are (§12). It is on
  storage made to be written all day and to survive having its power cut.
- **Its key and its secrets** come from its operating system's generator, which the
  board's own hardware source feeds.
- **It keeps no clock through a power cut.** §19 says what that leaves open.

To check on the bench before anything is built on them, because this page leans on each:

- that a uni-mod's controller sends and receives an Ethernet frame of type `88b5` whole,
  from an address it is given rather than the one it was made with, and from the address
  of a board it carries;
- that it hands the firmware a frame sent to a `03:` group address and one sent to a
  carried board's address, with its own address filter off if that is what it takes;
- that whatever passes frames between a uni-mod's up and down ports passes these, to a
  group and to one station alike, and keeps their order;
- that each microcontroller signs, checks a signature and makes a session's keys in well
  under the two seconds a call waits (§12). The RP2040 is the slower of the two;
- that the RP2350's generator gives, on this board, what its maker says of it.

## 18. What version 1 fixes

A firmware written to these is not undone by the open items of §19:

- the unit's eight-octet header and its ten kinds;
- addresses made from places, `02:`, `03:`, `06:`, and everything being to or from the
  principal node;
- the four constructions, the label, and a unit signed and a unit sealed, octet for
  octet;
- hello, assign, join, welcome and confirm, and when each is believed;
- the count in a session and the principal node's count for groups;
- a call and an answer as the packed frame, matched by number, in parts of 1468;
- beat, fetch and piece, and the seconds of §12;
- the line to a carried board;
- the rules of §16.

Each is in the vectors. A change to any of them changes the version octet.

## 19. Not decided

- **What a fab-mod reads and writes.** The rows of a printer's home document: a job, its
  file's digest, its state, a temperature, an order to stop. It is a document type of
  the library, one per kind of machine, and none is written yet.
- **A call at a device's own node**, and a `read` of what a device is: its firmware, its
  state, its serial, without a home document standing in for it.
- **Where a uni-mod's randomness comes from** (§17). A part on the uni-mod's board that
  is made to give it, or a seed given to the board once, at the bench, with a generator
  that cannot repeat. Until one is chosen a uni-mod's key is a bench key.
- **A signature of a device's own that reaches the instance.** Today the principal node
  is the proven sender (§11). A device seated in the instance with its own key
  ([`hardware-tree.md`](hardware-tree.md) §9) would let the instance check a reading
  without trusting the principal node for it.
- **Changing a placed board's home**, or moving it, without a person at the board (§8).
- **Handing a bus to a new principal node** without resetting every board at the board.
  A copy of the store is a copy of the bus key, and until this is decided that copy is
  the only way.
- **Two stations speaking to each other**, for bulk that should not cross the principal
  node ([`hardware-tree.md`](hardware-tree.md) §11).
- **A frame type of its own**, and with it a bus that may share a wire.
- **Firmware delivered over the bus.**
- **Time.** A device has no clock, and a row that needs a stamp is stamped by the
  principal node. The first build's principal node keeps no clock through a power cut
  either, so what a stamp is worth before the node has heard the time again is part of
  this. Whether a device is ever told the time is open.
- **Two copies out of step.** What a person does when the instance refuses a call the
  principal node has already answered *done* (§11).
- **More than one chain**: a uni-mod whose off-ramp is a bus of its own, which the tree
  allows and the first build does not use.

## 20. A worked example

The Ender 3's fab-mod, `1-5-1-1-1`, writes to the source `1-4-2-3`. It has a session
with its principal node, and has sent one beat in it. It reports a nozzle temperature,
and the instance is off. Every octet here is in the vectors: steps 31 to 34 of the
conversation, and "a call of ten octets" under `sealed`.

1. The fab-mod builds a call frame: `edit`, its own node, one datum, the temperature. It
   is ten octets, `0d11580087028000e507`
   ([`standard/mpi/frame.md`](standard/mpi/frame.md) §11).
2. It seals them. This is the second unit it seals in the session, so the count is 1 and
   the nonce `00000000 0000000000000001`. What is sealed in beside the ten octets is the
   two addresses and the header: `022c00000000 022f00000000 0101000700010022`.
3. One Ethernet frame leaves from `02:2f:00:00:00:00` for `02:2c:00:00:00:00`, type
   `88b5`:

   ```
   01 01 0007 00 01 0022          version 1, a call, number 7, part 0 of 1, 34 octets
   0000000000000001               the count
   b8198824662d9545246e           the ten octets, sealed
   dc287cd94f21af7b243b58e99ab66aad   the tag
   00000000                       zeros, to Ethernet's least payload
   ```

   This fab-mod is carried, so it hands the unit to its uni-mod over the line (§14), and
   the uni-mod's controller puts the frame on the wire from the fab-mod's address. The
   uni-mod cannot read it.
4. The frame is for the key `001011`. A uni-mod between here and the head, such as
   `1-5-1-2` with the key `001011010`, finds that it is not its own key and does not
   begin with it: **pass**, up the chain.
5. The principal node finds the board placed at `02:2f:00:00:00:00`, sees that 1 is above
   the last count it took from it, and opens the unit under that board's key of the
   session. It reads the source as node `1-5-1-1-1`, finds its home `1-4-2-3`, performs
   the edit on the copy it keeps, and answers *done, nothing read*: one octet, `72`,
   sealed under its own key of the session with its own count:

   ```
   01 02 0007 00 01 0019  0000000000000001  69  bbc28df6298648fa7a5b528043793feb
   ```

6. It puts the call in its queue. The instance is off, so the call waits.
7. An hour later the instance is reachable. The principal node sends the call as its own,
   signed with its seat's key, naming the seat at `1-4-2-3` as the actor, after every
   call it took before it.

The fab-mod made one call and heard one answer. It never knew the instance was off, and
nobody on the wire could read the temperature, change it, or send it again.
