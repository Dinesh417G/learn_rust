# Ultimate Rust Best Practices, Modules 2-3 + outro (items 4.2.1-4.2.8, 4.3.1-4.3.6, 4.4.1, 4.5.1): every point

Source: captures `ardan/capture/4.2.1` ... `4.4.1` (2026-12-09, 1.75x, audio only, all clean) and the review PDFs
(`ardan/capture/4.2.8`, `4.3.6`, `4.5.1` README.txt). Teacher: Herbert Wolverson. "(note: ...)" = what a real run on
this PC (rustc 1.96, clippy 0.1.96, rayon 1.12, rust_decimal 1.42.1) showed, filled in after `code/ws_run.py`.

## 4.2.1 2.0 Favor Iterators (8:07)
- One of his favourite best practices, and a natural progression: coming from an imperative language you first write
  `for`, `loop`, `while`; as you learn how iterators and data pipelines work you move to iterators. Using iterators is
  frequently the better answer, and why can be a mystery to a new Rust user.
- The carrot: an iterator converts to a stream or to Rayon, often a huge speed-up for very little effort. A good
  reason beyond "Rust users usually do this".
- Example 1: a struct `Row { language, message }` and a table of greetings: English hello, French bonjour, Spanish
  hola, and so on.
  - Imperative: `for row in rows.iter()` (at least not `for i in 0..rows.len()`: Clippy tells you not to), `if
    row.language == "French"` print the message and `break`, so you do not pay for the rest of the loop. Fine, works.
  - Iterator: one statement, three lines once formatted: `rows.iter().filter(|r| r.language == "French")
    .for_each(|r| println!(...))`. Or `.find(...)`, which returns an Option (did it find something?) and is slightly
    less code.
  - The iterator way of thinking: take the collection, filter it, map it if needed, emit what you need. A functional,
    data-pipeline approach instead of "each step in turn". A mindset jump.
  - Timing both: the imperative version found bonjour in 187,500 ns, the iterator version in 62,000 ns. That confused
    him; release mode gave similar improvements. In the assembly: the compiler optimised away most of the search
    because the answer was always the same. The optimiser is more likely to find such optimisations with iterators:
    the intermediate code handed to LLVM is easier to analyse and prove that only one row is ever needed, so it can
    skip building the table beyond that row.
- Chaining: `zip` (combine two iterators, an item from each), `chain` (everything from this source, then everything
  from that), `fold`, `reduce`, `map`, `skip`, `nth` (the nth element), every other element (`step_by`).
- Example 2: the deliberately inefficient prime finder from Foundations: for every number, does every number in a
  range match the predicate (`(2..=n/2).all(|i| n % i != 0)`).
  - Imperative: `for n in 2..max`, check each: 17,984 primes in 1.09 s.
  - Iterator: make a range, `filter` it, then the built-in `count()` (count, sum, min, max are all there). No speed-up,
    same speed, but less code, and the intent reads: with this range, filter, count. (Maybe because he has used Rust
    a long time.)
  - The magic: as in the end of Foundations' threading section, an iterator converts to a parallel iterator with
    Rayon: `into_par_iter().filter(...)` spreads across all CPUs; the same calculation took 0.1 s. Imperative code
    would have to be divided into chunks by hand: longer, harder to read.
- `.iter()` vs `.into_iter()` look alike but are not the same (he thinks the naming should be cleaned up):
  - `iter()` iterates non-destructively: you receive a reference to each item; the original is still there.
  - `into_iter()` converts the collection into an iterator, moving everything out: the original vector is destroyed.
    `let v = vec![1, 2]; v.into_iter().for_each(...)` and then using `v` again does not compile.
  - Use `iter` when you keep the data and use it again; `into_iter` when this is the last time you look at it.
- The biggest jump from "writing Rust" to "writing Rust as Rustaceans" is thinking in iterators and piping data from
  one operation to the next. Nothing wrong with imperative code when it expresses the job better; when the job is
  "here is data, filter, adjust, accumulate / sum / count / do something for each", iterators are a good fit and
  easier to read.

