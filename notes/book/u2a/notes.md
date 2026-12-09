# Ultimate Rust 2: Intermediate Concepts, Module 1 + Module 2 part 1 (items 5.0.1, 5.1.1-5.1.4, 5.2.1-5.2.9): every point

Source: captures `ardan/capture/5.1.1` ... `5.2.9` (2026-12-09, 1.75x, audio only) and the Module 1 Review PDF.
Teacher: Nathan Stocks. Course code: `ardan/ultimate_rust2` (exercise/, example/; never edited). "(note: ...)" = what a
real run on this PC (rustc 1.96, edition 2024) showed, filled in after `code/ws_run.py`.

## 5.0.1 Intro text (course outline)
- "Fundamentals to boost you up Rust's steep learning curve"; fast-paced, entertaining, hands-on; high-performance code
  without the worry of crashes or security vulnerabilities. With Nathan Stocks. Links: the GitHub repository
  (CleanCut/ultimate_rust2) and the list of all exercises.
- Hands-on: targeted exercises for each subject, projects to combine knowledge; kept up to date when Rust gets new
  features or editions.
- What you learn: language basics, tooling and ecosystem; fundamentals (variables, scope, functions, modules, scalar and
  compound types, control flow, strings, structs, traits, enums...); tips and tricks for Rust and systems programming;
  ownership, references and borrowing, the memory model, why Rust focuses on safety, concurrency and speed.
- Requirements: basic programming concepts; other languages (Python, C) help but are not required; Rust installed (you
  learn more by doing the exercises). For: aspiring systems programmers, developers, engineers, "wizards, warriors and
  hobbits"; anyone who needs code that is fast, efficient, secure, under tight constraints, with few bugs.
- Outline: Module 1 Introduction (1.1, 1.2); Module 2 Lectures & Exercises (2.1-2.23); Module 3 Project - Learn Rusty
  Engine (3.1-3.13); Module 4 Game - Road Race; Module 5 Game - Car Shoot.
