# Book 19 notes: Ultimate Rust 2, Module 2 lessons 2.10-2.16 (items 5.2.10-5.2.16)

Every point of each captured video (audio at 1.75x, transcripts in the gitignored `ardan/capture/5.2.x`), in the order
Nathan says it. "(note: ...)" = where today's Rust differs or what the real runs checked. Plan: `notes/book/u2_plan.md`.

## 5.2.10 Lesson 2.10 - Common Traits (13:26)
- What can implement a trait: four things: structs, enums, closures, functions. Closures and functions only implement
  a few advanced traits: focus on structs and enums.
- Derivable traits: the `derive` attribute; a trait can be derived if it has a derive macro; its docs usually say so.
- `Debug`: derivable if everything inside is Debug; all primitives and most library types are. Used for debug
  formatting `{:?}` (a one-line description that looks really similar to the definition: struct name, braces, field
  name, colon, value ...) and pretty debug `{:#?}` (lots of whitespace: indentation, newlines). Not exactly code:
  pasted back, the `&str` literal for name would have to become a String; still a great representation.
- `Clone`: lets the value be cloned with `.clone()`; derivable if everything inside is Clone. `#[derive(Clone, Debug)]`
  (comma-separated). Unlike Python or Ruby there is no interpreter introspecting objects at run time: if something can
  be cloned in Rust it implemented Clone at compile time.
- `Copy`: a special MARKER trait: a Copy type is copied instead of moved in move situations; makes sense for small
  values entirely on the stack (integers, floats, booleans are Copy). A type that uses the heap at all cannot be Copy:
  Puzzle cannot (String is not Copy). The enum `PuzzleType` with a single UNIT variant (no data): unit variants are
  Copy, so derive Copy... won't compile: Copy is a SUBTRAIT of Clone; implementing a trait requires all its parent
  traits. `#[derive(Clone, Copy)]` works. Good use: tiny structs/enums with trivial data are faster to copy than to deal
  with references and move semantics.
- Manually implementing: three easy steps. 1) bring the trait into scope with `use` (a common stumbling block:
  tutorials and Stack Overflow assume you know); some std traits are already in scope via the standard prelude
  (including today's); for others the trait's doc header has the full path, or the IDE adds the `use`. 2) boilerplate:
  have the IDE generate the required functions, or copy them from the docs' example section. 3) implement them.
- `Default` (prelude): derivable, but gives zero numbers, empty strings, empty collections: not wanted, so manual.
  rust-analyzer's boilerplate body is `todo!()` = panic "not yet implemented", so you replace it. Default puzzle:
  `PUZZLE_PIECES` pieces, named "Forest Lake". Why not just a `new()`? Idiomatic patterns: customize some fields, the
  rest default: `Puzzle { num_pieces: 3000, ..Default::default() }` - `..` is the range operator; this is STRUCT UPDATE
  SYNTAX, common, used in the Rusty Engine projects later.
