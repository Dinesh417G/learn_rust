# Retold videos: index (read this to continue)

**All story-book PDFs (latest only, course order): `books/`** (student 2026-12-07: "create a folder in learn_rust ... put all the pdf there, the updated ones only"). Each book.py renders straight into it.

**Printed book 0 (2026-12-07):** `books/1_crash_course_modules_2-4.pdf`, Modules 2, 3, 4 (concept videos only, no exercises), vehicles + PLC panel notes, 47 pages (build: `python tools/book_run.py notes/book/m234/code`, then `python notes/book/m234/book.py`).
**Foundations day one (2026-12-07):** `books/3_foundations_1_gate_register.pdf`, Foundations Module 1 (2.1.1-2.1.15) as the gate-register story, 57 pages; side story `books/4_foundations_1_review.pdf` (2.1.16 review + 2.1.17 quiz); every detail for discussion in `notes/book/f1/notes.md` (build: `python tools/book_run.py notes/book/f1/code`, `python notes/book/f1/code/ws_run.py`, `python notes/book/f1/book.py`).
**Foundations 2.0-2.15 (2026-12-07):** `books/5_foundations_2_day_shift.pdf`, the first sixteen threads lessons (threads, join, closures, chunks, builder, scoped threads, atomics, Mutex, RwLock, deadlocks and poisoning, DashMap, parking, channels, sending functions) as The Day Shift, 46 pages, the prequel of The Night Shift; notes `notes/book/f2a/notes.md` (build: `python notes/book/f2a/code/run.py`, `python notes/book/f2a/code/ws_run.py`, `python notes/book/f2a/book.py`).
**Foundations 2.16-2.20 (2026-12-07):** `books/6_foundations_2_night_shift.pdf`, the last five threads lessons (work queue, affinity, priority, Rayon, Rayon pools) as the night-shift story, 21 pages; notes `notes/book/f2/notes.md` (build: `python notes/book/f2/code/ws_run.py`, `python notes/book/f2/book.py`).
**Printed book (2026-12-07):** `books/2_crash_course_module_5.pdf`, the whole module as one story with vehicle pictures (build: `python tools/book_run.py notes/book/m5/code`, then `python notes/book/m5/book.py`).

Student's rule (2026-12-07, skill §15): the Ardan narrator feels alien, so the teacher records
each video, retells it in the vehicle world as one picture of tiles, and teaches one tile per
message. Raw transcripts are PC-only in `ardan/capture/` (index: `ardan/capture/INDEX.md`),
never in git (paid material, public repo). Everything below is in git.

| Video | Lesson file | Picture | Code (`exercises/vehicle_rules`) | Board | Where the student is |
|---|---|---|---|---|---|
| 1.5.1 Structs | `1.5.1_structs.md` | `notes/img/structs_video_map.png` | `bin/video_1_5_1.rs` | ticked in Oct (minidb) | captured + retold 12-07 (first from the Review PDF, redone from the video) |
| 1.5.2 Exercise H | `1.5.1_structs.md` | `notes/img/exercise_h_video_map.png` | `bin/video_1_5_2.rs` | ticked in Oct (minidb) | captured + retold 12-07; challenges open |
| Module 5 overview | - | `notes/img/module5_review_map.png` | - | 1.5.9 Review PDF: tick on the student's "done" | one tile per chapter |
| 1.5.3 Traits | `1.5.3_traits.md` | `notes/img/traits_video_map.png` | `bin/video_1_5_3.rs`, `bin/bay.rs`, `bin/horn.rs`, `src/main.rs` | ticked 12-07 (+6) | understood (own words below); tiles 3-6, 8 shown, not yet used in code |
| 1.5.4 Exercise I | `1.5.4_exercise_i.md` | `notes/img/exercise_i_video_map.png` | `bin/video_1_5_4.rs` | not ticked | picture sent 11:25, redone 12:45 from the full clean capture; open: fortune Gap |
| 1.5.5 Collections | `1.5.5_collections.md` | `notes/img/collections_video_map.png` | `bin/video_1_5_5.rs` | not ticked | ready, not sent |
| 1.5.6 Exercise J | `1.5.6_exercise_j.md` | `notes/img/exercise_j_video_map.png` | `bin/video_1_5_6.rs` | not ticked | explained 12-07 (no questions: student's rule) |
| 1.5.7 Enums | `1.5.7_enums.md` | `notes/img/enums_video_map.png` | `bin/video_1_5_7.rs` | not ticked | explained 12-07 (no questions) |
| 1.5.8 Exercise K | `1.5.8_exercise_k.md` | `notes/img/exercise_k_video_map.png` | `bin/video_1_5_8.rs` | not ticked | explained 12-07 (no questions) |
| 1.5.9 Review (PDF), 1.5.10 Quiz, 1.6.x | - | - | - | - | open, mark complete, 1 run each |

## What the student understood about traits (their words, 2026-12-07)
- Start of the day: "traits are rules like every vechile should have a horn,break or every
  vechile has a switch its struct and traits are default wiring". Sorted: trait = rule book,
  struct = the vehicle and its parts, impl = the wiring, default wiring = a trait method with a body.
- From the video's slides they asked "why trait he is says we can easily do this insted" and
  "once we have a trait invloved we can start using generic function what that means?".
  Landed with pictures, not words ("cant understand the words", "image please"): the 4-20 mA
  card (one AI card reads every brand that keeps the rule) and with / without
  (`notes/img/trait_with_without.png`: without = one bay per vehicle, with = one bay).
- Then: "okay perfect now i understood".
- Not yet: typed any trait code themselves. Closings left open: Bus `"PAAP"`, bool `"CLICK"`,
  fortune `item.color()`.

## Pictures (all in `notes/img/`, html sources beside them; tiles from `specs/` via `tools/lesson_map.py`)
`traits_diagram.png` (rule book -> vehicles -> test bay, plus the 4-20 mA card) ·
`trait_with_without.png` · `traits_video_map.png` · `exercise_i_video_map.png` · `collections_video_map.png`

## Next
Student's rule 12-07 11:40: "Do[n't] ask me questions right now ... i will tell when I can take the question": explain only, no closing questions, until they say so. Open questions wait in the list above.
1. Fortune Gap (1.5.4) -> on "done" tick 1.5.4, send the 1.5.5 picture.
2. Collections -> P04 axes (`Vec<Axis>`) and P05 pins (`HashMap`) on the machine.
3. Capture 1.5.6, 1.5.7, 1.5.8 when nothing else plays on the PC; re-record 1.5.4's middle.
4. Machine: P02 laser twist still parked (beam stays at 200 W after `refused 500`, line 18 gap).
