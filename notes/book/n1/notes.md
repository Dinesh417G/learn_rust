# Ultimate Rust Foundations: Next Steps (Part 3), lessons 1.0-1.4 + review: discussion notes (Book 15)

Student's word 2026-12-09 ("okay finish it ... finish the book 15"), after the plan `notes/book/n1_plan.md`.
Captured 2026-12-09 from the Ardan player at 1.75x, audio only (raw transcripts in the gitignored
`ardan/capture/3.1.1`-`3.1.5`). The Review PDF 3.1.6 was read through the pdf.js viewer; the quiz 3.1.7 was not
opened: it is the student's. Every point of each video, in my own words; the code in `code/ws` is mine, written from
the videos' description (Book 14's workspace, changed lesson by lesson; the curriculum's files are not copied). Every
output quoted is a real run on this PC (`code/ws_run.py`, Rust 1.96, edition 2024, Windows 11). "(note: ...)" marks
what I checked on today's Rust that the video does not say, or says differently.

## 3.1.1 1.0 Bi-Directional Communication (12:16)
- Next: talk in both directions. The collector and the server already share a TCP connection, so each side can
  speak and listen.
- What it buys: the server can acknowledge that it got the data and processed it. Later the same path carries
  commands: a collector that also drives the lights could be told to switch them on or off; a device can be told to
  sleep, shut down, install an upgrade, back off ("stop sending me so much data, come back when I have capacity").
- The price: it ties you to TCP. UDP is one-way; a reply to the address a UDP packet came from may never arrive
  (NAT, firewalls). TCP is the more reliable medium for this.
- The plan: answer each message with "thank you, got your data" (ACK), or not, in which case the data is sent again.
- Shared library, the same pattern as before: types used at both ends live in `shared_data`, and so do their
  encode and decode functions.
- `CollectorResponseV1` with one variant `Ack(u32)`, deriving Serialize, Deserialize, Debug, Clone, Copy (he says
  "copy it"), PartialEq: everything needed to write it to and from a format, print it while debugging, copy it and
  compare it. The u32 leaves room to stamp a message: "I got this one".
- `encode_response_v1` is just bincode serialize; `decode_response_v1` just deserialize. No magic number, no CRC
  this time: the connection is open and the frame protocol already proved itself.
- One more unit test: encode `Ack(123)`, decode it, assert the two match: a round trip, as before. `cargo test` in
  shared_data: the round trip passes.
- Server, in the connection's loop: after a reading is decoded and the INSERT did not fail, all is well: build
  `CollectorResponseV1::Ack(0)` (0 for now; the number is for later), encode it to bytes, and `write_all` them to the
  socket it still holds (await, unwrap).
- Collector, `send_queue`, "quite a bit more complicated": connect; a buffer for the answers; pop a message from the
  front; send it (fails: put it back, `UnableToSend`); read from the socket (fails: `UnableToReceive`); 0 bytes read
  means the server has gone: put the message back, `UnableToReceive`; decode the answer with the new library
  function; not an ACK: put the message back and give up; an ACK: print "Ack received".
- New error variant `UnableToReceive` ("Receiving data failed") next to `UnableToSend`; imports for
  `decode_response_v1`, `CollectorResponseV1` and `std::io::Read` (the TCP stream is treated as a reader). The
  comparison wanted a u32: `Ack(0)`.
- Run the server and the collector: "Ack received, Ack received, Ack received". Bidirectional communication; every
  packet acknowledged, so trouble in transit is taken care of.
- Beyond ACKs: message queues like RabbitMQ explicitly acknowledge every message that matters, and they number them
  ("I got this one, and this one") instead of sending zeros. A proof of concept is enough here. After its ACK a
  collector could also get "turn the light on".
- Where the project stands: an efficient binary protocol, a web server, a data collector, a database store: "a great
  project", enough to get going in the enterprise.
