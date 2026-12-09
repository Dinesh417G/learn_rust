# Ultimate Rust Foundations, Module 4 "Memory", lessons 4.0-4.5: discussion notes (Book 10)

Student's word 2026-12-09 ("continue book 10"). Plan: Module 4 in three books (10 = 2.4.1-2.4.6, 11 = 2.4.7-2.4.10,
12 = 2.4.11-2.4.16). Captured 2026-12-09 from the Ardan player at 1.75x, audio only (raw transcripts in the gitignored
`ardan/capture/2.4.1`-`2.4.6`). Every point of each video, in my own words, for discussion. Every output quoted is a
real run on this PC (`code/ws_run.py`, Rust 1.96, edition 2024, libc 0.2). "(note: ...)" marks something I checked on
today's Rust that the video does not say, or says differently.

## 2.4.1 4.0 Why Haven't We Manually Managed Any Memory Yet? (3:41)
- Module 4 is mostly how Rust memory management really works: some theory, and how to use it so programs do not
  turn into spaghetti.
- People who do not know Rust say two things: "scary syntax" (fair: an odd hybrid of C and ML) and "a systems
  language, so you must manage memory, and that is scary".
- Looking back over the class: memory came up a few times, but you never had to manage it yourself.
  - Lifetimes: only `'static` (he would rather call it "immortal": it never goes away). No other lifetime labels.
  - `Box<dyn Error>` to return any error ("dyn" = dynamic), soon replaced by anyhow.
  - Pinning: Box helps, macros and helper crates did the rest.
  - `impl Trait` (in Axum): return something that implements a trait, used without the details.
  - `unsafe` once, as an example of how NOT to do things.
  - Never allocated or freed memory, never freed a resource: Drop closed the mutex, the file, the channel.
- Usual question then: "so there is a garbage collector?" No, there is not.
- The first part of the module: what really happens under the hood, why Rust lets you write friendly code without
  allocation details, and that you can still go down to C level or even bits of assembly if you need to.
- For normal programs (web servers, command-line tools, a GUI app, a game) you never manage memory: the defaults are
  good and fast, the system libraries take care of it. The hard part lives in the low-level libraries; idiomatic Rust
  hides it from you but does not stop you going there.

## 2.4.2 4.1 The unsafe Keyword (9:05)
- Earlier, in the memory synchronisation part (Module 2), he showed code that does not work and should never be
  written; it used `unsafe` (note: the `static mut` counter of Book 5).
- `unsafe` is less scary than it sounds. It means "I know what I am doing, I take responsibility" ("hold my cookie").
  It tells code reviewers: Rust cannot prove this is safe, please check I have not done something stupid. Used
  responsibly, it is fine. Not a reason to make everything unsafe.
- Rust is safe by default. Bjarne Stroustrup (C++) recently said C++ has most of the same safety mechanisms and they
  are all opt-in. True: C++ has safe ways to check a vector entry exists, but the default is to crash in a fireball
  with undefined behaviour. Rust's default is to stop with an error message saying you asked for something impossible.
- That check has a small cost. Rust checks the index before it reads a vector entry.
  Real run (`unsafe_index.out`): `my_vec[2] = 3`, then `index out of bounds: the len is 5 but the index is 20`,
  exit code 101. A panic, not a read past the end of the vector ("at best a segfault" in C). About the same safety
  as Go.
- `get` asks first. He says "if it doesn't exist it returns an error"; (note: it returns an Option, not a Result).
  Real run (`unsafe_get.out`): `get(2) = Some(3)`, `get(20) = None`, then `if let Some(value)` uses it.
- `get_unchecked` (and `get_unchecked_mut`) skip the check: the same behaviour as C++ (nothing stops you reading
  garbage). It is an unsafe function.
  Real run (`unsafe_unchecked.out`): inside `unsafe { }` it prints `get_unchecked(2) = 3` and changes slot 2 to 30.
  Without the block (`unsafe_no_block.out`): `error[E0133]: call to unsafe function ... is unsafe and requires unsafe
  block`.
