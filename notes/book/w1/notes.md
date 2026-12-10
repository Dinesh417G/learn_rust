# Book 28 notes: webinar 7.1.1 Introducing Rust into your Company Ecosystem (56:10)

Source: capture `ardan/capture/7.1.1` (1.75x, one clean take, transcript 32:06 = 56:10 / 1.75; no foreign voice),
the slide deck `ardan/ArdanLabs_RustInYourEnterprise/SlideDeck.pdf` (34 slides) and the course code in the same repo
(May 2023: axum 0.6.18, sqlx 0.6.3, reqwest 0.11, pyo3 0.18.3, bincode 1.3.3, edition 2021). Teacher: Herbert
Wolverson, live webinar with chat questions. Real runs: `code/ws_run.py` -> `code/*.out`.

## 0:06 Intro
- Topic: where to put Rust in a company that already has many systems; how to make it work with what is there; how
  to do it without breaking everything if it turns out a bad idea.
- Herbert: trainer/consultant at Ardan Labs; author of Hands-on Rust (learn Rust by writing games) and Rust Brain
  Teasers; earlier the Rust roguelike tutorial; works on LibreQoS (traffic shaping at ISP scale) and bracket-lib (a
  teaching library).
- All code in the GitHub repo (pasted in chat): "starter kit" setups: web servers, calling Rust from Python and Go.
  "Based on battle tested code I'm using in production."
- Agenda (slide 4): benefits; where Rust fits; how to try it; Rust in a service-oriented architecture; in a
  message-oriented architecture; inside existing services (FFI); transforming legacy code; Q&A.

## 2:24 Benefits (slides 5-6)
- Safety first: memory safety built in, no buffer overflows, no use-after-free, by default. C++ has safety features
  you opt into; Rust has them by default and you can opt out where performance needs it.
- From Go/Java you already have much of the safety, but less protection against data races: Rust scans the code for
  unsynchronised sharing, "unbelievably thorough" (caught data crossing a thread boundary and coming back).
- Speed: native code via LLVM, extreme optimisation. No deep optimisation in today's examples, still fast.
  TechEmpower: 5 of the top 10 web servers in Rust; he uses Axum and Rocket.