- (note, capture: the first take had a few seconds of another voice over 0:43-0:46 of the transcript; a patch take
  of video 60-106 s, `ardan/capture/3.1.1_patch`, gives the missing line: TCP is more reliable "but it's also slightly
  heavier in weight. So let's go ahead and add the ability to acknowledge packets".)
- (note, real runs: `sd_test.out` both round trips pass; `show_ack.out` an ACK is 8 bytes on the wire, 4 for the enum
  variant and 4 for the u32, `Ack(123)` = `[0, 0, 0, 0, 123, 0, 0, 0]`. `ack_run.out`: every 56-byte reading is
  answered with "Ack received" within a few ms; 5 readings, 5 rows. On a read error my collector drops the message,
  as the video's code does: only the 0-byte and not-an-ACK branches put it back.)
- (note, real find `queue.out`: the collector starts alone, the server 8 s later. Book 14's binaries: 13 readings
  made, the server's first read is 224 bytes (four queued frames in one read), 10 rows stored: three readings lost
  silently, the bug found in Book 13. Book 15's binaries: 13 readings, 13 reads of 56 bytes, 13 ACKs, 13 rows. Waiting
  for the ACK before the next frame is what makes the queue safe.)

## 3.1.2 1.1 Sending Commands & Prevent Unbounded Growth (0:43)
- Bonus content. With both directions open, sending commands back is possible; it comes as a text document attached
  to the section: how to send a command back and have the collector do something. Extra credit, beyond what was
  planned and beyond what you need.
- (note: the text document of commands was not found as a download on the lesson page; the Review PDF also only says
  "attached text document". Nothing from it is in this book.)

## 3.1.3 1.2 Giving the Collector a Diet (16:39)
- More bonus content: the collector should run on something small. It already fits comfortably on a Raspberry Pi
  Zero; now "go the whole hog" and make it as small as possible without going `no_std` (where life gets painful).
  Each step: `cargo build --release`, then look at the size of `collector.exe` (he is on Windows).
- A `[profile.release]` override in Cargo.toml (in a workspace it applies to the whole workspace).
- `opt-level = "s"`: small, the default "make it small, but do not try too hard": 510,464 bytes (about 499K).
- The cargo manual also has `opt-level = "z"` (say it zed or zee), "sometimes smaller": 507,940. A small gain.
- `strip = true`: takes out debug information and symbols. A good idea when shipping anyway: symbols tell people how
  you wrote the program; open source, expose everything; closed source, maybe hide a little. In his experience a big
  difference in debug builds, not in release: 506,880. Every option makes compiling slower.
- `lto = true`, link-time optimization, worth enabling anyway in some cases: the optimizer crosses the boundaries
  between crates (it can inline a piece of serde you call all the time) and sees better what is not used, so the
  binary shrinks. The cost: compile time, worse with `lto = "fat"` (not tried). He has seen production builds go from
  5-10 minutes to an hour and a half, "but well worth it": 437,248.
- `codegen-units = 1`: cargo normally compiles in parallel units, one per CPU, each in isolation, so optimizations
  between units can be missed; there is no warning that says so. One unit: slower again, a few more optimizations
  found (he reads out "4448"; his summary at the end says 424K).
- Below a certain size smaller is automatically faster: the program sits in cache.
- `panic = "abort"`: normally a panic prints a friendly message and a big stack trace, which is what you want while
  debugging, but it adds weight. On an embedded device nobody sees it ("it crashed, call us"). Abort just crashes
  and tells you nothing useful. ("Don't panic", from old British TV.) 335,872: about 200K gone and no extreme measures
  yet.
- Extreme measures, Rust nightly (where features being tested live; they may change, not yet stabilized; nightly has
  extra options): `rustup toolchain install nightly`, `rustup component add rust-src --toolchain nightly` (the source
  of Rust and its standard library). He does not run them: already installed.
- Then rebuild the standard library itself optimized for size: a long command pasted from the curriculum:
  `cargo +nightly build` with `-Z build-std` (build our own standard library), `build-std-features` with
  panic-immediate-abort, and `--target`. His paste said Apple Darwin; `rustc -vV` shows the host:
  x86_64-pc-windows-msvc. Everything is rebuilt, dependencies and the standard library (which compiles surprisingly
  fast). The binary is no longer in `target/release` (that one is the old size) but in `target/<platform>/release`:
  175,104 bytes, with the standard library still in. From 510K to 175K by compiler options, no code rewritten.
- What is left? `cargo install cargo-bloat`, then `cargo bloat`: it builds and reports where the bytes went. 4% is
  rand_chacha, never asked for; rayon, never used. `cargo tree` shows who brought them: uuid (random v4 ids pull in
  rand, which is "pretty darn big"; idea: let the server hand out the ids on first contact, maybe 50K less) and
  sysinfo (rayon is a default feature: turn it off). bincode is efficient; syn appears everywhere (needed for
  procedural macros).
- The recap: s minimal, z smallish, strip (good anyway) 506, LTO 400-something, codegen 424, panic abort 335, and
  rebuilding std 175. Then look for bloat and trim what you use.
- (note, real runs `diet.out`, this book's collector (with the ACK code), each step keeping the ones above:
  default release 359,424 bytes; s 337,408; z 334,336; strip 334,848 (512 bytes BIGGER: on Windows the debug info
  lives in a separate .pdb file, so there is little to strip from the .exe); LTO 281,600; codegen-units 1 276,480;
  panic abort 242,688. Already smaller than his 510K start: sysinfo has had its default features (rayon) off since
  Book 13. First builds took 11-15 s each on 12 cores.)
- (note, `panic.out`: with `panic = "abort"` the panic message is STILL printed (the panic hook runs before the
  abort); what is gone is the unwinding: the `Drop` that prints "laser off" never runs, and the exit code is
  0xC0000409 instead of 101. Only the nightly std rebuilt with panic-immediate-abort removes the message.)
- (note, `diet_tree.out`: there is no rand_chacha today. uuid 1.26 pulls rand 0.10, which pulls chacha20: the same
  culprit under a new name. rayon is not in the tree at all. `collector_noid` (the same collector without the uuid
  crate) weighs 9-12K less at every step (233,472 at the end): today's rand is smaller than his "another 50K".)
- (note, `diet_nightly.out`, after the student's "Do the repair and the download" 2026-12-09: nightly installed
  minimal + rust-src = rustc 1.102.0-nightly (3839a756d 2026-12-08); cargo-bloat 0.12.1. The video's
  `-Z build-std-features=panic_immediate_abort` is now a compile_error in core: "panic_immediate_abort is now a real
  panic strategy!" (new spelling `-Zunstable-options -Cpanic=immediate-abort`, or `panic = "immediate-abort"` with
  `cargo-features = ["panic-immediate-abort"]`). With std rebuilt at opt-level s or z every try fails to link:
  unresolved external symbol `core::os::windows::__fastfail` (also with lto off, also with plain panic = abort; a
  scratch hello world links at opt-level 3 and fails at z). Adding `[profile.release.package.core] opt-level = 3`
  makes it link, although cargo warns the spec "did not match any packages": collector 129,536 bytes (stable full
  profile 242,688, video 175,104). The panicker built the same way prints only "laser on", exit 0xC0000409.)
- (note, `diet_bloat.out`: `cargo bloat --release -p collector --crates`: std 61.5% of .text (99.6 KiB), collector
  10.0%, sysinfo 5.7%, crc32fast 2.8%, chacha20 0.8%; file 237.5 KiB (bloat keeps the symbols). Biggest functions:
  collector::main 10.3 KiB, collect_data 5.9 KiB, then float formatting and the backtrace printer.)

## 3.1.4 1.3 Optimizing File Reading (6:56)
- One of Rust's claims to fame: ripgrep, by BurntSushi: like grep, but blazingly fast; Microsoft (VS Code's search),
  some Linux distributions and others ship it instead of grep. How do you read files that fast in Rust?
- A naive reader: `read_to_string` the whole file (do not do this on a server: a few thousand copies of War and Peace
  and the memory is gone), split into lines, count: debug 17 ms; War and Peace has about 66,000 lines.
- Fairer: the buffered reader from Ultimate Rust Foundations reads a chunk at a time: a little slower but scales on a
  server, the whole file never has to sit in RAM: debug 51 ms, release 9 ms. Good, not blazing.
- "Let's go a little crazy": mmap. `cargo add memmap2` (memmap2 is memmap with bug fixes; why a new crate and not a
  new version, he does not know). Open the file, then `unsafe`, because it talks almost directly to an OS call (mmap
  on Unix, a longer name on Windows): the file handle is mapped onto an area of virtual memory and can be treated as
  one big blob of bytes; the kernel's virtual memory manager pages it in and out. A buffered reader on top and a line
  count. With the whole file as an array of bytes, the bytes-to-types tricks from Foundations apply: zero copy,
  slices mapped onto structs. War and Peace: 11 ms, about the same: the file is small and opening it is the slowest
  part.
- Servers often deal with gigabytes. His benchmark, a 1 GB file of 10 million random lines, release: read_to_string
  2,311 ms (two seconds, somebody notices; the whole gig loaded at once), buffered reader 853 ms, mmap 701 ms, and that
  while inefficiently splitting into lines. A needle-in-a-haystack search over the mapped bytes, split into threads
  and iterated in parallel, came close to 300 ms in his tests (no exact number: it varies widely). mmap opens the door
  to every optimization of the Ultimate Rust series.
- (note, real runs `read.out`, `read_mem.out`: no War and Peace download; `make_text` writes made-up words: 66,000
  lines, 2.9 MB, and 10 million lines, 1.04 GB, both in 3 s. Small file: everything 1-11 ms, debug or release. Big
  file, release, three runs: read_to_string 540-583 ms, BufReader 935-969, mmap + BufReader 944-973, mmap counting
  bytes on one core 567-577, mmap + rayon on 12 cores 115-133. His order does not hold here: the file was just
  written, so it sits in Windows' file cache, and this PC has the RAM. What decides the time is making a String for
  every line (BufReader.lines() does, str.lines() only borrows). What decides the server question is memory: peak
  private memory 1,043 MB for read_to_string, 0.8 MB for BufReader, 2.7-3.5 MB for the mmap ways.)

## 3.1.5 1.4 Adapting Files In Flight (14:09)
- Foundations opened files as streams in async: marginally slower (it yields, a good citizen) but self-pacing: each
  step awaits the slowest part of the chain, ideally the network, so the disk idles while data is read, changed and
  sent. Foundations sent such a stream straight to the customer through Axum.
- When the file is not exactly what the customer gets, change it in flight: Tokio's stream adapters take a stream in
  and give a stream out. Some memory juggling; tokio-util has examples; he gives a template and a working example. It
  can be very fast and combines with all the other optimizations.
- Cargo.toml: tokio, axum, tokio-stream (ready-made adapters: a file into a stream, an iterator into a stream),
  tokio-util (a few extra IO utilities).
- main as always: a Router, the root bound to `handler`, listen, serve.
- `handler` returns `impl IntoResponse`, to build exactly the response wanted. The chain: open the file (404 if it is
  not there), Tokio's own `BufReader` on the async file (reading an async reader a character at a time is very slow,
  "ask the C world about getchar"; the buffered reader reads chunks of a few KB), tokio-stream's `LinesStream`
  (written with its full path; its source is a good model for parsing your own formats; one line per await; the
  reader under it could be a file, the network or hardware), then `ToUpper`, then Axum's `StreamBody`: bytes in, bytes
  out, paced to the network: "a just-in-time chain of translations". Headers: a TOML file, as an attachment. The input
  is the project's own Cargo.toml ("we've read War and Peace enough times").
