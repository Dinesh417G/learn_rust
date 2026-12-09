# Ultimate Rust Best Practices (Part 4): book plan (2026-12-09)

Student: "Next book". Same pipeline as Books 7-15. Part 4 = 19 videos, about 104 min, in two books.

## Book 16 · Module 1 Tooling (folder `notes/book/b4a`)
DONE 2026-12-09: `books/16_best_practices_1_inspection_bay.pdf` (40 pages, The Inspection Bay). 4.0.1 marked complete at the student's go.

| Item | What | Length | Plan |
|---|---|---|---|
| 4.0.1 | Intro text | Text | Mark complete in Ardan at the student's yes (it gates the videos). No tick. |
| 4.0.2 | The Best Practices Intro | 1:12 | capture |
| 4.1.1 | Formatting | 8:28 | capture |
| 4.1.2 | Clippy | 6:07 | capture |
| 4.1.3 | Documentation | 9:08 | capture |
| 4.1.4 | Understanding Dependencies | 4:57 | capture |
| 4.1.5 | Managing Your Own Dependencies | 5:06 | capture |
| 4.1.6 | Checking for Vulnerabilities | 1:45 | capture |
| 4.1.7 | Check for Outdated Dependencies | 1:42 | capture |
| 4.1.8 | Denying Dependencies by Licensing | 5:04 | capture |
| 4.1.9 | Review PDF | PDF | read, side page |
| 4.1.10 | Quiz | Quiz | not opened (the student's) |

Picture: the workshop inspection. rustfmt = the workshop's one way of laying out tools, clippy = the
inspector, docs = the owner's manual, dependencies = the suppliers, audit = recall notices, outdated =
parts past their service date, deny = import rules for parts.
Tools on this PC: rustfmt 1.9.0, clippy 0.1.96, cargo-deny 0.20.2, cargo-audit 0.22.2, cargo-outdated
0.19.0, advisory DB cached. Refreshing the advisory DB or the crate index is a download: the student's word first.

## Book 17 · Modules 2-3 + outro (folder `notes/book/b4b`)
DONE 2026-12-09: `books/17_best_practices_2_driving_lessons.pdf` (44 pages, The Driving Lessons).

| Item | What | Length |
|---|---|---|
| 4.2.1-4.2.7 | Iterators, cloning, not OOP, small functions, clever code, floats, platform code | 35 min |
| 4.3.1-4.3.4 | TANSTAAFL, YAGNI, domain boundaries, compile times | 16 min |
| 4.4.1 | Outro | 4:31 |
| 4.2.8, 4.3.6, 4.5.1 | Review PDFs + Full Final Review | side pages |
| 4.2.9, 4.3.5, 4.5.2 | Quizzes + final exam | not opened (the student's) |

Picture: good driving habits (floats = the odometer that drifts, 5000 x 0.04 mm; platform code =
left- and right-hand drive versions of one car).

## Steps (each book)
1. Capture the videos at 1.75x, audio only (`tools/lesson_capture.py`); raw in gitignored `ardan/capture/4.x.x`.
2. `notes.md`: every point, "(note: ...)" where today's Rust differs.
3. `code/ws`: every output a real run (`code/ws_run.py`).
4. Book: a chapter per lesson, review side pages, road-today table, rcnc S3 mapping, word garage.
   Rendered to `books/16_best_practices_1_<name>.pdf` and `books/17_best_practices_2_<name>.pdf`, checked, sent.
5. Bookkeeping, commit, push. No ticks.