- You cannot run unsafe code unless the whole function is marked `unsafe fn` or the code sits in an `unsafe { }`
  block. That marks for a reviewer where the dragons are.
  (note, edition 2024, real run `unsafe_fn_body.out`: inside an `unsafe fn` the unsafe call still wants its own
  `unsafe { }` block: `warning[E0133] ...`, "an unsafe function restricts its caller, but its body is safe by
  default".)
- He says an `unsafe fn` that does nothing unsafe gives a clippy warning. (note, real run `unsafe_safety_doc.out`:
  the warning clippy gives on a public unsafe fn is `unsafe function's docs are missing a # Safety section`
  (clippy::missing_safety_doc).)
- With doc comments, an unsafe function must say why it is unsafe under a Markdown heading `# Safety`: because it
  talks to C (Rust cannot prove external code safe), or because it does something clever for speed. Reviewers may
  then accept a tiny slowdown for a safety net, or you justify it with benchmarks.
  Real run `unsafe_safety_ok.out`: with the `# Safety` heading, clippy has no warnings.
- Why teach unsafe? You will read it in other people's code. Every program has some unsafe somewhere: calling the
  operating system cannot be proved safe by Rust. The right way: wrap the unsafe part, verify it, write the safety
  statement, and offer a safe interface.
- A colleague's unsafe block is not a fire alarm. It is a claim to know what they are doing, and a good spot to have
  an expert review.
- If you need it (speed, or something that cannot be made safe): wrap it in a safe interface so nobody else has to
  jump through the same hoops, document it: idiomatic Rust, a good Rustacean.
- His own habit: avoid unsafe in production if he can. Prefer a well-respected library that does the unsafe part
  (more eyes on it), document and test heavily.
- "Premature optimisation is the root of most security vulnerabilities": benchmark, test, profile, find the hot spot,
  use unsafe only there and keep it local.

## 2.4.3 4.2 Low-Level Memory Management (7:14)
- You rarely need unsafe or manual memory, but it helps to know what happens behind the scenes.
- Stack and heap. A program gets a stack and a heap. The stack is small (he says 64K on Linux); fine for primitives
  and the call stack of your functions. The heap is a big blob: you ask the operating system for memory, the
  allocator maps it somewhere; to the OS it is just a stream of bytes (to the CPU just bits) and Rust maps it into
  types: a Vec of people is person, person, person side by side; the characters of a string sit next to each other.
  (note, real runs: on this PC a 2 MB array on the stack dies before main prints its first line,
  `thread 'main' has overflowed its stack`, exit code 0xC00000FD (`mem_stack_full.out`); the same 2 MB in a Vec on
  the heap is fine (`mem_heap_fine.out`). The size of the main stack depends on the system: about 1 MB on Windows,
  8 MB for Linux's main thread, 2 MB for a Rust-spawned thread; "64K" is not today's Linux default.)
- When you would allocate yourself: hardware that dumps data into memory, an embedded platform where you do it the
  hard way. "Not code I expect you to write", only to see what happens underneath.
- libc: nearly every platform has a C standard library. It offers low-level building blocks: `malloc` for memory,
  usually a print function. Porting Rust to a new platform often starts from libc.
- One i32 the C way (`allocate_memory_with_libc`): `libc::malloc(size_of::<i32>())` asks for 4 bytes. It returns
  null (the dreaded null pointer: Rust has none in safe code, unsafe code talking to C cannot avoid them) or a
  pointer to the block. Write 42 through the pointer, assert it is 42, then `libc::free`: forgetting it leaks memory.
  Leaks: the program slowly takes more and more until everything crawls; easy to do in C and C++.
- The Rust way (`std::alloc`): the system allocator calls the OS, directly or through libc. Memory wants to be
  aligned: on 32/64-bit systems a 16-bit value is often placed on a 32- or 64-bit boundary and the rest is wasted
  unless something else fits. `Layout` holds size and alignment (with libc you work that out yourself). `alloc`
  returns a `*mut u8` (raw bytes); write 42, check it, then `dealloc` with the same layout: forget it and it leaks.
  Real run (`mem_alloc.out`): `libc: 4 bytes at 0x... hold 42` and `rust: layout size 2 align 2, 0x... holds 42`.
  (note: both lines showed the SAME address: the block libc's free gave back was handed out again by alloc. On
  Windows both go to the same system heap.)
- Take-away: Rust does no magic. A Vec uses a Box-like pointer that allocates all the way down to the operating
  system's allocator. Next lesson: Drop, so you can never forget to dealloc.

## 2.4.4 4.3 The Drop Trait & RAII (17:08)
- C++ popularised two ideas for objects: constructors and destructors. Rust is not object-oriented but kept the good
  parts.
- Constructor: a consistent way to initialise a struct. `MyStruct { n: i32 }`, `fn new(n: i32) -> Self` (Self
  shorthand), it must return the type it constructs. A `println!` in it shows when it runs.
- C++ often needs four or five constructors (default, copy, copy-assign, move, move-assign). Rust does not: you
  construct the data, it lives, and eventually goes away.
- Destructor = the `Drop` trait, available for any type. `impl Drop for MyStruct { fn drop(&mut self) }`; VS Code
  suggests the signature. It always gets a mutable reference to what is being dropped.
- This idea gave the phrase RAII, resource acquisition is initialisation: a struct can stand for a thing (a file
  handle, a memory allocation, a mutex lock); when it ceases to exist (dropped on purpose or out of scope), its drop
  runs. The mutex guard of Module 2 is exactly that. Exception: Ctrl+C or `kill -9`.
- Lifecycle demo, real run (`drop_life.out`): `Constructing 1`, `Constructing 2`, `Dropping 2` (the inner scope
  ended), `Back from borrow_me` (a borrow drops nothing), `Dropping 1` (moved into `move_me`, dropped at the end of
  that function, before it returns), `Back from move_me`, `Constructing 4`, `Ending the main function`, `Dropping 4`
  (inside `HasDroppables`, which has no Drop of its own).
- Moving = handing ownership over: "it's now move_me's problem", and thanks to Drop the object cleans itself up.
- Dropping is transitive: a struct holding a MyStruct drops it, a Vec drops all items, a Vec of Vecs drops every one.
  Unless someone kill -9s your program, drop runs and frees your resources: most of the benefit of garbage collection
  without one. No remembering to close a channel or unlock a mutex.
- RAII credit to C++ (including the unpronounceable name). It came from C, where cleanup often meant a `goto` to a
  cleanup section and things got forgotten (leaked file handles, memory).
- From the curriculum, not to write yourself: a smart pointer. `SmartPointer<T>` (generic: T is a placeholder for
  any type), `new()` prints "Allocating memory", gets a `Layout` for T, `alloc`s, keeps the raw pointer, the typed
  pointer and the layout. `set()` writes through the pointer, `get()` turns it into a reference with `as_ref()`
  (unwrapped: he does not care about safety in the example). `impl Drop` prints "Deallocating" and calls `dealloc`.
  Using it: `SmartPointer::<i32>::new()`, set 12, print. No cleanup code anywhere, yet it cleans up.
  Real run (`drop_smart.out`): `Allocating memory for SmartPointer`, `my_num = 12`, `Deallocating memory from
  SmartPointer`.
- Good news: Rust already wrote this type: `Box`. `Box::new(12)` allocates, stores, drops and deallocates, written by
  better experts. Real run (`drop_box.out`).
- Knowing Box, you know Vec (a pointer to an array of slots up to its capacity, and a length of how many are used),
  String (a Vec of bytes), HashMap (hashing logic over a Vec-like store), VecDeque (also built on a buffer). "Boxes
  all the way down": self-managing pointers into memory.
- Every resource uses Drop: a `File` closes its handle when it goes out of scope, network connections close,
  channels close.
- RAII plus Rust's single ownership: move it through a channel, pass it, lend it, wrap it in a mutex: the resource is
  cleaned up eventually. A box cannot be null; a pointer that may be missing becomes an `Option` or needs unsafe.
- When ownership gets too complicated: reference counting, next.
- (note, real runs) `drop(a)` (std::mem::drop) drops early: `valve A closed` before `end of main` (`drop_early.out`).
  Calling the method yourself, `a.drop()`, is refused: `error[E0040]: explicit use of destructor method`, help: use
  `drop(a)` (`drop_call.out`). Using x after moving it: `error[E0382]: borrow of moved value` (`drop_moved.out`).
  A panic still runs drop while unwinding (`drop_panic.out`: the panic message, then `valve A closed`), but
  `std::process::exit` does not (`drop_exit.out`: nothing closed).

## 2.4.5 4.4 Reference Counting (18:29)
- No garbage collector; RAII and drop cover most cases. But sometimes data needs several owners, spread around,
  dropped only when nobody uses it and you do not know the order.
- Reference counting (found in other languages too) is the weakest form of garbage collection. Generational or
  mark-and-sweep collectors are more thorough but pause; reference counting avoids the pause by being minimal.
- Inside, he says, it is a tuple: how many look at me, and the data. Clone increases the count, drop decreases it;
  at zero the data goes. Fast, small memory cost, no collection cycle, no latency spikes.
  (note: the real `Rc` box also keeps a weak count, for Weak references; he mentions those later.)
- Example: `Rc::new(Droppable::new(1))`, three clones in a scope, one moved into a function, printed,
  "Application exit". Constructed once, dropped once at the very end.
  Real run (`rc_count.out`, with `Rc::strong_count` added): `owners: 1`, `owners in the scope: 4`, `owners after the
  scope: 1`, `Moved 1 (owners now 2)`, `Application exit`, `Dropping 1`.
- Ideal for a finite resource: cloning does not copy, it counts. The borrow checker is happy: the Rc owns the data.
- Caveats: Rc is not for threads, and has no synchronisation: you cannot change the data through it.
  (note, real runs: `Rc` into a thread: `error[E0277]: Rc<i32> cannot be sent between threads safely`
  (`rc_thread.out`); changing through an Arc: `error[E0596]: cannot borrow data in an Arc as mutable`
  (`rc_arc_change.out`).)
- Threads: `Arc`, atomic reference count (Module 2 atomics: one uninterruptible operation). Very slightly slower.
  Use Rc only when you know it is single-threaded; Arc is far more common.
  Real run (`rc_arc_threads.out`): 10 threads print `Droppable(1)`, `owners left: 1`, `Application exit`,
  `Dropping 1` once. The count is a 64-bit number (note: usize): you will never run out.
- Changing shared data: `Arc<Mutex<SharedData>>` ("a real mouthful"): one Arc, a Mutex inside, the data inside that.
  10 threads lock, unwrap (std mutex with poisoning), push their number.
  Real run (`rc_arc_mutex.out`): `Hello 0 4 6 8 1 2 3 5 7 9` (thread order differs every run).
- Downsides: contention if many threads hit one complicated structure; and the type `Arc<Mutex<SharedData>>` gets
  hard to read: cognitive load.
- Interior mutability (seen before): put the Mutex inside the type, `SharedData { data: Mutex<String> }`, and give it
  methods that lock internally; users hold just `Arc<SharedData>`. That is what DashMap does. Kinder to the person
  using your type. Real run (`rc_interior.out`): same result, `Hello 0 1 2 3 5 7 6 8 9 4`.
- Send and Sync, the marker traits. The compiler works them out for each type (you can force them with unsafe:
  do not, unless you really know what you are doing). Send = may be moved to another thread. Sync = may be used from
  several threads at once.
  He says Arc is Send but not Sync, so only read-only. (note: `Arc<T>` is Send and Sync exactly when T is Send and
  Sync; what you cannot do is mutate through it. Real run `rc_arc_refcell.out`: an `Arc<RefCell<String>>` into a
  thread: `error[E0277]: RefCell<String> cannot be shared between threads safely`, help: the trait `Sync` is not
  implemented for `RefCell<String>`.)
  "X is not Send": check your logic or use an Arc. "X is not Sync": check your logic or add a Mutex / RwLock,
  outside or inside. That is the data-race protection: not magic, just impossible to forget.
- No threads (maybe the platform has none) and no Mutex overhead: `RefCell`. A cell = one unit of memory (a big
  struct or one number). You `borrow()` and `borrow_mut()` instead of lock: the borrow check moves from compile time
  to run time. Not unsafe: two borrows at once crash the program instead of corrupting data.
  Real run (`rc_refcell.out`): `move_data` borrows mutably, adds " World", main prints `Hello World`.
  A second borrow while the first lives compiles, then stops at run time. Real run (`rc_refcell_twice.out`):
  `first borrow holds: Hello World`, then panic `RefCell already borrowed`, exit code 101. (note: today's message;
  older Rust printed "already borrowed: BorrowMutError".) Nine times out of ten he prefers the compile-time check.
- Speed: Rc really fast, Arc slightly slower, RefCell extremely fast but no synchronisation: only when you are sure.
- Arc and Rc relax the borrow checker: one shared resource, high fan-out, cleaned up after you. There are ways to
  leak or break it (coming later).

## 2.4.6 4.5 Lifetimes (17:05)
- Lifetimes are less and less visible in modern Rust. Years ago every borrow carried a lifetime and code looked ugly.
- The apostrophe marks a lifetime (`'static` = forever). Convention: `'a`, `'b`, ...; longer names are allowed and he
  uses them when he will have to debug later: less cognitive load.
- Today, when the lifetime of a borrow is obvious, you write nothing: a function that borrows one value, or borrows
  one and returns one, needs no annotation (the compiler fills one in for you).
- Two borrows in and one out: `error[E0106]: missing lifetime specifier`: the return type contains a borrowed value
  but the signature does not say whether it is borrowed from `i` or `j`. Real run (`life_two_borrows.out`; today's
  compiler even shows the `<'a>` fix).
- Rust must prove the borrowed number still exists when the function returns: it needs the lineage of each reference.
  Fix: tie both to `'a` and the return value too. If they really live differently, use `'a` and `'b`.
  Real run (`life_borrow.out`): `borrow: 12`, `borrow_two: 15`.
- One of the more irritating parts of Rust; the compiler team works to need them less, but they cannot go without
  losing safety. They prevent use-after-free and dangling pointers (pointing at something that used to be valid),
  which in C and C++ are undefined behaviour the compiler does not catch.
- Storing references: `struct Cat(String)` and the object-oriented pattern `CatFeeder<'a> { cat: &'a mut Cat }`. A
  struct that keeps a reference needs a lifetime: the feeder is valid only while the cat exists ("no Schrodinger's
  cat feeder"). Real run without it (`life_struct.out`): E0106 on the field.
- Main: cats Frodo and Bilbo (cats and hobbits are similar creatures), a Vec of feeders, `for cat in cats.iter()`
  so each feeder gets a reference instead of moving the cat.
- Feeding: `impl<'a> CatFeeder<'a> { fn feed(&mut self) { self.cat.feed() } }`, and `Cat::feed(&mut self)` sets the
  name to "name (purring)". With `&'a Cat` from `iter()`: `error[E0596]: cannot borrow *self.cat as mutable, as it
  is behind a & reference` (`life_cats_iter.out`). So `&'a mut Cat` and `iter_mut()`; then the list itself must be
  `let mut cats` (`life_cats_not_mut.out`: E0596 `cats` is not declared as mutable).
  Real run (`life_cats.out`): `Frodo (purring)`, `Bilbo (purring)`.
- It works if you are sure the Vec of cats stays put. But it gets messy: remove a cat and the feeders are invalid,
  so you cannot drop cats before the feeders. (note, real run `life_cats_remove.out`: `error[E0499]: cannot borrow
  cats as mutable more than once at a time`.)
- The message everybody dreads coming from OO languages: "borrowed value does not live long enough": Rust cannot
  prove the borrow lasts long enough. (note, real run `life_cat_dies.out`: `error[E0597]: cat does not live long
  enough`, "cat dropped here while still borrowed".)
- He has yet to see a case where Rust was wrong. The Mozilla team said lifetimes made them pull their hair out, but
  digging through their C code they found pointers kept too long: real bugs.
- Advice: avoid structs that keep references except a parent-child relation (you point at your children because you
  are responsible for them). Usually better: reference-count the cats with Rc, and Weak references (later) even let
  you check the cat is still around.
  (note, real run `life_cats_rc.out`, `Rc<RefCell<Cat>>`: Frodo is removed from the list and still fed through his
  feeder: `Frodo (purring) (owners 1)`, `Bilbo (purring) (owners 2)`, `cats left on the list: 1`.)
- Summary: every borrow has a lifetime, written for you when it is obvious; you annotate when there are several
  borrows to tell apart, and when a struct stores references. `'static` is an escape hatch, but you must prove it.
- Prefer Rc or Arc over stored references; when you do use references, go top-down: the top owns, users take
  references. Rust is a hybrid (some OO, some functional, some imperative): treat the cat as data, make things that
  act on cats, one place creates the cats and you know when they are let go.