- `ToUpper` is the messy part: pinning (this pointer must stay in place). Almost every project uses the crate
  pin-project-lite: wrap the struct in `pin_project!`, mark the inner stream `#[pin]` (hard-coded here as a LinesStream
  of a BufReader of a File; could be generic over anything AsyncRead), a constructor `new`, then `impl Stream`: like
  an iterator it names the type handed out per poll; `poll_next(self: Pin<&mut Self>, cx: &mut Context)` returns a
  `Poll` (here is data / not ready, ask later / finished). Boilerplate: rust-analyzer's "implement missing members"
  writes it. The magic is `self.project()`, generated by the macro: then `stream.poll_next(cx)` and map the line to
  upper case plus a line feed. A template for any adapter: change the input and the output. He uses it in production.
- Run, open the browser: it downloads Cargo.toml (an attachment), opened in VS Code ("trust the author"): the file in
  capitals, streamed in real time. With War and Peace the slowest part would be the download.
- With Tokio framing the same pattern handles video: projects stream security-camera JPEGs and add a watermark on the
  way to the customer.
- The drawing: file -> buffered reader (bytes) -> line reader (strings) -> ToUpper (your code) -> web client. The
  client's link is usually the slow part (unless on localhost). Each time the client is ready for a chunk, a read
  happens, the chunk passes the chain and is sent; when the client's TCP ACK comes back, everything waits for the next
  chunk. Thousands of these cost the server almost nothing: self-paced. Need full speed: hand it to a worker thread.
