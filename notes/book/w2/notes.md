# Notes: webinar 7.2.1 Fearless Concurrency with Rust (Book 29)

Herbert Wolverson, live webinar, 2024-08-27, 1:37:06 in the player (talk 13:07-55:04 of the 1.75x capture; the
first ~18 min of video are the waiting room, silent). No course repo in `ardan/`: every program is typed from the
slides, grabbed from the video (seek + zoom). The slide PDF attached to the lesson was not downloaded.
Grey words on the slides (`data:`, `: Sender<i32>`, `extern "rust-call" MyDrop(i32) -> MyDrop`) are RustRover's
inlay hints, not typed code. Real runs: `code/ws_run.py` (package `crew`, edition 2024, rayon 1.12, dashmap 6.2.1,
crossbeam 0.8.4, parking_lot 0.12.5; corners compiled alone with rustc; the C++ slide with MSVC 14.44).
"(note, today: ...)" = what the runs on this PC (Rust 1.96, Windows 11, 12 cores) showed that the webinar did not.

## 0. Intro (13:07)
- "Fearless concurrency": Rust's advertising tagline since before 1.0 (2015). Doing several things is always
  complicated; Rust makes it more straightforward and much harder to shoot yourself in the foot.
- A laptop's cores do nothing without a thread on them: no concurrency, unused power.
- Herbert: Ardan Labs Rust trainer and consultant; Hands-on Rust, Advanced Hands-on Rust (beta, pragprog), Rust
  Brain Teasers, the Rust roguelike tutorial; lead developer of LibreQoS; maintains bracket-lib.
- Agenda: what a thread is, why hard; Hello World; std threads, scoped threads, Rayon ("easy mode"); ownership and
  borrowing with threads; Mutex, poisoning, deadlocks; RwLock; interior mutability ("the secret sauce"); lock-free
  structures; channels (Go people: bread and butter) to decouple a program from a rat's nest of shared control vars.

## 1. What a thread is (16:08)
- First reference he found: 1967, IBM OS/360 manual (room-sized mainframe, batch work).
- Before threads, Unix used `fork`: a whole copy of the process; cheaper later with copy-on-write.
- A thread runs in the same memory as the program, but has its own scheduler entry, call stack and state, and is
  preemptively multitasked: interrupted at any moment (unless in a critical section). The OS saves instruction
  pointer and registers, switches, restores. Can happen as often as every 16 µs. Cheap on x86/x64; old ARM was
  horrific, so early ARM systems used cooperative multitasking.
- Threads are heavier than async: tens of thousands of async tasks, not tens of thousands of threads. Modern Linux
  schedules waiting threads well; Mac and Windows not quite as well. He could spawn about 30,000 threads on his
  Linux desktop before errors.
  (note, today: 10,000 threads alive at once with `Builder::stack_size(64 KiB)`, spawned in 108 ms = 10.9 µs each,
  all joined after 327 ms. A program with no threads of its own shows 4 threads in Windows, debug and release.)
- All async systems use threads underneath. `std::thread` is a thin wrapper over the OS thread API: no lost speed.

## 2. Why threads are hard (18:15)
- Meme: "A programmer had a problem. He thought: I know, I'll use threads. Has now problems two he."
- A program read top to bottom becomes many things at once; any thread can be interrupted at any time, like a
  colleague's unscheduled meeting. Unlocked output comes out jumbled; you don't control the scheduling.
- Shared data: two threads changing one value without a blocking primitive almost never give the expected answer;
  the program is quietly corrupted, "really fast". Globals written from all over: impossible to debug. Spaghetti.
  Bill: the best code is code you can read from top to bottom.
- Not always faster: CPU caches must be kept in sync; a 16 µs switch can cost more than sorting a million numbers.
  Ask "do I need threads?" first.

## 3. Two programs that lie (20:37)
- C++: 8 `std::thread`s print `"Hello World" << i`, then join. Output on the slide: lines merged and torn
  ("Hello WorldHello WorldHello World02", a lone "1"). C++ syntax looks like Rust's: Rust began with Graydon Hoare's
  team at Mozilla fighting C++ problems.
  (note, today: built with MSVC 14.44 /O2, 20 runs: 2 runs had torn or merged lines.)
- Rust's `println!` locks stdout for the whole line: no garbage, but slower. A program that prints a lot should take
  the lock once (`stdout().lock()`).
  (note, today: the same 8-thread program in Rust, 20 runs: 0 torn lines, 16 different orders. 8 threads x 50,000
  lines to a file: println! ~1.2 s, one lock per thread ~0.78 s.)
