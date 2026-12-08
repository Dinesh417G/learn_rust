# Ultimate Rust Foundations, Module 3 "Async", lessons 3.0-3.5: discussion notes (Book 7)

Student's request 2026-12-08 ("Start asysc list out the plan first", then "Go"). Plan: `notes/book/f3_plan.md`.
These are the first six videos of Module 3 (items 2.3.1-2.3.6). Captured 2026-12-08 20:00-20:55 from the Ardan player
at 1.75x, audio only (raw transcripts in the gitignored `ardan/capture/2.3.1`-`2.3.6`; two short patches where another
session's voice leaked in). Every point of each video, in my own words, for discussion. Every output quoted is a real
run on this PC (`code/ws_run.py`, Rust 1.96, tokio 1.54, futures 0.3.34). "(note: ...)" marks something I checked on
today's Rust that the video does not say, or says differently.

## 2.3.1 3.0 Introduction / Async Overview (7:29)
- Module 2 was system threads: run by the operating system, preemptive (the OS takes the CPU away when your time is up),
  good for scheduling work, queues between threads, pinning threads to cores.
- The other side of concurrency is async/await. Threads are "parallel": with several cores they really run at the same
  time. Async can run on one thread and still look busy.
- The picture in the video: a big pile of work on your desk. Each time a job needs a reply from someone else (a colleague,
  a vendor), it goes on the "waiting for reply" stack and you take the next job. When the reply comes, you go back to it.
- Servers work like this: receive network data, send a database request, wait, reply. A huge soup of tasks, most of them
  waiting at any moment. When a task has what it needs it goes back on top, runs, and the reply goes out.
- That uses the waiting time ("latency"): the CPU stays busy. You do not need a system thread per task.
- Async is cooperative multitasking: a task runs until it awaits, yields or finishes. So you must take care not to hog
  the CPU.
- Use async for I/O-bound work (waiting on disk, network, database, anything in or out with long delays). A thread per
  connection wastes time: the OS keeps checking each thread, "not ready yet, not ready yet", and scheduling costs time.
- Use threads when the CPU must churn through hard work truly in parallel. Combining both is an art and depends on the
  workload; together they unlock Rust's fearless concurrency (threads for computing, async for throughput).
- Other languages are "batteries included": Node.js (async/await's home), Go (goroutines; async functions are also called
  coroutines), C#, Python all ship one built-in async model; you await a future or a promise and the language does the rest.
- Rust and C++ are systems languages and stay agnostic: the language itself does not need to allocate memory to build an
  async request. You pick a runtime (framework). A runtime has two halves: the executor (queues tasks and runs them) and
  the reactor (handles events, for example "the network data arrived").
- Because the standard library has no opinion, runtimes exist from tiny embedded devices up to huge data-centre servers.
- Runtimes named: futures (only half a runtime: an executor, no I/O reactor; a proof of concept with many useful tools);
  a tiny executor shown to fit in about 100 lines (works embedded, without the standard library, in WebAssembly);
  async-std (an async copy of the standard library, maximum compatibility); Tokio (the biggest, performance oriented,
  very active team, works with Axum for web services, Tungstenite for WebSockets, and tracing/telemetry; a great choice
  for enterprise). The course uses Tokio.

## 2.3.2 3.1 Hello Async/Await (15:27)
- Start: empty project "hello async". A normal function `say_hello` prints hello.
- Put `async` in front: `async fn say_hello()`. Now calling it from normal (sync) code does nothing. The compiler warns
  (real run, `code/no_run_build.out`): `warning: unused implementer of Future that must be used` with the note
  `futures do nothing unless you .await or poll them`. Running it prints only `main is done` (`code/no_run.out`).
- `async` is wrapper syntax: it turns the function into one that returns a type called a future. A future is a unit of
  work not executed yet; when it is run it gives you the result. Until then you can cancel it, schedule it, execute it.
- `let future = say_hello();` the type is an implementation of the Future trait with `Output = ()` (the unit type,
  because the function returns nothing).
- `.await` in a normal `main` does not work (real: `error[E0728]: await is only allowed inside async functions and blocks`,
  `code/await_in_main.out`). You need a runtime: an executor to schedule, a reactor for events.
- `cargo add futures` (only the executor half). Almost every runtime works the same way: create the runtime, then call
  `block_on` with your async entry point (an "async main"). block_on inverts control: you hand the thread to the runtime,
  and as long as the async program runs it runs inside the context block_on created.
- `use futures::executor::block_on; block_on(say_hello());` runs it. Hello world in async land, a bit longer than in sync land.
- Once in async land it is easy: `async fn second_function()` prints "Hello again"; inside say_hello call
  `second_function().await`. Await pauses the current function, the awaited future is queued as a task; the executor
  runs it (or other tasks); when it returns, the first task wakes up and carries on.
- Every await gives other tasks a chance to run. futures is single-threaded by default, yet switching fast between tasks
  fakes multitasking. A web server enqueues each request as a task: very high throughput for a little more complexity.
- `say_goodbye` and `futures::join!(second_function(), say_goodbye())`: enqueue both, run both, wait until both are done.
  No promised order, but on one thread they usually run in the order given.
- Corner in the video: `join!(second_function, say_goodbye)` without brackets. You must call the function to get the
  future. The error is "a little opaque" (real: `error[E0277]: fn() -> impl Future<Output = ()> {second_function} is not a
  future`, `code/join_no_call.out`; note: the full build prints 6 errors, one of them says "use parentheses to call this
  function").
- Async functions return values like normal ones: `async fn double(n: u32) -> u32 { n * 2 }`, `let n = double(4).await;`.
  The future is specialised to the return type (u32).
- Almost everything from Modules 1-2 still works: decorate with async, call to get the future, then await or join.
- A Vec of futures: `let futures = vec![double(1), double(2), double(3)];` then `join_all(futures).await` (import
  `futures::future::join_all`) gives a Vec of the answers `[2, 4, 6]`. Usually the list is built by code from incoming
  data; with Result outputs there are ways to flatten them (later, errors). Good pattern: work out everything to do, join
  on all of it; your function only wakes up when all are ready.
- Async code can call normal sync functions freely (`do_something_sync()` prints "Not async!"). Sync code cannot go into
  async code without a runtime; people say Rust has two halves that meet only in a few well-defined places.
- Summary: pick an executor/runtime, block_on hands control to it, from then on that thread runs async. You can make
  several threads and several runtimes, even different runtimes, and let them talk; it all depends on the program.
- Real run of the whole file (`code/hello_async.out`): Hello / Hello again / Goodbye / Hello again / 8 / [2, 4, 6] / Not async!

## 2.3.3 3.2 Getting Started with Tokio (9:06)
- Tokio: "all-singing, all-dancing", very high performance, single- or multi-threaded, ports much of the standard library
  into async versions with almost the same layout. Underneath many top web servers (Axum, Tungstenite). A Swiss army knife.
- The long way: `use tokio::runtime;` `runtime::Builder::new_current_thread().enable_all().build().unwrap()` then
  `rt.block_on(hello())`. Builder pattern. `new_current_thread` or `new_multi_thread`. Always `enable_all()` while learning,
  trim later. `build()` returns a Result (unwrap: crash if Tokio cannot start).
- Cargo.toml: `tokio = { version = "1", features = ["full"] }` (`cargo add tokio -F full`). "full" turns everything on;
  later, for a small system, list only the features you use.
- Knobs on the multi-thread builder: `worker_threads(n)` (default one per core), `thread_name` (names show in debug
  traces), `thread_stack_size` (tasks themselves start with a tiny stack, a few hundred bytes, so they are cheap), how
  often Tokio polls for events; the full list is in the docs. Start with the defaults.
- The easy way people use: `#[tokio::main] async fn main() { hello().await; }`, a three-line main plus the macro, no
  runtime import. It defaults to multi-thread, all features, the whole computer (highest performance).
- `#[tokio::main(flavor = "current_thread")]` runs on one thread; the macro takes the same settings as the builder
  (worker_threads, stack size...).
- "I showed you the hard way, then the easy way": knowing what happens helps. A big sync program with one small async
  part may build a small executor, block_on that part and leave. Test frameworks use the same idea.
- Real runs (`code/builder.out`, `multi.out`, `hello_tokio.out`, `flavor.out`): the async main body always runs on the
  thread called "main" (block_on runs it there). (note: a spawned job runs on a worker: our named "yard-worker", Tokio's
  default name today "tokio-rt-worker"; with flavor current_thread the spawned job also runs on "main".)

## 2.3.4 3.3 Working with Tokio Futures: Awaiting, Yielding and Spawning (14:01)
- Everything from futures still applies. `hello().await` inside `#[tokio::main]` works the same: await is part of the
  language, every runtime handles it the same.
- `tokio::join!(hello(), hello2())`: same as futures' join. With return values (3 and 4) you get a tuple `(3, 4)`.
  Concurrent, not necessarily parallel; it waits for both, however deep they go, then your task wakes with the results.
- A tuple can hold different types (a Vec needs one type): for example one database query, one cache read, joined.
  Destructure: `let (one, two) = result;` easier to read than result.0, result.1.
- futures' `join_all` on a Vec still works in Tokio (add the futures crate); Tokio also has its own JoinSet.
- Spawning: `async fn ticker()` prints tick 0 to 9. `tokio::spawn(ticker())`: on a multi-thread runtime the job very
  likely starts at once on another core. Like a thread, but no new system thread: it uses Tokio's task pool. Spawn returns
  a handle: await it for the result, or do not, and it runs anyway.
- `tokio::spawn(ticker()); hello().await;` printed Hello, then tick 0-9 in one block: a task is cooperative, so ticker
  runs as one block until it awaits; one task is never split up for you.
  (note, real runs `code/spawn_free.out`: 8 runs, the ticker finished every time, one run printed tick 0 before Hello.
  Nothing waits for it, so nothing promises it a finish: `code/spawn_slow.out` gives each tick 100 ms and main ends at
  0.3 s after tick 2; ticks 3-9 never print.)
- `let _ = tokio::join!(tokio::spawn(hello()), tokio::spawn(ticker()), tokio::spawn(ticker()));` then "Finished".
  `let _` ignores the results (and silences the warning). In the video each ticker printed all its lines together,
  not interleaved, because no task yields; they also queue on the stdout lock. Same on current_thread.
  (note, real runs today on 12 cores: many threads, no yield = chunks of 2-3 ticks alternating
  (`code/join_noyield.out`); one thread, no yield = ticker 1 all ten, then ticker 2 (`code/join_noyield_one.out`).)
- `tokio::task::yield_now().await` after each tick: "I have done enough, let another task go". Now the tickers run
  roughly in lockstep. Switching tasks inside Tokio is almost instant, faster than switching threads.
- With `flavor = "current_thread"` it still looks multithreaded: one thread, faking parallelism by passing control back
  and forth. "Pretending to be parallel, really concurrent." (real: `code/join_yield_one.out` 1 2 2 1 1 2 2 1 ...,
  many threads `code/join_yield.out` looser.)
- Lesson: Tokio has what runtimes have: await, join, select (soon), and spawn, which not all have. Spawn without await
  launches a background job (one runs for weeks monitoring something). Yield leads to blocking: a CPU-heavy job must let
  others run; 10 CPUs and 10 long tasks = nothing else runs. If the algorithm splits into steps, yield_now; otherwise see
  blocking.

## 2.3.5 3.4 Blocking Tasks (10:04)
- Sometimes yield is enough (in a big loop, yield every time). Sometimes a job just takes long and logically belongs on a
  thread: Tokio has a way.
- The trap that trips everyone: putting the task to sleep with `std::thread::sleep` sleeps the whole thread, Tokio too.
- `async fn hello_delay(task: u64, time: u64)` prints "Task n has started", sleeps `Duration::from_millis(time)`, prints
  "Task n is done". Duration is a good example of strong types (units built in). `tokio::join!` of (1, 1500), (2, 2000),
  (3, 3500). Expected: all start, then 1, 2, 3 finish. Got: 1 started, 1 done, 2 started, 2 done... because the thread
  sleeps and Tokio is cooperative, not OS-multitasked: it cannot stop you. On a one-thread runtime you just paused the
  only thread you have; your whole server sleeps. (real: `code/thread_sleep.out` 0.0 / 1.5 / 3.5 / 7.0 s, 7 s in total.)
- Fix: Tokio mirrors the standard library: `tokio::time::sleep(Duration::from_millis(time)).await`. Now 1, 2, 3 start
  together and finish 1, 2, 3 (real: `code/tokio_sleep.out`, all done at 3.5 s). Works on one thread too: the runtime
  does not wake the task until its time is up.
- When code really must block (a big sync function you cannot change, somebody else's code): `tokio::task::spawn_blocking`.
  Same syntax as giving a closure to a thread, because that is what it is: a facade over Tokio's thread pool. Await it;
  whatever the closure returns is in the result (real: `code/spawn_blocking.out`, same 1.5 / 2.0 / 3.5 s).
- Do not overwhelm the CPU. The runtime builder has a setting for how many blocking threads may exist; do not set it too
  low: some Tokio I/O uses spawn_blocking inside.
- Sometimes the better answer is Module 2: dedicated threads plus a way to talk to them (later). 90 % of the time you mean
  "this takes a minute, get back to me": spawn_blocking bridges the two worlds. To Tokio it looks like any waiting task;
  inside, a thread from the blocking pool runs it; pool threads are kept hot, so no full thread start cost.

## 2.3.6 3.5 Unit Testing Tokio (10:20)
- Libraries and large programs need tests. Company policies differ on coverage; write tests as you go, keep functions
  simple, test expected and unexpected input, crash when you mean to. More on testing later in the class.
- A plain sync test: `assert_eq!(2 + 2, 4)` passes.
- `async fn double(n: i32) -> i32 { n * 2 }`. A normal `#[test]` with `double(2).await` does not compile (real:
  `code/test_await.out`, E0728). `use super::*;` brings in everything from the parent module (module namespaces nest),
  so tests sit next to the logic.
- Tokio as a dev-dependency (`[dev-dependencies]`) is only built for tests and benchmarks.
- The hard way: inside the test build a runtime (`Builder::new_current_thread().enable_all().build().unwrap()`) and
  `rt.block_on(double(2))`. Multi-thread works too, but tests already run in parallel on all CPUs; many multi-thread
  runtimes at once ask a lot.
- The easy way: `#[tokio::test] async fn the_easy_way() { assert_eq!(double(2).await, 4); }`. The macro writes the same
  boilerplate. Tests default to one thread (tokio::main defaults to many) to stay quick.
- Same options as main: `#[tokio::test(flavor = "multi_thread", worker_threads = 2)]`. In the video he typed
  `workers_threads` (real: `code/test_typo.out`, `error: Unknown attribute workers_threads is specified; expected one of:
  flavor, worker_threads, start_paused, crate, unhandled_panic, name.`).
- Big applications (channels feeding channels): keep functions small (one or two things; more than half a screen = make
  two; Rust inlines well, no cost), many small fast tests; bigger set-ups (runtime, a task, another task talking to it) are
  possible; maybe integration tests at a higher level. Tests must run fast: slow tests are not run, and that defeats them.
- Real: `code/async_tests.out`, 4 tests, all ok.