- (note, `iter_*.out`: find_row: imperative 25-33 us, filter 3-5 us, find 3-4 us, but the imperative loop is also the
  first to print; run again last it took 4.6 us: the gap is mostly the first println!. Primes below 200,000: 17,984;
  debug 5.1 / 5.0 / 0.7 s, release 0.95 / 0.95 / 0.16 s (imperative / iterator / Rayon, 12 threads). E0382 for v after
  into_iter; the compiler's help suggests `v.clone().into_iter()`.)

## 4.2.2 2.1 Minimize Cloning (Cloning Can Be a Code Smell) (2:16)
- A code smell is like smelly underwear: if it smells, consider treating it. Stinky code might be bad code or just
  difficult code; not a guarantee.
- `clone` is the number one code smell in newcomers: that function wants ownership and does not give it back, I still
  need the value, so I spin off a clone and send it on its way.
- Types designed to be cloned are no smell: `Arc`, `Rc`, a database connection pool. All good.
- A complicated type with lots of data: cloning gets very slow, because clone is a deep copy: everything, all the
  collections inside, a complete copy. If speed matters, do not copy a giant data set if you can avoid it.
- Fixes in order: change the receiving function to take a reference (you keep ownership); if it really needs
  ownership and you need it elsewhere too, use `Arc` / `Rc`: the object owns itself and goes away when the last user
  stops; if each function really needs its own copy (you bifurcate), it is no smell, but put a comment explaining why
  you do something so expensive.

- (note, `clone.out`, release: lend 12 ms, clone + give away ~70 ms, deep clone alone ~39 ms for a million lines,
  Arc::clone 0-100 ns, strong count 2.)

## 4.2.3 2.2 Don't Emulate OOP (5:08)
- Rust is not object-oriented, but gives many ways that look like it: traits look like interfaces, combining traits
  looks like inheritance, `Any` lets you pretend to be a dynamic language (at a speed cost), like Python, not worried
  about types. An illusion: approach Rust as OOP and you give yourself pain and heartache.
- Traits are not the best approach to composition. His story: a Python tutorial for a roguelike game; he wrote the
  same in Rust with very Pythonic code; it worked, but he came out thinking Rust is terrible and never wanted to touch
  it again. A wise person on Discord showed him the better way and he tried again.
- The OOP habit: an employee "implements name", "implements address", "implements salary" as traits. It works, until
  a function needs both a name and an address: either a new trait requiring both (messy) or a function using `Any`
  to downcast and check it also implements the address trait. Slow, nasty to read, not Rust any more: "Java 1.0 with
  a Rust editor open".
- Favour composition: attach structures to a structure. Not a trait for "has a name" but a struct that is a Name, a
  concrete type (a name is a thing). Name may implement traits for generic work, but the employee has a name or not:
  `Option<Name>`, or with a trait, `Option<impl Name-like>`.
- Then the borrow checker is not miserable: a method on the employee with `&mut self` reaches down into name,
  address, salary and changes things. Logic attached to the name that needs the address ties you in a knot: the name
  must downcast to find out if this employee is also an address; convincing the borrow checker that you may mutably
  borrow one part of yourself and then another gets very hard.
- Think top down, in ownership: the employee has a name, address, salary; the department has employees; the company
  has departments. Compose; do not build the clever OOP trees learnt in college.
- Nothing wrong with OOP: a great paradigm, very useful for GUIs (he has wished for it writing GUIs in Rust). It is
  not there; you can emulate it to an extent; Rust is not the best tool for it. Use the tool that fits the job.

- (note, `oop.out`: the Any-downcast version works; composition with relocate(&mut self) changes name, address and
  salary in one method. Two field borrows (`&mut e.name`, `&e.salary`) compile; the same through getters
  (`e.name_mut()`, `e.salary()`) is E0502.)

## 4.2.4 2.3 Favor Small Functions (3:21)
- For code design he recommends The Pragmatic Programmer (20th anniversary edition; almost everything still true; it
  coined "don't repeat yourself") and Code Complete (Microsoft Press; C++, but nearly all of it applies to Rust).
- Keep functions small. Not every language inlines as well as Rust. Inlining: the compiler sees a function used once
  or a few times, or a very short one, and removes the call overhead (push variables to the stack, jump, jump back)
  by copying the body into the caller. Rust is excellent at deciding when; with link-time optimisation (LTO) even
  better. So no excuse for giant multi-screen functions "for performance".
- A short function (half a screen to a screen) is easier to read: you see what it does without scrolling.
- Easier to test: one job, one or two branches, less to test, more certainty you covered every possibility.
- Easier to compose: in iterator pipelines, filtering with a one-line closure or a link to a short predicate function
  beats something complicated; filtering twice with two small functions costs nothing noticeable: Rust inlines and
  expands them in place.
- The compiler optimises small functions better, especially pure ones (no state changed outside: input in, output
  out); occasionally the call becomes a constant if nothing changes.
- Small functions, well named, so their purpose is obvious: maintainable code you understand in six months, and you
  see why you came back (probably something broke).

- (note, `small.out`: rustc --emit asm, opt-level 0: layer_height_um and is_recoat_check defined, 3 calls, 2,767 lines;
  opt-level 3: only main left, 0 calls, 587 lines, `addl $200000` = 5000 x 40 worked out at compile time.)

## 4.2.5 2.4 Clever Code (5:23)
- Many Ardan students come from Go, where the saying is "don't write clever code": not "don't be clever", but write
  code you can look at, understand and explain; do not skip steps.
- Rust is a clever language with many ways to do things; easy to pat yourself on the back for something extremely
  clever and fast. His rule: do not write code you cannot explain.
- A superb optimisation: benefit everyone, wrap it in a library, document it well, make the library not overly
  clever to use, so anyone on the team or later can use it. Document your cleverness (literate programming, good
  names) so the next person says "ingenious, I see how you got there". Wrap it in a user-friendly facade.
- Rust is low level (your own smart pointers, allocating memory by hand, talking to the OS): you will often need to
  be clever. Foundations always took the difficult concept, wrapped it nicely, and presented an interface usable
  without being at your genius level of that morning. Easier said than done.
- How not to do it: GIS. Amazing Rust GIS libraries, and soon 5 or 6 definitions of latitude/longitude, none
  compatible, no settled standard, many wrapping other languages' libraries; you write your own (now there are six)
  and `Into` impls between all of them. Everyone was clever ("strong types save the day") but nobody talked to
  anybody about one standard. Closest: the `proj` crate, which projects between the standards; not perfect, compiles
  some C. So: if you write GIS code with lat/lon, offer feature flags to work with existing standard types and an easy
  way to get data in and out. His LIDAR-to-height-map project: the LIDAR library, the coordinate transformation
  library and the great-circle distance library all disagreed on lat/lon. Offer an escape hatch.
- When to be clever: Knuth, "premature optimisation is the root of all evil". Not "write terrible code, profile, fix
  the red part". Write good, solid, readable code you can explain to your significant other in 20 minutes (ideally
  2). Profile, take timings; where a timing is awful, be as clever as you possibly can and make it fast, then wrap it
  so whoever takes your job (or you after six months, or after a bus) has an idea what is going on.

