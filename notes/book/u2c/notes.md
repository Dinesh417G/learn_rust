# Book 20 notes: Ultimate Rust 2, Module 2 lessons 2.17-2.23 + Module 2 review (items 5.2.17-5.2.25)

Every point of each captured video (audio at 1.75x, transcripts in the gitignored `ardan/capture/5.2.x`), in the order
Nathan says it. "(note: ...)" = where today's Rust differs or what the real runs checked. Plan: `notes/book/u2_plan.md`.
Quiz 5.2.25 not opened (the student's).

## 5.2.17 Lesson 2.17 - Benchmarks (6:29)
- "Touch on benchmarks just a little bit": a more advanced topic, a short introduction. Rust has a built-in way to
  benchmark, but it is not really finished: only in the nightly compiler, folks don't use it a whole lot yet. So
  CRITERION instead: "how everybody does their benchmarking right now". Really powerful, more involved than regular
  testing; he hand-waves some of it, circle back to Criterion's documentation.
- Cargo.toml: a `[dev-dependencies]` section. Development dependencies are compiled for development subcommands like
  `cargo test` and `cargo bench`, so you can use extra libraries for tests or benchmarks that don't get compiled into
  your release product. `criterion = { version = "0.3", features = ["html_reports"] }` - instead of just the version, a
  list of features to enable; only one: the ability to generate HTML reports.
- `[[bench]]` section: why two square brackets? TOML syntax for sections you can have more than one of: one bench
  section per file you put benchmarks into. `name` = the name of the Rust source file holding that set of benchmarks;
  `harness = false` disables the built-in benchmarking functionality so Criterion can do it.
- A `benches` directory at the root of the project, like integration tests' `tests`. He creates `snuggle_speed.rs`;
  the file name must match the bench name in Cargo.toml.
- The benchmark file (hand-wave most here; lots of features, only the basics): import everything at the top. The
  benchmark function can be named anything but must accept a mutable reference to a `Criterion` struct. Call
  `bench_function` on it with a name (shows in the output, key for the stored statistics) and a closure taking a
  bencher; inside, call the bencher's `iter` method with another closure taking no arguments that calls `snuggle`.
  Wrap any literals in `black_box` to prevent the compiler from clever optimizations that fold the call away. Then
  some Criterion macro stuff (`criterion_group!`, `criterion_main!`) generates the code to make it work.
- Why all the trouble? Pretty reports that tell whether we're making things faster or slower: the whole point.
- `cargo bench` ("naturally"). A whole bunch of output; slow in real time: besides compiling Criterion's
  dependencies, each benchmark has a warm-up period of 3 seconds and a measurement period of 5 seconds. Again a
  section beginning with an indented `Running` line naming the exact binary; then the statistics: the bold one is the
  important one: snuggle(2) takes about two nanoseconds. Outliers in the statistics are categorized and listed. The
  fewer other things running on the computer the better; many outliers usually means too much in the background
  ("like maybe you're streaming video for an online course").
- Don't benchmark on public CI servers: super noisy, statistics all over the place. For benchmarks in CI, hook up a
  custom runner on dedicated hardware that runs one benchmark job at a time.
- Results stored in the target directory; change the code and see the effect. First run: the multiplication
  implementation. Then addition in a loop: he expected slower - "almost 10% faster". You never know what the compiler
  does to optimize. Recommendation: start with idiomatic code, identify something slow, write the benchmark, then
  optimize and measure.
- Bit shifting (same as multiplying by 8): he thought loop slowest, shift fast. Shift faster than multiplication but
  still slower than looping addition. "Who knew?" This is macOS on an Intel CPU with his Rust version: could be
  completely different on another OS, hardware or Rust version. If performance matters, measure in an environment as
  similar to production as possible (hardware, OS, Rust version, everything you can control).
- HTML reports regenerated every `cargo bench`, stored in `target/criterion/report/index.html`: lots of statistics,
  pretty graphs, a section comparing the previous run with this one (red = loop with addition, blue = bit shift).

## 5.2.18 Lesson 2.18 - Exercise: Testing (8:49)
- No main.rs, straight to lib.rs. Pause, do it, come back.
- 1: the config attribute marks the test module. Why: without it the test code is compiled into your library and
  shipped ("I don't think anyone's gonna call your private test code... there's no way to"). `#[cfg(test)]`.
- 2: bring the library's items into scope: `*` is fine here: of the three times it is okay (idiomatic) to use an
  asterisk in a use statement, this is one. `use super::*;` - since this is the library root `crate::*` would work too,
  but most test code won't be in the root (at the bottom of some other file), and `super::*` always works. Now
  sploosh and splish are in scope inside the test module, which has its own namespace.
- 3: a function `test_the_conditions` (no parameters; could optionally return a Result, he chooses not).
  `assert_eq!(sploosh(1, 2, 3), 4);` `assert_ne!(sploosh(5, 6, 7), 4);` `assert_eq!(sploosh(-100, 1, 2), 99);`
  (-100 is negative; the others don't matter). `cargo test`... "did we forget something?" the `#[test]` attribute:
  not run by the test runner unless marked. Run: error "missing tokens in macro arguments" - he forgot the 99. Run
  again: the top section, `test_the_conditions ... ok`, no doc tests, overall passed.
- 4: `#[test] fn second_test()` with the `assert!` macro (you do the boolean expression): `assert!(splish(100, 10) <
  0);` `assert!(splish(40, 20) > 0);` `assert!(splish(9, 3) == 0);` - remember the `!` to call a macro. cargo test:
  two tests, both ok. He notes the next comment's number should say 5 ("I'll go fix that in the repo").
- 5: a `tests` directory, `tests/more_tests.rs` (more than one file possible; one here). Like unit tests without the
  module stuff: `#[test] fn integration_test()` (no name given). Paste the expression: `assert_eq!(sploosh(splish(-1,
  0), splish(1, 1), splish(3, 2)), 4);`. Integration tests are a separate binary: treat the code as a library: `use`
  it by the LIBRARY'S name - not necessarily the directory's: Cargo.toml's package name is `testing`: `use
  testing::{sploosh, splish};` (braces for several). cargo test: the more_tests section with its exact binary,
  `integration_test ... ok`.
- The challenge (a Criterion benchmark of sploosh(8, 9, 10), then speed it up) is yours.

## 5.2.19 Lesson 2.19 - Logging (7:21)
- Logging is not handled by the standard library: Rust prides itself on supporting std forever, so they are very
  careful about adding anything before they are certain the API will last a long, long time. But there is an official
  library, `log`, the foundation for all Rust logging: all libraries should use `log` for simple logging.
- In the puzzles library's Cargo.toml: `log` (currently the 0.4 series). Five levels, each with its own macro, in
  descending priority: `error`, `warn`, `info`, `debug`, `trace`. The `!` is not part of a macro's name, it is the
  syntax for calling it: import without `!`, call with it.
- At run time the log level is set to one of the five: all messages of equal or higher priority are sent, all lower
  priority skipped. Level error: only error entries. Level debug: debug and above.
- The macro (warn in his example) encodes the level, requires a message, and can optionally take a first TARGET
  argument: `target: value` syntax - macros can define their own custom syntax (they receive a token stream to parse,
  so they can parse anything; a function call couldn't). Without a target it defaults to the name of the module you
  are in, "which is nice". They work like println!: the message is a template string if followed by arguments.
- Library changes: `new` uses the Default trait to get a puzzle, `info!` logs its debug representation, then returns
  it. `from_file` gets an `error!` explaining what goes wrong: the puzzle is always missing a piece.
- Libraries don't run by themselves: the puzzle_game app from the error handling section, as left. Add `log` to its
  Cargo.toml too; import `info` and change the println! in main to `info!` - now through the logging system, not
  straight to stdout. Expand the `?` on the hard-coded failing `get_puzzle` back into a match: intercept the error,
  ignore it, call `Puzzle::new()` instead, to trigger its logging. So: an error! in the library (from_file), an info!
  (new), an info! in the app.
- "So we're all set, right? Wrong!" Run it over and over: never any output. Why? The log library defines a common
  interface (traits) every basic logger conforms to, so simple logging from different libraries and applications is
  compatible: the PLUMBING that interconnects libraries and the applications using them. But pipes in the wall are not
  enough; you need somewhere for the output to go. Libraries use just `log` (just the plumbing). Applications use log
  as well, but must also choose an additional logging library that routes the output somewhere. "The most important
  concept I can teach you about logging in Rust. Lots of people get confused about this." Many choices: stdout,
  syslog, a file, Splunk, a cloud vendor service, a custom application.
- One of the simplest: `env_logger` - reads an environment variable for the level, outputs to standard ERROR. Add
  env_logger 0.9 to puzzle_game; only one thing to set it up: `env_logger::init()`.
- `cargo run`: now we're getting somewhere: the default level for env_logger is error, so only the error. The variable
  is `RUST_LOG`: `RUST_LOG=info` -> all three. The part in square brackets: a timestamp added by env_logger, the level
  (in pretty colours), the TARGET: not customized, so the module the entries came from: the first two from the puzzles
  library's lib.rs (module `puzzles`), the last from the root of the puzzle_game binary (`puzzle_game`). After the
  brackets, the message. The one-line debug representation of the puzzle works well (the line was so long it wrapped
  anyway).
- Ubiquitous, well designed, simple and basic. "Systems programmers can have nice things too." Structured logging,
  context, spans, tracing requests through async code or across threads: look into the `tracing` framework ("if you
  don't know what I'm talking about, you probably don't need it"; hyperscaler-level logging: go look at tracing).

## 5.2.20 Lesson 2.20 - Exercise: Logging (7:17)
- main.rs says start in lib.rs. Pause, do it, come back.
- 1: bring `error, warn, info, debug, trace` into scope from log; `cargo build --lib` should succeed after this step
  and each one after; first add log to Cargo.toml - "doop doop, it's all ready for us" (commented out, uncomment).
  `use log::{error, warn, info, debug, trace};` (copy-paste). rust-analyzer thinks `error` is something else (it is
  the macro; maybe fixed by now, or a different editor). `cargo build --lib`: builds, warnings: imported but unused
  (same as the IDE says); fine.
- 2: `debug!("A new Frog has been created");` "one of the easiest exercises."
- 3: `info!("A Frog hopped, it has {} energy left", self.energy);` - check the build after each step: still warnings,
  fewer.
- 4: `warn!(...)` the frog will go to sleep since he ran out of energy. 5: `error!(...)` the frog is already asleep
  (non-fatal).
- 6: `trace!` that a default value was generated with its debug representation: he believes the macros don't pass
  their values through, so an intermediate variable: `let frog = Frog { ... };` (semicolon now), `trace!("A default
  value of Frog was generated: {:?}", frog);` (takes a reference, like println!), then `frog` as the tail. "Sometimes
  you have to refactor things a little bit to log things about them." Library compiles without warnings.
- main.rs: 7 env_logger in Cargo.toml: "all ready and waiting" (version 0.9). 8: initialize env_logger with the `init`
  function at the top level of the library: no `use` needed - the idiomatic way to call a library function is through
  its parent module; init is in the root, so `env_logger::init();`.
- 9: `cargo run` (new dependencies compile): only "the frog is already asleep" - the default level is error. Lower
  it: `RUST_LOG=info cargo run`: info and above (infos, warn, error). `RUST_LOG=trace`: everything, "a veritable
  rainbow": the debug representation tries to be one line, nice for a log line; the substituted energy values; hopped
  a bunch of times; went to sleep.
- The challenge (`target:` for each call = the function's path, e.g. `Frog::new`) is yours.

## 5.2.21 Lesson 2.21 - Multithreading (8:40)
- Rust has a portable API wrapping native operating system threads: works across any major platform with native
  threads (macOS, Linux, Windows...). Some OSes (smaller embedded ones) have no native threads: this code simply won't
  compile there.
- Simplified refresher: every process starts with a single thread, the MAIN thread; you can launch more. Why not a
  whole other process? Threads are cheaper than processes, and threads in one process can share memory. Historically
  people cared about cheaper and easier communication; then multi-core CPUs. Each logical core processes one thread at
  a time; one CPU switches fast enough to appear to handle several, but really one at a time. Two threads on two cores
  can theoretically run twice as fast, minus the communication overhead. Multithreading = parallel processing:
  spending time processing on multiple CPUs at the same time.
- A fully functional example: `use std::thread;` `thread::spawn` spawns the native OS thread; it takes a closure with
  no arguments, executed as the thread's main function. Common practice: just call a function from the closure (not a
  lot of inline code). Whatever the closure returns can be retrieved by the thread that joins it. spawn returns a
  HANDLE; `join` on it pauses the current thread until the joined thread has completed and exited; it returns a
  Result: the value, or an error if the thread panicked. In the trivial example he unwraps and throws it away.
- Threads aren't free: a new thread allocates RAM for its own stack, usually a couple of megabytes. Switching a CPU from
  one thread to another is an expensive CONTEXT SWITCH: more threads per core = more overhead. Still great for using
  CPU and memory in parallel (simultaneously on different cores). If you just want to keep working while waiting for
  disk or network I/O: async/await, much more efficient for concurrently waiting on a single thread; an advanced topic
  outside this course.
- Realistic: cooking spaghetti (with sauce, naturally): three tasks: cook spaghetti, cook sauce, set the table. The
  `kitchen` project's Cargo.toml: log + env_logger for fancy output with timestamps and module information. main.rs:
  import the log macros, the thread module, the time module's Duration. A helper `sleep(seconds: f32)` passing a
  Duration to `thread::sleep` (less typing).
- Inline module `dad`: brings `info` and `sleep` into scope; `cook_spaghetti() -> bool`: cooks for 4 seconds (the thread
  is blocked), reports ready, returns true = success. Runs in the child thread: we look for that bool inside a Result.
  What can a thread return? Anything implementing the SEND trait (more in the channels section).
- Module `mom`: `cook_sauce_and_set_table()`, a series of steps, no return value; called from the main thread while
  dad's runs on the child.
- main: init env_logger; spawn a thread calling `dad::cook_spaghetti`; store the handle to join later. If you don't
  join child threads they are terminated when the main thread exits: bad hygiene; always join and exit cleanly when you
  can. While the OS builds and launches the child in the background, main continues with mom's function: both at the
  same time. When mom's function ends, main hits `join`: if dad hasn't finished, it pauses until he does. A Result
  wrapping a bool; `unwrap_or(false)` returns the true (hard-coded) or ignores an error and returns false. Success or
  failure output.
- More realistic would be CPU-intensive work (computing a fractal, or actually cooking spaghetti), but sleep is an easy
  cheat ("without having to type out a big long algorithm or hook up a hot plate").
- Run at `RUST_LOG=info`: the seconds in the timestamps show real time passing; all info level (the error case only if
  the child crashed - pretty unlikely). Target = the module by default: dad, mom, or main kitchen. Two threads
  parallelized mom's and dad's cooking. "Systems programmers can have nice things too. Man, if it only took five
  seconds in real life."

## 5.2.22 Lesson 2.22 - Channels (10:55)
- So far: start a thread with information moved into a closure, get a return value when it is joined. Now:
  communicating between threads with CHANNELS.
- The standard library has a channel implementation in `std::sync::mpsc`, created by the Rust core developers for the
  part of Firefox called Servo. He doesn't recommend it: a great first try, but after it went into std they realized
  some poor design choices they couldn't fix without breaking compatibility, and the core team won't break std
  compatibility, so it has been stuck there. They re-implemented channels from scratch with a much better design in
  the `crossbeam` library: use crossbeam channels: faster, more efficient, way more features.
- A channel = a ONE-WAY queue threads use to send ONE TYPE of value to another thread. To be sent, a value must satisfy
  the `Send` trait: a marker trait like Copy or Eq, but the compiler implements it automatically for anything safe to
  send between threads. All primitives are Send; most std types are. "If you're the type of genius who implements his
  own inter-thread communication primitives" there is technically a way to implement Send manually; for "us mere
  mortals", rethink the design if the compiler says your thing isn't Send.
- Two flavours. BOUNDED: a fixed capacity; once full, the sending thread BLOCKS on send until a receiver pulls
  something off: a great way to apply BACK PRESSURE (one thread doesn't generate more work than others can handle).
  UNBOUNDED: grows indefinitely ("well, until you run out of memory and crash anyway"): great for bursty loads if you
  are confident they'll never run you out of memory.
- Both can have multiple receivers: only one receiver gets a sent value, which one is undefined. Multiple senders:
  whichever sends first gets its item in first. Multiple senders and receivers at once. But the flow goes ONE way: for
  bidirectional communication use multiple channels, carefully: a CYCLICAL flow can DEADLOCK - e.g. two threads each
  fill the other's bounded channel and block waiting for capacity: neither can get unblocked to receive. Keep channels
  flowing in a DIRECTED ACYCLIC GRAPH.
- `cafeteria` project: crossbeam in [dependencies]. A cafeteria worker per thread converting lunch orders into lunches.
  Only unbounded channels (confident we won't make enough lunches to run out of memory); a realistic program would
  typically use a bounded channel with a reasonable size. `Receiver` and `Sender` (he calls them traits; used in the
  worker's signature). Imports for spawning threads and sleeping for a Duration.
- `enum Lunch { Soup, Salad, Sandwich, HotDog }`. Orders are borrowed string slices, converted to Lunch variants and
  sent back over the return channel.
- `cafeteria_worker(name: &str, orders: Receiver<&str>, lunches: Sender<Lunch>)`: run by each child thread; a name to
  recognize each worker; the receiving side of the orders channel; the sending side of the lunches channel. The body is
  a for loop: the receiving end implements IntoIterator and PAUSES until something is received; when the channel is
  closed the loop ends, execution falls off the end of the function, terminating the child thread: the main thread
  triggers clean termination of the children by closing channels.
- Print who received what. The match: (1) on an immutable reference `&order`, not `order` itself - this match would
  move the value into the expression and he wants to use `order` again afterwards; (2) MATCH GUARDS: like a mini if
  expression: `if` + a boolean expression with access to the pattern's bound variables, between the pattern and `=>`.
  A valid identifier is a pattern matching anything and binding the whole thing (that's `x`). Soup if it contains
  "soup", etc.; a wildcard gives a hot dog: order something not on the menu, like cake, you get a hot dog.
- A loop once per character of the order, sleeping 0.1 s each: preparation time proportional to the order's length.
  Print who sends what. `lunches.send(lunch)`: on a full bounded channel this would block; unbounded returns
  immediately. It returns a Result: an error if the channel has been closed: `is_err()` in an if, break out of the loop
  (terminating the thread). "Better safe than sorry."
- main: `channel::unbounded()` returns a tuple (sender, receiver): `tx` = transmitting, `rx` = receiving. A turbofish
  could give the type, but the worker's signature lets the compiler infer it. Clone the receiver (two workers ->
  two receivers for the same channel). The lunches channel likewise, cloning the SENDING side. Spawn two workers, Alice
  and Zack. Send four orders in quick succession: polish dog, caesar salad, onion soup, reuben sandwich: print the
  order, `send` it, ignore any error. Then immediately `drop(orders_tx)`: doesn't affect what's in the channel, but once
  empty, a channel with no sending side closes itself and the receiving for loops exit.
- `drop`: "does exactly what it says". Fun fact, its actual implementation: takes ownership of a value of type `T`
  (literally any type), named with a leading underscore (silences unused warnings), and does absolutely nothing with
  it; at the end of the empty block it goes out of scope, so the compiler drops it. "Fun stuff, huh?"
- Then loop receiving all lunches, print their debug representation, join the children, exit cleanly. "Easy peasy."
- `cargo run`: no need to walk line by line; the output can differ between runs depending on timing. In his run the
  main thread sent all four orders before either worker started receiving, and Zack and Alice each received some.

## 5.2.23 Lesson 2.23 - Exercise: Threads & Channels (13:52)
- Pause, do it, come back. Helpers: `sleep_ms` (shorter to call; he says it takes a float - it takes a u64), and
  `expensive_sum` (used soon).
- 1: `let handle = thread::spawn(move || expensive_sum(my_vector));` - technically a closure that captures nothing
  needn't be `move`; he always uses `move` so he doesn't have to come back and fix it after a tweak. (It does capture
  my_vector.) Returns a JoinHandle. Run: main prints letters a..f every 200 ms (1200 ms); expensive_sum sleeps 500 ms,
  prints "just about finished" in the middle (between c and d), then computes (really quick).
- 2: uncomment; `let result = handle.join();` (the whole Result: success = a number, error = something we don't care
  about). Get the i32: main doesn't return a Result, so no `?` (not changing main in this exercise): the old-fashioned
  way, `let sum = result.unwrap();` - crashes on an Err variant, fine: it only errors if the thread crashed (pretty much
  out of memory - you'd have other problems). Run: "The child thread's expensive sum is 20": info passed to the thread
  at the start, back at the end - the easy part.
- 3: channels pass values while the threads run. Remove the block comment's `/*` and `*/`; saving reformats it
  (format on save). `tx`/`rx`: traditional abbreviations for transmit (another word for send) and receive.
  Destructure: `let (tx, rx) = channel::unbounded();` (a tuple of the two). A turbofish could say the type if
  ambiguous; it isn't. `let tx2 = tx.clone();` showed an error at first ("not enough info for the channel's type")
  - it was just not saved yet: once saved, the compiler sees `&str` being sent; error gone.
- 4: examine thread A and B: A (move closure) sleeps 0, sends "Thread A: 1", sleeps 200, sends "Thread A: 2", falls off
  the end (the thread ends; joined if someone calls join). Main sleeps 100 ms before spawning B, which does the same.
  Expected A1, B1, A2, B2: `cargo run`: letters, the sum, then A1, B1, A2, B2. Increase A's first sleep so both B
  outputs come first: needs at least 300 ms (100 + 200); to be safe 1000 ms, even if the CPU is busy. Run: "sometimes
  I hit this error": every once in a while `cargo run` just crashes - VS Code, the Mac, or that Rust version, not sure
  if even cargo or Rust. Then B1, B2, A1, A2. Play with it: add something in main, watch the threads running at the
  same time.
- The receiver as an iterator: convenient until the channel closes; it closes automatically once all senders are
  closed (both threads finish, their senders go out of scope), then the loop stops pausing and finishes. That is
  IntoIterator ("remember that?"). Other methods avoid looping forever (look at it once...): see the docs.
- 5: forgot to join A and B: bad hygiene. At the end of main, child threads are simply killed; here they were already
  finished so not that unclean, but returned values would be ignored. `handle_a.join()`, `handle_b.join()`: join
  returns a Result; unused -> warning "unused Result that must be used". Option 1: `.unwrap()` (crash on error; the
  value is the unit type, nothing, safe to ignore). Option 2: `let _ = handle_a.join();` - an underscore = I'm ignoring
  this; any name starting with an underscore works (`_ignored_result`), but with one you usually just write `_`.
  Warnings gone.
- The challenge (two child threads each with a receiving end; main sends values, drops tx, joins) is yours ("So I'll
  go do the challenge" - he means you).

## 5.2.24 Module 2 Review (PDF, 22 pages) / 5.2.25 Quiz
- A study guide for all of Module 2 (lessons 2.1-2.23), one page per lesson: a summary paragraph, Key Takeaways, Key
  Concepts. No page for 2.6 (the publishing placeholder). The PDF repeats the course's numbers (Clippy "over 450").
- Points it adds or words differently: cargo publish "verifies the package (checks for uncommitted changes,
  recompiles), checks the version uniqueness, then uploads"; crates.io "at the time of recording" a single global
  namespace; Eq "e.g., required for use as a HashMap key"; Send "a marker trait automatically implemented by the
  compiler"; Black Box "tricks the compiler into believing a value is used in an unpredictable way"; bounded =
  back pressure, unbounded uses heap memory until exhaustion; channel flow "directed acyclic"; "Proper thread hygiene
  requires calling .join() on all handles, even if the result is unused (let _ = handle.join())".
- Slips in the PDF (checked against the videos): it writes "cargo format" (the command is `cargo fmt`) and "noDeps"/
  "cargo doc noDeps open" (`--no-deps --open`); "nvlogger" for env_logger (a transcription of the spoken name);
  "nvlogger::init()" for `env_logger::init()`; the 2.11 Traits page's summary paragraph is a copy of 2.12's errors
  summary (its takeaways are right); the unit test module "typically named tests" (Nathan: `test`); "use testing::{splish,
  splush}" (sploosh); the 2.22 page calls crossbeam "the recommended, superior implementation" (matches) and its last
  takeaway is cut mid-sentence ("until a value arrives or the channel").
- Quiz 5.2.25 not opened (the student's).