- `PartialEq` and `Eq` (he pronounces Eq "equal", what it means in std). PartialEq does the actual equality test; Eq
  is a marker trait you may add if equality is reflexive, transitive and symmetric (no formal definitions; e.g. if a
  value is not equal to itself the type can't be Eq). Floats have NaN, not equal to itself: floats are PartialEq, not
  Eq. Both in the prelude. Boilerplate: `fn eq(&self, other: &Self) -> bool`.
  - Syntactic sugar (repetition is the mother of learning): `&self` = `self: &Self`; `Self` = `Puzzle`. Desugared it is
    clear `eq` compares its own puzzle to another through immutable references; the short way is idiomatic.
  - Both: equal if both fields are equal; string equality depends on identical bytes, so it satisfies Eq too.
    `impl Eq for Puzzle {}` with empty braces. What does Eq get us? Not a lot: use a Puzzle as a HashMap key, a couple
    of other edge cases. Most equality checks only use PartialEq. Drop Eq -> the condition can be more flexible:
    ignore upper/lower case in the name. Flexible ("partial") comparison: just PartialEq; fully transitive, symmetric,
    reflexive: add the Eq marker.
- `From` and `Into`: implement From and Into comes automatically: always implement From to get both. Idiomatic to use
  Into in generic functions: implement From so you can use Into. In the prelude. Full forms `From<T> for U` and
  `Into<U> for T`: the same transformation from two viewpoints. Want `Into<String>` for Puzzle -> implement
  `From<Puzzle> for String` ("I know it's already confusing"). rust-analyzer's boilerplate left the parameter as `_`
  -> rename to `puzzle`; keep the name, lose the piece count: body `puzzle.name`. Use: `String::from(puzzle)` (seen
  with &str) or `puzzle.into()`.
  - Generic `fn show<T: Into<String>>(s: T) { println!("{}", s.into()); }` - prints any T convertible to String; call
    `show(puzzle)`. Drawback: both From and Into CONSUME the puzzle -> a clone just to show it; fine now, expensive if
    the puzzle stored a whole image file. Change to `From<&Puzzle> for String`; can't move `name` out of a reference
    -> `puzzle.name.clone()` (still clones a String: not a billion times a second, but far cheaper than cloning a
    struct holding a 10 MB image). `show` needs NO change ("systems programmers can have nice things too"):
    `show(&puzzle)`; the reference (a wide pointer, he says) is moved into show, used to make a new String, dropped at
    the end: the original puzzle still usable. Yay.
  - References to types are their own types: you can implement traits for `&T` / `&mut T`; references can have a
    different set of traits than the things they reference.
- (note: the course's `example/puzzles/src/lib.rs` holds this exact code: Default, PartialEq with to_lowercase,
  `From<&Puzzle> for String`, `show`, `blah`, `PuzzleType` with Clone + Copy.)

## 5.2.11 Lesson 2.11 - Exercise: Traits (10:20)
- Pause, do it, come back.
- 1: the code fails because `Cake` doesn't implement Debug: `#[derive(Debug)]` on the enum; `cargo run`: "What a nice
  Spice cake!" (`admire_cake` uses the debug representation). He expected `Cake::Spice`; it printed just `Spice`.
  Don't rely on exact debug representations: no guarantee (may be fully qualified, may change between editions); for
  something you can count on, implement it manually (Display).
- 2: uncomment the match; `cake` was MOVED into `admire_cake` (taken by ownership, Cake not Copy). Make Cake Copy so
  the call copies: derive Copy; the IDE hints Copy is a subtrait of Clone (parent traits needed) -> `#[derive(Debug,
  Clone, Copy)]`. Run: "Great, let's spice it up!"
- 3: uncomment the println: Party needs Debug and Default. `#[derive(Debug)]` on Party. Default manually: deriving would
  give false, 0, and enums have no default unless implemented ("not even derivable", "all sorts of wrong"). He copies
  the given value with column selection; `impl Default for Party`, then the IDE's "implement missing members" (Cmd+.
  on Mac) generates `fn default() -> Self`; the boilerplate body is not wanted; paste the value and change `Party` to
  `Self` (more idiomatic inside an impl; sugar for Party). Run: pretty debug of Party: true, 8, Chocolate.
- 4: struct update syntax: `Party { cake: Cake::MapleBacon, ..Default::default() }` - the customized values first, then
  `..Default::default()` with NO trailing comma ("one place where you can't use it, really annoying"): a comma there
  breaks it; usually a list allows a trailing comma, but this is not a list. Run: "Yes! My party has my favorite
  MapleBacon cake!"
- 5: parties are equal if they have the same cake. He uncomments the code first (other party: not at a restaurant,
  235 people, MapleBacon). `impl PartialEq for Party` via the IDE's boilerplate (or copy it from the docs): don't care
  about restaurant or people: `self.cake == other.cake`. `cargo run`: an error - he missed a step: cakes themselves
  can't be compared -> derive PartialEq on Cake (the derived one is fine: Chocolate == Chocolate ...; Party couldn't
  derive it because only the cake counts). Run: "Your party is just like mine!"
- The challenge (From<Party> for Cake, then From<&Party>) is yours.

## 5.2.12 Lesson 2.12 - Creating Errors (8:28)
- A lot to say about errors; hear different approaches: after this section watch Jane Lusby's 2020 RustConf session
  "Error Handling Isn't All About Errors" (link in the ultimate_rust2 README, exercise section).
