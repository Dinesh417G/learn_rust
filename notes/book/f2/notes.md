# Ultimate Rust Foundations, Module 2 "Threads", lessons 2.16-2.20: discussion notes

Student's request 2026-12-07 17:20 ("2.1.16 to 2.1.20 not covered cover it parallely that a separate
story"), clarified 18:10: "like 2.1.17 to 2.1.20 till rayon". These are the last five videos of Module 2
(items 2.2.17-2.2.21). Captured 2026-12-07 18:05-18:55 from the Ardan player (raw transcripts in the
gitignored `ardan/capture/2.2.17`-`2.2.21`). Every point of each video, in my own words, for discussion.
The lessons build on 2.0-2.15 (threads, spawn/join, closures, scoped threads, atomics, Mutex, RwLock,
channels, sending functions to workers, once_cell Lazy), which are not captured yet.

## 2.2.17 2.16 Let's build a work queue with a thread pool (9:27)
- Follows "sending functions to worker threads with channels". A work queue = a set of threads whose
  only purpose is to do jobs. Common pattern: a program sits in the background waiting for other servers
  to send it work, does it as soon as possible, sends the result on (making thumbnails from images,
  parsing text files, reading log files...). Jobs come into the queue; whichever thread is free takes one.
- Crates: `num_cpus` ("there isn't a built-in way in Rust right now to count how many CPUs you have and
  everyone uses num_cpus"), and `once_cell` again for `Lazy`. (note: std has had
  `std::thread::available_parallelism()` since Rust 1.59 and `std::sync::LazyLock` since 1.80.)
