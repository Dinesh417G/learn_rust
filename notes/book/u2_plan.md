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
