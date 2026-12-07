# Ultimate Rust Foundations, Module 1 "Getting Started with Rust": discussion notes

Every point of the 15 videos (2.1.1-2.1.15), in the teacher's own words, for discussion.
The story book (`book.py` -> PDF) is built from these notes; this file keeps everything,
including details the story leaves out. Teacher of the videos: Herbert Wolverson.
Source: audio captures of 2026-12-07 (`ardan/capture/2.1.*`, PC only, paid material).
Course code: https://github.com/thebracket/ArdanUltimateRust-5Days (named on item 2.0.1).
`(note)` = a remark from the teacher (Claude), not from the video.

## 2.1.1 1.0 Introduction (1:56)
- Course goal: from beginner (hello world) to intermediate and a bit of advanced Rust. Hands-on,
  "get you productive fast", Rust for daily use. This is part 1 of 5 sessions (the 5-day class).
- The course page links a GitHub repo with the whole curriculum.
- Herbert: ~20 years of software (BASIC, Pascal, C, C++), moved to Rust a few years ago. Author of
  "Hands-on Rust" and "Rust Brain Teasers" (Pragmatic Bookshelf).
- Day plan: a working Rust install; VS Code tweaks; hello world; workspaces ("keep some disk space
  at the end of the day"); Rust fundamentals; keyboard input; first library ("hello library");
  the world's simplest login system, and through it the data structures: enums, structs, vectors,
  hash maps; then serialising to/from disk and JSON; hashing passwords; and a full command-line
  application that takes parameters from the command line.

## 2.1.2 1.1 Setup & Update Rust (4:07)
- Install with rustup (rustup.rs), not with the OS package manager. Instructions differ per OS.
  On Windows, WSL (Windows Subsystem for Linux) is a bit more complicated but probably the easiest;
  Herbert mostly uses WSL.
- Why rustup and not apt / Homebrew: rustup gives the latest version. Package managers miss parts:
  Ubuntu's `apt install rust` lacks the full cargo suite; Homebrew is better but not the newest, and
  cannot pin. rustup can pin a project to one Rust version: important on a big long project with a
  frozen compiler version, for repeatable builds.
- The installer asks: Windows -> install the Visual Studio build tools; Mac -> says the dev
  environment is set; Linux -> install LLVM. Follow them.
- `rustup --version` shows the installed version (his screenshot is old, "1.25"; everything in the
  course works from that version up). (note: on this PC `rustc 1.96`.)
- `rustup self update` = rustup updates itself. Then `rustup update` = updates Rust itself (a giant
  screen of text). Not demoed live (already up to date).
- rustup is a Swiss army knife: `rustup target add <target>` to build for another platform (e.g.
  from Windows/Mac build for Linux; `wasm32-unknown-unknown` for WebAssembly); rustup lists the
  targets.
- Type `cargo clippy`; if "not installed": `rustup component add clippy`. Then all the class tools
  are there.

## 2.1.3 1.2 Setup Dev Environment (4:16)
- Editor in the videos: Visual Studio Code. Any editor works; Neovim is popular and can use the same
  extensions.
- Main extension: rust-analyzer: syntax highlighting, shows inferred variable types, expands
  macros, some debugger integration, part of the core Rust distribution, updated with Rust.
- CodeLLDB: interactive debugging (breakpoints, watching variables). Optional, not demoed.
- His other extensions (ignore the Jupyter ones, Python teaching): "crates" (tells you when a
  dependency in Cargo.toml is out of date), "Even Better TOML" (makes TOML config files easier to read).
- Setting 1: Preferences > Settings, search "breakpoints everywhere", turn "Debug: Allow Breakpoints
  Everywhere" ON: with optimisation on, a breakpoint still stops close to where you set it.
- Setting 2: rust-analyzer "Check: Command" (default `cargo check`): cargo check is a very quick
  compile that gives live red squiggles. Change it to `clippy`: the linter runs as you type. A bit
  slower (switch back on a huge project), but while learning it is the thing to turn on: it says
  "this works, but it is not idiomatic, try this", "you did something you did not need to".
  A pair programmer, "less irritating than the old Microsoft Office paperclip".
  (note: the student uses RustRover; its equivalent is "Run external linter: Clippy".)

## 2.1.4 1.3 IDE Configuration / hello world + workspaces (3:42)
- He keeps all course code in one **workspace**. Normal `cargo new` / `cargo init` gives a
  Cargo.toml without a `[workspace]` section; his root Cargo.toml adds
  `[workspace] members = ["session1/hello_world", ...]`.
- Why: every build writes into `target/`, with all dependencies. Without a workspace, every program
  has its own target folder: it gets enormous, fills the disk, and builds are slower because the
  library work is not shared, so everything is recompiled per program. With a workspace all members
  share ONE target folder (he says "not shared" by a slip; he means shared) -> space and time saved.
- `cargo new hello_world` in the parent folder. Cargo.toml: `name` (= the executable's name, .exe on
  Windows), `version` (semantic versioning, "don't worry for now"), `edition` (Rust updates its syntax
  periodically; 2021 current in the video; leave it unless you need old-Rust compatibility).
  (note: cargo on this PC writes edition 2024.)
- cargo writes hello world for you. First impressions: `fn` (Rust is terse, no wasted letters) and
  `!` (= a macro: an extended syntax, not a plain function call). `cargo run` prints Hello, world!

## 2.1.5 1.4 Rust Fundamentals (28:55)
**A new workspace member**
- In `session1/`: `cargo new variables`. Cargo warns the package is not a member of the workspace and
  says what to add, without doing it ("like a lot of Rust, it tells you what it wants"). Add
  `"session1/variables"` to `members` (a trailing comma is fine). Every `cargo new` writes a hello
  world whether you want it or not.

**Variables, mut, shadowing**
- `let n = 5;` no type needed: Rust infers it from the first use that cares. A type may be written.
  `println!("{n}")`. Semicolons at line ends; the last line of a function is forgiven (see tail
  expressions below).
- Immutable by default: `n += 1;` gets red squiggles, "cannot mutate an immutable variable".
  Fix: `let mut n` (said "mut" or "mute", depending who you ask).
- Functional style: shadowing instead of changing: `let n = 5; let n = n + 1;` -> a warning that
  the first n is never used. Only the most recent n is reachable; the old one still exists but is
  shadowed out of the namespace. A shadow declared inside an inner scope disappears with it, and the
  outer n is visible again.

**Scopes**
- A scope = a block = code between { }; blocks nest; inner contents exist only until you leave the
  block. `main`'s braces are its scope. A block may sit inside a function.
- Demo: outer n = 5; inner block `let n = 6;` prints 6; after the block prints 5. Same name, two
  variables. When a variable leaves its scope it ceases to exist. This is fundamental to how Rust
  manages memory (later sessions).
- A scope returns a value: `let n = { 6 };` -> the last line without a semicolon falls out of the
  scope. If the last line has a semicolon, the block returns the **unit type** `()`: "nothing at all".
  rust-analyzer shows it. Everything in Rust returns something, seen or not. `()` can even be printed
  with `{:?}`: `()`. A function that "returns nothing" secretly returns `()`.

**Functions**
- Rust is a hybrid: functional by inspiration (ML family languages) and imperative (its creators
  wanted to replace C and C++ at Mozilla). Hence some odd syntax, and a mindset of many small functions.
- A function is its own scope, isolated, only input and output matter (closures are an exception,
  later).
- `fn double(n: i32) -> i32 { n * 2 }`: parameters with types, `->` the return type. `return n * 2;`
  also works and is readable; idiomatic Rust writes just `n * 2` (math-like, ML heritage).
- `let n = double(5); println!("{}", n);` long form; nowadays `println!("{n}")`; or the call inside
  println as a parameter. Prints 10.
- `fn double_or_nothing(n: i32) -> i32 { if n > 0 { return n * 2; } 0 }`: early return.
  Also possible as `if n > 0 { n * 2 } else { 0 }` (both arms the same type, the if is the last
  expression). For beginners he recommends writing `return` when returning from inside the body:
  easier to read. The `else` may be skipped after a `return`.
- Logic can live in a bare scope instead of a function: `let n = { if i == 5 { 6 } else { ... } };`
  (he calls the variable i, "I recommend longer names normally"; slips into `i = 5` "I'm doing
  assignment" and fixes to `==`). Or skip the braces: `let n = if ... { } else { };`.
- Rule of thumb: pretend any scope is a function: it returns explicitly or implicitly. `let x =`
  a block, an if, a match: common in real Rust.

**Ownership: move by default, except when you copy**
- `let name = "Hello".to_string();` `fn greet(s: String) { println!("Hello {s}"); }`
  `greet(name);` works. `greet(name);` again -> does not compile, long error (value moved).
  Passing a non-trivial type like String by value **moves ownership**: main yields it, greet owns
  it. That happens on every assignment and every bare-type parameter.
- Fix 1, move it back: `fn greet(s: String) -> String { ...; s }` and `let name = greet(name);`
  (shadowing catches it). Works; generates some memory copies the optimiser removes. Only one owner
  at a time; greet owns it ("its problem"), then hands it back.
- Why: in C++ using a value after moving it out is undefined behaviour ("may work, may not, the spec
  does not say"). Rust makes that bug impossible; it makes you think "my data belongs to me".
  Data pipeline picture: data comes in (mine) -> passed to step 1 (theirs) -> step 2 (theirs);
  clean-up is the last step's job. No "everyone refers to it, someone must remember to delete it"
  (garbage collection or something complicated).
- Fix 2, clone: `greet(name.clone());` a complete deep copy. Common, found in production code
  ("sometimes hard to avoid"), but clone can be slow: not the best choice.
- Fix 3, **borrow** (= references / pointers in other languages):
  `fn greet_borrow(s: &String) { println!("Hello {s}"); }` called with `greet_borrow(&name);`
  `&` = "do not give me the variable, give me access; you still own it". His picture: lending your
  car to a friend for as long as they need; you get the keys and the car back; they may not change
  it, so it comes back exactly as lent. Any number of immutable borrows at once.
- Mutable borrow: `fn greet_borrow_mut(s: &mut String) { *s = format!("Hello {s}"); }`.
  `*` = dereference (covered later): change what the borrow points at. `format!` works exactly like
  println! but gives a String. Call `greet_borrow_mut(&mut name);` and `name` must be `let mut`.
  Three layers of permission: the variable may change (`let mut`), the function asks for change
  (`&mut String`), the caller grants it (`&mut name`). His picture: "take my car and keys, I don't
  mind if you paint it blue by next Tuesday; if you paint it pink I can't stop you".
  Prints "Hello Hello" (the string changed). main owns it all the way through.
- The borrow checker (infamous) = two rules: as many immutable borrows as you like (looking is always
  safe); only ONE mutable borrow at a time, even with 100 threads -> no data races. A whole section
  on this comes later in the course.

## 2.1.6 1.5 Console Text Input (7:49)
- Recap: create variables, move them or lend them, choose mutable or not. Aside: prefer immutable
  when you can: easier to see which parts of a program change.
- Goal: a `read_line() -> String` function used for the rest of the session. Tip: when writing a
  function, think what it should do, then what it naturally returns.
- Standard input belongs to the operating system; the Rust library abstracts it so it works the
  same on Windows and Unix. The OS call needs a **buffer** to store what is typed:
  `let mut input = String::new();` (mutable because stdin will change it, not you).
  Empty string ways: `"".to_string()` or `String::new()`; `String::new()` is a tiny optimisation
  (slightly less memory in debug builds, no difference in release).
- Everything in the standard library is under `std`: `std::io` (input/output) ->
  `std::io::stdin()` (also stdout, stderr) -> `.read_line(&mut input)`: its signature asks for a
  mutable reference, so we lend it the buffer. It fills the buffer with what was typed up to Enter.
- Test as you go: `let input = read_line(); println!("You typed: [{input}]");` square brackets show
  exactly what came in. Typed "hello" -> the closing `]` drops to the next line: stdin gives the line
  feed too (on Windows carriage return + line feed). Surprises everybody the first time.
- Fix: `input.trim()`, which returns `&str`, not String. **String** = text you edit in memory
  (change, add to, alter). **&str** = just a block of memory; trim points into the original string,
  no copy: very efficient. To return a String: `.trim().to_string()`.
  Two idioms: returning from the bottom of the function, and **chaining** methods (trim, then
  to_string; could add `.to_uppercase()`): "part of what makes Rust nice".
- The warning "unused `Result`": reading stdin can fail (a platform without it, embedded devices
  with no keyboard, keyboard locked by another program...). `.unwrap()` takes the Ok value out
  "like unwrapping a present" and stops the program on an error: fine when the program cannot work
  without the keyboard. `.expect("Stdin not working")` does the same with a readable message.
  Final run: `You typed: [hello]`.

## 2.1.7 1.6 Create a Library (15:04)
- Recap of section 1 (setup, IDE, variables, mut, scopes, scopes vs functions, move by default vs
  borrowing, owning data, the input function).
- Library = shared code used by several programs. In Rust: a **crate** (Cargo -> crates). A crate
  is usually a library but the words are used loosely ("utility"); crates are divided into **modules**.
- `cargo new --lib authentication` (if you forget `--lib`, fixable by renaming a file). Add
  `"session1/authentication"` to the workspace members: with libraries a workspace matters even
  more, no recompiling per program, one target.
- The library has Cargo.toml (name, version 0.1.0, a placeholder link to the manifest docs) and
  `src/lib.rs` instead of `main.rs`. The only difference between an application and a library: an
  application must have main.rs with `fn main` (where the program starts); a library is consumed by
  programs, so no main.
- Cargo's hello world of libraries: `pub fn add(left: usize, right: usize) -> usize`. **usize** =
  the native size of the platform: unsigned 64-bit on a 64-bit system, 32-bit on 32-bit.
- The generated unit test: `#[cfg(test)] mod tests { use super::*; #[test] fn it_works() {
  let result = add(2, 2); assert_eq!(result, 4); } }`. Unit testing is built in from the ground up.
  - `#[cfg(...)]` (hash/pound sign + square brackets) = check the configuration at compile time;
    compile the item only if it matches. So tests are not built into the library (no bloat); only
    `cargo test` compiles them. Tests in the same source file cost nothing in production: free.
  - `mod tests { }` creates a module; from outside it is `tests::name`. Modules can also live in
    other files (later).
  - `use super::*;` super = the module above in the tree (here the library root); `*` = wildcard:
    every function of the root is visible in the test module.
  - `#[test]` marks a function as a unit test. rust-analyzer shows the inferred `usize`.
    `cargo test` compiles, runs, lists each test with ok.
- "The next billion-dollar idea: Hello World as a service": remove `add`, keep `use super::*`.
  `pub fn greet_user(name: &str) -> String { format!("Hello {name}") }`.
  - `&str` = a pointer to a bunch of characters somewhere in memory. A String becomes a &str just by
    borrowing it (automatic). str cannot be changed: once the buffer exists you can read it, delete
    it, or make a new one.
  - Return a String instead of printing: the library may be used outside a terminal; abstract a
    little. `format!` = println! that returns a String (no `.to_string()` needed).
  - Test: `#[test] fn test_greet_user() { assert_eq!("Hello Herbert", greet_user("Herbert")); }`
    (`assert_ne!` also exists). `cargo test` -> ok. `cargo run` fails: a library cannot be run;
    some code somewhere must use it.
- New program: `cargo new login` in session1, add to workspace members. In login's Cargo.toml:
  `[dependencies] authentication = { path = "../authentication" }`. (Other ways: a version number
  from crates.io, or `git = "<url>"`.)
- `authentication::greet_user("Herbert")` -> error: function `greet_user` is private. Plain `fn` =
  usable inside the library (same module) but not from outside. `pub fn` exports it. Use this to
  split a library into what users may call and internal helpers. Then `use authentication::greet_user;`
  and `println!("{}", greet_user("Herbert"));` -> `Hello Herbert`. "Congratulations, your first library".
  Libraries are how you share code with friends and teammates.

## 2.1.8 1.7 World's Simplest Login System (9:09)
- Why libraries: bundle code shared by several programs; also faster builds: Rust compiles several
  crates at once in a big project, and an unchanged library is not recompiled.
- Admit one user with the right password:
  `pub fn login(username: &str, password: &str) -> bool { username == "admin" && password == "password" }`
  (&str because the inputs will not change). bool = true or false. An if is possible, but a
  comparison already gives true/false. `==` compares, `&&` = logical AND: both must be true.
- Tests: `assert!(login("admin", "password"));` (assert! passes if true); plus
  `assert!(!login("admin-not", "password"));` and `assert!(!login("admin", "not-password"));`:
  right user + right password -> true, wrong user -> false, wrong password -> false. (Something this
  simple usually does not need tests.) `cargo test` -> all ok.
- Case: "Herbert" vs "herbert": `username.to_lowercase() == "admin"`, one more test
  (`login("ADMIN", "password")`), passes.
- Move `read_line` (from 1.5) into the library: consumers get an easy way to read the console.
- In login's main: `use authentication::{login, read_line};` (curly brackets = a list). `*` would
  import everything: fine when you use masses of a namespace. Herbert prefers listing items, or
  letting rust-analyzer add them: if you stop using one you get a warning, a clue to clean up.
- The program: `let mut tries = 0; loop { println!("Enter your username:"); let username =
  read_line(); println!("Enter your password:"); let password = read_line();
  if login(&username, &password) { println!("Welcome!"); break; } else {
  println!("Incorrect username or password"); tries += 1; if tries >= 3 {
  println!("Too many failed logins"); break; } } }`
  - `loop` runs forever until `break`. `&username` lends the String as &str. if/else like other
    languages; a counter.
- Run: herbert/password x3 -> "Too many failed logins" (passwords not masked); admin/password ->
  "Welcome!". You used loop, a counter, library functions, borrowing strings.

## 2.1.9 1.8 Enumerations (23:40)
- Want more than yes/no: is the user an admin? wrong password vs unknown username (maybe offer to
  create an account, like websites do)?
- Rust enums go far beyond C enums: they are full data types, from a plain list down to structured
  data inside; they act like a "sum type": several options, but a value is always exactly ONE of them.
- Step 1: `pub enum LoginAction { Admin, User, Denied }` (pub = usable outside the library).
  `login` returns LoginAction: far more readable than true/false.
  `let username = username.to_lowercase();` (shadow once, stop converting in every check).
  Layered if: admin/password -> `LoginAction::Admin`; else if "bob"/"password" (Bob's password is
  also "password", easy to remember) -> `LoginAction::User`; else `LoginAction::Denied`.
- Tests updated: `assert_eq!(login("admin","password"), LoginAction::Admin)`, bob -> User,
  admin + wrong password -> Denied. Error: comparison not supported for the enum. Rust implements
  very little on a type by default (with many fields comparison may not be easy). **derive** fills
  in the boilerplate automatically for simple types: `#[derive(PartialEq, Eq)]` (PartialEq = the
  equality check; Eq = full equality, "always accurate"). Rust also caught a typo: assigning (=)
  instead of comparing. It then asks for `Debug`: when an assert fails, the message must display
  the enum's value -> `#[derive(PartialEq, Debug)]`. A leftover `!` (not) removed. Tests pass.
- Summary he gives: you can create an enum; plain variants are purely numeric underneath; derive
  PartialEq / Eq to compare.
- Step 2, data inside: `#[derive(PartialEq, Debug, Clone)]`-style derive (PartialEq + Debug; Eq taken
  away because it becomes a child type, else full equality would be needed too):
  `pub enum LoginRole { Admin, User }` and `pub enum LoginAction { Granted(LoginRole), Denied }`.
  Reads like the real thing: "granted, as an admin" / "granted, as a regular user" / "denied";
  matches what an authentication database would store. A variant holding values in brackets = a
  **tuple variant**: the inner value is the role (`.0`). Returns become
  `LoginAction::Granted(LoginRole::Admin)` / `Granted(LoginRole::User)`. Enums can keep growing data
  and can also use struct-like syntax ("later"). Unit tests now break: ignored for the moment.
- In main `if login(..)` no longer works. **match**: Rust's pattern matching, heavily optimised at
  compile time (super fast), easy to read, matches nearly anything.
  `match login(&username, &password) { LoginAction::Granted(role) => { match role {
  LoginRole::Admin => println!("Admin"), LoginRole::User => println!("User"), } break; }
  LoginAction::Denied => { /* do nothing, loop goes on */ } }`
  - Not covering every variant = a compile error (or acknowledge the rest with `_`). Good: if you add
    a variant later, every match on that enum is flagged, "saving you from updates making your life
    miserable".
  - `Granted(role)` = a capture: the inside is unpacked into the variable `role` in that arm (after
    the fat arrow `=>`). Like switch/case in other languages but far more flexible.
  - Nesting in one pattern: `LoginAction::Granted(LoginRole::Admin) => ...`: "enums all the way down,
    match all the way down". There are ways to match several things at once, and even slices of
    arrays (later). Exhaustive match protects against combinatorial explosions and forgotten options.
- Step 3, does the user exist at all? Use **Option** (could also be a NewUser variant). Option, like
  the Result of stdin, is an enum underneath: `None` (no data) or `Some(value)` (the type comes from
  generics, later). Where other languages return null/nil, Rust returns None, and you cannot reach the
  contents without checking (match, or `if let` = match with one arm), or `unwrap` = explicitly say
  "crash here if there is nothing". So no null dereference.
  `pub fn login(..) -> Option<LoginAction>`; wrap the results in `Some(...)`. Early
  `if username != "admin" && username != "bob" { return None; }` (explicit `return` needed: not at
  the end of the function; not the same as the final else, which assumes the password matched).
  Results: admin exists; herbert -> None (does not exist); admin + wrong password -> exists but
  denied. A web app might say "Bob, you don't exist yet: join us".
- In main: `match login(..) { Some(LoginAction::Granted(role)) => {..} Some(LoginAction::Denied) =>
  {} None => println!("New user system") }` ("just add Some to the match"). Layers can keep being
  added. Enums describe everything a value can be; Option describes whether a value exists at all.

## 2.1.10 1.9 Structures (14:55)
- Recap: enums when exactly one of several things is true and you want to store data (granted with
  a role, or denied); Option for "the user does not exist" (programmatic, not necessarily shown to
  users).
- Combine everything about a user in one place, like a database record: a **struct**.
  `pub struct User { pub username: String, pub password: String, pub role: LoginRole }`.
  Structs and enums are the baseline building blocks of Rust. Each field is private unless marked
  `pub` (here all pub; "generally you don't always want that"). Password in plain text for now
  ("worry later"). Enums can sit inside structs, and structs inside enums.
- Rust is not object-oriented in the sense of inheritance, but you can attach functions to data:
  `impl User { ... }`.
- A **constructor** is nothing special in Rust, just a convention: an associated function in the
  User namespace that does not need an existing instance (Self only as a type), takes data, returns
  an instance. Common names: `new` and `default`.
  `pub fn new(username: &str, password: &str, role: LoginRole) -> Self { Self { username:
  username.to_lowercase(), password: password.to_string(), role } }`.
  `Self` (capital S) = the type being implemented; "probably the only time capitalisation really
  matters". Field shorthand: if the parameter needs no change, list the name (`role`). The username
  is lowercased here; the password converted to String. You can also build with
  `User { username: ..., password: ..., role: ... }` directly (defaults later).
- A fake database: `pub fn get_users() -> [User; 2] { [User::new("admin", "password",
  LoginRole::Admin), User::new("bob", "password", LoginRole::User)] }`. Static array syntax: type and
  count. Arrays are static: they never change length. "You don't use static arrays often; vectors
  next."
- New login body:
  `let users = get_users(); let username = username.to_lowercase();
  if let Some(user) = users.iter().find(|user| user.username == username) {
  if user.password == password { return Some(LoginAction::Granted(user.role)); }
  else { return Some(LoginAction::Denied); } } None`
  - `if let` = a match with only the arm you care about (extract Some, or None).
  - **iterators**: `.iter()` starts one; used throughout the class. `.find(...)` checks a
    **predicate** against each record.
  - The predicate is a **closure**: an inline function that can reference things from the local
    scope ("later"). Parameters between pipes `|user|`. Each call gets a reference to a user: just a
    pointer, the data is not moved. Bob: record 1 admin != bob, record 2 matches.
  - Username lowercased (works for any language Rust can lowercase); find checks only the username
    (exists vs not); then the password; None if no such user: same behaviour as before.
- Error: "cannot move out of `user.role` which is behind a shared reference; move occurs because
  `user.role` has type `LoginRole`, which does not implement the `Copy` trait". "Not very helpful as
  error messages go." Meaning: you hold a reference; the users array owns the user; the array dies
  at the end of the function. The borrow checker prevented an easy C bug.
  `user.role.clone()` alone fails too: a type must support cloning. Derive it: `#[derive(Clone)]` on
  LoginRole (and LoginAction); anything that contains nothing un-cloneable can derive Clone. Fixed.
- main did not change at all: same interface, new back end (an array instead of hard-coded ifs).
- Learned: build a data structure (enums inside structs and back), derive Clone, PartialEq, arrays,
  an iterator to search one. Next: a vector of users. C programmers have told him "everything is a
  vector"; "and they're right. Everything really is a vector, unless it's not."

## 2.1.11 1.10 Vectors (12:10)
- A vector = an array that can change size (like list types elsewhere). Stored on the **heap**, not
  the stack: slightly slower (always a pointer to follow) but still very fast, and the contents are
  guaranteed **contiguous** like an array: once the CPU cache starts reading it keeps reading forward.
  So almost everything in Rust boils down to a vector (a queue is a vector with nice access; hash
  maps too). Get comfortable with them. Like C++ vector but safe by default (unsafe options exist);
  C++'s is unsafe by default unless you remember the safe version.
- `get_users() -> Vec<User>` and `vec![ User::new(...), User::new(...) ]`: the `vec!` macro takes
  the array syntax. Alternative: `let mut users = Vec::new(); users.push(User::new(..));`. Prefer
  `vec!` when creating a fixed starting vector: easier, and optimised (less stack use while building).
- login and main need **no change at all**: arrays, vectors, queues, hash maps... all support
  iterators. You gain add / remove / change, lose nothing.
- Under the hood (Rust is for high performance; that is why you learn it): `Vec::new()` has
  capacity and length 0, just a pointer meaning "no data". First push allocates a block: the item
  plus slack space. Pushes fill it; at capacity the whole vector doubles (memory may move, depending
  on the allocator). Length = items stored; capacity = memory actually reserved. One entry often
  has room for 4, then 8, 16, and the 17th item gives 32. Adding one by one pays a small penalty per
  growth, no longer small when a multi-megabyte vector must be resized and copied.
- Example: exactly 33 items added one at a time -> capacity 64. With 1.2 million items, or on an
  embedded device, the spare space adds up: `my_vector.shrink_to_fit()` brings capacity down to the
  length. Call it only when needed (it takes a moment): after loading a lot of data you will not add
  to. (note: `Vec::with_capacity(n)` reserves up front; not in the video.)
- Playground fn `test_vec`:
  - `.iter()` lends a reference to each item; `.into_iter()` is a **destructive** iterator: it
    consumes the vector, moving each item out; the vector cannot be used afterwards.
  - Iterators are about filtering and mapping. `.filter(|u| u.role == LoginRole::Admin)` (closure
    again) keeps matching items. `.collect()` turns the iterator back into a collection; needs a type
    annotation `let admins: Vec<User> = ...` so collect knows what to build (many collection types,
    more in crates). Example: a get-admin-users function.
  - `.map(...)` transforms each item; calls chain: filter then `.map(|u| u.username)` -> a
    `Vec<String>` of admin names, no passwords (you could also blank the passwords). To keep the
    users list, use `.iter()` instead; then you get references (or clone into the new vector).
  - **retain** is the most useful vector function for actually removing things; filter + collect
    gives a similar result.
- Next: HashMap, which Rust implements internally as a vector plus a second vector as an index; from
  outside a different type with different characteristics.

## 2.1.12 1.11 HashMaps (10:01)
- A vector keeps everything in consecutive memory, but `find` reads every item one by one: a needle
  in a haystack of a million. A **HashMap** is like a map/dictionary elsewhere: indexed by a **key**,
  storing **values**. Inserting is much slower than into a vector; searching is massively faster.
  Built into the standard library: common.
- Derive `Debug` (easy printing) and `Clone` (an extra copy of a user to work on) on `User`.
- Old vector `get_users` commented out (kept for copy-paste). New
  `pub fn get_users() -> HashMap<String, User>`; `use std::collections::HashMap;` (collections =
  where the standard collection types live). `HashMap<K, V>` = key type and value type. Key = the
  username String, which is **hashed**: hash once, look the hash up, instead of iterating every item.
- No convenience macro like `vec!` for hash maps ("sometimes I wish there was"; easier ways exist;
  the hard way now): `let mut users = HashMap::new(); users.insert("admin".to_string(),
  User::new("admin", "password", LoginRole::Admin)); users.insert("bob".to_string(), User::new("bob",
  "password", LoginRole::User)); users`. insert instead of push.
- The old get_admin_users demo is ignored (comment out; compilation error otherwise).
- In login, `find` on a HashMap is not idiomatic: `if let Some(user) = users.get(&username) {...}`:
  `get` with just the key, built into HashMap, fast. Also `users.entry(key)` gives an entry API with
  `.or_insert(...)` to add what you did not find (not what we need here).
- Again main does not change; login changed only one line (iterator find -> get).
- Why insert is slower: hash the key (some maths; need not be cryptographically secure unless you
  need it), check capacity, grow if needed, insert: extra steps. Search: hash once and look up
  instead of scanning; beyond a certain size far faster. Hash maps = an **index** over lots of data;
  vectors = bulk storage.
- His benchmark (work laptop; benchmark code is in the curriculum repo), roughly as he says it:
  inserting ~13 million elements: vector ~5,000 microseconds, HashMap ~68,000 (a bit worse than 10x
  slower, still faster than lists in some languages). Searching a million items for one near the
  end: vector via iterator ~9,000 microseconds in debug, ~1,000 in release; HashMap ~110 in debug,
  ~107 in release. (note: the numbers come from the audio and may be slightly off.)
- Trade-off, like everything in computer science: searching matters -> HashMap; bulk insertion and
  handling large data -> vector.

## 2.1.13 1.12 Serialization/Deserialization (15:47)
- Recap: users in an array, then a vector (growable), then a HashMap (fast search); own data
  structures, enums, iterating.
- Users should not be hard-coded: recompiling and redeploying for every sign-up "won't make you
  popular". Data comes from outside. Serialisation is one of the things Rust does best; this was when
  Herbert started to see Rust's power.
- `cargo add serde -F derive` (serde = SERialize/DEserialize). Dependencies have **features** = flags
  choosing which parts are compiled in; serde's `derive` is near essential; many crates have a derive
  feature, off by default to speed up compiling when unused. cargo add checks crates.io for the
  latest version (takes a second; "cargo add is relatively new").
- serde is format-agnostic (JSON, YAML, binary, protobuf...): it gives the framework; a second crate
  gives the format: `cargo add serde_json` (JSON = the lingua franca of the internet). Cargo.toml now
  lists serde 1.x and serde_json 1.0.x (the "crates" VS Code plugin lagged behind). These two are well
  trusted crates everybody uses.
- In the library: `use serde::{Serialize, Deserialize};` (crate name = namespace; curly list).
  `#[derive(Serialize, Deserialize)]` on User: writes the conversion code for you using compile-time
  reflection over the struct's fields. Fails: LoginRole must also be serialisable: every type inside
  must support it all the way down -> derive both on LoginRole too. "Written a ton of code on your
  behalf"; you can write it by hand later if needed.
- Copy `get_users` into `get_default_users()` (the starting list, so no hand-written JSON file).
  New get_users:
  `let users_path = std::path::Path::new("users.json"); if users_path.exists() { /* load */ } else {
  let users = get_default_users(); let users_json = serde_json::to_string(&users).unwrap();
  std::fs::write(users_path, users_json).unwrap(); users }`
  - `Path::new` constructor; `.exists()` true/false. A placeholder `HashMap::new()` first so it runs.
  - `serde_json::to_string(&value)` borrows the value; works for anything Serialize. Binary formats
    may return bytes (Vec) instead of a string. `to_string_pretty` for nicer formatting (he keeps
    machine JSON). Serialising can fail: `unwrap` = crash for now; proper error handling later.
  - `std::fs::write(path, contents)` (fs = file system); can fail -> unwrap. Return the list already
    in memory instead of reloading it.
- Run login: recompiles serde and serde_json; admin/password still works; `users.json` appears in
  the login folder (he auto-formats it to look pretty). One line to serialise, one to write. Formats
  exist for almost everything (CSV to binary protocols). serde reads pretty JSON as happily as ugly.
- Load branch: `let users_json = std::fs::read_to_string(users_path).unwrap();` (helper: opens a file
  and reads it all into a String; streaming without loading it all is more efficient, not now).
  `let users: HashMap<String, User> = serde_json::from_str(&users_json).unwrap(); users`
  - The type is spelled out so serde knows what to build and can fail if the data does not match.
    Returning `serde_json::from_str(..)` directly would do (he spells it out for clarity).
- Run again: file not recreated (formatting kept), admin/password works. Round trip done: struct ->
  JSON -> disk -> JSON -> struct, with strong typing back. "Absurdly easy" (dad joke: serde/absurd).
- Last test: edit users.json, Bob's password -> "password2" (he typed "passsword" with 3 s by
  mistake); login with it works. "That gives you a lot of what you need to be productive today."

## 2.1.14 1.13 Hashing Passwords (11:09)
- Passwords sit in plain text in users.json: anyone who reads the file sees them ("all `password`,
  except the misspelled one, probably the strongest").
- Normal practice: store a **hash** (like HashMap hashes keys). A hash is one-way: text/numbers in,
  maths applied, a guaranteed fixed length out. Its quality = how hard it is to find two inputs with
  the same hash. A bad hash is easy to reverse: the old Unix `crypt` logins of the 90s: web pages
  told you how to recover passwords from a stolen password file.
- Hash functions keep improving, so Rust's standard library provides the framework and fast but not
  cryptographically secure hashes (for HashMap); better ones are loaded as crates. Today SHA-2 is a
  good choice. Plan: hash stored passwords; hash what is typed at the keyboard; compare the two
  hashes; the real password is stored nowhere.
- Cargo.toml has serde + serde_json. Add `sha2`. Other way to find crates: `cargo search <keyword or
  name>` (sha2 has many implementations). Version strings need not be exact: `1.0.180` is very
  specific; `sha2 = "0"` = any 0.x (will not jump to 1.0, but 0.10 -> 0.11 is fine): flexible, Cargo
  decides. Sometimes wanted, sometimes not; checking/pinning code before use is a policy question:
  "protecting your nuclear missiles is quite different from protecting your blog".
- Normally you read the sha2 docs; he "read them on your behalf":
  `pub fn hash_password(password: &str) -> String { use sha2::Digest; let mut hasher =
  sha2::Sha256::new(); hasher.update(password); format!("{:X}", hasher.finalize()) }`
  - &str in: handing a pointer is faster than copying the string. String out: what the record
    stores, and easier to return than a pointer to text.
  - `use` need not be at the top of the file: inside one function (or block) is often cleaner.
  - Digest = the technical name: the whole string is digested into a hash. A **hasher** is a state
    machine: data keeps being fed in, the hash keeps being rotated; a good hash changes a lot when one
    character changes, so changes are easy to detect. Sha256 chosen; the crate supports all the
    major SHA types.
  - `{:X}` in format! = the hexadecimal representation of a number (format! has many such options).
    No semicolon: the String is returned.
- In `User::new`: store `hash_password(password)` instead of the plain password.
- Delete the old users.json, run login: login now fails, but the new users.json holds big
  unguessable hashes: "good luck reversing that".
- Real programs also add a **salt**: a predetermined extra applied before hashing. Salting is "an
  art form", worth a class of its own (whole books): it must be repeatable and nearly unguessable.
  Even prefixing "bob" to every password stops **rainbow tables** (precomputed hash->password lists)
  unless the attacker knows the trick.
- In `login`, one line: `let password = hash_password(password);` (shadowing again): now hashes are
  compared. admin/password -> works: "a somewhat secure login system", the plain password stored
  nowhere. Shows how easily crates add features and how a good type system makes extensions easy.
- Next (after the break): a login manager program: add, remove, edit users; command-line parameters
  with the **Clap** library; everything so far put together.

## 2.1.15 1.14 Start a CLI App (41:04) (retake 17:16; the first take was mixed with other audio)
- Capstone of day 1: an application using everything learned: a command-line **login manager** built
  with the **clap** crate (parses command-line parameters and builds a help system; "a good example
  of a crate that makes life easier"). The basic CRUD pattern (create, read, update, delete) on the
  command line; the same logic could later sit behind a web app or service (next days).
- `cargo new login_manager` (already added to the workspace off camera). Depends on authentication
  by path (same as login). `cargo add clap -F derive` (derive = helper macros, simpler code). clap's
  default features: colour, error context, automatic help, usage suggestions.
- Normally read the clap docs first (docs.rs explains Parser and Subcommand well); boilerplate
  "pretty much cut and pasted from the clap instructions":
  `use clap::{Parser, Subcommand};`
  `#[derive(Parser)] #[command(author, version, about, long_about = None)] struct Args {
  #[command(subcommand)] command: Option<Commands>, }`
  `#[derive(Subcommand)] enum Commands { /// List all users
  List, }` -> Args holds an *optional* command; procedural macros ("compile-time macro magic") write
  the parsing code. Subcommands can nest further.
- Rust has a built-in documentation system (like Go's): `///` doc comments. clap goes further: it
  reads those comments through the derive macros and uses them as the help text of each command and
  argument.
- main: `let cli = Args::parse();` (clap goes through every argument; handles quoted strings with
  spaces as one; "the de facto standard"). `match cli.command { Some(Commands::List) => {
  println!("All Users Goes Here") } None => { println!("Run with --help to see instructions") } }`
  (could use `todo!()`; println does not stop the program).
- First build pulls more dependencies (clap links to OS-specific bits; serde, sha2 piling up).
  `cargo run -- --help`: `--` ends cargo's own parameters, the rest goes to your program (same for
  cargo test etc.) = running `login_manager --help`. Output: usage `login_manager.exe <COMMAND>`, the
  command list with "list  List all users" (from the comment), automatic `help`, `-h`/`--help`. Each
  subcommand gets its own help too (`list --help`). "Quite impressive in so little code."
- `fn list_users()` (separate functions = smaller test targets):
  `println!("{:<20}{:<20}", "Username", "Role"); println!("{:-<40}", "");`
  - `{:<20}` = left-align and pad to 20 characters ("left pad without loading something from npm");
    `{:<20?}`-style with `?` uses Debug to print the role without writing Display for it;
    `{:-<40}` with an empty string = fill with `-` 40 times (no counting dashes). Rust's format docs
    are full of such options.
  - `get_users` must be `pub` in the library; rust-analyzer adds the `use authentication::get_users`.
  - `users.iter().for_each(|(_, user)| { println!("{:<20}{:<20?}", user.username, user.role); });`
    Iterating a HashMap yields (key, value) tuples; `_` = deliberately ignore (the key repeats the
    username; an unnamed unused variable would warn). `into_iter` would do the same here (the list is
    dropped right away). `for_each` = another way to write a for loop: sometimes faster code with an
    iterator, and considered more idiomatic ("Rustacean").
  - `cargo run -- list` creates users.json (with hashes, as before) and prints a neat table: admin
    Admin, bob User; roles shown, never passwords.
- Library: `pub fn save_users(users: HashMap<String, User>)` ("save the users, save the world"):
  same path, `serde_json::to_string`, `std::fs::write`. Real code would return a Result (saving may
  fail); later.
- Add: `/// Add a user  Add { /// The user's login name  username: String, /// The user's password
  (plaintext)  password: String, /// Optional - mark as an admin  #[arg(long)] admin: Option<bool>, }`
  An enum variant can be **struct-like** (named fields), not just a tuple; variants need not match
  each other. `admin` is an Option: you may leave it out. `#[arg(long)]` = a long-form flag
  `--admin`.
- The program stops compiling: the match is no longer exhaustive. Good: you cannot forget the new
  command. `Some(Commands::Add { username, password, admin }) => add_user(username, password,
  admin.unwrap_or(false))` (rust-analyzer fills in the fields). `add --help` shows
  `login_manager add [OPTIONS] <USERNAME> <PASSWORD>` and `--admin <ADMIN>`.
- `fn add_user(username: String, password: String, admin: bool) { let mut users = get_users();
  let role = if admin { LoginRole::Admin } else { LoginRole::User };
  let user = User::new(&username, &password, role); users.insert(username, user);
  save_users(users); }` (`get_users` as a mutable map; insert key + value). `unwrap_or(false)` =
  unwrap with a default: not an admin.
- Tests: `add fred password` -> fred appears in users.json as User. `add fred2 password --admin`
  -> "unexpected argument" at first (flag in the wrong place / needs a value): `--admin true` -> fred2
  is Admin. "In a few minutes, a command-line app with list and add."
- Delete: `/// Delete a user  Delete { /// The user to delete  username: String }`; match arm
  `Some(Commands::Delete { username }) => delete_user(username)`.
  `fn delete_user(username: String) { let mut users = get_users(); if users.contains_key(&username)
  { users.remove(&username); save_users(users); } else { println!("{username} does not exist"); } }`
  - Why not one global users list shared everywhere? Possible: tomorrow's topic.
  - Most likely failure: the user is not in the list -> `contains_key` (just "is it there?"; `if let
    ... else` also works, but we remove, not edit). `remove` = the opposite of insert, by key (a Vec
    removes by index). Save only when something changed.
  - `delete fred2` -> no message (you might want one), but fred2 is gone from the file.
- Update = change password (usually handled apart from changing everything else about a user;
  changing the username is left as homework: "you have everything you need").
  `/// Change a user's password  ChangePassword { /// The user to change  username: String,
  /// The new password  new_password: String }` -> command `change-password` (clap derives the
  name from the variant; a Unix person would demand `passwd`; Herbert prefers readable). No
  "type it twice" (you know how).
  `fn change_password(username: String, password: String) { let mut users = get_users();
  if let Some(user) = users.get_mut(&username) { user.password =
  authentication::hash_password(&password); save_users(users); } else {
  println!("{username} does not exist"); } }`
  - `if let` = a match with one condition. `get_mut` instead of `get`: change the record in place in
    the map instead of taking it out and putting it back. Most Rust collections offer get and
    get_mut; the usual borrow rule applies (mutable access to several records at once is a pain:
    borrow checker, later). "Simple code is more likely to work." `hash_password` must be pub.
- `--help` now lists list, add, delete, change-password, help. `change-password bob parsword`
  ("like password but all badly"): bob's hash in users.json differs from all the "password" hashes.
- Wrap-up of the day: from hello world to a useful command-line app: reads a JSON user list into
  strong types, lists, adds, deletes, updates, saves back, with generated instructions. Used arrays,
  vectors, enums, HashMaps, serde, hashing, clap. Next session (day 2): system threads, using every
  CPU core, sharing data between threads, why Rust often makes you think multi-threaded even in a
  single thread, and how its safety guarantees save you from data corruption, crashes and security
  problems.