- (Marked complete in Ardan at the student's go, 2026-12-09; it was the gate. The next item "Our Services" is an ad.)

## 5.1.1 Lesson 1.1 - Introduction (2:08)
- About deepening practical Rust knowledge. Nathan Stocks: 20+ years as a developer at startups and at Amazon and
  GitHub; teaching Rust since 2017 (conference talks, half-day workshops, corporate trainings, online courses).
- By the end: write idiomatic Rust, use standard-library features like threads and channels, collaborate with other
  professional Rust developers "without stepping on their toes".
- Fun to watch like a movie, but you learn more by participating: hands-on, "practice makes perfect, not listening makes
  perfect". Practical everyday topics professionals use; every topic has exercises.
- Later: step-by-step scenarios to build small game prototypes with Rusty Engine, a game engine he built for this course.
  Rusty Engine needs Vulkan drivers on Linux and Windows: a real physical machine with a graphics card; any Mac on a
  recent macOS should work. The courses are a side effect of his building Rust games; people learn better when it is
  interesting.
- Ideal student: already gets non-trivial code to compile (syntax, control flow, simple types, structs, traits, and
  especially ownership); otherwise take his Ultimate Rust Crash Course first. For the experienced developer who wants
  efficient, high-performance code, to work on larger projects with other Rust developers without embarrassing
  themselves, and to deploy Rust to production.

## 5.1.2 Lesson 1.2 - Exercises Overview (1:10)
- A companion repository on GitHub, user "CleanCut", name "ultimate_rust2": example code from many lectures (folder
  `example`) and a set of exercises (folder `exercise`). Clone or download it.
- The exercises also work in a virtual environment such as GitHub Codespaces; the game projects later need a physical
  machine with a modern graphics card.
- Each exercise folder is a standalone Rust project: open the project directory in your IDE/editor, open `src/main.rs`,
  follow the directions (numbered instructions in the code comments, per the README).

## 5.1.3 Module 1 Review PDF (2 pages) / 5.1.4 Quiz (not opened)
- Page 1, Lesson 1.1: intermediate course by Nathan Stocks; deepen practical Rust for experienced developers: idiomatic
  code, standard library features, professional collaboration; hands-on, exercises plus small game prototypes on Rusty
  Engine, which needs a physical machine with a graphics card.
  - Takeaways: audience knows the fundamentals (syntax, control flow, ownership); success = idiomatic,
    high-performance Rust deployed to production comfortably; exercises for every topic plus game scenarios; Rusty
    Engine needs Vulkan drivers (Linux/Windows) or a recent macOS.
  - Key concepts: Idiomatic Rust Code = "the native, preferred style of experienced Rust developers" (efficiency,
    performance, easy collaboration); Hands-on Course Structure = active participation, not passive viewing; Rusty
    Engine = a game engine built for this course, a simplification layer wrapping the Bevy engine.
- Page 2, Lesson 1.2: repository "UltimateRust2" under "Cleancut" (spelled that way in the PDF); `example` = lecture
  code, `exercise` = practice; Codespaces fine for exercises, not for the games; open the project directory, follow
  the directions in `src/main.rs` (the PDF writes "source/main.rs").
  - Key concepts: Companion Repository; Standalone Rust Project (each exercise item independent and runnable);
    Project Structure (open the dedicated project directory, read `src/main.rs`).
- (note: the review adds one fact the video did not say aloud: Rusty Engine wraps Bevy.)
- Quiz 5.1.4: not opened (the student's).

## 5.2.1 Lesson 2.1 - Idiomatic Code (6:30)
- Idiomatic = using a language like a native speaker: Rust like someone who used it every day for years. "Everything
  you need to know ... in a few minutes": the community distilled it into two tools (automation).
- rustfmt ("Rust format": f-m-t is pronounced "format"). We call it through cargo: `cargo fmt`. It is the de facto Rust
  style guide; no thousand rules to memorize, just run it.
  - Before: a struct all on one line with no spaces around the braces, an enum scattered across lines, no indentation.
    After `cargo fmt`: tidy, and a trailing comma added after the last struct field and the last enum variant.
  - It will NOT add blank lines (it collapses several blank lines into one); it does NOT check that the code compiles.
    It fixes most whitespace and punctuation so the layout is idiomatic.
  - Run it on save: VS Code global "format on save" (rust-analyzer turns it into rustfmt); IntelliJ: settings of the
    IntelliJ Rust plugin, enable the rustfmt options. Great defaults; most use it as is; disagree -> a config file at
    the project root.
- Clippy (not Office 95's, though that inspired the name): `cargo clippy` ("we use cargo for just about everything").
  It compiles the code and checks for over 450 specific problems, in four big categories:
  1. Style: a more idiomatic way exists. `return x;` on the last line works but emits `needless_return`; fix = a tail
     expression: remove `return` and the semicolon.
  2. Correctness: code that compiles but is outright wrong or very useless (the slide: code that "does absolutely
     nothing"); Clippy warns.
  3. Complexity: two flavours. Sure: unnecessary parentheses -> remove them. A guess: more than seven arguments to a
     function (`too_many_arguments`); usually right, sometimes the code is fine -> silence it.
     - Silencing: take the lint's name from the warning's note line (`clippy::too_many_arguments`), put it in an allow
       attribute: `#[allow(clippy::too_many_arguments)]`. Attributes: `#` then square brackets, the attribute inside;
       what follows the name depends on the attribute; `allow` works like a function call with one or more warnings
       separated by commas. An OUTER attribute applies to the next item outside it: put it right above the function.
       Cheat: copy the attribute straight from Clippy's output and change `warn` to `allow`.
  4. Performance: cloning all integers out of an iterator and collecting them into a new Vec only to take its length;
     Clippy warns it is much slower than calling `count()` on the iterator (no clones, no Vec allocated and thrown
     away). Iterators in detail later.
- Google "clippy lints": the first result is the master list. Reading the 450+ descriptions reads like a list of tips
  and tricks for better code.
- (note: Book 16 covered rustfmt and Clippy with Herbert; here Nathan's four categories and the outer allow attribute.
  Today's count and the needless-collect behaviour checked in the real runs.)

## 5.2.2 Lesson 2.2 - Exercise: Idiomatic Code (9:18)
- First exercise, so the repo again: ultimate_rust2 under CleanCut on GitHub; clone to your machine or a virtual
  environment; `exercise/` subfolder; open each folder as the project; instructions in `main.rs`. Any IDE, but get
  the Rust plugin working (VS Code: rust-analyzer).
- He disables auto format on save for this exercise only (recommends it on in most circumstances), so `cargo fmt` is
  seen working by hand.
- "Pause the video here, do the exercise yourself, then come back" (every exercise video starts this way).
- Step 1: `cargo fmt` on terribly formatted code (all smashed onto one line, no indentation) -> proper indentation,
  nothing crammed onto one line; "for a first pass, pretty good".
- Step 2: rustfmt does not add blank lines; he adds them between the constant and the functions ("between things like
  my constants and my functions"); the function inside looks fine. More than one blank line in a row: `cargo fmt`
  reduces it to one; otherwise it leaves your blank lines alone.
- Step 3: `cargo clippy` until silent. Method: fix the BOTTOM warning first (no scrolling), run again, repeat. First
  run may compile dependencies. Six warnings overall at the start. Order he met them:
  1. Constant `pi` should have an upper-case name -> rename both places with VS Code's rename to `PI` (works, but not
     idiomatic: Clippy makes code look like other Rust programmers expect).
  2. `foo = foo + 1` = manual implementation of an assign operation -> `foo += 1` (the expected way: `+=`, `*=` ...).
  3. "Use of a blacklisted placeholder name `foo`" (foo, bar, baz are placeholders, meaningless, must not reach
     production) -> renamed `number`.
  4. Unneeded `return` -> tail expression (remove the semicolon and the return).
  5. Float has excessive precision: f32 cannot hold the digits; Clippy prints how much it can hold (with underscores
     only for looks); he copies that, so a reader does not expect precision that is not there.
  6. Then an ERROR (Clippy "really adamant"): it recognizes the constant as pi, which is in the standard library ->
     delete the constant, use `std::f32::consts::PI`; inline if used once, or a `use` statement and plain `PI`.
  7. Collapsible if: `if number > PI as i32 { if number > 5 { break; } }` -> one `if` with `&&`; copy Clippy's
     suggestion, remove one closing brace, `cargo fmt` tightens it. Then he re-enables format on save.
  Finally `cargo clippy`: no warnings, no errors.
- The challenge (Clippy does not find everything) is NOT walked through: figure it out; still stuck -> the platform's
  messaging or agileperception.com (his contact info).
- (note: today's Clippy names: `blacklisted_name` is now `disallowed_names`; counts and messages from the real run.)

## 5.2.3 Lesson 2.3 - Documentation (7:09)
- Documentation is only useful if readable: `cargo doc` generates a good-looking website. He almost always runs
  `cargo doc --no-deps --open`: `--no-deps` = only your library's docs, not all dependencies'; `--open` = opens the
  index page in the default browser (otherwise open `target/doc/<package>/index.html` by hand, "a waste of valuable
  time").
- Example (the course's `example/puzzles`): a public constant `PUZZLE_PIECES` is documented; public items land in the
  website; private items can be documented but are left out unless a special argument is passed to `cargo doc`.
- Doc comment = a regular comment with an extra slash: `/// text` (a space after). As many lines as you like.
- Index page = front page of the library docs; this library has only a constant, so only a "Constants" section. Only
  the FIRST paragraph shows on the index page: give it extra attention. Click `PUZZLE_PIECES` -> full page with a
  somewhat syntax-highlighted snippet of the item.
- Doc comments use CommonMark markdown (the same flavour as GitHub). `# History` (one hash at the line start) = a
  header: yellow in his dark theme, a linkable anchor ("snazzy"). Description FIRST, sections with headers after: had
  the header come first, "History" would have become the description on the index page ("terrible"). Rule: Rust docs
  always start with a description, then sections with headers.
- Block doc comments too: a block comment with an extra asterisk `/** ... */`; he uses line comments.
- Markdown as usual with a couple of exceptions; notable: intra-doc links (links to other parts of the docs). An item
  in scope: put its name in square brackets and backticks, [`PUZZLE_PIECES`], and the link is built for you (here it
  links to the page you are on: not very useful). Backticks optional: with them monospace (code look, usually wanted);
  without, body-text font. If not shown as code, use the normal markdown link form `[any text](Item)`: the link can be
  anything in scope; not in scope -> the absolute path in the parentheses.
- So far OUTER doc comments (outside the thing documented). Inside the thing (the library itself, a module you are
  in): INNER doc comment `//! text` (exclamation mark instead of the extra slash); block style `/*! ... */`. The front
  page of the puzzles library = `//!` lines at the top of `lib.rs` (there is no place outside lib.rs).
- The real page also has a sidebar and a top bar (left out of his screenshots): a fully functional, dynamically
  searchable site; the gear = settings; a help button with tips, tricks, keyboard shortcuts.
- Inner comments for libraries and modules; outer for pretty much everything else.
- Structs: document the struct at the top, each field separately (`num_pieces`, `name` each have their own `///`);
  struct docs at the top of its page, field docs in the field's section. The `impl` block is usually not documented
  (nothing to say about the group that the struct docs did not say); if documented, it shows below the fields, above
  the methods. DO document each associated function and method (a `///` above each definition inside the impl).
- Generated page: struct docs at the top, then the fields with their docs, then the associated functions and methods.
- (note: Book 16 had Herbert's docs chapter (doc tests, `cargo doc`); this lesson's points kept whole.)

## 5.2.4 Lesson 2.4 - Exercise: Documentation (10:06)
- `main.rs` says the exercise is in `lib.rs` this time. Pause, do it, come back.
- Step 1: the first paragraph of Wikipedia's Pumpkin page as module-level docs, inner doc comments `//!` (documenting
  the library we are already inside). The pasted paragraph has square brackets (citation marks): delete them, markdown
  would treat them as links. He re-wraps the lines to fit the screen (optional). `cargo doc --no-deps --open` (opens in
  his default browser, Firefox): "Crate docs" (project name `docs`); the five or six lines reflow into one paragraph
  (markdown). A Structs section with `Pumpkin` but no description; a Constants section with `BURNT_ORANGE`, no
  description; the skeleton is generated anyway. Pumpkin's page: the structure is there (no need to document that
  `roundness` is an f32: that is structure).
- Step 2: an image at the end of the module docs: `![alt text](url)` (an exclamation mark, then like a link). Alt text
  "pumpkin image" plus the given Wikimedia URL. `cargo doc` again: a picture of a whole bunch of pumpkins; all those
  markdown features are supported. The private code below (the enum) does not show up: private.
- Step 3: the Pumpkin struct, outer `///`. First paragraph "Big orange thing" (shows on the index page and at the top
  of the struct's page). `# Recipes` header; "Recipes will most assuredly be coming very, very soon." Fields
  documented ON the fields: `roundness` is a percentage, `orangeness` is a number from 8 to 27 (in backticks so they
  show as code). This is what to document: semantics not evident in the code, nothing can auto-generate it ("pretty
  arbitrary, that is why it goes in the documentation"). Result: description on the index, a linkable Recipes header,
  the field docs in the fields section, backticked names in the code font.
- Step 4: document `smash`. Tempting to put it above the `impl` (it is the only thing in it): possible, but that text
  goes above all the implementations; document the method itself. "If you smash the pumpkin, it will be gone. Then it
  can't be used for pie." Source code is UTF-8, so a real sobbing emoji instead of :'-( (copied from another app); it
  shows fine in the docs.
- Step 5: `BURNT_ORANGE` is for the `orangeness` field in the Pumpkin struct, with a link: `Pumpkin` is in scope, so
  `[Pumpkin]` works. Not in scope -> `[Pumpkin](absolute::path::Pumpkin)` (e.g. a std path); an arbitrary URL to
  another website works too. The word is highlighted; clicking it opens the struct page.
- The challenge (the `cargo doc` option for private items) is yours.
- (note: the answer, `--document-private-items`, is checked in the real run.)

## 5.2.5 Lesson 2.5 - Publishing (5:50)
- Publish a crate ("package") on crates.io, the community's crate registry.
- Whatever you publish is PERMANENT: no way to remove it. Never publish private credentials (passwords, private SSH
  keys, AWS access tokens); don't publish useless packages nobody is meant to use.
- (Recorded in 2021.) Names must be unique: one shared, global namespace. Publish "Highlander" and it is unique,
  "there can only be one". The community is experimenting with namespace support; may change.
- Step 0: a free GitHub account. Step 1: log into crates.io with GitHub; drop-down under your name -> Account Settings;
  API Access section near the bottom; the yellow New Token button; follow the directions. Then `cargo login` and paste
  the token: once per machine. That is authentication.
- Preparing the package, his own Rusty Engine's `[package]` section as the example. Only `name` and `version` are
  required; he strongly recommends more. The top ones (seen before) show on crates.io: make them look right.
  - `homepage`: a website for the project; big projects have dedicated sites; small ones (like his) reuse the
    repository URL.
  - `repository`: host anywhere: a GitHub account is needed to authenticate with crates.io, not for the code; GitLab,
    Bitbucket, self-hosted all fine. For issues and contributions he recommends GitHub (least friction; most Rust
    open-source development happens there).
  - `readme`: a markdown file rendered as the crate's crates.io page; almost always the main README at the repo root.
  - `keywords`: up to five free-form, to boost rank in crates.io search ("does it make a difference? I don't know, it
    can't hurt").
  - `categories`: up to five from crates.io's "all valid category slugs" page; not many; Rusty Engine fits only "game
    engines".
  - `license`: more than one -> one string separated by `OR` with spaces (`MIT OR Apache-2.0`); this dual licence is
    everywhere in the Rust game-engine ecosystem. Other rarely used keys: crates.io docs.
- `cargo publish`: checks for uncommitted changes; recompiles the whole project to make sure it works; checks that the
  version in Cargo.toml was not published already; then logs into crates.io and publishes. Output looks like a
  regular build plus packaging, verifying and uploading steps. Success: a crates.io page with metadata on the right
  and tabs across the top.
- The really cool part: every published crate automatically gets its docs generated and hosted on docs.rs (exists
  just for that, for every crate); often the first place people look; reduces the friction of documenting.
- No publishing exercise: not nice to use up unique names for practice. If namespaced packages ever become real, he
  will add an exercise to publish under your own namespace.

## 5.2.6 Lesson 2.6 - Exercise: Publishing (0:50)
- A placeholder. At recording time crates.io has a global namespace and crates cannot be removed or deleted, so no
  exercise that uses up the namespace. If namespace support arrives (a crate behind your own login or similar), he
  will come back and add the exercise here. Until then, no publishing exercise.

## 5.2.7 Lesson 2.7 - Iterators (10:34)
- (Placed before closures in this module: closures are used a lot with iterators.)
- Crash Course said for loops iterate over any iterable value: they use iterators under the hood. The vector `v` is not
  used directly: a for loop works on an iterator; given something that is not one, it calls `into_iter()`, a method of
  the `IntoIterator` trait; anything implementing IntoIterator is converted automatically. `into_iter` returns an
  iterator that TAKES OWNERSHIP of the collection, consuming it. That is why the Crash Course exercises only used for
  loops on vectors no longer needed: after the loop the vector is gone.
- Functional style: `v.into_iter().for_each(|num| println!("{}", num));` the same as the loop. `for_each` takes a
  closure that accepts a value from the vector.
- Why: iterators are typically faster than for loops; and iterator ADAPTERS: a functional-programming tool that takes
  an iterator and outputs a different iterator acting on values as they pass through; many Iterator trait methods are
  adapters.
- `map`: transform each item; its closure takes OWNERSHIP of the value; whatever it returns is the new value; may
  return a different type (he keeps integers). `* 3`: 6, 7, 8 -> 18, 21, 24.
- `filter`: removes values not meeting a condition; its closure receives an IMMUTABLE REFERENCE (leave the value alone
  if kept); return true to keep, false to drop. With annotations: `map(|x: i32| x * 3)`, `filter(|y: &i32| *y % 2 ==
  0)`. How to know the argument types and the meaning of the return value? Documentation: every adapter documented with
  examples. filter's docs: the "predicate" (general term for a function-like thing; here a closure) takes `&Self::Item`
  -> `&i32` -> dereference with `*` in the expression. Even numbers kept: 18 and 24. "Well, sort of."
- So far nothing touched a number: adapters produce new iterators; iterators are LAZY, do nothing unless consumed.
  Always end a chain with an iterator CONSUMER, which consumes the final iterator and makes the chain do its
  processing. `for_each` is a consumer: each value passed to a closure whose return value is discarded -> prints 18,
  24.
- `sum`: adds all values. `let total = ... .sum();` does not quite work: consumers use generics so heavily they often
  cannot tell what type to output. Fix: annotate the variable, `let total: i32 = ...` -> 42. No variable (returning
  sum from a block): works if the block's return type is known; unknown or generic -> error "cannot infer type for type
  parameter `S` declared on the associated function `sum`"; the compiler's help: use the turbofish to specify the type
  argument.
- TURBOFISH `::<>`: one of Rust's oddest quirks; the right side looks like a fish swimming rapidly right in turbo mode,
  leaving bubbles. Specifies the type of the generic parameter(s) of a generic function or method; goes BETWEEN the
  name and the argument list: `.sum::<i32>()`. "Someday hopefully replaced with a simpler syntax."
- `collect`: gathers all items into a new collection; does not know which collection: annotate `let v: Vec<i32>`. It
  only needs the container type, the item type it knows: `Vec<_>` (super helpful for big complicated item types).
  Or in the turbofish: `.collect::<Vec<_>>()` - "despite the amusing name, one of the least favourite bits of Rust
  syntax"; outer part = the turbofish, inner part = the same type as before.
- Not destroying the collection: like immutable/mutable references to a variable, iterators over references to the
  items. `into_iter` = consumes, owned items. `iter` = immutable references (only look at values); in a for loop call
  `.iter()` and the loop variable is `&item`. `iter_mut` = mutable references, modify in place; loop variable `&mut
  item`.
- The standard three flavours, available in many places; other iterators too: HashMap over just keys, just values, or
  keys and values. Custom std iterators usually come in the three flavours (owned / & / &mut).
- Syntactic sugar: `for x in v` = into_iter; `for x in &v` = iter; `for x in &mut v` = iter_mut.
- Corner: empty a collection without consuming it: `drain`. Arguments differ per collection; always returns an
  iterator that takes ownership of some or all items, removing them but leaving the collection intact for further use.
  Vec's drain takes a range: a bare `..` drains the whole vector. HashMap's drain takes no arguments, returns all
  key-value pairs. Other std collections similar.
- (note: Book 17 had Herbert's iterator chapter (iterators vs loops, timing); this lesson's points kept whole. The
  "cannot infer" wording is checked against today's compiler in the real run.)

## 5.2.8 Lesson 2.8 - Closures (3:17)
- A closure = an anonymous function that can borrow or capture some data from the scope it is nested in. Syntax: a
  parameter list between two pipes, usually without type annotations, then an expression (often a block with several
  expressions of its own). Assign it to a variable, pass it around, call it later. Syntax inspired by Ruby and
  Smalltalk. The compiler figures out argument and return types from how the closure is used.
- `let add = |x, y| { x + y };` then `add(1, 2)` returns 3.
- No parameters: empty pipes `||`; no meaningful body: an empty block `|| {}` is a valid, uninteresting closure.
- The interesting part: a closure automatically BORROWS a reference to values in the enclosing scope:
  `let s = "🍓".to_string(); let f = || { println!("{}", s); };` - each `f()` prints a strawberry. Fine as long as the
  closure is dropped before the value it references; it won't compile if the compiler cannot guarantee the value
  outlives the closure.
- `move` before the closure: it moves the variables it uses into itself and owns them; `s` dropped only when the
  closure is dropped. Then the closure can be sent to another thread or returned from a function without worrying when
  `s` drops; but `s` is no longer usable in the outer scope. Need it outside too -> clone `s` and let the move closure
  take the clone: the closure has its own strawberry, `s` still usable outside.
- Passing closures to or from functions: specify the closure's type with one of three traits from `std::ops` (the
  slide: Fn, FnMut, FnOnce). Advanced; not covered in this course; read up on them in the standard library.
- (note: the strawberry emoji and the three traits come from the slides; the audio names neither: checked in the
  real run.)

## 5.2.9 Lesson 2.9 - Exercise: Closures & Iterators (9:50)
- Pause, do it, come back.
- 1: `let square = |x| x * x;` - the semicolon is not part of the closure, it ends the `let`; everything between the
  pipe and the semicolon is the body; several statements would need curly braces. `cargo run`: "5 squared is 25".
- 2: `.map(|t| (t.0 + 1, t.1))` - tuple indexing: `t.0` the first element plus one, `t.1` left alone; braces only if
  more lines. Output (0,1)->(1,1), (2,3)->(3,3), (4,5)->(5,5). Other way: destructure in the parameter list (works in
  functions and on the left of `let` too): `.map(|(x, y)| (x + 1, y))` - reads nicer, fine unless you need the whole
  tuple. Same output.
- 3: `for x in numbers.iter_mut() { *x = *x * 3; }` works; more idiomatic (the idiomatic exercise) `*x *= 3;` ->
  [3, 6, 9, 12]. Short form `for x in &mut numbers` = sugar for iter_mut: same output.
- 4: the words are borrowed string slices. `words.into_iter()` explicitly (a for loop would do it by default; this
  is not a for loop). `.filter(|s| !s.contains("h"))` - look up the closure semantics in the docs; filter gives an
  immutable reference to each item (annotated it would be `&&str`, he removes it again); `s.contains("h")` would KEEP
  the h-words, so negate it. Filter is an adapter: nothing happens yet. `.map(|w| w.to_uppercase())` - map takes
  ownership; whatever is returned is the new value (could be numbers or something completely different); names are
  arbitrary (`w`, `s`). Still adapters: need a consumer: `.collect()` and tell it which collection: `let transformed:
  Vec<_>` ("nicer to let the compiler figure it out when it can"), or the turbofish `.collect::<Vec<_>>()` - balance
  the angle brackets. Output: AUTOBOT, CAR, DECEPTICON, ENERGON: no h, all upper case.
- The challenge (2 as a for loop, 3 in functional style ending with a consumer) is yours.
