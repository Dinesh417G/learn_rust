# Ultimate Rust Foundations, Module 2 "Threads", lessons 2.0-2.15: discussion notes

Student's request 2026-12-07 ("Threads │ 2.0 to 2.15 │ not done yet do it"). These are the first sixteen
videos of Module 2 (items 2.2.1-2.2.16), the part before the Night Shift book (2.16-2.20, `notes/book/f2/`).
Captured 2026-12-07 20:00-21:25 from the Ardan player at 1.75x (raw transcripts in the gitignored
`ardan/capture/2.2.1`-`2.2.16`). Every point of each video, in my own words, for discussion.
"(note: ...)" marks something I checked on today's Rust that the video does not say, or says differently.

## 2.2.1 2.0 Introduction (4:26)
- Module 1 recap: hello world, data structures, enums, iterators (moving and by reference), HashMaps,
  serde, and a CLI app with clap. Enough to be productive on small projects.
- Today: system threads. Rust's promise is "fearless concurrency": a whole class of bugs that plague
  other languages (data races) becomes a compiler error instead of a bug you hunt at run time.
- The price: you must prove to Rust that shared data is protected. Once the compiler accepts it, you
  know it will not race, and concurrency becomes much less frightening. You still think about the logic.
- Multitasking in Rust is split in two: system threads (this module) and async/await (next module).
- Road map of the module: what a system thread is and when to use one; parameters and closures; getting
  data back; dividing a workload; tweaking threads (builder); scoped threads (share local data, simpler
  ownership); sharing data between threads with its warnings (deadlocks, poisoning, panics); parking
  threads (asleep, not even scheduled, until needed); channels (ownership travels with the data, which
  keeps the pipeline simple); sending functions to workers (your own thread pool, a work queue);
  CPU affinity (dedicate one or two cores to one job); thread priority (matters less than it used to:
  modern schedulers give everyone a turn, and priority inversion can even make a low thread run faster);
  and Rayon, the shortcut library for everything learnt "the hard way".

## 2.2.2 2.1 System Threads: Overview (6:01)
- A system thread is a full operating-system object. It lets you run several tasks at once; with one CPU
  it just fakes it well.
- Threads live inside their parent process and share its memory. Each thread has its own stack; the heap
  is shared, so the heap is where threads can share data.
- Preemptive scheduling: the OS decides when a thread runs. Your code never has to say "I can yield
  here". A switch means saving and reloading every register, the instruction pointer and the stack
  pointer: a heavyweight operation, though fast on modern Intel.
- With several cores, threads really run at the same time. Creating one still costs microseconds, plus
  waiting until the OS schedules it, and you have little control over the order threads run in (on Linux
  the Completely Fair Scheduler decides when it is your turn).
- Good for: CPU-heavy work. With fewer busy threads than cores you nearly own the CPU and are rarely
  interrupted. Bad for: thousands of network clients, one thread each. The OS spends its time checking
  each thread, loading its state, letting it run a moment, switching away again: wasted CPU.
- Cost to create a thread: about 9,000 ns on Intel/AMD (Skylake), closer to 20,000 ns on ARM. Make a
  thread only when its work is worth that cost.
- Limit: Linux `/proc/sys/kernel/threads-max` (63,700 on his machine); about 8,000 on his Windows box.
  You cannot make 100,000 threads; async can handle that many tasks, because async is built for talking
  to huge numbers of network peers. Threads are built to max out the CPU and crunch numbers.
- Take-aways: creating threads is slow but not terribly slow; often worth making them up front and
  reusing them (a thread pool); only spawn when the work justifies it.
- Threads shine on "embarrassingly parallel" work: the same operation on many independent items. If
  every item depends on the previous one, threads do not help: they wait on each other and you run in a
  straight line anyway.
- Threads also keep a program interactive while calculating in the background; combined with async
  (next module) the two work hand in hand.

## 2.2.3 2.2 Create Your First Thread (5:12)
- New project with `cargo new` inside the session-2 workspace (the course code has everything).
- A plain function `hello_thread()` that prints "Hello from thread!"; main prints "Hello from the main
  thread".
- Every program already has one thread: the main thread. It starts and ends the program; when it ends,
  everything ends.
- `std::thread::spawn(hello_thread)`: makes a new thread and runs the function in it. No brackets:
  you hand spawn the function itself, not its result.
