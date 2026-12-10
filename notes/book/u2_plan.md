# Ultimate Rust 2: Intermediate Concepts (Part 5): book plan (2026-12-09)

Student: "Ultimate Rust 2: Intermediate Concepts arrive a plan fro these whats the next book". Same pipeline as
Books 7-17. Part 5 = 56 items, 44 videos, about 304 min (capture at 1.75x: about 3 h of recording). Teacher: Nathan
Stocks (the crash course's teacher), course code in `ardan/ultimate_rust2` (exercise + example folders, never edited).
Five books, 18-22. Characters as before: Arun and the Old Mechanic.

| Book | Items | Videos | What | Picture |
|---|---|---|---|---|
| 18 | 5.0.1, 5.1.1-5.1.4, 5.2.1-5.2.9 | 11, ~67 min | intro, idiomatic code, documentation, publishing, iterators, closures | the house style, the manual, the national parts catalogue (crates.io), the conveyor; a closure = a tool that remembers its setting |
| 19 | 5.2.10-5.2.16 | 7, ~65 min | common traits, creating errors, handling errors, unit tests, integration tests | standard fittings on every part (Debug, Clone, Copy, Default, PartialEq, From); the fault report form; the test bench and the road test |
| 20 | 5.2.17-5.2.25 | 7, ~63 min | benchmarks, logging, multithreading, channels + Module 2 review | the stopwatch on the dyno, the logbook, mechanics passing parts through a hatch |
| 21 | 5.3.1-5.3.15 | 13, ~52 min | Rusty Engine: configuration, game state, sprites, colliders, keyboard, mouse, text, audio, timer, engine structs | the driving simulator |
| 22 | 5.4.1-5.4.4, 5.5.1-5.5.6, 5.6.1-5.6.2 | 6, ~58 min | Road Race, Car Shoot (4 parts), full final review | two games, reskinned for rcnc's twin (recoater sweep, laser spot) |

## Rules
- 5.0.1 is an intro text that likely gates the videos: mark it complete in Ardan only at the student's go. No ticks.
- Exercise videos (the walkthroughs) are captured like lessons ("don't miss out on a single information"). In the book
  the exercise is the chapter's "Your road" job; the video's walkthrough goes to an answer section at the back of the
  same book, so the job can be tried first. Code runs from a copy of `ardan/ultimate_rust2/exercise/<name>`.
- Overlap with Books 16-17 (idiomatic, docs, iterators, errors): Nathan's points all kept; where Herbert said the same,
  one line points back to the earlier book.
- Review PDFs read as side pages; quizzes and the final exam not opened (the student's).
- Downloads need the student's word first: `criterion` (benchmarks, Book 20) and `bevy` 0.18 for Rusty Engine
  (Books 21-22: several hundred crates, a big first build). Without them those chapters show the video's code and
  say "not run". Offline already: anyhow, thiserror, log, env_logger, crossbeam.
- Books 21-22 need a window: real runs as screenshots (grayscale) from this PC.

## Steps (each book)
1. Capture at 1.75x, audio only (`tools/lesson_capture.py`); raw in gitignored `ardan/capture/5.x.x`.
2. `notes.md`: every point, "(note: ...)" where today's Rust differs.
3. `code/ws`: every output a real run (`code/ws_run.py`).
4. Book rendered to `books/18_ultimate_rust_2_<name>.pdf` ... `books/22_...`, checked, sent.
5. Bookkeeping, commit, push. No ticks.

## Done
- Book 18 DONE 2026-12-09: `books/18_ultimate_rust_2_house_style.pdf` (45 pages, 6 chapters + Module 1 review side page +
  three walk-throughs at the back, The House Style). Notes `notes/book/u2a/notes.md`, real runs `notes/book/u2a/code`
  (ws_run.py). Finds: Clippy 0.1.96 lists 809 lints (482 on by default); clone-collect-len now hints to_vec()
  (iter_cloned_collect), count() is needless_collect in nursery; the pi error comes in the first Clippy run;
  disallowed_names; crates.io allows deletion within 72 h or for small single-owner crates; namespaces RFC 3243
  accepted, not shipped; the exercise's own `#[allow(unused_mut)]` trips empty_line_after_outer_attr. No ticks.
- Book 19 DONE 2026-12-09: `books/19_ultimate_rust_2_test_bench.pdf` (31 pages, 5 chapters + two walk-throughs at the
  back, The Test Bench: common traits = the standard fittings, error type = the fault report form, unit tests = the
  bench, integration tests = the road test). Notes `notes/book/u2b/notes.md`, real runs `notes/book/u2b/code`
  (ws_run.py). Finds: enums derive Default with `#[default]` (E0665 without); anyhow's backtrace works on stable with
  RUST_BACKTRACE=1 (video: nightly); `#[non_exhaustive]` E0004 seen from a downstream crate; `--no-fail-fast` runs the
  doc tests after a failure; a binary tested through `std::process::Command` + `CARGO_BIN_EXE_hello`. No ticks.
- Book 20 DONE 2026-12-09: `books/20_ultimate_rust_2_hatch.pdf` (37 pages, 4 chapters + three walk-throughs at the
  back + the Module 2 review side page, The Hatch: benchmark = the stopwatch on the dyno, log/env_logger = the
  logbook (plumbing and tap), threads = two cooks in one kitchen, channel = the hatch between the bays). Notes
  `notes/book/u2c/notes.md`, real runs `notes/book/u2c/code` (ws_run.py). Finds: criterion not run (not cached);
  nightly `#[bench]` gives multiply/loop/shift the same ~0.74 ns (optimiser folds them alike); `#![feature]` E0554 on
  stable; env_logger 0.11 timestamps in UTC; the course's puzzles lib still prints `HERE` on stdout; panic names the
  thread's OS id; two threads 0.11 s vs 0.23 s; bounded(2) back pressure and a bounded(1) circle deadlock shown;
  std mpsc Receiver has no clone (E0599); drop is a const fn with a Destruct bound. Review PDF slips listed. No ticks.
- Book 21 DONE 2026-12-10: `books/21_ultimate_rust_2_driving_simulator.pdf` (24 pages, 7 chapters + Module 3 review
  side page, The Driving Simulator: shed = set-up, logbook = GameState, film = frames, cut-outs = sprites, bumper =
  collider, pedals/pointer, dashboard/radio/egg timer). Notes `notes/book/u2d/notes.md`, real runs + screenshots
  `notes/book/u2d/code` (ws_run.py, robot gamebot.py; rusty_engine 7.0.0 / bevy 0.18.1 / rand 0.9 downloaded at the
  student's word, asset pack gitignored). Finds: run(()) E0277 (needs #[derive(Resource)]); Timer bool E0308;
  KeyCode::Up E0599; WindowDescriptor E0422; thread_rng E0425; 50 frames a second on this 50 Hz screen; a game started
  outside its folder prints FATAL; an .exe started by hand needs CARGO_MANIFEST_DIR for bevy's pictures. No ticks.
- Book 22 DONE 2026-12-10: `books/22_ultimate_rust_2_test_track_fairground.pdf` (25 pages, 5 chapters + Full Final
  Review side page + both finished programs at the back, The Test Track and the Fairground). Notes
  `notes/book/u2e/notes.md`, real runs `notes/book/u2e/code` (ws_run.py: road, road_long, shoot, corners, inspect;
  the games live in Book 21's ws). Finds: the video's iter() obstacle loop E0277 (&SpritePreset, help *preset); Game
  Over freezes the screen (0 pixels in 1.5 s) and stop_music gives silence; driving off leaves `Health: 5` on the
  card; hands-off car loses all 5 health in ~22 s; player.translation.x in the marble line = E0499; the blooper's cars
  never enter the window; blind robot hit 13 of 25 cars, pair order random; Car Shoot has no end state. D: was full
  (LNK1318): cleaned target/ of books 8, 9, 13, 14, 15 (12.6 GB, rebuildable). Quizzes and final exam not opened.
  No ticks. Ultimate Rust 2 complete in books 18-22.
