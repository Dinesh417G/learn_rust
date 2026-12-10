# Plan: Part 7 webinars (items 7.1.1-7.5.1) as story books 28-32

Student 2026-12-10 18:02: "Run bye rituals start the next book". Rule: show this plan, start Book 28 at that go.

Part 7 = 5 webinars, 5 h 51 min, each its own Ardan course with one video (no text pages, no PDFs, no quizzes).
Teacher in all five: Herbert Wolverson. One book per webinar, in course order. Every example is rebuilt and run on
today's crates; each change shows as a "Today's road" box.

| Book | Item | Length | Course code | Story picture (working title) |
|---|---|---|---|---|
| 28 | 7.1.1 Introducing Rust into your Company Ecosystem | 56 min | `ardan/ArdanLabs_RustInYourEnterprise` (web services, TCP, JSON timing, C from Rust, Python lib, Go calling Rust) | a new machine joins an old line: adapters on every connector |
| 29 | 7.2.1 Fearless Concurrency with Rust | 97 min | none in `ardan/`: rebuilt from the video | the crew on one job: who may touch which tool |
| 30 | 7.3.1 1 Hour Dive into Asynchronous Rust | 74 min | `ardan/Ardan-1HourAsync` (tokio spawn, join, select, channels, streams, tracing) | one dispatcher, many waiting jobs |
| 31 | 7.4.1 Rust Foundations Highlights Webinar | 63 min | none in `ardan/`: rebuilt from the video | the year's highlights in one drive |
| 32 | 7.5.1 Debugging & Optimizing Rust | 61 min | `ardan/ArdanRustDebugOptimize` | the diagnostics bay: the scope, the stopwatch, the tune-up |

## Rules (same as Books 23-27)
- Capture each video at 1.75x, audio only, into `ardan/capture/<id>` (gitignored); transcript; RMS check; long
  takes are waited out in chunks inside one turn (nothing else may play).
- notes.md with every point + "(note, today: ...)" for today's differences; real runs in `notes/book/<b>/code`
  (ws_run.py); every box is real output.
- Story: Arun and the Old Mechanic; vehicle pictures; "On the PLC panel" per chapter.
- Epilogue: what goes into rcnc.
- Downloads only on the student's word (a crate or tool not in the cache is listed and asked for first).
- Disk: D: 32 GB free on 2026-12-10. `cargo clean` each ws after the book is sent.
- No ticks: capture playback is not the student's watch.

## Done
- Book 28 DONE 2026-12-10: `books/28_webinar_rust_in_company_new_machine.pdf` (21 p, The New Machine on the Old Line:
  new machine = Rust in an existing fleet, itch = the one part to fix first, forklift = rewriting all at once, web
  counter = axum, waybill = serde JSON, records room = SQLx, stopwatch = timing, direct pipe = TCP + bincode, notice
  board = message queues, adapter plate = PyO3, standard coupling = the C ABI, old relay cabinet = legacy C). Notes
  `notes/book/w1/notes.md`, real runs `notes/book/w1/code` (ws_run.py parts road, hello, db, timed, json, tcp, crust,
  ffi, warn; call_from_python.py). Finds: axum::Server gone (E0433), today's server 12 lines vs 16; course JSON file 24
  lines ("10 more" = 8); query_as! with a relative sqlite path fails (code 14) when cargo builds from the workspace,
  hence Herbert's absolute path; connect does not create the file; `10_1000` = 101,000 requests; release 71 µs with
  SQLite, 38 µs without, debug 363 µs, JSON 104 ns release / 2,660 debug; localhost adds 0.3 s hidden in the thrown-away
  first request; TCP 26-27 µs, the server panics (UnexpectedEof) on every client disconnect; `irrefutable if let`
  warning; crust overflow test fails in debug, passes in release (both wrap alike); edition 2024 wants `unsafe extern`
  and `#[unsafe(no_mangle)]`; say_hello called from Python ctypes. No ticks.
  REBUILT 2026-12-10 ~21:00 (22 p) after the student's word: PyO3 0.18.3 + 0.30.1 crates, maturin 1.16 (venv
  C:\Users\work\tools\pyo3-venv), Go 1.27.5 (zip, C:\Users\work\tools\go). Parts py + go in ws_run.py. Finds: course
  PyO3 0.18 code works on Python 3.13; on 0.30 E0599 add_wrapped / E0277 Bound; Rust 64x on a heavy loop but 1M tiny
  calls slower than Python (40 vs 25 ms); cgo needs gcc (absent), Go calls the DLL via syscall.NewLazyDLL; Go's
  Windows clock reads 0s; ~0.7 µs per crossing.