- spawn returns a thread handle (a `JoinHandle`), your grip on the thread from outside. `handle.join()`
  waits for the thread to finish, then main continues (and it gives you the thread's result).
- join returns a `Result` (joining can fail, for example if the thread panicked); for now `.unwrap()`.
  Error handling comes later in the course.
- Forget the join (comment it out): sometimes both lines print, sometimes only the main one. When main
  ends, the child threads are stopped. Whether the child got its turn first is up to the OS scheduler.
- Lesson: you never control how threads are timed relative to each other, including main. Think of a
  thread as an independent program: data goes in, it does something, data comes out. Always join your
  threads, or use a scope that waits for all of them (2.7).

## 2.2.4 2.3 Spawning Threads with Parameters and Closures (6:05)
- Usually you want to give a thread data to work on. `hello_thread(n: u32)` prints "Hello from thread
  {n}".
- Spawn several: keep the handles in a `Vec` (`let mut thread_handles = Vec::new();`). Type inference:
  the hint says "Vec<unknown>" until the first push tells the compiler what goes in.
- `for i in 0..5`: a range, 0 to 4; `0..=5` would include 5. (He says "ranges are inclusive" and means
  the start; the end is excluded.)
- spawn wants a function with no parameters, so wrap the call in a closure:
  `std::thread::spawn(move || hello_thread(i))`. The closure runs in the new thread and calls the
  function with the parameter.
- Why `move`: a thread wants to own the data it uses. The closure may outlive the loop's scope; a
  reference to `i` could point at nothing by the time the thread runs. Rust refuses that. `move` hands
  the value over. `u32` is a Copy type, so the move is really a copy: no clone, no ownership worries.
- Push each handle into the Vec. At the end `thread_handles.into_iter().for_each(|h| h.join().unwrap())`:
  `into_iter` consumes the Vec (each handle moves into the closure and is used up; plain `iter` would
  borrow), `for_each` runs code on every item.
- Run: 0 1 2 3 4 in order once, 0 2 1 3 4 the next time: not deterministic, the OS decides.
- The building block: make a thread, move data in, it runs. Next: getting results back out (sometimes a
  thread just runs in the background forever; often it calculates something for you).

## 2.2.5 2.4 Returning Data from Threads (5:16)
- `fn do_math(i: u32) -> u32`: a loop of 10 doubling steps (`for _ in 0..10`: the underscore ignores the
  counter and silences the warning). Returning from a thread function is like any function: the last
  expression is the result.
- Main: still "Hello from the main thread", a Vec of handles, 10 threads,
  `spawn(move || do_math(i))`.
- A closure needs no return type: it deduces it from what it calls. A closure that calls nothing that
  returns gives `()`, the unit type, exactly like a function.
- `join()` returns whatever the thread returned, wrapped in a Result. The handles Vec is inferred as
  `Vec<JoinHandle<u32>>`: the closure returns u32 because do_math does. You almost never write these
  types yourself.
- Print each result as it arrives (a block with curly brackets after splitting the line). No guarantee
  of order; this time they came back in order: don't count on it.
- Normally you would split data into chunks and recombine the answers (next lesson).
- Fundamentals done: make a thread, wait for it, send data in, pull results out.

## 2.2.6 2.5 Dividing Workloads (9:35)
- The most useful pattern: a big set of data, the same operation on every item. Split it into chunks,
  one thread per chunk, recombine at the end: faster overall.
- New workspace member `divide_work`. `let to_add: Vec<u32> = (0..5000).collect();` (0 to 4999, the end
  excluded; collect gathers the range into a Vec).
- `const N_THREADS: usize = 8;` A constant is a good place for a tuning value you change at compile time;
  constants always need a type. (His laptop has 16 cores; 8 is a convenient number.)
- `let chunks = to_add.chunks(N_THREADS);` He says: "divide the vector up into eight chunks". (note:
  checked on a real run. `chunks(n)` makes chunks of n ITEMS each, not n chunks. With 5,000 numbers and
  `chunks(8)` there are 625 chunks of 8, so the program spawns 625 threads, not 8. The sum is the same,
  so the mistake is invisible. To get 8 chunks: `to_add.chunks(to_add.len().div_ceil(N_THREADS))`.)
- `chunks_exact` exists if every chunk must be the same size. Chunks are slices: references to parts of
  the original Vec, nothing is copied.
- `for chunk in chunks`: each chunk is a `&[u32]`. A thread wants to own its data, so
  `let my_chunk = chunk.to_owned();` turns the slice into its own `Vec<u32>` (to_owned is like clone;
  here a real copy of a few numbers, fine). Scoped threads (2.7) avoid this copy.
- `thread_handles.push(thread::spawn(move || my_chunk.iter().sum::<u32>()));`: each thread sums its
  chunk. You could also write a loop that adds every value; same result.
- Main adds the partial sums: `let mut sum = 0; for handle in thread_handles { sum += handle.join().unwrap() }`.
  The join handles are how the results leave the threads. The `sum::<u32>()` turbofish says which number
  type the thread returns.
- Prints the total (12,497,500). One of "the big three" uses of threads: divide a big job (this, or the
  Rayon version later), background threads doing one task, and a thread pool running any task.

## 2.2.7 2.6 The ThreadBuilder Pattern (8:08)
- Sometimes you want more control over a thread, or to know about the thread you are in.
- `use std::thread;` to type less. Inside `my_thread()`: `thread::current()` describes the current
  thread: an id (usually a number), a name, and `unpark` (2.13). `thread::current().name().unwrap()`:
  name gives an Option (a thread may have no name), unwrap it.
- Naming is optional. It helps in a debugger and in logs (tracing): an error shows which named thread
  it happened in. Unnamed threads are just numbered.
- `thread::Builder::new()`: the builder pattern: start with new, chain settings until the thread is
  described. Options: `name`, `stack_size`, `spawn`, `spawn_scoped`. A short list.
- `.name("Named Thread".to_string())`: a String, purely for you; users never see it.
- `.stack_size(std::mem::size_of::<usize>() * 4)`: `size_of::<T>()` gives a type's size in bytes;
  `::<T>` is the turbofish (turbo.fish exists to help you remember it). On 64 bit a usize is 8 bytes,
  so four of them is 32 bytes. A smaller stack makes threads spawn a little faster and use less memory
  when you run many; too small and the program crashes when the stack runs out (then raise it).
- `.spawn(my_thread).unwrap()`: builder spawn returns a Result (the plain spawn panics instead), and gives
  a JoinHandle. Run: "Hello from a thread named Named Thread".
- Default stack: 2 MB per thread (the Linux default). Not much on a server; a lot at 10,000-30,000
  threads, but by then you should be using async. Worth trimming on embedded or a small VM ("reduce
  your Amazon bill"). (note: the OS rounds a tiny request up to its minimum stack size, so the 32-byte
  request still gets a working stack. Checked on a real run.)

## 2.2.8 2.7 Scoped Threads for Easy Local Data Sharing (10:07)
- Scoped threads: added to the standard library about a year before the video (Rust 1.63, 2022),
  inspired by Rayon. A scope makes a group of threads and guarantees they have all finished when the
  scope ends: no join handles needed, and the threads may borrow local data, because Rust can prove the
  data outlives them. Fewer `to_owned` and `clone` copies.
- The flip side: a thread in a scope cannot run forever. The scope waits for every thread.
- The chunk example again. `use std::thread;` (his habit: type away, let rust-analyzer add the import).
  `const N_THREADS: usize = 8;`, `let to_add: Vec<u32> = (0..5000).collect();` (collect needs the type,
  either on the variable or on collect), `let chunks = to_add.chunks(N_THREADS);`.
- `let sum = thread::scope(|s| { ... });`: a block's value can be assigned. The closure gets the scope
  handle `s`. Making no thread in it: nothing happens, execution goes on.
- Inside: a Vec of handles, made inside the scope: the threads do not exist outside it, so neither should
  their handles.
- `let thread_handle = s.spawn(move || chunk.iter().sum::<u32>());`: like `thread::spawn`, but on the
  scope. `thread::spawn` without `s.` would be a normal global thread again. The chunk is a borrowed
  slice; no to_owned, no copy, because `to_add` stays valid the whole time.
- Results still come through the handles. If the threads only work on shared state, skip the joins:
  the scope joins everything when it ends.
- End of the scope: `thread_handles.into_iter().map(|h| h.join().unwrap()).sum::<u32>()` with no
  semicolon: the value falls out of the scope into `let sum`. rustfmt breaks the long line up.
- Prints the same answer, very slightly faster (the copy is gone). Cleaner: no copies, the code is
  self-contained and easy to move into a function. Doesn't have to be a sum: a median, anything.
- When you have many calculations to run, a scoped pool is often the way to go.

## 2.2.9 2.8 Sharing Data with Atomics (18:12)
- So far the data flowed simply: make it, use it, done. Real programs often need a global (whose access a
  module can limit) or data shared by all threads, made `static` because the threads live long.
- First what Rust will not let you do: project `footgun`, using `unsafe` to shoot yourself in the foot
  concurrently. Code that is valid in other languages, to show why Rust has its rules.
- `static` outside any function: one shared copy. Read-only statics are fine (the compiler may even
  replace the reads with the constant).
- `static mut COUNTER: i32 = 0;` (statics are upper case by convention): no warning yet, merely having
  it is no problem.
- 1,000 threads (enough that they collide often), each loops `for _ in 0..1_100` doing `COUNTER += 1`.
  Error: the operation is unsafe and needs an unsafe block. He wraps it in `unsafe { }` "because the
  compiler is my friend". Printing a `static mut` is unsafe too: another unsafe block.
- Runs: 109,094,733?? (he means: not 1,000 x 1,100 = 1,100,000), and a different answer every run. That
  is a data race. "Use unsafe" really means "rethink what you are doing".
- Why: `+= 1` is three steps: read the value, add one, write it back. Two threads read the same value,
  both add one, both write: one increment is lost. Everything out of sequence, wrong result.
- C and C++ give no protection; Go finds some races with a flag; Rust finds them at compile time, and a
  missed one counts as a bug in Rust that the core team will fix. Uber found thousands in its Go code
  once Go could detect them, and more that Go could not.
- "FootGun for a reason: do not do this in real code." (avoid "explaining to your manager why the
  quarterly sales numbers are wrong").
- The fix: synchronization primitives, in `std::sync`. First the atomics: the easiest way to make
  numeric operations thread-safe. Atomic as in "the smallest thing, indivisible": no other thread can
  change the number in the middle of the operation.
- `static COUNTER: AtomicI32 = AtomicI32::new(0);` from `std::sync::atomic`. No `mut`: interior
  mutability (the type changes itself inside, the outside stays unchanged) versus exterior mutability
  (`mut`). Atomics exist for all primitive integers (8/16/32/64 bit, usize = your CPU's word) and for
  pointers (safe pointer swaps in low-level code).
- `+=` no longer compiles for an AtomicI32: use `COUNTER.fetch_add(1, Ordering::Relaxed)` (returns the
  previous value if you need it). The ordering parameter: `Relaxed` = a hint to the CPU, do not work hard
  to keep the additions in the order they came; `SeqCst` (sequentially consistent) = apply them in
  arrival order. You cannot control thread order anyway, so Relaxed is fine here.
- Reading: `COUNTER.load(Ordering::Relaxed)` (also atomic; works while threads still run). No unsafe left.
- Same answer every run, debug or release: it compiles down to a CPU instruction that cannot be
  interrupted. The orderings are one place where the documentation is your friend (not every option on
  every CPU; the ones listed work on Intel, AMD and ARM; the C++ standard defined them). Book: Mara Bos
  ("Rust Atomics and Locks"), how to build your own atomics.
- Speed (his travel laptop, 1.1 million additions): debug: wrong answer ~0.1 s, atomic ~0.2 s (debug adds
  checks: overflow panics and suggests checked arithmetic; bounds checks). Release: wrong answer
  ~0.03 s (useless), atomic ~0.1 s: still fast.
- Moral: release mode can hide bugs (the broken version sometimes gives the right number because the
  loop finishes too fast to collide). Atomics only exist for numbers; more complex data needs another
  primitive: mutexes next.
- (note: Rust 2024 (the default edition now) refuses even to compile the footgun's print: taking a
  reference to a `static mut` is a hard error (`static_mut_refs`). The `+= 1` inside unsafe still
  compiles. Checked on a real run.)

## 2.2.10 2.9 Sharing Data with Mutexes (9:48)
- Atomics only cover the basic numeric types. To share a String, a Vec or a complex type: Mutex,
  RwLock, and a few esoteric ones.
- A mutex is like a traffic light: green, you get the data and do what you want; red, you wait your
  turn. Many threads on one mutex can cause a traffic jam. Lock as late and release as early as you can.
- Preview of Module 4's Drop: you never have to remember to unlock; the lock opens when the guard goes
  out of scope.
- `static NUMBERS: Mutex<Vec<u32>> = Mutex::new(Vec::new());` from `std::sync`. A mutex wraps the type
  it protects, like a Vec wraps its items; nested types give the double angle brackets.
- 10 threads, handles kept ("don't forget to store the handle"; scoped threads would skip this).
- In each thread: `let mut lock = NUMBERS.lock().unwrap();` (lock returns a Result, see 2.11).
  The guard dereferences automatically to the Vec (use `*` when you need the value itself). The thread
  waits at the light until green. `lock.push(1);`. When the guard's scope ends, the lock is released.
- Main: join all, then lock again (any access to a mutex needs a lock, main thread included) and
  `println!("{:#?}", lock)`: `#` = pretty print. Ten 1s.
- Slower than atomics: contention. A mutex actively takes the lock, holds it, releases it. In his
  benchmark (the same 1.1 million operations) debug mode with a mutex took almost a second: each
  operation makes the others wait, the program becomes more serial.
- Lessons: if an atomic will do, use it; finer-grained locking if you can; a mutex is still reasonably
  fast, but justify the cost. Sometimes a plain loop without threads is faster. "Use a mutex when you
  need it."

## 2.2.11 2.10 Read/Write Locks (14:39)
- Mutexes protect but serialize: threads trip over each other. A very common pattern: data read often,
  changed now and then. RwLock = a traffic light where you ask to lock for reading or for writing. Any
  number of readers at the same time, no contention: very fast. A write lock waits for all readers to
  finish and then is exclusive, like a mutex. For "build some data, read it a lot, write it sometimes"
  the RwLock is your saviour.
- Second pattern: lazy initialization. When does a global start to exist? Constant things (an empty Vec)
  are set up by the compiler in advance. Dynamic things, or types without const construction
  (floating point, many String cases, though Rust gets more const-friendly), need initialization at
  first use.
- Crate `once_cell` ("on its way into the standard library, half of it already there"): lazy
  initialization. The old way was the `lazy_static!` macro: deprecated, replaced by `Lazy` (easier, no
  slow-compiling macro). "Cell" = a unit of memory. Feature `parking_lot` exists: ignore unless told.
  (note: done since then: `std::sync::LazyLock` in Rust 1.80, 2024. No crate needed today.)
- `use std::sync::RwLock; use once_cell::sync::Lazy;` (once_cell mirrors std's layout).
- `static USERS: Lazy<RwLock<Vec<String>>> = Lazy::new(|| RwLock::new(build_users()));`: Lazy on the
  outside, RwLock inside, Vec of Strings inside that ("hopefully I got the right number of angle
  brackets"). Lazy::new takes a function, like spawn: runs on first access, inside the RwLock's new, so
  no early race.
- `fn build_users() -> Vec<String> { vec!["Alice".to_string(), "Bob".to_string()] }` (the names from
  security papers).
- `read_line()` from Module 1 again (buffer, stdin().read_line, trim, to_string).
- A background thread, handle ignored (it loops forever, stops at Ctrl-C or when main ends):
  `loop { println!("Current users (in a thread)"); let users = USERS.read().unwrap(); println!("{users:?}");
  std::thread::sleep(Duration::from_secs(3)); }`. Sleep tells the scheduler "come back later"; a
  sleeping thread costs almost nothing. Duration (std::time) takes care of the units.
- Main loop: "Enter a name to add to the user list (q to quit)"; `q` breaks; otherwise
  `let mut lock = USERS.write().unwrap(); lock.push(input);`. Writing blocks the program only for that
  moment.
- Run: Alice, Bob every 3 s; he adds Herbert, Fred, Doug, Blah. q quits: when main ends the child threads
  end. Joining that thread would hang forever, so don't.
- (note: checked on a real run, typing with pauses. The reader thread keeps `users`, its read guard, until
  the end of the loop body, so it holds the read lock through its 3 s sleep. A write must wait for that
  nap: Herbert typed at 1.0 s, the prompt came back at 3.0 s. With the print in its own `{ }` block the
  lock opens before the sleep and the prompt returns at once (1.0 s). The 2.11 lesson's rule: hold a lock
  as briefly as you can.)
- Learnt: RwLock is more efficient than a mutex for read-mostly data; lazy initialization when the
  initial value is not const (a `const fn` can be assigned directly); a background thread can just be
  spawned and dies with the program.

## 2.2.12 2.11 Deadlocks, Panics and Poisoning (18:28)
- Recap: threads, data in and out, scopes, sharing (atomics, mutexes, RwLocks). Now the complexity: what
  the Result from lock() is about (poisoning), deadlocks ("Rust provides no protection whatsoever"), and
  asking "can I have the lock now?". Rust protects you from data races, not from logic pain or a frozen
  program.
- Deadlock: `let my_shared = Mutex::new(0);` (defaults to i32), `let lock = my_shared.lock().unwrap();`
  then the same line again. The program runs forever ("if I came back in a week it would still be
  running"). The first lock holds the light red; the second waits at the eternal red light. (Works with
  an RwLock too: two writes, or a read that never ends before a write.)
- Protection 1: a scope `{ let lock = ...; }` around the work: the lock is released when the scope ends.
  Mutexes do not guarantee fairness, but another waiting thread will probably get a turn. Deep nesting
  reads badly: write a function instead.
- Protection 2: `try_lock`: "can it be my turn now?" `if let Ok(_lock) = my_shared.try_lock() {
  println!("Got the lock") } else { println!("No lock") }` (if let = a match with one arm). Lets you do
  something else and come back later.
- He hit "my_shared does not live long enough" and made it a static: `static MY_SHARED: Mutex<u32> =
  Mutex::new(3);`. (note: on Rust 2024 the local version compiles; the 2024 edition shortened how long
  the temporaries of an `if let` and of a block's last expression live. Checked on a real run.)
- try_lock is an escape hatch (send the job to another worker), but messy: did I get it? no, what now?
  Often you just lock and wait, and very carefully avoid deadlocks: lock, do the work (or copy the data
  out), unlock as fast as you can, never lock twice in the same scope. The compiler will not warn you.
- `std::mem::drop(lock)`: releases it now, as if it left scope; the variable is gone, any destructor
  (the Drop trait) runs. Common when you hold a read lock and need a write lock: drop the read first.
  After drop, the second lock works: "Got the lock".
- Poisoning: a thread that holds a lock panics. Usually only that thread ends, not the program (good for
  servers: fail the task, not the server). But the data inside may be half-changed: Rust marks the mutex
  poisoned.
- `fn poisoner() { let mut lock = MY_SHARED.lock().unwrap(); *lock += 1; panic!("The poisoner strikes!"); }`
  Main: spawn it, print `handle.join()` (an Err: the thread crashed), then print `MY_SHARED.lock()`
  (an Err: PoisonError). "Bad data is always worse than no data" (try finding the corrupted rows in a
  big database). Irritating when the thread only read; Rust cannot know that.
- `parking_lot` crate: mutexes and RwLocks without poisoning and without unwrap, otherwise the same.
- Recover: `let recovered = MY_SHARED.lock().unwrap_or_else(|poisoned| { println!("Mutex was poisoned,
  recovering data..."); poisoned.into_inner() });` `into_inner` hands back the data you can no longer
  fully trust. Save what matters, then fix the program.
- Summary: deadlock = locking the same mutex twice in one thread, it never recovers; scope locks;
  `mem::drop`; poisoning and recovery.

## 2.2.13 2.12 Sharing Data with Lock-Free Structures (7:23)
- Lazy, RwLock, Vec, your type: long type names, exterior mutability. Interior mutability turns it round:
  a structure with the lock inside and plain methods outside, hiding the complexity.
- crates.io has such types. DashMap (and DashSet): mature (version 5 then), very fast, used in many big
  projects including his own open-source ones. Map-like data without thinking about locks, at a small
  cost.
- `cargo add dashmap` and `once_cell`. `static SHARED_MAP: Lazy<DashMap<u32, u32>> = Lazy::new(DashMap::new);`
  Just two levels; without a static you would not need Lazy either.
- 100 threads (`for n in 0..100`, move n), each loops forever: `if let Some(mut v) = SHARED_MAP.get_mut(&n)
  { *v += 1 } else { SHARED_MAP.insert(n, n) }` (the entry API would also work): each thread counts how
  often it got in. Mutable access with no visible lock: DashMap does it.
- Main sleeps a while, prints the map, ends; the unjoined threads are killed. (Live-coding slip: he first
  added the crate `lazy` instead of once_cell.) The map printed while the threads were still adding.
- (note: DashMap 6.x today, not 5. Inside it is not lock-free: the map is split into shards, each behind its
  own RwLock, so threads on different shards do not meet. Real run on this PC (12 cores): the map printed
  after 2 s held only about half the 100 counters; asking `len()` while 100 threads hammer the map waited
  7-13 s for the shard locks. 100 threads that never rest on 12 cores: the warning of 2.1. Printing the
  static also shows the wrapper: `Lazy { cell: OnceCell({...}) }`.)
- Other lock-free structures: crate `crossbeam` (skip lists and trees). Look at crossbeam or DashMap to
  avoid "the cognitive overload" of sharing data by hand.

## 2.2.14 2.13 Parking Threads (7:13)
- A thread that should do nothing until woken from outside. Simplest way: parking (remember `unpark` on
  the thread handle in 2.6).
- A thread can only park itself (you cannot park it from outside); anyone can unpark it. The OS ignores a
  parked thread until it is signalled (inside, a condition variable).
- A parked thread stays parked until unparked. Joining one: on some platforms an error, on others the
  program never ends. Be sure to unpark it or end the process.
- `fn parkable_thread(n: u32) { loop { std::thread::park(); println!("Thread {n} is unparked, briefly"); } }`
  `park_timeout(duration)` also exists: wakes by itself after the time, but unlike sleep it can be woken
  early.
- 10 threads, handles in a Vec (`spawn(move || parkable_thread(n))`). `read_line` again.
- Main loop: "Enter a thread number to unpark, or q to quit". `if let Ok(number) = input.parse::<usize>()`
  (first use of parse in the course: it returns a Result, a number or not; turbofish says the type; usize
  because a Vec is indexed by usize). `if number < 10 { threads[number].thread().unpark() }`
  (or `< threads.len()`).
- Run: the chosen thread wakes, prints, parks again. Out of range or "blah": nothing.
- The start of a thread pool: threads made up front, parked until there is work.

## 2.2.15 2.14 Sending Data Between Threads with Channels (8:34)
- Often data must flow between threads (workers to a collector, to main). Rust has channels in std:
  `mpsc` = multi-producer, single-consumer: many senders, one receiver. More (multi-receiver, broadcast):
  the `crossbeam` crate.
- Differences from Go: Rust channels are strongly typed, one type per channel. He likes an enum
  (Rust enums can hold data). Channels need no explicit close: drop semantics, like mutex guards; when
  nothing refers to a channel it disappears.
- `use std::sync::mpsc;` `enum Command { SayHello, Quit }`.
- `let (tx, rx) = mpsc::channel::<Command>();` (a tuple, destructured; "I always have to look up which
  comes first"; the turbofish says what travels in it). tx = sender/transmitter, rx = receiver.
- `let handle = std::thread::spawn(move || { while let Ok(command) = rx.recv() { match command {
  Command::SayHello => println!("Hello"), Command::Quit => { println!("Quitting now"); break; } } } });`
  move only takes what the closure uses. Only one receiver (it cannot be cloned); clone the sender as
  often as you like. `recv` returns Ok(message) or an Err when the channel is gone. `while let`: keep going
  while the pattern matches. A waiting recv parks the thread (condition variable): almost no CPU.
- Main: `for _ in 0..10 { tx.send(Command::SayHello).unwrap(); }` (send fails if the channel is gone),
  then `tx.send(Command::Quit).unwrap();`, `handle.join().unwrap();`. Prints Hello ten times, then
  Quitting now.
- A common use: telling child threads to clean up before they finish (otherwise they are just killed).
- In real programs the messages carry much more; you can even send a function ("run this now", next
  lesson). Moving data into a channel moves ownership along: a pipeline passes ownership stage to stage,
  and the memory model does not hurt you. References are possible but you must prove the data lives long
  enough: "a good way to tie yourself in knots". Same data down several channels: `Arc` (Module 4).

## 2.2.16 2.15 Sending Functions to Worker Threads (13:57)
- Last lesson hinted: instead of data, send a worker thread a pointer to code to run. The building block
  behind many thread pools (Rayon, Crossbeam, and tomorrow's async). Not code you will often write
  yourself: code that shows what is really going on.
- `use std::sync::mpsc;` and a type alias (new in the course): a short name for a complicated type,
  easier to read: `type Job = Box<dyn FnOnce() + Send + 'static>;`
  - `Box`: a smart pointer, never null, points at the heap, frees what it holds when it goes out of scope
    (details in the memory module). Not unsafe.
  - `FnOnce`: a function you do not intend to keep around, run once.
  - `Send`: safe to hand ownership across a thread boundary. Most types are Send; Sync (safe to use from
    several threads at once: mutex-wrapped, RwLock-wrapped, atomic, interior mutability like DashMap) is
    rarer. Types are Send and Sync automatically unless they contain something that is not.
  - `'static`: "should really be named immortal": the job must not hold anything that can go away (lifetimes
    in Module 4).
- `fn hi_there() { println!("Hi there!"); }` ("a jolly greeting, a change from hello").
- `let (tx, rx) = mpsc::channel::<Job>();` (now you see why the alias: the type is long). One worker:
  `let handle = std::thread::spawn(move || { while let Ok(job) = rx.recv() { job(); } });` A function
  pointer runs by putting parentheses after the variable. (No parameters here; they are possible.)
- Ways to make a job (he is "sneakily teaching ways to work with functions"):
  `let job1 = || println!("Hello from the thread!");` a closure in a variable;
  `let job2 = || { for i in 0..10 { println!("{i}"); } };` a longer closure with a loop;
  `hi_there` a normal function; `|| println!("I'm in the box!")` written straight into `Box::new`
  ("a song from the 80s").
- Send each: `tx.send(Box::new(job1)).unwrap();` A box: "it does not matter what is inside, it knows its
  size", like the boxes in your attic.
- `handle.join().unwrap()` at the end: "we are not going to terminate until that thread is done, which it
  will never be". All four jobs run: Hello from the thread!, 0-9, Hi there!, I'm in the box!
  (note: checked on a real run: the program then hangs. The worker waits for more jobs and `tx` still
  exists. Dropping `tx` before the join ends it, as 2.14 said: a channel closes when nothing refers to it.)
- About 30 lines: a powerful pattern, the beginning of a thread pool. The rest is up to you: a pipeline
  that sends results to another channel, and so on. The safety rules stay (Send and Sync are checked):
  no high-wire act without the unsafe net.
- Back to the command pattern: `enum Command { Run(Job), Quit }`; channel of Command; the worker does
  `match command { Command::Run(job) => job(), Command::Quit => break }`. Send
  `Command::Run(Box::new(...))` then `Command::Quit`; join. (Live slip: "Command defined multiple
  times": an accidentally accepted import.) Now the program prints the jobs and exits.
- A primitive job queue. Real ones queue the jobs for the next free thread, may build a backlog (which must
  not grow forever), and decide what to do with the results. You can retask channels, change the flow,
  even build something like Rayon: "a flexible generic system that can make Rust do what you need, fast".

## Checked on today's Rust (real runs, `notes/book/f2a/code/*.out`)
- Without a join, 3 of 6 runs lost the thread's line. Five threads came back in three different orders.
- `chunks(8)` on 5,000 numbers = 625 chunks = 625 threads; `chunks(5000.div_ceil(8))` = 8.
- Footgun on edition 2024: compile error (shared reference to a mutable static). On 2021: debug runs gave
  1,099,113 / 1,099,569 / 1,098,033; release gave 1,100,000 twice: release hides the race.
- Atomic vs mutex, 1,000 threads x 1,100 additions (this PC): debug 0.034 s vs 0.133 s; release 0.034 s
  vs 0.035 s.
- Double lock on Windows: hangs ("first lock taken", then nothing).
- `try_lock` with a local mutex: compiles on 2024 (prints No lock), E0597 on 2021.
- Poison: `join()` gives `Err(Any { .. })`, the lock gives `Err(PoisonError { .. })`; recovery gives 4.
- Receiver has no `clone` (E0599). The 2.15 job worker hangs after the jobs until `tx` is dropped.
- RwLock users: the write waits for the reader's nap (see 2.2.11). DashMap: shards, 7-13 s for len().
