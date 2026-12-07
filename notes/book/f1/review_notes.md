# Foundations Module 1: the Review PDF (2.1.16) and the Quiz (2.1.17), for the separate review story

Read 2026-12-07 from the Ardan player (PDF.js text, 15 pages; the quiz page already shows the
student's earlier result: 5 of 5, 100 %). Own-words summary; kept apart from `notes.md` (videos).

## What the Review PDF says, lesson by lesson (one page each: summary, key takeaways, key concepts)
- 1.0 Introduction: hands-on, beginner -> intermediate/advanced, five sessions; aim: productive fast,
  from setup to command-line apps. Concepts: hands-on learning, progressive curriculum.
- 1.1 Setup & Update: rustup installs and manages Rust versions (pick specific versions); package
  managers may lack the newest version or the full cargo suite; rustup manages components (the
  compiler, clippy). Keep Rust and rustup updated.
- 1.2 Dev Environment: VS Code; rust-analyzer (highlighting, completion, error detection, real-time
  feedback); CodeLLDB (breakpoints, watching variables); Clippy (linter, idiomatic suggestions, helps
  you learn).
- 1.3 IDE Configuration: workspaces = several projects sharing one target directory and dependencies
  (less disk); Cargo.toml = name, version, dependencies; target directory grows big without a
  workspace; `cargo new` makes a project with Cargo.toml.
- 1.4 Rust Fundamentals: fn defines a function, `!` marks a macro, `cargo run` compiles and runs.
- 1.5 Console Text Input: `std::io::stdin().read_line()` into a mutable String buffer; String (edit
  text) vs &str (points to a block of memory); `.trim()` removes whitespace/newlines.
- 1.6 / 1.8 (see errors below): libraries (crates), `cargo new --lib`, `pub`, modules; enums (named
  values, the state of something; algebraic data types with one value at a time), Option
  (Some/None), pattern matching.
- 1.7 Simplest Login: libraries share code; `loop` until `break`; `if` statements; login attempts.
- 1.9 Structures: structs group related data; `impl` adds functions/methods; iterators traverse
  arrays, vectors, similar.
- 1.10 Vectors: growable, contiguous, on the heap (dynamic memory; stack = static memory for a
  function's locals); `vec!` macro; capacity (allocated) vs size/length (items); iterators like arrays.
- 1.11 HashMaps: key-value pairs, keys for fast lookup, implemented as a vector with an index;
  `get()` returns an Option to handle; `insert()`; slower insert, much faster lookup.
- 1.12 Serde: serialisation = data structure -> storable/transmittable format; deserialisation = back;
  serde = the framework, many formats; serde_json = JSON; the derive feature simplifies it.
- 1.13 Hashing: data -> fixed-size string, hard to reverse; sha2 crate (SHA algorithms); salting =
  extra data added before hashing, protects against attacks.
- 1.14 CLI App: clap parses command-line arguments and generates help; subcommands (add, delete,
  list...) defined as an enum; CLI = text commands typed at the command line.

## Where the PDF disagrees with the videos (checked against the captures)
- Page "1.4": "Workspaces: used to define functions" is wrong: `fn` defines functions; workspaces
  group projects. And it summarises only hello world, while video 1.4 covers variables, mut,
  shadowing, scopes, unit type, functions, return/tail expressions, ownership, move, clone,
  borrowing, &mut and the borrow-checker rules.
- Pages "1.6" and "1.8" are swapped: video 1.6 creates the library (`cargo new --lib`, tests,
  `pub`, path dependency); video 1.8 teaches enums, Option and match.
- Small typos in the PDF: "VHands-on", "TPackage", "cargo.tml".
- Salting: the PDF says "random data"; the video describes a predetermined, repeatable extra (e.g.
  prefixing "bob"). (note: real systems use a random salt per user, stored next to the hash; both
  views are worth discussing.)

## The quiz (already passed 5/5 by the student), questions and the explained answers
1. Why rustup and not a package manager? Pin a specific Rust version for repeatable builds; package
   managers may lack control and the newest versions.
2. Vector vs array? A vector grows/shrinks and lives on the heap; an array has a fixed size set at
   compile time.
3. When is a HashMap better than a Vec? Fast lookup by key (insert slower, search much faster,
   especially for big data); Vec for bulk data, order, iterating everything.
4. What is serde's derive feature for? It generates the serialise/deserialise code for your types.
5. "What does `cargo check -- -A clippy` do?" The quiz's explanation says it enables the linter.
   (note: this is not right as written: `-A` means *allow* (silence) a lint, and the linter is run
   with `cargo clippy`; the video sets rust-analyzer's check command to clippy. Worth discussing.)