- (note, `clever.out`: three mini libraries (degrees lat-first, radians lon-first, micro-degrees) and a facade type
  Place with From impls; the radians pair read as degrees puts Bengaluru at lat 1.35 lon 0.23 with no complaint;
  through the facade Chennai-Bengaluru = 290.2 km.)

## 4.2.6 2.5 Floating Point Numbers (4:15)
- From Python you may expect `0.01 + 0.02` to give `0.03`. Rust implements standard IEEE 754 floats, where
  inaccuracy is built into how fractional numbers are stored. 64-bit floats are more accurate than 32: his example
  works in 64 bits; add a few more zeros and it fails again.
- Never store money in a float: when balances get large, precision goes and pennies vanish, never to be seen again.
  Floats store an approximation with some precision. Databases have a money type (Postgres does): use it; on the
  Rust side it usually maps to `BigDecimal` (crate `bigdecimal`, pretty much the standard), fixed point: no lost
  pennies, the numbers add up.
- Never compare two floats for equality: they may be very close, one ending in ...0001, the other ...9999; and there is
  sometimes more than one way to represent the same number. Use the crate `approx`: helpers for absolute equality,
  relative equality, equality within a margin; its docs have everything.
- "If you write float1 == float2 you get a compiler warning telling you this is inaccurate; the explanation is
  incomprehensible until you follow the link."
