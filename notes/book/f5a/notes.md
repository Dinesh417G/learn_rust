# Ultimate Rust Foundations, Module 5 "Build a network service", lessons 5.0-5.4: discussion notes (Book 13)

Student's word 2026-12-09 ("Start module 5"). Plan: `notes/book/f5_plan.md`. Captured 2026-12-09 from the Ardan player
at 1.75x, audio only (raw transcripts in the gitignored `ardan/capture/2.5.1`-`2.5.5`; two first takes of 2.5.1
recorded silence and are kept aside as `2.5.1_silent`; the cause was the loopback recorder delivering nothing while no
sound stream was open, fixed in `tools/lesson_capture.py` with a silent keep-alive output stream). Every point of each
video, in my own words. The code in `code/ws` is mine, written from what the video describes (the curriculum's files are
not copied). Every output quoted is a real run on this PC (`code/ws_run.py`, Rust 1.96, edition 2024, Windows 11, crates
from the local cache: serde 1, serde_json 1, crc32fast 1, tokio 1, anyhow 1, thiserror 2, and sysinfo 0.37.2,
downloaded at the student's word). "(note: ...)" marks what I checked on today's Rust that the video does not say, or
says differently.

## 2.5.1 5.0 Introduction & Planning Our Project (6:27)
- Look back: Module 1 = a command line app (data structures, serde, enums, control flow, the create/read/update/delete
  cycle). Module 2 = sync Rust, threads, sharing data safely, channels. Module 3 = async, TCP and web servers,
  databases; capstone = the thumbnail server with its JavaScript page. Module 4 = memory, Rc/Arc and their traps,
  traits and generics, how not to turn Rust into a full object-oriented language.
- Module 5 is the capstone: a compact plan that fits one module, then build it. The end result is a working set of
  programs to use as a template at work: fast, small.
- Every project starts with a plan, even though (Moltke) no plan survives first contact. Agile is built around a plan
  that evolves; waterfall builds it all in one go and finds the problem at the end. Start with a plan anyway.
- Plan version 1 (meetings skipped because it is a class): WidgetCorp builds a data collection system. Small low-power
  widgets read sensors and send to a central server: Internet of Things.
- Three programs: (1) a small daemon on each collector that gathers data and sends it; (2) a server that receives the
  data and stores it so it can be looked at; (3) a web service to query and show it.
- The data: nobody ships a nifty sensor with the class, so the placeholder is CPU and memory use: every computer has
  it and it changes over time.
- Storage: SQLite so it fits on your computer; in real life a time-series database such as InfluxDB (InfluxDB 3 is
  written in Rust).
- Web service: minimal REST with Axum (used before) over SQLite (used before). Nothing new: put the pieces together.
- Data flow: collectors (maybe many) -> ingestor -> database -> web service -> reports; JSON format; a small web page
  with Apache ECharts graphs.

## 2.5.2 5.1 Shared Data Structures (15:30)
- First: what both sides share goes into a library: reuse, do not repeat yourself.
- "We need a protocol" in a company brings every senior engineer out of the woodwork into long meetings. Here it is
  just written; his example of a decent binary protocol, borrow it or do your own.
- Goals: room to grow later, a little error detection for widgets on poor connections, few bytes (a widget may sit on a
  bad dial-up line far away; aim for the minimum, grow in a later version).
- The frame, field by field:
  - 2 bytes magic number, first. If the first bytes are not what you expect, the other side is not speaking your
    protocol: drop the whole conversation.
  - 2 bytes version number (65,535 versions; if ever not enough, version 65,535 could mean "sub-versions follow").
  - 4 bytes timestamp, Unix seconds since 1970 in a u32: the protocol breaks in 2106, fine.
  - 4 bytes payload size (u32), so the receiver knows exactly how many bytes to read. The payload varies, above all
    while it is JSON (expensive; something leaner later).
  - the payload from byte 12 on.
  - the last 4 bytes: a CRC32 checksum of the payload (crate crc32fast). Same checksum on both ends = what arrived is
    what was sent, safe to store.
  - No security: no cryptographic signing; whoever learns the protocol can send bad data. How much that matters is up
    to your company.
- New crate `shared_data` (a default library): `cargo add serde -F derive`, `cargo add serde_json`, `cargo add
  crc32fast` (there are several CRC32 crates; this one is common, lean and quick; nightly feature not used).
- Constants: the address the server listens on (localhost and a port: collecting from our own computer, not the
  internet); `MAGIC_NUMBER: u16 = 1234` ("the same combination as my luggage"); `VERSION_NUMBER: u16 = 1`.
  (note: my port is 9004.)
- Helper `unix_now()`, straight from the Rust docs: `SystemTime::now().duration_since(UNIX_EPOCH)`, expect "Time went
  backwards" (he has never seen it happen), return the seconds. Rust does not use Unix time inside, nearly everything
  it talks to does.
- The payload: `enum CollectorCommandV1 { SubmitData { collector_id: u128, total_memory: u64, used_memory: u64,
  average_cpu_usage: f32 } }`. u128 because a UUID is 128 bits: random ones are printed on everything (Windows
  activation, baby cameras) and are extremely likely to be unique. u64 memory is enough unless you invented a 128-bit
  computer. Derives Serialize, Deserialize (and Debug, Clone, PartialEq for the test).
- `encode_v1`: versioned in the name so that a later `encode_v2` can sit next to it with a match choosing the
  version. Steps: `serde_json::to_string`, `.as_bytes()`; `crc32fast::hash(bytes)` gives the checksum; payload size =
  the byte count as u32; timestamp = `unix_now()`. `Vec::with_capacity(140)` (he measured about 140 bytes a message:
  no regrowing). Then `extend_from_slice` of magic, version, timestamp, size (each `to_be_bytes()`, big-endian =
  network order), the JSON bytes, the CRC. Same order as the plan, so it matches the protocol exactly.
- `decode_v1`: the exact inverse with `from_be_bytes` on each field; payload = `&bytes[12..12 + size]` (the slice
  follows the size); CRC from the 4 bytes after it. Three `assert_eq!`: magic, version, recomputed CRC == received CRC.
  An assert stops the program: inside a thread or task you may want a Result instead; kept simple for now.
- Keep encode and decode together, then a unit test can round-trip: `#[cfg(test)] mod test`, `use super::*`,
  `#[test]`; command with collector_id 1234 ("if you want to be safe stick a five on there"), 100 total, 50 used; encode,
  decode, `assert_eq!` same command and timestamp > 0. The optimiser drops what a program does not use, so the collector
  does not carry the decoder.
  Real run (`sd_test.out`): `test test::test_encode_decode ... ok`, 1 passed.
- (note, real run `sd_frame.out`, a `show_frame` program of mine): 112 bytes on the wire for that test command: magic
  `[4, 210]` (4 x 256 + 210 = 1234), version `[0, 1]`, size `[0, 0, 0, 96]`, the JSON, 4 CRC bytes. One bit flipped in
  the payload (`collector_id` reads `comlector_id`): decode stops at the CRC assert, `left: 334638386 right: 3998300951`.

## 2.5.3 5.2 Collection Daemon Mk 1 (13:22)
- Version 0.1, a raw collector: `cargo new`; Cargo.toml gets `shared_data = { path = "../shared_data" }` and sysinfo
  with the feature "apple-app-store": it keeps sysinfo away from calls that break App Store rules, so Mac users get no
  "privileged information" security error; sysinfo can read disks and other private data we do not want by accident.
  (note: sysinfo 0.37.2 here, `default-features = false, features = ["system", "apple-app-store"]`.)
- Target: something like a Raspberry Pi Zero: small, little CPU, no deep async, but not no_std on a tiny chip.
- Mostly copied from sysinfo's own instructions: `System::new_all()`. sysinfo works on deltas, so refresh memory and
  CPU once, sleep 1 s, then readings are accurate.
- `collect_data(tx)` loops forever (meant for a thread): note `Instant::now()`, refresh memory and CPU, read total and
  used memory, the list of CPUs (probably more than one), sum the usage and divide by the count = mean CPU use.
  (note: in 0.37 the calls are `refresh_memory()`, `refresh_cpu_all()`, `cpus()`, `cpu_usage()`.)
- `tx.send(CollectorCommandV1::SubmitData { collector_id: 0, ... })` on an mpsc Sender (Module 2); collector_id 0 for
  now, filled in later. On a send error just print it for now (later tracing, or on a tiny platform maybe a way to
  report home).
- Cadence: elapsed since the start of the round; under 1 s: sleep the rest, so ticks land once a second. Over 1 s we
  are running behind: experience says "can never happen" happens, so check. Choose what to do (even stop collecting);
  here sleep another second, ticks go out of step, a time-series store such as Influx copes.
- Imports from shared_data include the address; `std::io::Write`.
- `send_command`: encode with `encode_v1`, print how many bytes (that is where 140 came from), `std::net::TcpStream`
  (same as tokio's, only not async: nothing to await), connect to the address, `write_all` the bytes, drop the stream.
  Fire and forget: no retries, no confirmation: a minimum viable product.
- `main`: `mpsc::channel::<CollectorCommandV1>()` (the angle brackets specialise it), spawn a thread running
  collect_data with tx moved in, then `while let Ok(command) = rx.recv() { send_command(command) }`. Collecting is split
  from sending because the network can be slower: the channel queues a backlog and it is sent when possible.
- About 73 lines, one file. Runs in debug: about 130 bytes a message ("132 last time, I must be using more RAM"). No
  server yet, connection refused is unwrapped: it crashes. Fixed in a later version.
  Real run (`cl_mk1_alone.out`): `Encoded 131 bytes`, then `panicked at collector\src\bin\mk1.rs:10:75`
  `ConnectionRefused` (os error 10061), exit 101.
- Release build, no size tuning: his collector.exe 514,048 bytes (about 504-510 K, varies with the Rust version); fits a
  Pi Zero; smaller later. (note, real run `size.out`: mk1.exe 323,584 bytes in release here, sysinfo 0.37 with only the
  "system" part.)

## 2.5.4 5.3 Collection Server Mk 1 (9:00)
- Minimal server, but on Tokio: the collector is as small as possible, the server must scale (thousands of
  collectors; more servers behind DNS round-robin).
- New workspace project `server` (in real life a less generic name): shared_data path, tokio with "full" (size does not
  matter here), anyhow (the tokio + anyhow stack of the course).
- `#[tokio::main] async fn main() -> anyhow::Result<()>` with `Ok(())` first: saving lets cargo check confirm the
  dependencies before anything else.
- A module `collector.rs` (`mod collector;`): the server will also run a web service in the same binary, so split it.
- `pub async fn data_collector() -> anyhow::Result<()>`: the pattern used twice before: `TcpListener::bind(address)`,
  loop `accept()` (idle until a connection comes), gives socket and address, `tokio::spawn(new_connection(socket,
  address))` (a separate function only for readability).
- `new_connection`: print "New connection from {address}"; a 1 K buffer (messages are about 130 bytes; a bit bigger is
  fine; allocating it once means it is just reused); loop `socket.read(&mut buf)`: 0 bytes = the other side left, print
  connection closed and return (later we stop logging that, collectors will close all the time); print received n
  bytes; `decode_v1(&buf[0..n])`; print the data. Proof that collect -> send -> receive -> decode works.
- Imports: tokio's TcpStream, `SocketAddr`, `decode_v1`, `AsyncReadExt` for `read`. About 36-37 lines. Unused code
  gives a warning, so call it: main spawns `data_collector()` and awaits the handle (spawned because other servers
  will join; awaiting keeps main alive) with `?`.
  Real run (`net_mk1.out`): every second `New connection from 127.0.0.1:...`, `Received 131 bytes` or 132,
  `Received data: (1796793251, SubmitData { collector_id: 0, total_memory: 33396543488, used_memory: 11824361472, average_cpu_usage: 3.702652 })`, `No data received - connection closed`.
- Stop the collector before the server: it crashes without a server. In a resource monitor the server uses almost no
  CPU; his server about 10 MB RAM on Windows, the collector hardly any. (note, real run `size.out`, release build:
  server.exe 6,060 K, collector mk4.exe 15,508 K: `System::new_all()` loads the whole process list too.)

## 2.5.5 5.4 Error Handling in the Collector (22:46)
- The collector dies when the server goes away. Servers go down (power cuts, reboots, upgrades): never assume it is
  there. And the error handling is messy.
- Own error type (Module 3): `cargo add thiserror` (very thin, hardly grows the collector); `#[derive(Debug, Error)]`
  (an error always needs Debug); `enum CollectorError { #[error("Unable to connect to the server")] UnableToConnect }`.
- `send_command(...) -> Result<(), CollectorError>`, `Ok(())` at the end. Encoding cannot fail; still print the size
  while developing. A bare `?` will not do: TcpStream's error is another type; `.map_err(|_|
  CollectorError::UnableToConnect)?` (the `_` ignores the inner error). `write_all` gets `UnableToSend`
  ("Sending the data failed"; "work a little harder on the wording" normally). Adding variants is easy with thiserror.
  The inner error's details are not kept, to stay small.
- main: an unused Result warns on every build; for now swallow it: if sending fails the reading is dropped, try again
  next time. Now the collector can run forever.
  (note, real run `net_mk2.out`, server started 6 s after the collector: 8 readings encoded, 6 arrive: the attempts at
  1.18 s and 3.19 s are lost. On Windows a refused connect to localhost takes about 2 s to fail (1.18 s -> 3.19 s),
  so readings pile up in the channel meanwhile, and the attempt still running when the server comes up gets through on
  the retry.)
- Size check after adding thiserror: his collector.exe still about 514 K. (note: mk2.exe 324,096 bytes here, 512
  bytes more than mk1.)
- Dropping data while the server is down is poor; keeping it forever is also poor: a queue, sent when the server is back.
- Thundering herd: open the gate and all the cattle run at once. Thousands of collectors that each send their whole
  queue the moment the server is back = maybe 10 x the normal load. Plan capacity for it or add rate limiting.
- `encode_v1` changed to take `&CollectorCommandV1` (it only serialises; no need to own it); the unit test drops its
  clone and passes a reference.
- `VecDeque` (a queue backed by a vector) `with_capacity(120)`: one reading a second = about two minutes for the server
  to come back before data is dropped; losing some is not critical here.
- On each command: `push_back`; then `while let Some(command) = queue.pop_front()`: if `send_command(&command)` errs,
  print "Error sending command", `push_front` it back (it goes first next time), `break` (no use trying the rest).
- The borrow checker: the command is moved out of the queue into send_command, but must still be owned to push it
  back. Not Rc, not a clone: make send_command take a reference. The queue owns the data; popped, it is ours for a
  while; it must stay ours in case it goes back. Changing the ownership design means changing signatures down the line.
- Run: errors while no server; then the server: a burst "much faster than one second" until the queue is empty, then
  the one-second cadence again.
- Waste: the queue held commands and each retry encoded again. Store the encoded `Vec<u8>` instead: encode once on
  arrival, the queue becomes `VecDeque<Vec<u8>>`, send_command takes `&[u8]` and gets simpler (no encoding, no
  ownership change).
  Real run (`net_mk3.out`, server at 6 s): `Error sending command` at 3.19 s and 5.19 s, queue `2 waiting`; at 6.19 s
  every stored reading arrives at once, each on its own connection, nothing lost.
- One TCP connection per reading is not optimal. `send_queue(&mut queue)`: connect once, pop and `write_all` each
  message, disconnect only when the queue is empty; on a write error push it back and return UnableToSend. Variable
  renamed `data_queue` so it is not confused with the function. main may ignore the result (it just tries again) or,
  the correct way, print the error.
- Result in his run: a slight burst; one thundering-herd problem gone: one connection per collector instead of up to
  120. Async pacing spreads the server's load.
  (note, real run `net_mk4.out`, server at 6 s: the three stored readings go down one connection, the server prints
  `Received 396 bytes` but only one `Received data`: the Mk 1 server decodes only the first frame of a read, so two
  readings vanish without an error. One read is not one message; the size field is there to split them.)
- End of the first half: a server design, an IoT collector that gathers and sends, queue on error and retry, an
  efficient TCP server. Still JSON, about 130 bytes a message: can do better. Collecting and receiving work; not yet
  stored. Next section: match the rest of the plan.
