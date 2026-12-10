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
  and `#[unsafe(no_mangle)]`; say_hello called from Python ctypes (Go not installed). NOT RUN: PyO3 (not cached,
  maturin absent) and Go (not installed): ask before downloading. No ticks.
