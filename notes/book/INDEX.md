# Story books: the map (student's rule, 2026-12-10)

The student learns Rust from the story books and their sources only. When a doubt comes from a book, follow the row:
the PDF -> the story folder -> `notes.md` (every point of the video, plus "(note, today: ...)") -> `code/` (the real
programs and their `.out` files; `code/ws_run.py` reruns them) -> the recordings and transcripts in
`ardan/capture/<video id>/` (PC only, gitignored; which take went where: `ardan/capture/INDEX.md`).
Doubts asked and answered: `notes/book/DOUBTS.md`. How to answer one: CLAUDE.md "Story-book mode".

| Book | PDF (`books/`) | Story folder (`notes/book/`) | Videos (Ardan ids = `ardan/capture/` folders) | Plan |
|---|---|---|---|---|
| 1 | `1_crash_course_modules_2-4.pdf` | `m234/` | 1.2.x, 1.3.x, 1.4.x (Crash Course Modules 2-4) | - |
| 2 | `2_crash_course_module_5.pdf` | `m5/` (+ `notes/lessons/`, `notes/img/`) | 1.5.1-1.5.8 (Module 5) | - |
| 3 | `3_foundations_1_gate_register.pdf` | `f1/` (`book.py`, `notes.md`) | 2.1.1-2.1.15 (Foundations Module 1) | `f1/PLAN.md` |
| 4 | `4_foundations_1_review.pdf` | `f1/` (`review_book.py`, `review_notes.md`) | 2.1.16-2.1.17 (review, quiz) | `f1/PLAN.md` |
| 5 | `5_foundations_2_day_shift.pdf` | `f2a/` | 2.2.1-2.2.16 (Module 2 lessons 2.0-2.15) | - |
| 6 | `6_foundations_2_night_shift.pdf` | `f2/` | 2.2.17-2.2.21 (lessons 2.16-2.20) | - |
| 7 | `7_foundations_3_service_yard.pdf` | `f3a/` | 2.3.1-2.3.6 (async 3.0-3.5) | `f3_plan.md` |
| 8 | `8_foundations_3_real_work.pdf` | `f3b/` | 2.3.7-2.3.13 (3.6-3.12) | `f3_plan.md` |
| 9 | `9_foundations_3_front_office.pdf` | `f3c/` | 2.3.14-2.3.19 (3.13-3.16 + review) | `f3_plan.md` |
| 10 | `10_foundations_4_parking_lot.pdf` | `f4a/` | 2.4.1-2.4.6 (4.0-4.5) | `f4_plan.md` |
| 11 | `11_foundations_4_road_train.pdf` | `f4b/` | 2.4.7-2.4.10 (4.6-4.9) | `f4_plan.md` |
| 12 | `12_foundations_4_freight_dock.pdf` | `f4c/` | 2.4.11-2.4.16 (4.10-4.13 + review) | `f4_plan.md` |
| 13 | `13_foundations_5_courier_run.pdf` | `f5a/` | 2.5.1-2.5.5 (5.0-5.4) | `f5_plan.md` |
| 14 | `14_foundations_5_records_room.pdf` | `f5b/` | 2.5.6-2.5.11, 2.6.1-2.6.2 (5.5-5.8 + reviews) | `f5_plan.md` |
| 15 | `15_foundations_next_steps_return_road.pdf` | `n1/` | 3.0.1, 3.1.1-3.1.7 (Next Steps) | `n1_plan.md` |
| 16 | `16_best_practices_1_inspection_bay.pdf` | `b4a/` | 4.0.2, 4.1.1-4.1.10 (Tooling) | `b4_plan.md` |
| 17 | `17_best_practices_2_driving_lessons.pdf` | `b4b/` | 4.2.1-4.2.9, 4.3.1-4.3.6, 4.4.1, 4.5.1 | `b4_plan.md` |
| 18 | `18_ultimate_rust_2_house_style.pdf` | `u2a/` | 5.1.x, 5.2.1-5.2.9 (UR2 intro, Module 1, 2.1-2.9) | `u2_plan.md` |
| 19 | `19_ultimate_rust_2_test_bench.pdf` | `u2b/` | 5.2.10-5.2.16 (2.10-2.16) | `u2_plan.md` |
| 20 | `20_ultimate_rust_2_hatch.pdf` | `u2c/` | 5.2.17-5.2.23 (2.17-2.23 + review) | `u2_plan.md` |
| 21 | `21_ultimate_rust_2_driving_simulator.pdf` | `u2d/` | 5.3.1-5.3.14 (Rusty Engine tutorial) | `u2_plan.md` |
| 22 | `22_ultimate_rust_2_test_track_fairground.pdf` | `u2e/` | 5.4.x, 5.5.x, 5.6.1 (Road Race, Car Shoot, review) | `u2_plan.md` |
| 23 | `23_rust_as_a_service_service_counter.pdf` | `rs1/` | 6.0.1, 6.1.1, 6.2.1-6.2.11 (1.0, 2.0-2.7) | `rs_plan.md` |
| 24 | `24_rust_as_a_service_back_office.pdf` | `rs2/` | 6.2.12-6.2.24 (2.8-2.21) | `rs_plan.md` |
| 25 | `25_rust_as_a_service_logbook_catalogue.pdf` | `rs3/` | 6.3.x, 6.4.1 (tracing, OpenAPI) | `rs_plan.md` |
| 26 | `26_rust_as_a_service_settings_radio.pdf` | `rs4/` | 6.5.x, 6.6.x (config, gRPC) | `rs_plan.md` |
| 27 | `27_rust_as_a_service_live_line_container.pdf` | `rs5/` | 6.7.x, 6.8.x, 6.9.x, 6.10.1 (WebSockets, deploy, design) | `rs_plan.md` |
| 28 | `28_webinar_rust_in_company_new_machine.pdf` | `w1/` | 7.1.1 (webinar: Rust in your company) | `w7_plan.md` |
| 29 | `29_webinar_fearless_concurrency_crew.pdf` | `w2/` | 7.2.1 (webinar: Fearless Concurrency) | `w7_plan.md` |
| 30 | `30_webinar_async_dispatcher_desk.pdf` | `w3/` | 7.3.1 (webinar: 1 Hour Async) | `w7_plan.md` |

Not yet written: Book 31 = 7.4.1 Foundations Highlights, Book 32 = 7.5.1 Debugging & Optimizing (`w7_plan.md`).

Inside a story folder: `notes.md` (sections numbered like the book's chapters, with video times), `book.py` (the
book's text; every fact asserted against a `.out` file), `*_story.html` (the rendered book, searchable),
`code/ws_run.py` (`python notes/book/<dir>/code/ws_run.py [part]` rebuilds and reruns; `cargo clean` was run after
each book, so the first rerun compiles again).