- Porting C code built with fast-math (relaxed accuracy for trig functions etc.): Rust almost never gives the same
  numbers; Rust's should be more accurate, the C version faster.
- If accuracy and precision matter more than speed: BigDecimal or other types; arbitrary-precision numbers (stored
  effectively as strings) go beyond the limits of normal numbers.
- Every programmer of a few years has been bitten by something like adding 1.0 to 199.7 and being surprised.

- (note, `floats*.out`: f64 0.01+0.02 = 0.03, 0.0001+0.0002 = 0.00030000000000000003, 0.1+0.2 =
  0.30000000000000004, 199.7+1.0 = 200.7. One paisa x 1,000,000: f32 9865.224, f64 10000.000000171856, Decimal
  10000.00 (rust_decimal 1.42.1 from the cache; bigdecimal and approx not cached, not run). 5000 x 0.04 mm: f32
  199.99046, f64 199.9999999999945, i64 200000 um exact. No warning on float == from rustc or plain Clippy:
  float_cmp is in clippy::pedantic.)

## 4.2.7 2.6 Platform & Feature Specific Code (6:20)
- 99 times out of 100 Rust works the same on all platforms. Sometimes it is platform- or feature-specific: graphics
  through OpenGL, Vulkan, Metal on Mac. Rust has feature flags and compiler directives that detect the platform.
- First: most libraries handle this for you; and do you need cross-platform at all? Deploying only to Linux: fine to
  use the `nix` crate (POSIX only, some Linux-only features): you lose compatibility you will never need.
- Shipping to end users (not in a browser): Windows, Mac; all works until the one thing Mac does differently, "and
  from experience it's usually Windows".
- Feature flags in Cargo.toml change which crates are available: well documented. Less documented: making it work
  inside your library.
- His preferred approach: multi-file modules (`mod whatever;`). Example from bracket-lib, which he maintains:
  crossterm (text rendering) or OpenGL (graphical), OpenGL native or in a browser through Wasm (a limited profile).
  Directives get gnarly: `#[cfg(all(not(feature = "opengl"), feature = "crossterm"))]`: compile the next line or block
  only if everything listed is true. These backends cannot be true together, so the attributes stack up: a
  combinatorial explosion with many backends.
- Platforms: `#[cfg(windows)]`, Linux, Mac; `unix` = basically everything that is not Windows.
- Build an abstraction layer: export the same type with the same interface from several modules, each module built
  only for its feature or platform; maybe a shared trait they all implement. Flag the `use` too, importing into a
  generic module (the hardware abstraction layer), so there is one `Renderer` type, built concretely in the module that
  matches. Teams can split by platform. It builds for your platform with your flags.
- It does get messy; save complexity by always having a trait or generic type as the interface, and tag whole files,
  not single lines: do not mark this block for Windows and that one for Mac inside a function (spaghetti); maybe a
  whole function. A module "figure out the file path", marked Windows as a whole: file_path_windows, _linux, _mac.
  Binary not bloated; no trouble compiling on a platform where some code does not exist.
