# Ultimate Rust Foundations: Next Steps (Part 3): book plan (2026-12-09)

Student: "Continue to Book 15", then "Give me a plan for this first". Same pipeline as Books 7-14. The course
continues the Module 5 project (Books 13-14): collector, server, protocol, web pages.

| Item | What | Length | Plan |
|---|---|---|---|
| 3.0.1 | Intro text (course outline) | Text | Marked complete in Ardan at the student's yes (it gates the videos). No tick. |
| 3.1.1 | 1.0 Bi-Directional Communication | 12:16 | capture |
| 3.1.2 | 1.1 Sending Commands & Prevent Unbounded Growth | 0:43 | capture |
| 3.1.3 | 1.2 Giving the Collector a Diet | 16:39 | capture |
| 3.1.4 | 1.3 Optimizing File Reading | 6:56 | capture |
| 3.1.5 | 1.4 Adapting Files In Flight | 14:09 | capture |
| 3.1.6 | Review PDF | PDF | read, side page |
| 3.1.7 | Quiz | Quiz | not opened (the student's) |

Steps:
1. Capture 3.1.1-3.1.5 at 1.75x, audio only (`tools/lesson_capture.py`), about 30 min; raw in gitignored
   `ardan/capture/3.1.x`. Read the Review PDF.
2. Commit a checkpoint (the weekly Claude limit is at 97 %, resets 2026-12-11 21:30 IST).
3. `notes/book/n1/notes.md`: every point of each video, "(note: ...)" for what today's Rust does differently.
4. `notes/book/n1/code/ws`: Book 14's workspace copied and changed lesson by lesson; every output a real run
   (`code/ws_run.py`). A crate not in the local cache is downloaded only on the student's word.
5. Book 15: one chapter per lesson (1.1 folds into 1.0), Review side page, road-today table, rcnc S7 mapping,
   word garage. Rendered to `books/15_foundations_next_steps_<name>.pdf`, checked, sent.
6. Bookkeeping (INDEX.md, this plan, memory, PROGRESS Hook + log), commit, push. No ticks.

DONE 2026-12-09 (evening, on the student's "okay finish it ... finish the book 15"): captures 3.1.2-3.1.5 (+ a patch
for 3.1.1), Review PDF read, notes `n1/notes.md`, real runs `n1/code` (ws_run.py: proto, ack, queue, diet, read,
adapter), book `books/15_foundations_next_steps_return_road.pdf` (22 pages, The Return Road). Not run: the nightly
build-std step and cargo bloat (neither installed; downloads wait for the student's word). No ticks.