- Go: 100 goroutines each add 1 to a global counter 10,000 times: a different answer every run. Incrementing is
  load, add, store; an interruption between them loses updates. Go has a race detector: turn it on. Uber reported
  tens of thousands of such bugs. Rust can't protect races between services over the network; inside a program it
  does.
  (note, today: Go not installed. The same program forced into Rust with `unsafe` and `static mut`: debug runs gave
  147,657 to 217,376 of 1,000,000; release gave 1,000,000 three times: the optimiser hides the race, it is still
  undefined behaviour.)

## 4. Hello thread (22:42)
- `thread::spawn(|| println!("Hello Thread"))`, then `println!("Hello World")`, then
  `join_handle.join().expect("Something went horribly wrong")`. spawn takes a closure or a function name without
  parameters. Without join, "Hello Thread" may or may not print. join usually doesn't fail, hence unwrap/expect.
  "Order isn't deterministic."
  (note, today: 200 runs on this PC: "Hello World" came first 200 times.)
- Chat: Rust version of the Go program? Shown in the previous webinar, not repeated.

## 5. std::thread (24:23)
- Upside: simple, foolproof, ideal for an independent job. `thread::Builder` for stack size (and names).
- Priority and CPU affinity are not in std: crates, because platforms differ too much.
- The capture problem (slide 1): `let mut counter = 0`, 8 spawns each doing `counter += 1` a million times, then
  `handles.into_iter().for_each(|h| h.join().unwrap())`. Does not compile: the data-race protection. Rule: many
  read-only borrows or exactly one mutable. `mut` also means "compile-time mutex".
  (note, today: E0373 closure may outlive `counter` + note "function requires argument type to outlive `'static`" +
  help "use the `move` keyword"; then E0499 cannot borrow `counter` as mutable more than once.)
- Slide 2: an `AtomicU32` (not `mut`), `fetch_add(1, Relaxed)`. Error: "function requires argument type to outlive
  'static", and it suggests `move`, which would move the atomic into the first thread. std::thread can't know the
  thread ends before main; join is fallible; proving it is the halting problem. Technically correct, "trying a
  little too hard".
  (note, today: the same E0373. Taking the `move` advice: E0382 "use of moved value: `counter`", "value moved into
  closure here, in previous iteration of loop". The compiler now names the type `Atomic<u32>`: today's std defines
  AtomicU32 as an alias of the generic `Atomic<u32>`.)
- Slide 3: a `static COUNTER: AtomicU32` (the early-Rust way): lives before main and to the end; compiles, right
  answer. But statics in functions called again and again keep their value: not what you expect.
  (note, today: the counter in a function called twice: first call 8000000, second call 16000000.)
- Slide 4: return a value through the JoinHandle: each thread counts in a local, returns it, main sums the joins.
  Downside eight more additions; upside no globals, readable.
  (note, today: 8000000 in ~4.8 ms debug, ~0.4 ms release; most of it is starting 8 threads.)
- std::thread shines for detached threads: timers, network I/O, hardware interrupts, the actor model.

## 6. Scoped threads (28:44)
- Added after 1.0 because people complained. `thread::scope(|scope| { scope.spawn(|| ...) })`: every thread ends
  when the scope ends, so local data can be borrowed. Join is automatic unless you want return values.
- Perfect for batch / scientific work: split data (even `chunks`), all cores, no segfault at the end. More verbose;
  don't forget to use the scope you made.
  (note, today: the slide's atomic counter: 8000000 in ~74 ms debug, ~50 ms release. All 8 threads fight over one
  atomic: about 100x slower than the return-a-value version in release.)
- Chat: in a scope you only need join handles to get data back; the scope joins the rest.

## 7. Rayon (30:23)
- Almost as old as Rust, inspired by Intel Threading Building Blocks. Easy, fast, less control: not for timing-
  sensitive work with many moving parts. One thread per core on first use, idle until work. Tasks, not threads:
  halfway between async and threads. Work stealing.
- `use rayon::prelude::*;` and `iter()` -> `par_iter()`: works with map/fold/for_each/sum. Safety kept; a Mutex
  works inside.
  (note, today: 12 threads in the pool; the slide program 8000000 in ~0.2 ms release, ~5 ms debug.)
- His recommendation: async for I/O-heavy work, threads for computation, mix the two.
- Warning: someone's `par_sort` of a million u64 was slower than the single-threaded sort.
  (note, today: 1,000,000 u64: sort 14.5 ms, par_sort 3.9-4.0 ms (3.7x faster); 10,000 u64: 0.14 vs 0.15-0.26 ms
  (no gain); 10,000,000: 184 vs 83 ms. The warning holds for small inputs, not for a million on this PC.)
- Summary: std::thread for separate jobs; scope to fan out over local data and gather; Rayon when threads are not
  the point but a job must go faster ("sped up 30-40x with two lines").

## 8. Memory: ownership with threads (34:12)
- Ownership rules exist partly because of threads. A single-threaded Windows program shows 3-4 threads in Task
  Manager. No garbage collector, unlike Go, Java, C#. Keep ownership simple and natural.