- Cross-compiling still works: compiling for WebAssembly sets the wasm flag (`target_arch = "wasm32"`).
- Like everything in Rust: take the complicated thing, wrap it in a simple facade; people not working on platform code
  have one interface; less work, easier teamwork, clearer code.

- (note, `platform_*.out`: one Renderer from three cfg'd files; only the chosen backend's strings are in the exe;
  --no-default-features stops at our compile_error!; --print cfg: windows / unix (linux) / neither (wasm32);
  cargo check --target x86_64-unknown-linux-gnu passes (unix file checked on Windows); wasm32 build 1.69 MB holds only
  the WebGL backend and the browser settings file. Linux-only code without cfg on Windows: E0433 + E0599.)

## 4.2.8 Module 2 Review PDF / 4.2.9 Quiz
- 7 pages, one per lesson 2.0-2.6: summary, Key Takeaways, Key Concepts. Page 1 is headed "Module 1: Tooling" by
  mistake. Quiz not opened (the student's).
- New wording only (all points are above): 2.0 iterators = "what you want to do with the data, not how to loop";
  `.iter()` gives `&T`, `.into_iter()` moves `T` out. 2.1 terms: clone, code smell, deep copy, references,
  smart pointers (cloning an Arc/Rc only bumps a count). 2.2 terms: OOP, traits, composition ("A has a B"), borrow
  checker, idiomatic Rust. 2.3 terms: small functions, inlining (by heuristics), readability, testability,
  composability. 2.4 terms: clever code, readability, maintainability, facade (a pattern: a simple interface hiding a
  subsystem), premature optimisation. 2.5 terms: floating point, precision, IEEE 754, fixed point (`bigdecimal`),
  approximate comparison (`approx`); "avoid `==` between floats". 2.6 terms: cross-platform, feature flags (enabled
  with cargo command-line arguments), `#[cfg(target_os = "windows")]`, `#[cfg(feature = "my_feature")]`,
  conditional compilation, abstraction layer (a trait).

## 4.3.1 3.0 TANSTAAFL (There Ain't No Such Thing As A Free Lunch) (3:58)
- General wisdom collected over the years. Long ago, when the internet was young, on a game-developer forum, a user
  called "Tanstaafl"; he thought it was German; in a one-to-one chat: "No, I'm from New York, it's an acronym: there
  ain't no such thing as a free lunch." Probably true in New York; later he saw it is a programming idiom to keep in
  mind always.
- Rust is fast, paid for with a compiler that is slow compared with other languages; more optimisations = faster
  program, slower compiler.
- Every trade-off in Foundations and his other classes is a trade-off, not a free lunch:
  - developer time spent optimising vs execution time and cheaper servers / data-centre space; or accept more
    execution time and cost to keep developers fast (high velocity). No right answer; your company chooses where on
    the spectrum.
  - readability vs performance (clever code): code gets messy when you dig in for speed; you can spend more time
    documenting it so it stays maintainable; not necessarily a trade of speed for maintainability, but "quite a
    dance" and it takes time. Make sure it is worth going knee-deep into the swamp instead of taking the speed Rust
    already gives over high-level languages.
  - compile time vs execution time: traits, generics and especially macros slow the compiler (more work), but give a
    friendly interface that speeds up your programmers; buying developers a faster computer may be worth it.
- Everything is a trade-off: performance, cost, compile time, development time, cognitive load. Nothing is free.

- (note, `tanstaafl.out`: primes build from clean / run: debug 2.3 s / 10.8 s, release 2.7 s / 2.1 s, release with
  lto = fat + codegen-units = 1: 4.1 s / 2.1 s (no faster, file 222 KB vs 247 KB).)

## 4.3.2 3.1 YAGNI: You Ain't Gonna Need It (4:34)
- Early in his career: a beautiful library, everything sorted out, a week of gold plating, by mid-90s Windows DLL
  standards; interfaces for every way it might be used. Sent to the team; a one-word reply: "YAGNI". Explained as
  another acronym: you ain't gonna need it. They used one function of the 50 or more he wrote. He still felt good (fine
  code), but nobody used it: depressing; it all got deleted (compilers then were not as good at removing unused code):
  very depressing; it sits on a floppy disk in his cupboard.