- Making your own error type for a library you intend to publish: things to remember, numbered:
  1. Errors should be ENUMS. Anything implementing the Error trait can be an error (an error struct is possible) "but
     just don't"; the rule saves grief. Example `PuzzleError`; "Error" in the name is optional but helps when not
     obvious.
  2. Group errors as variants of AS FEW ENUMS AS MAKES SENSE. Two conditions (WontFit, MissingPiece) in one enum; add
     variants as you discover errors; something significant should justify a second error type; many variants is no
     reason to split. `std::io::ErrorKind`: file, socket and pipe errors grouped (similar enough); integer errors are a
     separate enum (no sense grouping them with IO). Think hard about grouping; don't fear a long list.
  3. Only return YOUR errors from your public library. If your puzzle library uses someone's fractal library to make a
     pretty image and it returns a FractalError: don't pass it to your users; convert it into a new PuzzleError
     variant. Passing through external errors (a) lets the dependency break your public API, (b) stops you changing
     your backend without breaking your API. Exception: standard library errors may make sense to pass straight
     through (an io::Error from opening a puzzle file), or not: judgment.
  4. Make the enum NON-EXHAUSTIVE: `#[non_exhaustive]` above the enum. Users can't match without a wildcard, so the
     match without one won't compile - good: otherwise every new variant breaks their code; breaking code upsets users
     and forces a MAJOR version bump although you only added a feature or fixed a bug. Users must always add a default
     arm; you can add variants without breaking anyone.
  5. "The big one": implement Debug, Display and Error, IN THAT ORDER: Error is a subtrait of Debug and Display (must
     implement both to implement Error). Debug: derive it ("one down, two to go"). Display: not in the prelude: import
     `Display` and the `Formatter` struct from `std::fmt`; `impl Display for PuzzleError`; one method `fmt` taking a
     mutable reference to a Formatter; inside he does `use PuzzleError::*;` (bringing all of an enum's variants into
     local scope is "one of the three times it is okay to use an asterisk in a use statement"); a match, each arm
     writing a different string with the formatter. Error: import `std::error::Error` (not in the prelude), `impl Error
     for PuzzleError {}` - no required behaviour. "You'd think there would be a derive macro... no, there isn't. No
     idea why not."
- Recap of the five on the full code. Step 5 is a lot of work; without it, concise but not a usable error.
- 5b: use `thiserror`. Add it to Cargo.toml `[dependencies]`. `use thiserror::Error;` - a derive macro implementing
  Display AND Error; `#[derive(Debug, Error)]`. Then `#[error("...")]` annotations on each variant give the Display
  string: `#[error("Piece {0} doesn't fit!")] WontFit(u16)` - numeric indices in braces substitute tuple data; for an
  anonymous-struct variant, the field name in braces. Side by side: 5 vs 5b functionally identical. Advice: do 5b
  unless you have special needs and must implement things by hand.