- Latency: no garbage collector, allocates only when told; reference counting built in when wanted. Predictable:
  JVM gives great latency 90 % of the time and spikes in the last few percent. Rust "recently named a safe language"
  (NSA), fit for safety-critical latency (a car's braking system). A friend ported Linux kernel modules from C to
  Rust and saw speed up; LibreQoS ported kernel-talking code to Rust: 25 Gbit/s of shaping in software.
- Control: opt into memory allocation, threads, stack size, buffers; sensible defaults otherwise.
- Loved (Stack Overflow's most loved language); he came from C++. Expressive: much with little code, readable six
  months later. Large ecosystem: a blessing and a curse (which crates are good?). Overall: productive.

## 5:52 Where Rust fits (slide 7)
- Shines with raw performance needs; a handful of transactions: any language will do.
- Plays nicely with every system he tried.
- CPU-bound: great fit. I/O-bound (waiting on others): small gain; a program 99 % waiting on a database is not sped
  up by Rust.
- Fearless concurrency (no data races): threads or green threads. Predictable latency (brakes; financial
  transactions). Security emphasis for customer-facing apps.

## 7:00 How to start (slides 8-9)
- Find an itch: a spot that annoys you (slow, crashes, disliked) that Rust suits; scratch it; test it (Rust is good
  for testing); side-by-side in production; talk about productivity gains. Low-risk, small scale.
- Avoid forklifting: replacing the whole system at once, companies usually regret it. Replace parts one at a time;
  once sure, bigger chunks. A manager accepts a small risk more easily than a rewrite of X years of work.

## 8:00 Service-oriented architecture (slides 10-18)
- SoA is not necessarily microservices: services of any size talking over a network, monolith-ish down to nano.
- Hello World web server, 16 lines (slide 11): Cargo.toml + main.rs. Tokio: green threading, several system threads,
  async tasks cooperatively multitasking; a task waiting on a database pauses, the thread serves others. Axum:
  "usually fast", ranked 8th at TechEmpower then, backed by the Tokio project, fast updates, recommended for
  everything: serialization, dependency injection, WebSockets, streaming video. `#[tokio::main]` rewrites main with
  defaults; Router with route "/" -> handler `say_hello_text` returning "Hello, world!"; listens on 127.0.0.1:3000.
  (note, today: `axum::Server` is gone in axum 0.8: E0433 `could not find Server in axum`; today's version uses
  `tokio::net::TcpListener::bind` + `axum::serve` and is 12 lines, `road_course_hello.out`, `road_lines.out`.
  `hello_world_run.out`: 200, text/plain, 13 bytes, Hello, world!)
- JSON in "10 more lines" (slide 12): serde with feature derive, de facto standard, talks to nearly every format;
  `#[derive(Serialize)]` struct HelloJson { message }; handler returns `Json<HelloJson>`; Deserialize for incoming
  JSON with minimal copies; nested types fine as long as each is serializable. Performance suffered for him around
  3 GB of JSON ("maybe JSON isn't what you need").
  (note, today: course file 24 lines, i.e. 8 more; today's 20. `hello_json_run.out`: application/json, 27 bytes.)
- Database (slides 13-14): SQLx, de facto standard: SQLite, Postgres, MS SQL, more; not an ORM; built-in migrations
  (`cargo install sqlx-cli`, `sqlx migrate add initial`, write the SQL: table messages (id, message), three rows
  Hello World/Galaxy/Universe; `sqlx migrate run` applies only new ones). `.env` holds DATABASE_URL (do not commit
  secrets; his slide shows an absolute Windows path `sqlite:C:/Users/Herbert/...hello_db.db`). Program: connect to
  `sqlite:hello_db.db` (a pool of about five connections by default; many tuning options); `sqlx::migrate!` runs
  migrations at startup; `.layer(Extension(pool))` = dependency injection ("provided by hyper", clone it anywhere);
  handler takes `Extension(pool)`; `query_as!` checks the SQL and the types against the database at compile time
  (a wrong column type = compile error); for dangerous state-changing queries use the non-macro form once the syntax
  is known; rows map onto the struct ("not an ORM but it can remap"); unwrap = crash on error, for the demo. 35 lines.
  (note, today: `db_no_url.out`: no DATABASE_URL -> `set DATABASE_URL to use query macros online, or run cargo sqlx
  prepare`; `db_no_file.out`: URL set but no file -> `(code: 14) unable to open database file`; `db_relative.out`:
  `sqlx database create` + `sqlx migrate run` in hello_db/ and still code 14 when cargo builds from the workspace
  folder: the macro opens the relative path from where the compiler runs, which is why the slide uses an absolute
  path; `db_run.out`: absolute URL -> builds, JSON list of 3 rows; `db_elsewhere.out`: the exe started in a folder
  with no hello_db.db panics code 14 at line 6: `connect` does not create the file.)
- How fast (slide 15): his laptop, no optimisation: without SQLite 53 µs, with SQLite 99 µs (says "like 90"),
  serialising the JSON alone 132 ns ("mind-bogglingly fast"). Timed client = also how to call other services:
  reqwest (de facto standard, pure Rust), create a client once and reuse it, `.get().send().await.json().await`.
  "I cheated": the first result is removed, the first request is much slower (setup).
  (note, today: `NUM_REQUESTS = 10_1000` is 101,000, not the 10,000 he says; the average divides by 101,000 after
  removing one. The client parses a list, so it only works against hello_db; plain = a copy for hello_world.
  `timed_release.out`: release, 127.0.0.1-only server: hello_db 71 µs (localhost) and 71 µs (127.0.0.1) but the
  whole run 7.6 s vs 7.3 s: the ::1 miss of `localhost` is inside the thrown-away first request; hello_world 38 µs.
  `timed_debug.out`: debug server and client 363 µs. `json_timing.out`: 2,660 ns debug, 104 ns release.)
- HTTP is not always the most efficient between services: set up TCP, send a header, receive, close; for small
  queries setup costs as much as the data. If you control both ends, consider raw sockets.
- TCP server (slide 16): serde + bincode (Mozilla's binary encoding; "convenient and easy to teach", fast; protobuf
  also common; one of his projects uses the old C binary object interface). Protocol: a serialized enum Command
  (SayHello) -> Hello { message }. Listen on 127.0.0.1:3000, `loop`, accept, `spawn` a task per connection; read_u64
  size (network order), read_exact the buffer, deserialize, if SayHello build Hello, serialize, write the size
  first ("so the other end knows how much to read, no read-to-end hoping the socket dies"), write all. Hundreds of
  clients; Tokio may or may not put tasks on separate threads. "48 lines" (later 49).
- Chat question: graceful way to read environment variables? "The env crate" (dotenv-style): read as a map, check by
  name, default if missing; platform-specific ways are a bit faster but env reading was never his bottleneck. A
  listener (Brian) posted reading the maximum number of connections from an environment variable.
- TCP client (slide 17): structures duplicated (in real code: a shared library so client and server compile from the
  same base); connect, write size, write bytes, read size, read_exact, deserialize. 44 lines client, 49 server.
  Patterns in production: copy and replace the middle. His timing: Linux Hyper-V VM to VM, 29 µs ("in some cases
  printing Hello World takes that long").
  (note, today: course files 48 and 44 lines. Client sends 100,000, slide says 10,000. `tcp_run.out`: release 26 and
  27 µs, 2.7 s for 100,000; the server panics `Unable to read size: Kind(UnexpectedEof)` in a worker task every time a
  client leaves (read_u64 + expect), and keeps serving. `warnings.out`: `irrefutable if let pattern` (Command has one
  variant), unused `message`, field never read, `double_it` never used.)
- Summary slide 18: 16 lines web server, +10 JSON, +9 SQL with migrations, compile-time SQL checks and DI pools,
  49 lines TCP RPC; no manual memory/resource management, no optimisation; 130 ns JSON, 53 µs HTTP round trip,
  29 µs TCP. "Unless you're at Amazon scale you probably don't need more"; safety came free.

## 23:00 Message-oriented architecture (slides 19-20)
- Kafka, ZeroMQ, RabbitMQ and more via crates; same shape as a network service: wait asynchronously for a message,
  spawn a worker. ZeroMQ reply example in ~13 lines (slide) / "30" (spoken) with the async zmq crate: wait, print,
  respond. ZeroMQ is fast; on Unix it uses local sockets: good for several programs on one box. RabbitMQ examples
  are bigger; well supported.
  (note, today: the ZeroMQ example is only on the slide, not in the repo; not run.)

## 24:00 Inside existing services: Python (slide 22)
- Sysadmins have more Python scripts than they know. PyO3: write Rust, add wrappers, export to Python. Cargo.toml:
  crate-type cdylib. One function marked `#[pymodule]` names the library and adds the functions; each exported
  function gets `#[pyfunction]`, receives a `Python` token (to reach the runtime / call Python), returns PyResult
  (marshals to Python). Build, put the .so next to the script, `import mypylib`, `say_hello()`.
- Why: Python is slow at heavy number crunching. LibreQoS: ~20,000 tc traffic-shaping rules from Python took about
  2.5 s; batched and sent to Rust via PyO3 doing the netlink update: 0.02 s. Fix the pain point, keep the Python
  (like NumPy, which is C/C++).
  (note, today, run 2026-12-10 after the downloads at the student's word: `py_course.out`: the course crate
  unchanged (pyo3 0.18.3) builds against Python 3.13.5 and prints Hello, world!; the course's run.sh is Linux-only,
  on Windows the file is mypylib.dll renamed mypylib.pyd. `py_course_on_030.out`: the same lib.rs on pyo3 0.30.1:
  E0599 no `add_wrapped`, E0277 `&PyModule` from `&Bound<'_, PyModule>`. Today's form in py/py30/mypylib_now
  (`m: &Bound<'_, PyModule>`, `m.add_function(wrap_pyfunction!(f, m)?)`). `py_speed.out` (not in the course): sum of
  i*i % 7 below 10M: Python ~370 ms, Rust 5.8 ms (64x); add one to 1M numbers: Python 25 ms, 1M calls into Rust
  40 ms, one Rust call with the list 17 ms. `py_maturin.out`: maturin 1.16 builds a 99,718-byte wheel, pip installs
  it into a venv, import works.)

## 25:57 Inside existing services: Go (slides 23-26)
- A Go-side project (rustgo) exists but is not mature; the repo has a working Go + Rust example.
- Chat question: backend drops SQL connections? Use a connection pool shared through the program to cap the total,
  maybe some retry code, tune the pool size; maybe a bigger database; "how long is a piece of string".
- Rust side: crate-type staticlib (Go links it statically; dynamic works too, as for Python); depends on libc ("C is
  the lingua franca of FFI"); `#[no_mangle] pub unsafe extern "C" fn hello(name: *const libc::c_char)`; CStr from
  the pointer (unsafe: Rust cannot verify the pointer), to_str, println. no_mangle = use the platform naming so Go
  finds it; extern "C" = callable from outside. Builds a .a; header by hand (`void hello(char *name);`) or cbindgen.
- Go: cgo LDFLAGS in a comment, `import "C"`, print "Hello from GoLang!" timed, call `C.hello(C.CString("from
  Rust!"))` timed. His VM: Go print 23.838 µs, Rust call 27.563 µs: 3.7 µs to cross the boundary ("faster than a
  network boundary, slower than a native call").
- Pitfalls (slide 27): marshalling costs (Python objects, cgo stack switching); make sure the task needs Rust; avoid
  many small calls, make one big call that does a lot; at the boundary you are stuck with C-friendly types, losing
  some of both languages; make a nice interface; never as pretty as native.
  (note, today, run 2026-12-10 with Go 1.27.5 at the student's word: `go_cgo.out`: cgo on Windows needs gcc
  (MinGW), not on this PC: by default `build constraints exclude all Go files`, with CGO_ENABLED=1 `cgo: C compiler
  "gcc" not found`. `go_dll.out`: without cgo, `syscall.NewLazyDLL` loads say_hello.dll and calls `hello`: single
  timings read 0s (Go's clock on Windows is coarse), first call ~0.5 ms incl. loading the DLL; average of 10,000:
  Go print ~0.2-0.36 µs vs Rust call ~0.93-0.99 µs to NUL, 1.46 vs 2.19 µs to a file (~0.7 µs per crossing +
  Rust's locked print). `ffi_python.out`: the same `say_hello` crate built as staticlib +
  cdylib, called from Python with ctypes (call_from_python.py, not in the course): first round print 21.6 µs vs Rust
  call 42.8 µs, later rounds 3-5 µs each. say_hello.lib 12,065,256 bytes (std inside), say_hello.dll 125,440.
  `road_say_hello24.out`: edition 2024 refuses `#[no_mangle]`: `unsafe attribute used without unsafe`.)

## 29:34 Transforming legacy code (slides 28-32)
- Every company has a library nobody dares touch: old C; a client had a radio-propagation calculator in Fortran,
  30 years old, perfect results, everybody terrified of the file.
- Process: wrap the legacy library in Rust; unit tests that the original does what you expect; port one function at
  a time with tests proving the same results (or the results you want, when fixing); what you can't port stays
  wrapped, safely. Works for any language with C linkage; similar pattern for web services (tests, replace one RPC at
  a time).
- crust: build-dependency cc; build.rs compiles crust.c; `int double_it(int x) { return x * 2; }`;
  `extern "C" { fn double_it(x: i32) -> i32; }`; bindgen can generate the Rust side (and binding tests) from a C
  library, heavily used by Rust in the Linux kernel; test 2 -> 4; a `mod rust` with the Rust version (avoids name
  clashes); test that both agree; when done, stop importing C and promote the Rust functions.
- The C has a bug: doubling more than half of i32 wraps. Rust debug tests fail on overflow; choose wrapping,
  saturating or checked.
  (note, today: `crust_test.out`: 2 passed. `crust_big.out` adds 1,500,000,000: debug -> `attempt to multiply with
  overflow`, FAILED; release -> ok: both sides wrap to the same wrong number, so the comparison test passes.
  `road_crust24.out`: edition 2024 needs `unsafe extern "C"`.)

## 31:53 End
- All code at the repo; out of time; "I need my coffee".
