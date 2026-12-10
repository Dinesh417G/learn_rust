# Notes: webinar 7.3.1 1 Hour Dive into Asynchronous Rust (Book 30)

Herbert Wolverson, webinar recorded 2023-08-02 in the Ardan studio in Miami ("rather than my usual basement with a
squeaky chair"), 1:14:11 in the player (4451 s). Captured whole at 1.75x (2570 s, sound from the start, no waiting
room). Times below are video times (capture time x 1.75). Course repo: `ardan/Ardan-1HourAsync` (19 programs; slide
PDF `1-Hour-Async-Deep-Dive.pdf`, 45 slides, in the repo). The code of slides 41, 42 and 44 (pinning + select,
recursion, async traits) is not in the repo: typed from the slide PDF. Real runs: `code/ws_run.py` (copy of the repo
in `code/ws`, Cargo.toml unchanged, resolved offline on today's crates: tokio 1.54.1, futures 0.3.34, rand 0.8.8,
tokio-stream 0.1.19, tokio-util 0.7.20, tracing 0.1.44, tracing-subscriber 0.3.23, anyhow 1.0.105,
pin-project-lite 0.2.19). Members under `ws/today/` are the course programs with one change each, or slide code.
"(note, today: ...)" = what the runs on this PC (Rust 1.96, Windows 11, 12 cores) showed that the webinar did not.

## 0. Intro and agenda (3:28)
- Async Rust and threaded Rust are not two separate worlds: they talk to each other and together build the fastest
  service architectures. Threads: low latency, heavy processing. Async: take advantage of the waiting (clients
  connecting, databases, disks, other services) and keep the CPU busy.
- All code on his GitHub (thebracket/Ardan-1HourAsync). Not live-coded: code on screen, talked through. Clone it,
  use it as templates.
- Agenda (slide 4): threads vs async; runtimes (executors and reactors) and why Rust left them out of the language;
  "block on" ("sounds like a great Aerosmith song"), inversion of control; running async code; blocking, "the
  biggest scary point"; channels; streams (async iterators); Tokio + Axum; tracing (log files, an htop-like live
  view, OpenTelemetry); Q&A.
  (note, today: Axum is on the agenda slide, but there is no Axum slide and no Axum code: he says he has shown
  "a web server in eight minutes" in other streams and skips it.)

## 1. System threads (7:00, slides 5-7)
- `std::thread` maps straight to an OS thread: the OS makes a new stack, links it into the program's memory space.
  Heavyweight; limited (about 60,000 on his Linux system); each thread scheduled by the OS as a full entity.
- Even a busy thread gets looked at by the kernel ("yep, still busy, next"). 60,000 customers = 60,000 threads,
  60,000 stacks, the scheduler crawling, "unless you find a computer with 60,000 cores".
- Upside: you write normal code, top to bottom; the OS decides when to switch: stores stack, registers, instruction
  pointer, restores the next. Great for CPU-intensive work, no need to yield.
- Why not threads for everything: a busy server would have thousands, and most would sit idle: waiting for the
  network (customers are not on fibre to you), for storage (an Amazon storage pool, or slower), for the database.
  The scheduler wastes time asking each "are you ready? no, next".
- The old `select` system call (pick the sockets that are ready) was an early form of async; your runtime does
  something similar for you.

## 2. Async (11:30, slides 8-9)
- A task: lightweight (very little memory), cooperatively scheduled by your runtime, easy to cancel. Queues run one
  task at a time; a task runs until it yields or awaits another. The runtime's own thread is still scheduled by
  the OS.
- The life of a request: it arrives, you fire off the database requests, join them; your task goes idle to the back
  of the queue; each sub-task sends its request and goes idle; answers come back, your task wakes, builds the page,
  sends it, waits again for the TCP confirmation. Cooperative, not preemptive. One thread can do all of it.
- Danger on one thread: do too much and you starve the other tasks. With thousands of connections all waiting on
  other services it works really well: a giant queue, order unknown, throughput maximised.
- Tokio (the bigger runtimes) runs a queue per core; an idle core steals work from another's queue: "truly superb
  performance", why so many top web servers are Rust. Work stealing is fun to write: read crossbeam's. Effectively
  one Node.js per CPU, transparent to your code.
- Slide 9: divide the cores: x cores for one or more async runtimes, y cores for compute, high-performance channels
  between them: no I/O starvation, compute cores crunch.

## 3. Runtimes (16:00, slides 10-12)
- Many languages bake one async strategy in: great while you write what the language imagined. Industrial control
  on a tiny microcontroller is not that.
- Rust (and C++) put only the plumbing in the language, designed so the core never needs to allocate; the
  runtime (executor + reactor) comes from a crate: choose, or build your own. 5 of TechEmpower's 10 fastest web
  servers are Rust, 4 of the 5 on the built-in async.
