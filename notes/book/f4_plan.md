# Foundations Module 4 "Memory": book plan (2026-12-09 06:35)

Student: "whats next" / "after book9", then "continue book 10". Same pipeline as Books 7-9: capture each video at
1.75x (`tools/lesson_capture.py`, raw in gitignored `ardan/capture/<id>`), `notes.md` with every point in order,
real runs on this PC, B&W story book, PDF into `books/`. 14 videos (about 3 h 1 min) + Review PDF + Quiz.
No ticks from capture playback: ticks only on the student's "Done".

| Book | Folder | Videos | Items | Video |
|---|---|---|---|---|
| 10 | `notes/book/f4a` | 4.0-4.5 why no memory management yet, unsafe, low-level memory, Drop/RAII, Rc/Arc, lifetimes (DONE 2026-12-09, books/10_foundations_4_parking_lot.pdf, 32 p) | 2.4.1-2.4.6 | 73 min |
| 11 | `notes/book/f4b` | 4.6-4.9 traits, generics, iterators, cycles and linked lists | 2.4.7-2.4.10 | 66 min | DONE 2026-12-09: books/11_foundations_4_road_train.pdf (29 p, The Road Train) |
| 12 | `notes/book/f4c` | 4.10-4.13 allocators and arenas, packing, bytes to types, FFI + leaks; Review PDF + Quiz side page | 2.4.11-2.4.16 | 42 min | DONE 2026-12-09: books/12_foundations_4_freight_dock.pdf (23 p, The Freight Dock; quiz left for the student) |

Story picture (vehicle world): the parking lot. Stack = the workbench next to the mechanic, heap = the lot, the
allocator = the lot office, a pointer = the bay ticket, unsafe = the override key past the guard rail, Drop = the
checkout that clears the bay by itself, Box = the valet ticket, Rc/Arc = the crane sign-out board, Mutex = the key
box, RefCell = the sign-out sheet checked on the spot, lifetime = the date on a ticket (the yard cats Frodo and Bilbo
and their feeders, as in the video).
