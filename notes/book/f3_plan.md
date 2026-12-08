# Foundations Module 3 "Async": book plan (2026-12-08 19:55)

Student: "Start asysc list out the plan first". Same pipeline as The Day Shift / The Night Shift:
capture each video at 1.75x (`tools/lesson_capture.py`, raw in gitignored `ardan/capture/<id>`),
`notes.md` with every point in order, real runs on this PC, B&W story book, PDF into `books/`.
17 videos (5 h 42 min) + Review PDF + Quiz. No ticks from capture playback: ticks only on the student's "Done".

| Book | Folder | Videos | Items | Video | Capture at 1.75x |
|---|---|---|---|---|---|
| 7 | `notes/book/f3a` | 3.0-3.5 intro, async/await, Tokio, futures, blocking, testing | 2.3.1-2.3.6 | 66 min | ~38 min |
| 8 | `notes/book/f3b` | 3.6-3.12 errors, file I/O, network I/O, channels, shared state, select, pinning | 2.3.7-2.3.13 | 127 min | ~73 min |
| 9 | `notes/book/f3c` | 3.13-3.16 tracing, databases, Axum, thumbnail server; Review PDF + Quiz side page (DONE 2026-12-09, books/9_foundations_3_front_office.pdf, 36 p) | 2.3.14-2.3.19 | 148 min | ~85 min |

Story picture (vehicle world): the service yard. One mechanic, many vehicles. `.await` = park the
vehicle while parts come, work on the next one. Tokio = the yard foreman who hands out jobs.
Blocking task = a job that jams the mechanic (send it to the back shed). Channels = radio between bays.
`select!` = whichever horn sounds first. Pinning = chocks on the wheels so the vehicle cannot roll.
Crates (tokio, futures, anyhow, thiserror, tracing, sqlx SQLite, axum, image): already in this PC's cargo cache.