- LibreQoS: one thread per CPU plus two; one crash in production in two years across hundreds of ISPs.
- Move by default: `do_it(s)` moves the String; using `s` after fails. Moving into a thread: `move ||`; destructive,
  the original no longer exists. Hand data to threads, they clean up.
  (note, today: E0382 "borrow of moved value: `s`" for both slides; it suggests `s.clone()` / cloning before the
  closure.)
- Drop: like a C++ destructor; automatic at end of scope, nested. Slide: `struct MyDrop(i32)` with `impl Drop`,
  moved into a thread: "Doing it: 1 / Dropping: 1 / Program Ending". C++ `std::move` is not destructive (leaves an
  unknown state): one of its biggest footguns.
  (note, today: the slide's `let d = MyDrop;` then `d(1)` compiles: a tuple struct's name is a constructor function,
  and the grey hint on the slide says so: `extern "rust-call" MyDrop(i32) -> MyDrop`. Output as on the slide.)
- Borrowing: a reference to something that must stay valid. Scoped threads can borrow from outside; plain threads
  only `'static`. Slide: 10 scoped threads print a borrowed String (10 lines). Mutable borrow from 10 threads does
  not compile; cloning won't change the original; atomics only exist for primitives.
  (note, today: E0499 cannot borrow `my_data` as mutable more than once at a time.)

## 9. Mutex, poisoning, deadlocks (38:27)
- Mutex = mutual exclusion; `mut` in Rust also means compile-time mutex. Locking serialises: 10 threads in a queue,
  no speed-up. Unlike other languages the Mutex holds its data: no access without the lock. The Mutex isn't `mut`;
  the guard is. No unlock call: the guard's Drop releases it.
  (note, today: "Hello, World!!" up to 10 extra "!", one per thread.)
- Why unwrap: a thread that panics while holding the lock poisons it; later `lock()` returns `Err(PoisonError)`.
  For safety (the data may be broken), but verbose. parking_lot: slightly faster, no poisoning.
  (note, today: the panic message now carries the thread id: `thread '<unnamed>' (17860) panicked`. The slide's
  `let lock` gives an unused-variable warning. parking_lot version prints 42. With std the value is still there:
  `is_poisoned: true`, `unwrap_or_else(|e| e.into_inner())` gives 43; a named thread (`Builder::name`) shows
  `thread 'recoater'` in the panic.)
- Locking the same Mutex twice on one thread deadlocks: zero CPU, never wakes, the compiler says nothing (true in
  most languages). Deadlock-detecting mutex projects exist, not ready.
  (note, today: it printed "taking the second lock" and was still waiting after 3 s; `try_lock` returns
  `Err("WouldBlock")` at once.)