- Lesson for life and development: focus on what the code needs to do; make the hot path (what you need) first.
- You will brim with ideas: note them down, even document how you could build them: good personal development; but
  the company pays for code it uses. Avoid the "sad panda" moment: 1,000 lines written, two (or three) used.
- For lower-level managers: walk around saying "YAGNI" to junior developers, look wise and grumpy, explain when asked.
- Otherwise you end up writing Windows: one of the most amazing pieces of code, but nothing is ever thrown away;
  calls still there for 16-bit Windows from the early 90s; CreateWindow, CreateWindowEx, "with options", "with options
  Ex": version after version, never removable because 20-year-old code must still run.
- Focus on what you need; finish the project. If your idea is important, talk to the people who will use your code;
  persuade them they want it; then you ARE going to need it: the other way to use YAGNI. Do not invent things just
  because they are cool.

- (note, `yagni.out`: six layer functions, main uses one: rustc warns "function ... is never used" five times.)

## 4.3.3 3.2 Domain Boundaries (4:50)
- In large, especially distributed, systems the bugs are at domain boundaries; and the things that are technically
  not bugs but become integration bugs, because what you thought you expressed is not what the user of your code
  understood. Very common.
- In one of his books he snuck in "doors and corners: that's where they get you" (a line from The Expanse): a doorway
  is a connection between two chunks of code. Team one writes and unit-tests their code: it works. Team two the same.
  Join them: the bugs are where the two connect, because something in the documentation was unclear.
- Especially bad with FFI: a 20-year-old C library whose users know 15-year-old bugs and work around them; unless you
  read e.g. the Linux kernel mailing list you never learn what not to do.
- Partly communication, partly defensive programming: even if you like team two (down the hall, lunch together),
  check the preconditions of all data coming in, and the postconditions of what you send out; document what does not
  work and why. Otherwise integration issues no unit test catches. Integration testing in your pipeline: test both
  modules together, do not only mock each other.
- Boundaries are also where performance problems come from: sharing data through network calls is nearly instant on
  one box via localhost; across several boxes you add bandwidth; calling Go from C/Rust or back costs marshalling
  (much faster now, still a delay); even creating a thread and sending it data. Do enough work to justify the call:
  creating a network connection is probably the slowest thing you do if your functions are tiny; 100-200 µs on some
  platforms, worse if far away. Think about how your benchmarks interact with external dependencies.
- Those dependencies are where bugs happen, and they are communication bugs: keep an open discourse so what you send
  is what they think you send, and what they do is what you think they do. That is why architects have their jobs.
- At the line-programming level: "this function never works if x is less than 3": make a really obvious error
  message saying so, maybe say why in the docs; if a caller gives data you can never answer correctly, the error
  must say so in plain language, so you do not end up in a series of meetings.