- (note, real runs `adapter.out`: axum 0.8 has no StreamBody: `Body::from_stream(upper)`, as found in Book 9;
  tokio-stream 0.1.19 needs its `io-util` feature for LinesStream. GET answers 200, content-type text/toml,
  content-disposition attachment, transfer-encoding chunked, no content-length (the size is not known in advance): the
  file in capitals, 241 bytes in, 241 out. Started in an empty folder: HTTP 404 "File not found: The system cannot
  find the file specified. (os error 2)".)
- (note, corners: without pin-project-lite, `self.stream.poll_next(cx)` on a pinned self is E0599 "no method named
  poll_next found for struct LinesStream" with the advice "consider pinning the expression"; typing that advice in
  gives E0507 "cannot move out of dereference of Pin<&mut ToUpper>". The macro's `project()` is the way through.)

## 3.1.6 Review PDF (5 pages), 3.1.7 Quiz
- One page per lesson: key concepts and takeaways. Nothing beyond the five videos. Its numbering skips 1.2: the
  pages for the videos 1.2, 1.3, 1.4 say Lesson 1.3, 1.4, 1.5. It spells Tokio "Tokyo" and rand_chacha "round
  cha-cha-cha", as the transcript heard it.
- Page 1 (1.0): ACK = confirm receipt, retransmit if needed; TCP over UDP for two-way (NAT, firewalls), TCP a little
  heavier; a binary protocol. Page 2 (1.1): commands back are bonus content in an attached text document. Page 3
  (1.2): opt-level s/z, LTO, panic abort, cargo bloat (rand chacha, rayon), rebuilding std for size, a Pi Zero.
  Page 4 (1.3): BufReader vs read-all, mmap = file mapped into virtual memory, zero copy, ripgrep is fast because of
  mmap. Page 5 (1.4): stream adapters (uppercase in transit), pinning, pin-project-lite, the Stream trait names the
  item type per poll, async is slower but self-pacing.
- The quiz 3.1.7 was not opened: it is the student's.