- A larger example, shown already written ("otherwise you get to watch me make a whole lot of typos").
- Imports: `Mutex` (protects the work queue, a synchronization primitive as before); `VecDeque` from
  std::collections, new: a queue (first in, first out: items work their way down and come off the end),
  implemented on a vector ("various other implementation attempts, vector always seems to win on
  performance"), hence the name. Very standard, very stable, very fast: don't be afraid to use it when
  you need a queue. `Duration` for time.
- `static WORK_QUEUE: Lazy<Mutex<VecDeque<String>>>`: wrapping types again; Lazy handles initialisation,
  Mutex protects the whole thing. Strings only: no real work, just the technique.
- CPU count set to 2 (num_cpus would go there to use every CPU). A Vec of join handles for the pool,
  made with `Vec::with_capacity`: allocates room for N entries up front, avoids reallocation, speeds things
  up very slightly.
- `broadcast`: a Vec of channel senders. "Multi-producer single consumer": here a list of senders, one per
  CPU; for each CPU a `(tx, rx)` channel of the unit type `()`: no data, the channel exists purely to say
  "there is some data, wake up and do something". Push tx into broadcast: each CPU has a link from outside.
- Each thread: `std::thread::spawn(move || { while let Ok(_) = rx.recv() { ... } })` (he says the usual
  pattern, here written with `is_ok`; same thing). Inside: lock the work queue; `pop_front()` removes the
  front item, `Some(item)` if there is one, else nothing to do; print which CPU took it; `std::mem::drop`
  the lock as fast as possible (done with it); pretend to work: sleep 2 s ("sleeping on the job is a
  time-honoured tradition"); say it finished. Handles pushed into the pool list so main can wait on them.
- Main: `loop` forever: `sent = false`; lock the queue (exclusive access for a moment); print how many
  items are queued; if fewer than 5, `push_back("Hello")` and sent = true (otherwise no more than five
  messages, don't send this time). If sent, iterate broadcast and send `()` to every thread: "consider
  checking if there is something for you". Sleep 1 s: gives the others a chance. Jobs added every second,
  each takes two seconds, so jobs are added faster than finished; it loops forever.
- Run: different CPUs (0 or 1) pick up messages, ping-ponging; the jobs list gradually accumulates; you
  never know which CPU gets the job.
- It is a simplification of the work-queue pattern. For "all singing, all dancing" with work stealing:
  **crossbeam** has a beautiful implementation; major projects later in the class use it underneath.
- Learned: lazy init under a Mutex to create the queue safely at start; lock when accessing; a queue you
  add jobs to and pop jobs from; notify each worker to wake, take a job if there is one, run it. Idle
  workers use no CPU (waiting on the channel): a system that can sit idle for hours, then a burst arrives,
  "boom, zoom through", back to idle. Continuous work just queues up. Real world: add a bound ("too much
  work: add a server, or pause"); always put those safeties in.

## 2.2.18 2.17 Thread CPU/Core Affinity (7:46)
- "A very slightly controversial topic." Two camps argue; he takes no side, just shows how.
- Affinity = binding a thread to be locked onto (or, on some OSes, to prefer) one CPU core. His laptop:
  16 physical, 20 virtual cores. For an extremely low-latency job: bind its thread to, say, core 6 and keep
  everything else off core 6: the thread keeps that CPU to itself and runs at great speed.
- It used to be a backbone of high-frequency trading and similar; some games too. Recently operating
  system developers say "please don't": modern schedulers are complicated, make many decisions and often
  decide better than you. Benchmark and see if it suits your case. With modern schedulers a high priority
  can degrade performance if you wait on anything; excessive affinity may do the same. Know how, so you can
  when it is a requirement.
- Affinity is very platform specific: the `core_affinity` crate did the hard work. `cargo add core_affinity`.
- `let core_ids = core_affinity::get_core_ids().unwrap();` = a list of every core that can be used.
- `core_ids.into_iter()` (destructively consuming the list) `.map(|id| std::thread::spawn(move || { ... }))`:
  map transforms each core id into a thread that does the work with that id. No semicolon after spawn: the
  handle is returned out of the map into the next stage, `.collect::<Vec<_>>()` (collect puts what comes
  out of the iterator into a vector; `_` = "I don't care what type, figure it out": a nice feature when you
  genuinely don't care).
- In the thread: `let success = core_affinity::set_for_current(id);` returns true/false: did it move the
  thread to that CPU. Platform dependent: macOS without root will not let you pin to CPU 0; other systems
  protect CPU 0 heavily (much system work runs there), so pinning to 0 often fails; other cores should work.
  Print `Hello from a thread on core {id:?}` (Debug) or `Unable to set affinity to core {id:?}`.
- Join the handles at the end (`for handle in handles { handle.join().unwrap(); }`: "handles, not handlers").
- On Windows it loads the Win API (Mac, Linux, FreeBSD each load their own platform code; unsupported
  platform: ask the crate authors). Every thread pinned successfully.
- On Windows affinity is "a guideline more than a guarantee": the thread runs there unless there is a big
  reason to move it. Typically true elsewhere, but platform specific. Use: a server where you really want a
  couple of cores dedicated to one task. "Test it, see what works for your workload."

## 2.2.19 2.18 Thread Priority (12:19)
- A little less controversial than affinity. Big issue: never entirely clear what it will do; operating
  systems have very different priority systems. Windows: real-time, high, low... Unix: `nice` changes the
  priority of whole processes; how that interacts with thread priority is "a bit of a mystery", less
  documented than you would think.
- Manually setting high priority can make things slower: the high-priority thread runs fast, then waits for
  something that, at normal priority, it would not wait on as much. Then you raise what it depends on, and
  "before you know it everything's high priority": as in business, when everything is top priority nothing
  is.
- **Priority inversion** by mistake: something very low priority that hardly ever runs, but what it does is
  important. Early Linux schedulers were bad at ever running low-priority jobs; that led to the **Completely
  Fair Scheduler (CFS)**, which guarantees low-priority jobs run: but now low priority is not very low.
- Often better: schedule with channels, inter-thread communication, signals, waits, sleeps. "Thread
  priority is a band-aid. It can help. Benchmark to see if it is what you need." Not built into Rust: a
  crate. Not cross-platform: may not behave as expected.
- Project folder named `tprio`: naming a project like a crate it depends on (`thread_priority`) makes a
  mess (fixable, but messy). `cargo add thread-priority`. `use thread_priority::*;` (wildcard: it is front
  and centre here).
- Three atomic counters: `static LOW_COUNT / MEDIUM_COUNT / HIGH_COUNT: AtomicI32 = AtomicI32::new(0);`.
  Run low, medium, high priority threads, let them run, compare how often each incremented: shows how much
  difference priority makes on your system ("honestly shocking how little difference it made" on his).
- `fn low_prio() { set_current_thread_priority(ThreadPriority::Min).unwrap(); loop {
  LOW_COUNT.fetch_add(1, Ordering::Relaxed); std::thread::yield_now(); } }`. fetch_add: fetch the current
  value, add (here 1). Relaxed: order does not matter here. `yield_now()` = "I'm done with this iteration,
  you may schedule another thread": a hint to the OS that it may preempt now, no guarantee; a nice thing
  to do.
- `fn regular_prio()`: the same, incrementing MEDIUM_COUNT, no priority set at all (the default).
- main: `std::thread::spawn(low_prio); std::thread::spawn(regular_prio);` (no parentheses needed: passing
  the function), `std::thread::sleep(Duration::from_secs(5))`, print `LOW_COUNT.load(Ordering::Relaxed)` and
  the medium count.
- Run (it loads Windows API code): after 5 s the difference is minuscule: priority does not matter much
  any more because the scheduler keeps adjusting priorities anyway. If told to make a low-priority thread:
  this is how, but point out it will not lower much.
- Platform-specific levels are reachable; the crate lists Max. High vs Max for another 5 s: the max-priority
  thread did WORSE. Interactive OSes penalise grabbing maximum priority (CPU hogging): scheduled often but
  interrupted more often, so the rest of the system keeps working. Windows has a special Realtime class
  ("jump through a few hoops") that really gives massive priority; probably similar on Linux. Max priority
  is reportedly much more effective on Linux than on Windows.
- Don't defeat yourself combining the two: a whole core dedicated to a low-priority thread is pointless
  (it only competes with itself). Affinity is more useful when dedicating whole chunks of hardware;
  priority when you have many threads and want some to stay responsive. Mostly trust the OS. Real-time
  needs: use a real-time operating system rather than faking it with thread priority.

## 2.2.20 2.19 Making it Easy with Rayon (16:33)
- Most of the module did things the hard way (system threads, scoped threads, built-in, long-winded) so you
  understand how they work: better than blindly copying. In a few hours you built systems that parallelise
  large blocks of work, protect data from races (data races are hard to write in Rust), chunked work, work
  queues, sending functions across threads to run elsewhere.
- **Rayon** (R-A-Y-O-N), a very popular crate, automates much of this and adds iterator syntax: "you've
  learned the hard way, now the easy way". Use the hard way a couple of times before relying on the easy
  one. Writing a server (next module) where not every CPU should solve one problem: you have the tools to
  combine jobs.
- Project `rayon_iterators`; `cargo add rayon`: he forgot to add it to the workspace first ("a common issue
  in a workspace"). Rayon is a relatively small dependency; many optional features, self-contained by
  default, quick; heavily updated, 1.7 in the video (still 0.x when he first used it).
- `use rayon::prelude::*;`: the common convention of a `prelude` module holding the things you most likely
  want.
- `let numbers: Vec<u64> = (0..1_000_000).collect();` (`_` as a digit separator for readability): one
  million numbers at startup. Before: divide into chunks, sum each chunk, sum the chunk sums. Now
  `let sum = numbers.par_iter().sum::<u64>();`: `par_iter` (parallel iterator) instead of `iter`; most
  iterator functions work in parallel (not all). It uses Rayon's thread pool, created at startup with one
  thread per core by default. It replaced the whole chunking code. The build shows crossbeam inside Rayon.
  More or less instantaneous. Heavy CPU work through it can bring the computer to its knees (every core):
  can be tamed (next lesson). "Easy mode": naturally iterable problems become parallel without writing
  the algorithm: summing, combining, filtering, spread across CPUs for you.
- "The world's least efficient prime number detector": `fn is_prime(n: u32) -> bool { (2 ..= n/2)
  .into_par_iter().all(|i| n % i != 0) }`: try every divisor from 2 to half (an inclusive range);
  `into_par_iter` spreads even this inner work across threads; `all` = true only if every check holds
  (no remainder of 0 anywhere = prime).
- Benchmark: `let now = std::time::Instant::now();` `let numbers: Vec<u32> = (0..1000).collect();`
  (he first wrote u64; u32 matches is_prime). `let mut primes: Vec<&u32> = numbers.par_iter().filter(|n|
  is_prime(**n)).collect();` (parallel iteration outside AND inside is_prime: no thread explosion, the work
  goes into queues and is shared with work stealing; references, not clones). `primes.par_sort_unstable();`
  (Rayon extends sorting with a parallel sort; unstable = does not keep the order of equal items, which
  allows a faster sort). `let elapsed = now.elapsed().as_secs_f32();` print found N primes in S seconds.
- By hand (chunks plus a parallel sort) maybe 50-100 lines; with Rayon main went from 9 to 15 lines, two
  of them the benchmark. Debug: 170 primes in about 0.003 s; release: about 0.008 s (as he read it). Note:
  0 and 1 count as "prime" here (the range is empty, `all` of nothing is true).
- How to think: start naive and imperative (for each number, is_prime, count); then chunks + atomics or
  per-chunk sums returned from threads; once comfortable with iterators and a functional style: chains
  (iterate, filter, map, reduce). Then Rayon helps: replace `iter` with `par_iter`, `into_iter` with
  `into_par_iter`.
- Warning: moving work into the Rayon pool is not free (faster than a new thread because the threads
  already wait, but not free): a vector of three items gains nothing, may be slower. Use it for a decent
  workload.
- Next module async/await: Rayon still works inside async, but be careful with blocking: Tokio keeps its
  own threads too (two sets, one per CPU each). Next: Rayon scoped pools; Rayon originated that idea and can
  set the global pool size.

## 2.2.21 2.20 Scopes and Pooled Threads with Rayon (17:17)
- Rayon also has a scoped thread system; Rust's built-in scoped threads came later and were partly inspired
  by it; Rayon's is still slightly more capable. Last threads example of the day.
- `let pool = rayon::ThreadPoolBuilder::new().num_threads(4).build().unwrap();` (full path to make clear it
  is Rayon's builder, not std's; builder pattern, many options; build can fail, so unwrap). Default thread
  count = number of CPUs, looked up at run time, assuming they are all Rayon's: often not true when a server
  does more than one thing (most do).
- `pool.spawn(|| println!("Hello from pooled thread"));`: like a work queue / the function-passing example:
  the pool's 4 threads are built up front (scoped std threads: you still create threads yourself; a pool's
  threads are allocated and yours; spawn into them as much as you like: a queue of functions to execute).
  **Work stealing**: an idle thread peeks at the others' queues and steals work not yet started: maximises
  CPU use, hides a lot of complexity.
- Scopes inside the pool: `pool.scope(|scope| { for n in 0..20 { scope.spawn(move |_| { println!("Hello
  from scoped thread {n}"); }); } });`. Works like std scoped threads: the scope does not return until its
  tasks are done, but the threads are not destroyed: the cost of creating threads is paid once up front,
  not at run time, and the scope's execution is still well defined (less trouble passing data in). Each
  spawned closure receives the scope (so it can add more jobs without confusion about who owns the scope);
  unused here: `move |_|` ("looks like a smiley face").
- `println!("Hello from main thread")` at the end. Output: scoped, pooled, main lines; never more than 4
  threads. No joining needed: Rayon is task oriented; once no tasks are left the program may finish.
- Several pools are allowed (parts of a program whose tasks compete with each other but should be scheduled
  separately); even nested pools (`rayon::ThreadPoolBuilder::new()` again inside). Generally: one pool, the
  right size.
- `scope.spawn_broadcast(|_scope, ctx| println!("Hello from broadcast thread {}", ctx.index()))`: one copy of
  the function per pool thread (4 threads: 4 tasks in one call). Parameters: the scope, and a
  BroadcastContext with the index (0, 1, 2, 3) so each knows which chunk is its. "A little esoteric".
- `pool.join(test, test)`: Rayon spawn gives no join handle; join takes exactly two functions, runs them
  concurrently, returns when both finish. Prints test twice. Less flexible than handles; Rayon has examples
  for dependencies between jobs, which gets complicated.
- `spawn` returns nothing: Rayon assumes tasks run in the background; to get a result, its example uses a
  static and atomics. For results, Rayon leans on its iterators.
- Module 2 wrap-up: a system thread saying hello, join to wait; parameters in, data out through the join
  handle; dividing workload across threads; sharing data, protecting from data races; read-write locks;
  poisoning and other problems with synchronization primitives; work queues (threads look for work, keep
  CPUs busy, spread work over cores); sending functions into waiting threads; then Rayon simplifying most of
  it. Next module: async/await (more for input/output and servers than CPU crunching), then combining
  threads and async; the big high-performance servers use everything in this module.

## Real runs added 2026-12-07 22:05 (crates downloaded at the student's word: "Okay go ahead")
- core_affinity 0.8.3: on this PC (Windows, 12 logical cores) all 12 threads were pinned, core 0 included
  (`code/ws_affinity.out`). Same as the video on Windows.
- thread-priority 3.1.1: after 5 s, Low / Medium / High = 36,950,452 / 36,941,786 / 37,033,570 (debug) and
  37,597,260 / 37,612,134 / 37,500,143 (release): within 0.3 %, high not always first. Three busy threads on
  12 cores never queue for a core, so the tags have nothing to decide (`code/ws_tprio*.out`).