- (note: `example/puzzles` has both versions, thiserror 1.0; today's cache holds thiserror 1.0.69 and 2.x: both run.)

## 5.2.13 Lesson 2.13 - Handling Errors (11:44)
- Handling errors in an APPLICATION. Refresh: `enum Result<T, E> { Ok(T), Err(E) }` - Ok wraps the value we want, Err
  some error type (made in the last section).
- Non-recoverable (no way to proceed sanely): the nuclear option, `panic!("message")` crashes the program. `expect` on
  an Err calls it under the hood with your message; `unwrap` the same without a message. Panic only when certain there
  is no other reasonable option ("why are you crashing the program?"). LIBRARY authors should never panic if they can
  possibly avoid it, nor call expect/unwrap. Applications may panic when appropriate, still the last resort. Don't try
  to catch panics (defeats the purpose), unless doing something exotic like writing a testing framework.
- Recoverable: handle it or return it.
  - `if let Err(e) = ...` - super useful when you care more about the error than the success value: if the pattern on
    the left matches, its variables are bound for the block; here print a warning and continue.
  - A default value on error: a `match` handling both arms returning the same type; e.g. can't load the saved score
    from disk: don't care why, score 0. Many such cases: Result's helper methods (read Result's docs): this match =
    `unwrap_or(0)`.
  - Don't know what to do: return it to the caller. `fn poem() -> Result<String, io::Error>`: each fallible call in a
    match that unwraps Ok or re-wraps and returns the Err. So common it has syntax: the QUESTION MARK operator, also
    called the TRY operator (began as the `try!` macro in Rust 2015). Strip the match, put `?` after the call: same
    thing: Ok -> the inner value; Err -> return it from the function. Chains nicely: `optimus.stand()?.transform()?
    .rollout()?.chase()?` (made up): happy path each call's value gets the next method; unhappy path returns early; any
    `?` may return a TransformerError or the chain yields a Vehicle. Compare the old `try!(try!(try!(...)))` nesting
    ("oof"); the long match form with intermediate variables isn't bad, just long and repetitive. "Systems
    programmers can have nice things too."
- Multiple error types. Library: handle any error that isn't yours and convert it to a variant of your error (with
  your own match); `?` for your own errors flowing up and down your call stack. Application: not limited to one type:
  traits. The manual way has many pitfalls: skip it; use the `anyhow` crate (competitors eyre and snafu; anyhow
  "the most mainstream choice right now"). Plus the puzzles library as a dependency (code in the repo's example dir).
- main.rs: `use anyhow::Result;` (does the right things with the Error trait and generics, works with any error),
  `use puzzles::Puzzle;`, `use std::fs::File;`. `fn get_puzzle(filename: &str) -> Result<Puzzle>` - anyhow's Result
  hard-codes the error, so only the Ok type. `File::open(filename)?` - io::Error implements Error, anyhow accepts it.
  `use anyhow::Context;` - context methods on Result add context to errors (like `expect`, without the crash, with
  more sophisticated handling): `.context("...")`; `.with_context(|| format!("couldn't open the puzzle file {}",
  filename))` - the closure runs only on error (no allocating/formatting on success). Then `Puzzle::from_file(fh)
  .context("couldn't convert data into a puzzle")?` (returns Result<Puzzle, PuzzleError>): two error types, IO and
  Puzzle, both passed up with context. `Ok(puzzle)`.
- `fn main() -> Result<()>` - main may return a Result because Result implements the TERMINATION trait; anyhow's Result
  wrapping unit. `let puzzle = get_puzzle("puzzle.dat").context("Couldn't get the first puzzle")?;` print the name.
  Nobody handles the errors: all passed out.
- Run without puzzle.dat: first build pulls more dependencies (why some avoid such crates: longer first compile,
  slightly bigger binary; but convenient). anyhow prints the output because main returned its Result: "Error:" the
  outermost context (Couldn't get the first puzzle); "Caused by:" the chain: couldn't open the puzzle file
  puzzle.dat (with the inserted file name), then "No such file or directory" taken from the io::Error's Display. Traced
  from the highest level to the lowest.
- With a puzzle.dat: no recompile, less output: same top error; then couldn't convert the data into a puzzle; because
  "Missing a piece" ("why is it always that one piece?").
- Bonus: nightly Rust plus the right environment variable gives the backtrace, hard to get otherwise without
  crashing.
- (note, real run: on Windows the io error reads "The system cannot find the file specified. (os error 2)". The
  backtrace no longer needs nightly: anyhow 1.0.105 on stable 1.96 prints "Stack backtrace:" with RUST_BACKTRACE=1,
  because std::backtrace has been stable since Rust 1.65.)

## 5.2.14 Lesson 2.14 - Exercise: Errors (7:50)
- `exercise/errors` (package name `aquarium`): main.rs says start in lib.rs. Pause, do it (as far as you can), come back.
- 1 (lib.rs): `pub enum DolphinError { Hungry, TooYoung, LongName }`. The five guidelines ticked: (1) an enum, (2) one
  enum makes sense, (3) no foreign errors exposed, (4) `#[non_exhaustive]`, (5) take 5b: thiserror's Error derive does
  Display and Error. Cargo.toml already has thiserror (and anyhow). `#[derive(Debug, Error)]` (Debug separately) - no
  autocomplete, so he types `use thiserror::Error;`. Display needs a description per variant: `#[error("The dolphin is
  hungry")]`, `#[error("The dolphin is too young")]`, `#[error("The dolphin's name is too long and annoying to
  say")]`. `cargo build --lib` (just the library, not running main): builds.
- 2a (main.rs): uncomment `play_time`; bring anyhow's Result in (the IDE autocompletes and adds `use anyhow::Result;`);
  return `Result<Vec<String>>` - the Strings are successful outcomes of the tricks.
- 2b: two-line way: `let response = dolphin.say_your_name()?;` then `responses.push(response);` (the `?` unwraps or
  returns the error). 2c: one line: `responses.push(dolphin.flip()?);` - shorter, keep that style. He first forgot the
  `?`: pushing a Result onto a Vec<String> would not compile ("expected String, found Result"); the `?` goes on the
  outside of the call, on the value. 2d: `responses.push(dolphin.shake_hands()?);`
- `cargo run`: a problem: an unclosed angle bracket `Result<Vec<String>` -> add `>`. Then he takes a `?` off once more
  to show the error: expected String, found Result. Put it back, run: the loop over the dolphins; most can't perform
  (name too long, too young, too hungry) but Devin is old enough, short name, not hungry: says his name, flips, shakes
  hands ("he doesn't have hands... whatever, dolphins").
- The challenge (main returns a Result and uses `?`) is yours.

## 5.2.15 Lesson 2.15 - Unit Tests (10:40)
- Unit testing = testing small units of code. Example: `snuggle` in lib.rs. Where do the tests go? Idiomatic place: their
  own sub module at the bottom of the same file as the code being tested; convention: inline (curly braces right after
  `mod`), not a separate file. The sub module is typically called `test`.
- Left like that it would be compiled into the library; we do not want to ship test code (only compile and run
  locally or in CI). So `#[cfg(test)]` ("config"): the config attribute controls conditional compilation of the item
  it applies to; with `test` it is compiled only when running tests.
- Access: one of the three situations where a `*` wildcard import is idiomatic: `use super::*;` so everything above in
  the file is in scope.
- The three parts of a test: (1) the `#[test]` attribute - tells cargo the test runner should run this function; (2)
  the signature - may be private, any name, no parameters, returns nothing or a Result (later); (3) the body:
  `assert_eq!(snuggle(2), 16);`.
- Only three assert macros: `assert_eq!` (two arguments of the same type implementing PartialEq; fails if not equal),
  `assert_ne!` (ne = not equal; fails if equal), `assert!` (you do the comparison yourself, give it a bool: true passes,
  false fails) - covers all other logical conditions.
- Panics: a panic fails the test unless the test is marked `#[should_panic]`, then panicking passes. Attributes stack;
  order does not matter. Example: a test that panics, marked should_panic.
- Run: `cargo test` (the code is in the repo's examples directory, project `hello`). "Rust has made testing a first
  class part of the language ... systems programmers can have nice things too" - though he wishes for a better output
  format.
- Reading the output: first two lines = compiling hello in test mode, how long it took. Sections: each begins with one
  of cargo's bold green words, right-aligned to column 12 (so the start of each section looks indented, "sort of
  weird"). First line of a section = the path of the compiled test binary (you can run it on its own and hook a
  debugger to it). Second line = how many tests will run. Then one line per test: `test`, almost the absolute path to
  the test function (missing the library crate name "for some reason"), `...`, the result. All tests of the library
  crate are in this one section; tests in the binary crate would be in a separate section.
- Two definitions of "crate": (1) people talking to people: crate = PACKAGE (zero or one library + any number of
  binaries); (2) the Rust language and cargo: a crate = a library or a binary, each its own crate even inside one
  package. The module system, cargo's test output and official docs use definition 2. He says "package" for 1 and
  "crate" for 2. Picture: the rounded box = the package; inside, 0 or 1 library (a crate), any number of binaries
  (each a crate). "Hey, did you hear about this cool crate?" = definition 1.
- Every crate (definition 2) gets its own section. Last line of a section = the summary: `test result:` the overall
  result for this crate (he wishes it said it was the library), counts of the statuses, the time.
- One special section: doc tests. Cargo finds tests in the LIBRARY's documentation and runs them ("sorry, binaries, no
  doc tests for you"). Convention: in an `# Examples` section, code fenced by triple backticks; written as if inside a
  test function in a binary outside the library. A `# ` (hash surrounded by spaces) line before the `use` = hidden from
  the docs but needed to run. The rendered docs show the other two lines, syntax highlighted, no use line. In the run:
  `test` then the FILE name, then the documented item (snuggle), then the line number of the example.
- Tests returning a Result: the success type is ignored, so `()`; `ParseIntError` as the error type (the only one in
  this test); anyhow's Error would work too. Why: so you can use `?` in the test. Remember the `Ok(())` at the end.
- A failure: the built-in parsing cannot parse the word "four" into a number. More output: a red FAILED on the test's
  line; a `failures:` header, a blank line, a header for the captured stdout; the captured output - the only useful
  line is the error itself; another `failures:` header listing the failed test again (redundant); the summary. Any
  failing test fails the whole run. NOTICE: no doc tests section - Rust tests fail fast by default, stopping after the
  first section with a failure. Last, the odd line: its first half repeats that a test failed; second half suggests how
  to rerun failing tests faster - he recommends instead giving the test path to `cargo test` and running just the one
  test you are working on.

## 5.2.16 Lesson 2.16 - Integration Tests (2:26)
- "Way quicker than unit tests" - lots of overlap. First: a `tests` directory at the root of the project, at the same
  level as `src`. Every Rust file in `tests/` is searched for tests; he makes `anything.rs`.
- Import from the hello library: `use hello::snuggle;` (the only thing there). Usually an integration test tests a
  bunch of functions and structs TOGETHER - the integration of multiple components; with one function it looks like a
  unit test.
- Same `#[test]` attribute, same signature, same assert macros.
- Output: "remember the indentation is backwards". The integration test section sits BETWEEN the library section and
  the library doc-test section ("doesn't make a lot of sense to me"). Only new thing: the name of the integration test
  file is hidden in the section's first line (`anything`).
- Testing a binary: convention - put the absolute bare minimum in the binary, everything possible in the library, even
  in a private project you will not publish. The binary maybe handles command-line arguments, then calls the library;
  so small that it needs no test. If you really want to test it: `std::process::Command` to run the compiled binary
  in a subprocess and check whether it worked. "That's it for integration tests."