- Book 29 DONE 2026-12-10: `books/29_webinar_fearless_concurrency_crew.pdf` (30 p, The Crew on One Job: thread = a
  mechanic, scope = the shift, Rayon = the agency crew, Mutex = the tool cabinet with one key, RwLock = the notice
  board, interior mutability = the parts counter with a clerk, Arc = the shared manual with a sign-out count,
  lock-free = bins with a latch each, channel = the job-slip hatch). No course repo: code typed from 22 slide frames.
  Notes `notes/book/w2/notes.md`, real runs `notes/book/w2/code` (ws_run.py parts road, hello, count, own, locks, arc,
  free, chan, heavy; 31 bins in package `crew`, 9 corners via rustc, the C++ slide via MSVC 14.44). Finds: C++ tore
  lines in 2 of 20 runs, Rust 0 of 20; unsafe race debug 147,657-217,376 of 1,000,000, release always 1,000,000 (race
  hidden); "Hello World" first 200 of 200; E0373 + E0499 for the mut counter, `move` advice gives E0382 and the type
  now prints `Atomic<u32>`; static counter 8M then 16M; return 0.4 ms vs one shared atomic 50 ms vs Rayon 0.2 ms
  (release); par_sort of 1M u64 3.7x FASTER today (Herbert: slower), no gain at 10k; Mutex / RwLock read / write /
  parking_lot all ~7.4 ns uncontested (no read penalty); poisoned value still readable via into_inner (43); panic
  message now shows the thread id; slide's `let d = MyDrop; d(1)` builds (tuple-struct constructor);
  `Arc::new(data: ...)` from the slide is RustRover's hint, does not build; MultiPart 601 -> 200 ms; Arc clone 7.4 ns vs
  100 MB Vec clone 9.8 ms; select! read the E-STOP after 0-2 of 1000 busy messages; 10,000 threads in 108 ms; a
  thread-less program shows 4 threads in Windows; println! 1.2 s vs one lock 0.78 s. NOT RUN: Go (not installed),
  oneshot crate (not cached; std channel used), crossbeam-skiplist (not cached). No ticks.
- Book 30 DONE 2026-12-10: `books/30_webinar_async_dispatcher_desk.pdf` (22 p, The Dispatcher's Desk: runtime = the
  dispatcher, future = a job card, await = the waiting tray, join!/select! = three phones at once, blocking = the long
  phone call, spawn_blocking = send it to the workshop, mpsc = the pneumatic tube, stream = the conveyor, tracing = the
  logbook and the stopwatch, pinning = bolted to the bench). Course repo `ardan/Ardan-1HourAsync` copied to
  `notes/book/w3/code/ws` (19 programs unchanged + 8 under `today/`), slides 41/42/44 typed from the repo's slide PDF.
  Real runs: ws_run.py parts road, start, join, blocking, chan, stream, trace, today (corners via rustc 1.96). Finds:
  course builds clean on tokio 1.54.1; rand 0.10 breaks tokio_select (E0425 thread_rng); `double()` returns n*4
  (Herbert: "two times"); block_on runs its future on the thread `main`, spawned tasks on the pool; 12 workers by
  default; current_thread JoinSet results in order; thread::sleep version 5.05 s vs tokio sleep 2.05 s, and with a
  tokio::spawn per task the thread::sleep version is parallel too (2.05 s): the serial run is join_all polling all in
  one task; primes inline on current_thread: ticker never runs; War and Peace 3 x 66,055 lines in 0.3 s, readers swap
  ~1,230 times in blocks of ~150 lines (one file chunk), not per line; a span enters once per poll (3 enters, busy
  183 us, idle 1.00 s); slide 41 without pin! = E0277 "cannot be unpinned" with a pin! note; E0733 now says Box::pin
  (no crate), fib(20) = 10946 with Box::pin; async fn in traits builds (stable 1.75), dyn of it = E0038; gen blocks
  still E0658 on stable. Axum on the agenda but never shown. NOT RUN: tokio-console (console-subscriber not cached).
  No ticks.