- Tokio: "do everything", high performance; reimplements much of std as async versions; its reactor is an event
  system (this file is ready, this request is pending). async-std: same idea, slower development, aims at what
  should one day be the standard library (hence the name); friendly competition. futures: no I/O reactor; began as a
  proof of concept, now a big box of utilities plus a tiny executor for a mostly-sync program with one async piece.
  smol: as small as possible. pasts: no std, minimal allocation, embedded and WebAssembly (WASM threads differ from
  Rust threads).
- The talk uses Tokio. Usual stack: Tokio + hyper (HTTP) + tower (services) + Axum or Actix on top; or go down to
  TCP and write your own protocol.

## 4. block_on (21:00, slides 13-16)
- Every program starts synchronous. You can't run an async function outside a runtime. Calling an async fn alone
  does nothing: `async` is sugar that makes the function return a `Future` (a promise in other languages); it runs
  only when awaited, and awaiting needs a runtime.
- `block_on(first_future)` = inversion of control: "here is the first async function; you provide the runtime; when
  it exits, give control back". futures 0.3.28 (`cargo add futures`).
  (note, today: `futures_block_on` prints "Hello, sync world" then "Hello, async world!"; futures resolves to 0.3.34.)
- Tokio's Builder (tokio_block_on, "you don't have to specify any of these"): multi-thread or current thread,
  `worker_threads(4)`, `thread_name_fn` (my-pool-#), `thread_stack_size(3 MB)`, `event_interval(61)` (I/O polling),
  `global_queue_interval(61)` (moving jobs between CPUs), `max_blocking_threads(512)`, `max_io_events_per_tick(1024)`,
  `enable_all`. Useful when you attach a whole runtime to one thread (Actix does that, the actor model); overkill
  otherwise.
- `#[tokio::main]`: an async main; `flavor = "current_thread"` for one thread; default: one worker per CPU, tuned
  for performance. You can still spawn threads and runtimes inside them.
  (note, today: `block_on_names`: `hello()` given to `rt.block_on` runs on the thread `main`, not on a pool thread;
  a task spawned from it ran on `my-pool-3`. Workers: 4 as set; a runtime with nothing set gets 12 = the cores.)

## 5. Writing async code (24:30, slides 17-22)
- Await = suspend my task, put the awaited one on the queue; usually it runs at once. Task switching inside a runtime
  is almost instant and not at the OS's mercy.
- `tokio::join!` (also in futures, and async-std): launch several, resume when all are done; results in a tuple.
  Send all the database requests for a page at once and join. `futures::future::join_all` on a Vec (a varying
  number of jobs); Tokio `JoinSet` the same ("I think futures' join syntax is a little nicer; Tokio's is better at
  showing what went wrong").
  (note, today: the course's `double(n)` returns `n * 4`; Herbert says "just returns two times the value": the
  output is `(8, 12)`, `[8, 12]` and Ok(0)..Ok(36). JoinSet results come back in any order on the multi-thread
  runtime; on current_thread they come back 0, 4, 8 ... 36 in order, and the ticker waits: `tick 0`, ten results,
  then `tick 1`-`tick 9`.)
- `tokio::spawn`: detached; the task joins the queue and does not need to come back. Background jobs: a channel
  listener, a disk check. Several servers (binary TCP, web, hardware) spawned side by side; on multi-thread likely
  on different cores, not guaranteed; for a guarantee, threads with their own runtimes.
  (note, today: `tokio_spawn`, 3 runs: once interleaved (tick 0-3, tock 0-1, tick 4-5 ...), twice all ticks then all
  tocks.)
- CPU-heavy async code is a problem: cooperative, nothing interrupts you, especially on one thread.
  `tokio::task::yield_now().await`: go to the back of the queue; if you are the queue, you just continue. A band-aid;
  if you regularly slow other tasks you need blocking (next section).
  (note, today: `tokio_yield` alternates tick/tock almost perfectly; which one starts first changes between runs.)
- `select!`: runs all listed futures, takes the first to finish, the others are cancelled ("unlike threads, very easy
  to cancel futures"; Tokio drops what must be dropped). Uses: timeouts, several channels/streams, ask several
  sources and take the fastest ("what DNS and NTP do").
  (note, today: 10 rounds of random 0-4 s sleeps: Task 2, 1, 1, 3, 1, 2, 3, 3, 2, 2; 8.1 s in all. And the course
  code no longer builds on rand 0.10 (what `cargo add rand` picks today): E0425 `thread_rng` not found; the repo pins
  0.8.5, resolved to 0.8.8.)

## 6. Blocking (33:00, slides 23-24)
- Blocking = something that ties up your task and stops others: heavy CPU, a peripheral without an async API.
  "Minimise it."
- tokio_blocking: five tasks, `std::thread::sleep(500 * i ms)`, joined with join_all: "even though we are in a
  multithreaded runtime ... your whole program runs in serial", because the task runs on the thread that drives Tokio
  and pausing it pauses the runtime. "It surprises newcomers every time." Tokio has a shadow std: `tokio::time::sleep`
  makes them interleave.
  (note, today: course version 5.05 s, start/done/start/done; with `tokio::time::sleep(..).await` 2.05 s, all start
  then done in order. `blocking_spawned`: same `std::thread::sleep`, but each task its own `tokio::spawn`: all five
  start at 0 ms, done at 0, 500, 1000, 1500, 2000 ms, 2.05 s. So the serial run is join_all polling all five inside
  ONE task: a blocking call stops its own worker thread and every task on it, not the whole multi-thread runtime.
  On a current_thread runtime it is the whole runtime.)
- `spawn_blocking`: same shape as spawning a thread; await it, your task sleeps until it returns. It runs on a system
  thread; Tokio bridges the worlds. The pool size is set at startup (Tokio uses some for its own I/O; don't make it
  too small). Make sure the job is big enough to deserve a thread. Not awaited = it runs on its own (send its answer
  somewhere). is_prime "the slowest way I could come up with" on 2..100,000: the ticker keeps saying "Still alive!".
  (note, today: 9592 primes in 1.4 s, debug, "Still alive!" twice. `primes_inline`: the same count straight inside
  the async fn on a current_thread runtime: 9592, 1.4 s, "Still alive!" never printed: the ticker starved.)

## 7. Channels (37:00, slides 25-28)
- Tokio mirrors std: `tokio::sync::mpsc` (multi-producer, single consumer), same code shape as std's. Also
  `broadcast` (many receivers) "I've not had amazing results with it of late". Send an enum: as much data as you
  want.
- Biggest difference: the constructor needs a maximum queue length. "Nothing in Tokio by default is unbounded."
  Bound your thread channels too.
- `rx.recv().await`: the task sleeps until a message arrives: practically zero CPU, less than an idle thread.
  Like Go's channels, except you don't close them: Rust's drop does it.
  (note, today: `tokio_channels` prints Tick each second: 4 in 3.5 s.)
- Two channels, two senders, one receiver looping on `select!` over both: an event funnel; an event-driven program.
  Channels queue up to the bound: you don't lose data.
  (note, today: `tokio_multi_channels`: messages 1 and 2 in pairs, the order inside a pair changes.)
- Threads to tasks: `tokio::runtime::Handle::current()`, pass it to a `std::thread`; the thread (sync code, can't
  await) calls `handle.spawn(async move { tx.send(n).await })` into the existing runtime: no new block_on. Senders
  clone freely. Pattern: CPU threads crunch, a runtime (maybe one core, single thread) keeps the network fast; send
  answers back. "Not peanut butter or chocolate: you can have both."
  (note, today: "Received 0/1/2 from the system thread" in 3.5 s.)

## 8. Streams (44:30, slides 29-32)
- An iterator is synchronous: no yielding; someone else's long iterator blocks you. A stream = an iterator whose
  `next()` is async: you yield on every element; streams are self-pacing (the pipeline runs at the speed of its
  slowest stage, idle while paused). Implement `tokio_stream::Stream::poll_next`.
  (note, today: `tokio_streams` with a yielding ticker: 99 dots and 136 or 163 T's interleaved (two runs).)
- Generators: the gen syntax "has been in nightly for quite a while"; a stream works as a generator now. His
  roguelike pre-generated random numbers in a stream, a thread topped the list up: CPU use went way down.
  (note, today: `tokio_stream_generator` prints 2, 4 ... 1,073,741,824: 30 numbers, then None at u32::MAX/2. And
  `gen { yield 1; }` on stable Rust 1.96, edition 2024: E0658 "gen blocks are experimental": still nightly.)
- Readers into streams: File::open, BufReader, `.lines()`: one line at a time, yielding at each line. Three readers
  of War and Peace on a single-thread runtime: "chunks of War and Peace coming by on each of the tasks; they never
  block each other".
  (note, today: 3 x 66,055 lines, 198,168 lines in 0.3-0.4 s; the readers took turns 1,229-1,231 times, in blocks of
  hundreds (first blocks 401 or 844 lines, then ~125-155): a task gives way only when it must wait for the next
  chunk of the file (about 8 KB, ~150 lines at 51 bytes a line), not at every line. Which reader goes first changed between runs.)

## 9. Tracing and metrics (48:30, slides 33-38)
- `tracing` is the de facto logging standard (a year earlier many still used `log`). Libraries just emit; the
  program installs a subscriber (console, files, databases, analytics). The long way: `tracing_subscriber::fmt()`
  `.compact()` `.with_file(true)` `.with_line_number(true)` `.with_thread_ids(true)` `.with_target(false)` `.finish()`,
  then `set_global_default`. The defaults are fine ("pick sane defaults: the Rust way"). info green, warn yellow,
  error red. Good under systemd too.
  (note, today: `tracing_log`: three lines, INFO/WARN/ERROR, ThreadId(01), file:line.)
- JSON: enable the `json` feature, `.json()`: one JSON object per event; crates write to files with rotation.
- `#[tracing::instrument]` + `.with_span_events(FmtSpan::ENTER | FmtSpan::CLOSE)`: a note at enter, busy and idle
  time at close: "a miniature benchmark built right in"; async-aware. Still use Criterion to prove an improvement.
  `tracing::span!` builds a span at runtime (only when the config wants timing).
  (note, today: `tracing_spans`: "enter" printed 3 times for one call: once per poll; close shows
  `time.busy=183µs time.idle=1.00s`. Herbert's slide showed the 1 s sleep overshooting by 0.01 s.)
- tokio-console: "not quite baked yet" (needs an unstable flag), worked on Windows, Mac, Linux.
  `cargo install tokio-console`, `console_subscriber::init()`, listens on localhost port 6669; an htop of tasks:
  busy/idle, latency histogram (p99 1.47 ms vs p50 47 µs). Debugging, short bursts in production.
  (note, today: not run: console-subscriber is not in the cargo cache; ask before downloading. Same as Book 9.)
- tracing-opentelemetry: no repo example (needs a whole OpenTelemetry setup); spans and logs from the whole cluster
  in one dashboard; screenshot of Aspecto. SQLx emits query timings; Axum with a tower HTTP layer times every request.
  (note, today: Book 25 ran OpenTelemetry into Jaeger.)

## 10. Pinning (58:00, slides 39-43)
- "The topic people like least." Rust's memory model forbids use-after-free; async can feel loose: a stream reading
  another stream must be sure the first has not moved or been dropped. Pinning says: this stays here, at this
  address, until unpinned. Mostly via `Box` (`Box::pin`). Needed: a stream that wraps a stream, select on futures held
  in variables, async recursion.
- Pinning and select (slide 41, from the Tokio examples): `pin! { let future1 = ..; let future2 = ..; }` then
  `select! { _ = &mut future1 => {} _ = &mut future2 => {} }`. Error messages got much better: they often say
  "you need to pin this".
  (note, today: the slide code runs: "future1 answered first". Without `pin!`: E0277 "`{async fn body of
  my_async_fn()}` cannot be unpinned", note "consider using the `pin!` macro / `Box::pin`": the message does say it.)
- Recursion (slide 42): `async fn fib` calling itself "won't compile"; the error even points at the
  `async_recursion` crate; with `#[async_recursion]` it does, and each await still yields.
  (note, today: E0733 "recursion in an async fn requires boxing", note "must introduce indirection such as
  `Box::pin`": no crate mentioned any more. Since Rust 1.77 `Box::pin(fib(n-1)).await` is enough, no crate:
  fib(20) = 10946 in 1.1 ms.)
- Stream adapter (slide 43): a stream that reads a stream, changes items in flight, self-paced. `ToUpper` over
  `LinesStream<BufReader<File>>` with `pin_project_lite::pin_project!` and `#[pin]`; `self.project().stream.poll_next(cx)`.
  (note, today: `stream_adapt` prints its own Cargo.toml in capitals.)
- Async traits (slide 44): `trait MyTrait { async fn f() {} }` "won't compile"; use the `async_trait` crate on trait
  and impl; the working group "should have it live in stable Rust relatively soon".
  (note, today: it compiles: async fn in traits is stable since Rust 1.75 (December 2023). Slide 44's Advertisement
  runs without the crate. What is still missing: `dyn Advertisement` gives E0038 "not dyn compatible ... because
  method `run` is `async`": for a box of mixed types the crate (or a hand-written boxed future) is still the way.)

## 11. Wrap-up and the class (65:00)
- The code link again; next: Ultimate Rust Foundations, new format: kickoff, video at your own pace, live Q&A after
  each section, email; from Hello World to a multi-threaded async server by day five; this hour was "a teaser for
  module three". Starting August 28th.

## 12. Q&A (68:00)
- Tokio vs async-std: friendly competition, each pushes the other. async-std hoped to become the standard; both fast.
  Tokio went further on enterprise features (obsessive bug hunting, hyper, tower), Axum and Actix sit on Tokio, and
  its documentation makes it easier to start.
- Tokio on Android: he has not targeted Android; Rust works well there (part of Android is now Rust), like C++ you
  build a library into the APK.
- Go closes channels so receivers know there is no more data: in Rust, when every sender is dropped, `recv()` gives
  `None` (no null in safe Rust): the `while let Some(..)` loop ends. Sometimes cleaner: a message "I'm going away".
- "You may want to watch it in slow motion."
