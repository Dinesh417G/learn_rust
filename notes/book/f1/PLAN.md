# Plan: Foundations Module 1 story book (state for the next model)

Student's request 2026-12-07 ~17:00: "tell this whole concept as a story not miss a single detail may
include more information ... if its building an cli app for certain thing how can be build one
according to our story, so do a deep analysis on that part and structure a story for my
understanding, keep every detail you have recorded in memory ... that separate thing and the story is
separate ... 2.1.16 to 2.1.20 not covered cover it parallely that a separate story".

Done: `notes.md` (every detail, 2.1.1-2.1.15, the discussion record), `review_notes.md` +
`review_book.py` -> `review_story.pdf` (5 pages, sent). Module 1 ends at 2.1.17 (no 2.1.18-20).
To do: `book.py` -> `foundations1_story.pdf`, every point of notes.md, real runs only.

## Story frame (deep analysis of the CLI app, in our world)
Arun arrives at the Foundations workshop in Rustpur (day 1 of 5). The workshop has a GATE.
- The gate register (who may enter, with which badge) = the user list -> `users.json`.
- The gatehouse parts store = the `authentication` library (shared by two programs).
- The gate guard = the `login` program: asks name + secret word, 3 tries, then the gate stays shut.
- The register office's control desk = the `login_manager` CLI with clap: list / add / delete /
  change-password: the CRUD of the register. `--help` = the printed instruction plate clap writes
  from the `///` comments.
- Roles: LoginRole::Admin = the foreman's master badge, LoginRole::User = a mechanic's badge.
  LoginAction::Granted(role) / Denied = the gate's lamps; Option None = "no such name in the register".
- User struct = the driver's licence card; Vec = the register book that grows (new page block when
  full = capacity doubling); HashMap = the key cabinet (straight to the hook by name).
- serde = writing the register onto paper and reading it back; sha2 hash = a fingerprint instead of
  the secret word (salt = the guard's private trick).
- Keep the course's code names (LoginRole, LoginAction, User, get_users, ...) so videos and book match.
- PLC panel notes per chapter: HMI user levels; DUT/UDT = struct; CASE = match; recipe save/load =
  serde; ARRAY fixed vs a FIFO/dynamic list; lookup table = HashMap; stdin = operator keypad.
- Tie to rcnc S2 (operator console: Operator/Service/Admin, users.json with hashes, `rcnc` CLI).

## Chapters (one per video, 2.1.1-2.1.15) and their real programs
Single-file programs in `code/*.rs` (run by `python tools/book_run.py notes/book/f1/code`):
fundamentals (let/mut/shadow/scope/unit/fn/double_or_nothing/block-let/move/move-back/clone/borrow/
&mut + format!), read_line demo (stdin piped), errors (E0384, E0382, E0596, E0004, E0277/E0369...).
Cargo workspace `code/ws` (members authentication, login, login_manager, playground) built OFFLINE
(cached: serde 1.0.228/229, serde_json 1.0.149+, sha2 0.10.9/0.11.x, clap 4.x); a `ws_run.py`
script runs cargo test / login with piped input / login_manager commands and saves `.out` files
(mask build times like m234's cargo_demo.py). Code edition 2021, as in the video.

## Status 2026-12-07 18:00
DONE: `book.py` -> `foundations1_story.pdf` (57 pages). Workspace members are authentication, login, login_manager (no playground: stdin, clippy and privacy demos are single files in `code/extra/`, run by `ws_run.py`). sha2 pinned to "0.10" (0.11 breaks `{:X}`, kept as a real page in ch 14).