- (note, `domain.out`, release, 1000 requests: function call ~1 ns, thread round trip over channels ~820-860 ns, new
  localhost TCP connection per request ~177-187 us. Errors name the limit: "layer of 10 um refused: the recoater
  cannot spread powder thinner than 20 um".)

## 4.3.4 3.3 Taming Compile Times (2:50)
- He loves Go's instant compile; with Rust the code runs very fast but you wait for the compiler, and it gets painful
  with more and more modules.
- Keep the team happy: fast storage. More laptop RAM helped; a fast M.2 internal drive made a massive difference:
  link times went through the floor. Beyond a certain RAM, faster storage = faster links.
- Use workspaces: no recompiling everything each time.
- An environment variable can tell Cargo to build into the same place every time (shared target): avoids rebuilding
  dependencies for each project. Danger: with different compiler flags you cannot rely on all binaries in the shared
  target folder being compatible: recompiles that way.
- Cargo is very parallel: code split into many small module files compiles much faster than a handful of big files;
  the compiler builds them at the same time and the linker, mostly disk speed, becomes the bottleneck.
- A big chunk of code that is basically done and rarely changes: incremental compilation already avoids rebuilding it
  often; break it off into its own crate/library: it compiles once and almost never again unless flags change.
- Macros add a whole extra layer of compiler work: use them, but TANSTAAFL: macros are quite an expensive lunch.

- (note, `compile_*.out`: floats from clean -j1 3.8-3.9 s vs 12 cores 2.4 s; nothing changed: 0.02 s; one file
  touched: only that crate, 0.27 s. Shared CARGO_TARGET_DIR: the second project compiled only itself (0.12 s).
  400 structs: plain 0.2 s clean / 0.1 s touched; with serde derives 7.7 s / 1.5 s.)

## 4.3.5 Quiz / 4.3.6 Module 3 Review PDF
- 4 pages. Page 1 is headed "Lesson 3.0 TANSTAAFL" but repeats Lesson 2.6's platform text word for word: TANSTAAFL
  has no summary in any review. Page labels 8, 17, 18, 19. Quiz not opened.
- New wording only: 3.1 terms: YAGNI, scope creep (uncontrolled growth of requirements), complexity, maintainability,
  the hot path; "note ideas down, build them when required and agreed by users". 3.2 terms: domain boundaries (API
  endpoints, calls between modules, inter-process communication), integration bugs, communication bugs,
  preconditions/postconditions, performance across boundaries; "document inputs, outputs, errors and when a function
  may panic". 3.3 terms: compile times, link times, workspaces, parallel compilation, incremental compilation.

## 4.4.1 The Best Practices Outro (4:31)
- Summary: tooling, code, general.
- Tooling: cargo is powerful, pluggable, extensible. Formatting, and hooking git to the formatter so unformatted code
  is never committed (nasty for the repo: blame should show who made the change, not the last person who remembered
  `cargo fmt`). Clippy, the friend that follows you nagging for idiomatic code; can be irritating, you learn to live
  with it, and after a while it stops nagging because you do the right thing. Documentation, everyone's least
  favourite topic: why it matters and the Rust way with its tooling. Dependencies: thousands of crates, growing; hard
  to know the good ones; easy to import a vulnerability or a licence problem: cargo audit and cargo deny so you are
  not caught by known or recently found vulnerabilities (they update fast), and do not open-source your project by
  linking something GPL; keep dependencies up to date; vendor them for repeatable builds.
- Code: favour iterators (more options later; idiomatic), minimise cloning, do not emulate OOP, favour small functions,
  "don't write clever code" applies but Rust encourages cleverness: handle it without making it unreadable,
  floating-point caveats, differences between Mac, Windows, Linux.
- General: TANSTAAFL (always true), YAGNI, doors and corners between systems (communication bugs more than code
  bugs), speeding up the compiler.
- With Ultimate Rust Foundations, an arsenal to get going. Books: Code Complete and The Pragmatic Programmer (better
  in any language); Zero To Production in Rust (building enterprise applications from zero to production); Rust in
  Action by Tim McNamara (short, sweet, idiomatic examples); The Rust Programming Language whenever stuck (the
  language well defined; Steve Klabnik explains it well). "Thank you for joining me."

## 4.5.1 Full Final Review PDF / 4.5.2 Final Exam
- 19 pages = the three module reviews in a row (Module 1 pages 1-8, Module 2 9-15, Module 3 16-19), with the same
  three flaws (page 8 repeats page 7's Key Concepts; page 9 headed Module 1; page 16 TANSTAAFL = copy of 2.6).
  Nothing new. Final exam not opened (the student's).