## 10. RwLock (41:03)
- In std; `.read()` / `.write()`; many readers or one writer, like `&` / `&mut`. Warnings: a read lock is slower than
  an uncontested Mutex; easier to deadlock (the writer waits for every reader; don't hold a read lock forever).
  Use only for many readers + occasional writer, and only after you are at home with Mutex.
  "The best code is code you can still understand after a vacation."
  (note, today: 3 readers read at 0 ms, the writer asking at 50 ms waits until all let go at 300 ms. Uncontested,
  10 M each: Mutex lock 7.6 ns, RwLock read 7.4, RwLock write 7.4, parking_lot 7.3: no read penalty on this PC.)

## 11. Interior mutability (41:55)
- Why the Mutex is not declared `mut`: interior mutability and the `Sync` trait. Sync is auto: a struct whose
  fields are all Sync is Sync. Implemented by Mutex, RwLock, atomics; or one line of `unsafe impl` ("think very
  carefully"; he won't show it).
- Hide complexity: `struct MyComplexThing { data: Mutex<String> }`, `fn do_something(&self)` locks and pushes "!".
  Users never see the Mutex; `&self`, not `&mut self`; you can swap the lock later without breaking them.
  (note, today: 10 scoped threads call do_something on a non-mut value: "!!!!!!!!!!".)
- Improve concurrency: `MultiPartThing { data, data2, data3: Mutex<String> }` (use real names): each function locks
  only its part.
  (note, today: three workers, 200 ms each: one Mutex for all = 601 ms, one Mutex per part = 200 ms. RefCell in
  threads: E0277 `RefCell<String>` cannot be shared between threads safely, "use RwLock instead".)

## 12. Arc (44:04)
- No garbage collector "unless you want it": Arc = an atomic usize (the count) next to the value on the heap. Clone
  increments, drop decrements, zero destroys. Like C++ `shared_ptr`; early garbage collectors worked this way.
- Slide: `Arc::new(MyDrop(1))` cloned into 10 threads: "Thread n" 10 times and one "Dropping: 1".
  (note, today: strong_count 10 after the clones, 1 after the joins, "Dropping: 1" after main's last line. Rc in a
  thread: E0277 `Rc<i32>` cannot be sent between threads safely. The slide's `Arc::new(data: MyDrop(1))` typed as
  shown does not compile: `data:` is RustRover's parameter hint.)
- Clone is nanoseconds; one shared value, effectively garbage collected; circular references "mercifully rare".
  (note, today: Arc clone + drop 7.4 ns; cloning the 100 MB Vec inside it 9.8 ms; an Arc is 8 bytes on the stack.)
- Use it all the time: global config read once into an Arc, database pools, gatekeeper to hardware in embedded;
  when ownership isn't clear (high fan-out, last one cleans up via Drop); when clone is expensive (GBs). Combine
  with interior mutability for the part that changes. LibreQoS is over 100,000 lines.

## 13. Lock-free structures (46:47)
- Trade a little speed for no locking worries; you can "fake" one with interior mutability.
- DashMap / DashSet: locks inside, clever node switching, very hard to deadlock.
- Crossbeam: AtomicCell, a work queue (Deque, what Rayon uses), SkipList, Go-style WaitGroup, Epoch (a garbage
  collector for part of a program).
  (note, today: 8 threads x 1000 keys into DashMap = 8000 entries; `AtomicCell<f64>` is lock-free and stores -0.2;
  SegQueue from 4 threads = 1000; WaitGroup waits for 5 workers. SkipList is a separate crate, not on this PC.)
- Memory summary: race safety everywhere; move to hand over; borrowing harder for good reason; Arc to opt out;
  interior mutability hides and divides; Drop = RAII.

## 14. Channels (48:22)
- An old idea (he credits Jacobson, 1989); Linux kernel has five or six; Go uses them everywhere; C++ Boost; JS.
  Sender and receiver. Before channels: global flags ("I'm quitting", "do this"): spaghetti that doesn't scale.
- Quick demo: `std::sync::mpsc::channel()`, 10 threads with cloned `tx` send 0..9, main receives 10 times. Clone tx
  freely. RAII: no transmitters left or receiver gone, the channel closes and send/recv return errors, no crash.
  (note, today: three runs printed 0 4 8 3 1 6 7 2 9 5 / 0 1 8 3 4 5 6 7 2 9 / 0 1 3 2 5 4 6 7 9 8: in order of
  arrival, not of number. recv after the last sender: Err(RecvError); send to a dropped receiver:
  Err(SendError { .. }).)
- Not just numbers: an `enum Command { DoubleIt { n, tx: oneshot::Sender<i32> } }`, a worker matches and replies on
  the one-shot channel: "you invented the actor model" in 20 lines; function pointers too: the basis of a simple
  non-work-stealing Rayon. Also how early object-oriented message passing was meant.
  (note, today: `oneshot` crate not on this PC; a std channel carries the reply: prints 42; dropping the last sender
  ends the worker's `while let`.)
- `try_recv` (no wait; good for a quit channel, since killing a thread from outside is painful), timeouts.
  Crossbeam `select!` over many channels, first ready wins. Fairness not guaranteed.
  (note, today: try_recv Err(Empty) then Ok(()); recv_timeout 200 ms Err(Timeout); 1000 busy messages + 1 E-STOP:
  E-STOP read after 0, 1, 0, 2, 0 busy messages in five rounds: crossbeam picks among ready channels at random.)
- Unbounded channels grow until out of memory; a bounded channel blocks the sender when full: back pressure.
  (note, today: `sync_channel(2)`: layers 1-2 sent at 0 ms, layer 3 only at 100 ms when the first is taken.)

## 15. Conclusion (51:31)
- std::thread for detached jobs, scope for local processing, Rayon for easy mode. Move / borrow in scope / Arc /
  crossbeam Epoch. Interior mutability keeps coupling low and divides locking. Drop cleans up and tells you when all
  tasks are done. Channels instead of spaghetti; at most a 16 µs wait if a context switch is involved.
- Ardan Labs pitch: training, consulting, staffing.

## 16. Q&A (52:32)
- Threads vs async, local vs cloud: threads for CPU and sometimes disk-bound work; async for heavy network work
  (web, gRPC). Number crunching: start with threads; a current-thread Tokio runtime for the I/O part, or `ureq` for
  REST without async. Rust async is harder than threaded Rust.
- Mutex vs RwLock vs channel: Mutex guards a variable (low contention); RwLock splits readers/writers (occasional
  changes); a channel sends data between threads (orders, finished results).
- Seeing inside an Arc in a debugger: derive Debug; RustRover's debugger sees inside an Arc; VS Code may need Debug;
  don't debug a release build.
- Rust or Go easier? Both great; Go for webby enterprise I/O, Rust where performance is king; "if it compiled, it's
  going to do something close to what I thought".
- Close: in-person classes, Zoom training, RustConf, Rust Nation London workshops.
