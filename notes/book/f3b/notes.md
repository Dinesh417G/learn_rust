# Ultimate Rust Foundations, Module 3 "Async", lessons 3.6-3.12: discussion notes (Book 8)

Student's word 2026-12-08 ("go", after Book 7). Plan: `notes/book/f3_plan.md`.
These are videos 7 to 13 of Module 3 (items 2.3.7-2.3.13). Captured 2026-12-08 21:40-22:25 from the Ardan player at
1.75x, audio only (raw transcripts in the gitignored `ardan/capture/2.3.7`-`2.3.13`; one short patch in 2.3.8 where
another session's voice leaked in). Every point of each video, in my own words, for discussion. Every output quoted is
a real run on this PC (`code/ws_run.py`, Rust 1.96, tokio 1.54, anyhow, thiserror 2, reqwest 0.13, futures 0.3).
"(note: ...)" marks something I checked on today's Rust that the video does not say, or says differently.

## 2.3.7 3.6 Handling Errors (41:43)
- Applies to async and normal code alike; async adds little. Until now every Result was unwrapped, expected or
  ignored. That is fine in class, not in production code.
- How languages got here:
  - C: an error number, or null. Up to you to find out what error -132 means; sometimes a function turns the number
    into a name. A start, but not helpful to the library user.
  - C++: exceptions. Throw, and some catch further up sees a detailed, maybe typed message; uncaught, it climbs to
    the top, the program crashes with a stack trace. Costs: early exceptions were slow (still slow when thrown on the
    hot path), and nobody is forced to catch them: ignore them, or one catch-all at the top that prints and dies.
  - Java: checked exceptions. Every function declares what it throws; not catching is a compile error. People wrote
    a catch-everything at the top to get on with coding; Java has been relaxing it since.
  - Go and Rust: return a result type, a good path and an error path, and force you to acknowledge the error at
    some point.
- Rust's Result is an enum like Option: `Ok(data)` or `Err(error)`. Not an exception: no stack unwinding, does not
  bubble to a catch. Unwrap an Err (or panic) and you still get a message and a trace. An unused Result is at least a
  compiler warning, and you cannot reach the data without unwrap, match or if let. "Your function is fallible."
- The cost: a combinatorial explosion of error types. Every library brings its own; good for precise handling and
  messages, painful when eight error types flow into one function. "A blessing and a curse."
- Code 1 (open.rs): `Path::new("myfile.txt")` (a path, not the file; handles slashes per OS);
  `std::fs::read_to_string(my_file)` returns `io::Result<String>`; match: `Ok(contents)` print, `Err(e)` print with
  `{e:#?}`. Errors are always Debug-printable. Real run: `Os { code: 2, kind: NotFound, message: "The system cannot
  find the file specified." }`: the OS gave an error code, std decoded the kind. His pet hate: an error that says
  "file not found" without naming the file. Tell the user which file.
- Code 2 (kind.rs): match on `e.kind()`, `ErrorKind::NotFound => "File not found - myfile.txt"`, `_ => ...`.
  The list of kinds is huge and many are network errors (NetworkDown, HostUnreachable, ConnectionRefused...): the
  OS error numbers are one big batch. Do not try to match them all: new ones may be added, many cannot happen when
  reading a file. Always keep the catch-all `_`. Story: with a Linux kernel networking contributor he searched the
  kernel for the full list of codes a call could return; it was never specified, only what each number means.
- Code 3 (question.rs): `fn maybe_read_a_file() -> Result<String, std::io::Error>` just returns read_to_string's
  result: same signature, the error passes straight through. `fn file_to_uppercase() -> Result<String, io::Error>`:
  `let contents = maybe_read_a_file()?;` The `?` means: if Err, return it from this function now; if Ok, unwrap
  and carry on. Only works when the error types match. `Ok(contents.to_uppercase())`.
- In main: `let _ = file_to_uppercase();` is the correct way to ignore a result. `if let Ok(content) = ...` reaches
  the string (moved in; borrow if you must keep it). `?` in main works only if main returns a Result.
- The next trap: two kinds of error in one function. load_users: read users.json (io::Error) then
  `serde_json::from_str` (serde_json::Error). The video says the second `?` fails: "expected one type, got another".
  (note: real build today: it COMPILES. serde_json ships `From<serde_json::Error> for io::Error`, so `?` converts it.
  bad_users.json gives an io::Error of kind UnexpectedEof. A truly foreign error does fail: a number parse in an
  io::Error function: E0277 "`?` couldn't convert the error to `std::io::Error`", "the trait `From<ParseIntError>` is
  not implemented". Files: errors/src/bin/two_errors.rs, corners/src/bin/two_errors_parse.rs.)
- Fix 1 (generic.rs): `type GenericResult<T> = std::result::Result<T, Box<dyn std::error::Error>>;` A type alias
  (checked at compile time). T is the placeholder for the good type. Box = a pointer to the heap, size worked out at
  run time; dyn = "work out what it is at run time" via the vtable; anything implementing the Error trait fits. Now
  every `?` funnels into one type. Good for client programs and early development (print every error). He defines
  the alias once and reuses it because the syntax is a mouthful.
- Fix 2 (with_anyhow.rs): the anyhow crate. `anyhow::Result<T>` does the same with helpers for context;
  `anyhow::bail!("Oh no! We can't go on")` returns an error with that text from anywhere. main can return
  `anyhow::Result<()>`; an Err from main prints `Error: Oh no! We can't go on`. The community's standard for client
  code: "an error occurred, anyhow, carry on".
- Fix 3 (with_thiserror.rs): for a library, say what went wrong precisely, with your own error type. Writing one by
  hand is boilerplate (derive Debug, implement Display, Error); nearly everyone uses thiserror (tiny, few
  dependencies). `#[derive(Debug, Error)] enum UsersError { #[error("No users found")] NoUsers,
  #[error("Too many users were found")] TooManyUsers }`. Enums suit errors: each variant is one thing that can go
  wrong, and variants may carry data.
- `map_err(|_| UsersError::NoUsers)?`: if this is an error, hand it to the closure and return something else. Every
  io and json error becomes NoUsers; callers match a short list you control, not 20-100 kinds. The closure can be a
  block: log, add detail, or keep the original error inside the variant.
- Async: the same. An async fn returning Result gives a future of a Result; `my_function().await?`.
- Summary: do not catch every C-level error kind; use anyhow (client) or thiserror (the errors you promise). Never
  unwrap in public, shared or production code; at least `expect` with a reason; best, a meaningful error that tells
  the user how to fix it ("cannot frobnicate because...").

## 2.3.8 3.7 File I/O (17:20)
- Async adds options, takes none away: you can always spawn_blocking or use a thread.
- read_to_string pulls a whole file into memory. War and Peace from Project Gutenberg is about 3.2 MB. On a server,
  many copies of big files add up: more RAM, bigger VM. Use a buffered reader.
- read_lines (from Rust by Example; he gives them credit): `File::open(filename)?`, `io::BufReader::new(file).lines()`.
  BufReader reads the file a chunk at a time; Lines hands out whole lines. main times it, `for_each` line, count
  the lines that are not empty after trim. Under half a second in debug; release faster: then you benchmark the disk.
  (note: our book is a made-up 3.1 MB text, 80,002 lines, 68,596 not empty; sync_lines debug 0.018 s, release
  0.005 s. The file sits in the OS cache, so far faster than the video's.)
- Tokio version, step 1 (fake_async.rs): tokio full plus anyhow; main returns anyhow::Result; the same read_lines
  inside an `async fn line_count`; join two counts of the book. He first got the path wrong (the book is in the
  parent folder: `../`). "Sort of concurrent, not great": a little scatter, because the file reading is blocking code
  inside async. spawn_blocking would work but means a thread per file read: overkill.
  (note: real run: the two reads finish one after the other, 0.018 s each, 0.035 s total.)
- Step 2 (main.rs), really async: `use tokio::io::{AsyncBufReadExt, BufReader}; use tokio::fs::File;` (he cannot
  remember AsyncBufReadExt either: let rust-analyzer or the compiler find it). Opening becomes
  `File::open(filename).await?`: everything Tokio mirrors becomes an awaited version. `BufReader::new(file)` is not
  awaited (it only connects the two). `reader.lines()` gives a <b>stream</b>, not an iterator: like an iterator but
  next is async, so you await each item. Self-pacing: the program does other work while the disk is slower.
  `while let Some(line) = lines.next_line().await? { ... }`: Some until the end (None); `?` for the read error.
- Result: each count takes a little longer (await, yield, one line at a time) but no stutter: each task yields every
  line. Six readers at once (`let _ = join!(...)`): each slower, all concurrent, great overall throughput, fair shares
  even on one thread. Release mode: all of War and Peace six times in under half a second.
  (note: real runs: two async reads finish together in 0.051 s debug (slower than fake_async's 0.035 s total), 0.010
  s release; six readers 0.171 s debug, 0.027 s release, finishing in a mixed order.)
- The lesson: fastest possible result: spawn_blocking or plain sync code in a thread. Smoothly reading big data while
  staying responsive: the async version. Tokio mirrors the std I/O library.

## 2.3.9 3.8 Basic Network I/O (23:49)
- Tokio's name: from "tokenized I/O". It mirrors std networking and adds more; works well as client and server.
- HTTP clients: reqwest (simple, quick to use) and hyper (big, powerful, like curl: set every option yourself; use it
  when you need control of each step). The video uses reqwest with the json feature, plus anyhow.
- weather_text: open-meteo.com (open-source meteorology), forecast for the middle of Columbia, Missouri (his home
  town), current_weather=true. `reqwest::get(url).await?` makes the request in the background; `?` bails on a
  network failure or an error code. `response.text().await?` gives plain text (the bare response is cryptic). Times
  in GMT; elevation; he saw 30 degrees, "Celsius, pretty warm".
  (note: real run 2026-12-08: 3.6 °C, December. reqwest 0.13 from this PC's cache, without its system-proxy
  feature, because two of its Windows crates were not cached.)
- weather main: serde structs mirroring the JSON (`Weather { latitude, longitude, current_weather: CurrentWeather
  { temperature, windspeed } }`; JSON numbers become f64; nested braces become a nested struct).
  `response.json::<Weather>().await?`: deserialisation built in. Debug print shows a strongly typed result. reqwest
  has all verbs (put, post, delete...). "A 100 % Rust REST client."
- TCP echo server (net/main.rs): TCP is what HTTP runs on; a TCP connection with your own (binary) protocol can be
  far leaner than verbose JSON. `TcpListener::bind("127.0.0.1:8123").await?`: localhost (other computers cannot
  connect), a port above 1024 (8000-9000 is a habit). A listener queues incoming connections. `loop`, then
  `listener.accept().await?`: "pick up the phone"; zero CPU until the reactor says someone is calling. You get the
  socket (a TcpStream, async) and the address.
- `tokio::spawn(async move { ... })`: moves socket and address into a new task; main goes back to waiting. Inside:
  print "Connection from ...", a 1024-byte buffer, `socket.read(&mut buf).await` (never more than the buffer; 0 means
  the other side has gone: return, the task ends, the accept loop goes on), `expect` (a panic inside a task crashes
  only that task, not the executor), `socket.write_all(&buf[0..n]).await` (send back exactly what came). Sending
  takes time: the task idles, others run. Thousands of clients; about 1 KB per connection plus Tokio's few hundred
  bytes; 34 lines of code.
- He connects with telnet/PuTTY (plain text, no encryption): typed text echoes back. Port numbers on the client side
  are random; about 64,000 connections per server port; add a port for more.
- TCP client: `TcpStream::connect("127.0.0.1:8123").await?` (pick the tokio::net version, not std::net),
  "Connected to the server!", `write_all(b"Hello World").await?` (b"..." = the bytes of the text), a 1024 buffer
  (matching buffers are convenient, not required), `stream.read(&mut buf).await?`,
  `String::from_utf8_lossy(&buf[..n])`. A client_runner loops: sleep 1 s, run the client. Spawned at the start of
  main. "An async client, an async server and an async REST client all together."
  (note: real run: one round every second: Connected, Connection from 127.0.0.1:<random port>, Response: Hello World.)
- Advice: enterprise REST: reqwest or hyper (Axum server later). If you control both ends and bandwidth matters,
  a binary format (bincode, CBOR, protobuf) beats JSON. Rust servers are among the fastest web servers.

## 2.3.10 3.9 Async Channels (Tokio) (14:27)
- Channels from the threads module work in async too, with one exception: receiving. A thread asleep in recv makes
  the runtime stutter.
- thread_channel.rs: `enum Command { Print(String) }`, a std mpsc channel, `std::thread::spawn` with the receiver
  (threads and rayon still exist inside Tokio; the thread is scheduled by the OS, no Tokio context). Async side: a
  loop, `tokio::time::sleep(1 s).await` (sleeping the Tokio way), `tx.send(...)`: calling sync code from async is
  always allowed. Prints Hello 0, 1, 2... every second, Ctrl+C to stop.
- Sending back: receiving a std channel inside async is a blocking call, so do not. spawn_blocking would be messy.
  Better: a second channel from `tokio::sync::mpsc::channel::<String>(10)`. Tokio insists on a bound: how many may
  wait in the queue (std has a bounded constructor too).
- But the thread is not in async land. The escape hatch: `tokio::runtime::Handle::current()`, a handle to the running
  runtime. Pass it out; several runtimes can swap handles; it lets you reach in from outside and inject async code
  into the task queue of the existing runtime. In the thread: clone the reply sender (multi producer, clone as often
  as you like), then `handle.spawn(async move { tx_reply.send(s).await.unwrap(); })`: spawn is the same as
  tokio::spawn; inside the block you are in async land.
- A spawned receiver: `while let Some(reply) = rx_reply.recv().await { println!(...) }` (rx_reply must be mut:
  receiving changes its state). The thread no longer prints; replies are printed back in async.
  (note: real run identical to thread_channel: Hello 0, 1, 2 at 1, 2, 3 s.)
- The pattern: system threads for heavy lifting (resizing images, parsing big files), async for staying responsive.
- broadcast: every receiver gets every message. "You probably won't use it": chat systems built on it get swamped
  when recipients grow. Use in moderation, not with 10,000 tasks. Type and bound as usual; `tx.send(...)`. The video
  says there is one sender and you clone the receiver. Best use: tell all children "we are shutting down" when they
  need special clean-up that Drop cannot do. Open question: how long to wait before killing them anyway.
  (note: tokio 1.54 source: Sender implements Clone; Receiver does not: new receivers come from `tx.subscribe()`
  (or `rx.resubscribe()`). Real run: three workers hear "closing time", then "all workers stopped".)
- Summary: Tokio mirrors mpsc; the Handle trick injects async work from sync threads into the same task pool, even on
  one thread with other threads doing CPU work. Good for data pipelines with a CPU-bound part.

## 2.3.11 3.10 Shared State (Tokio) (3:46)
- Atomics are exactly the same in async: still one CPU operation, nothing to await.
- std::sync::Mutex locks by waiting: in async the whole thread waits, because the OS does not know you are in an
  async context. Use `tokio::sync::Mutex`. Two differences: you await the lock ("Tokio, wake me when it is mine"
  instead of asking the OS), and no poisoning, so no unwrap. Some like that, some do not; he prefers handling his
  own errors.
  (note: real build: `m.lock().await.unwrap()` is E0599 "no method named unwrap found for MutexGuard".)
- RwLock: same semantics, await instead of unwrap. Remember to use the Tokio version.
- A std mutex from async: usually harmless, it may make Tokio "bark". Then: spawn_blocking, take the lock inside,
  move the data in with the closure, release, leave. A small overhead (sync/async impedance), but it works.
  (note: what "bark" looks like: holding a std MutexGuard across an .await inside tokio::spawn does not compile:
  "future cannot be sent between threads safely", "MutexGuard ... is not Send", "await occurs here". Real run of the
  Tokio version: 100 tasks, counter = 100, atomic ticks = 100, notes from jobs 0, 25, 50, 75.)

## 2.3.12 3.11 Selecting Futures (9:15)
- Join waits for all; select runs several futures, takes the first answer, cancels the rest. Through a macro, with an
  odd syntax; data may come in on several paths of different types.
- timeout.rs: `async fn do_work()` sleeps 2 s ("sleeping at its desk"); `async fn timeout(seconds: f32)` sleeps
  `Duration::from_secs_f32(seconds)`. `tokio::select! { _ = do_work() => println!("do_work finished first"),
  _ = timeout(1.0) => println!("timeout finished first"), }`: the left side is the pattern for the result (`_`
  here). Timeout 1.0 wins; change it to longer than 2 and do_work wins.
  (note: real run: timeout first after 1.0 s; with 3.0, do_work first after 2.0 s.)
- select cancels the losers: the future is removed from the task pool, never gets another time slice, its data is
  dropped. Uses: a REST call raced against a timeout (one second is optimistic); the same question to several
  servers (DNS from Google, Cloudflare and your network), take the first reply.
  (note: cancel.rs: the slow job starts and never prints "finished"; its job card is dropped at 0.5 s. Which branch
  starts first changes from run to run: only 2 of 10 runs started the quick job first. tokio's docs: by default select!
  picks a branch to check first at random; `biased;` keeps the written order.)
- Multiplexing channels (main.rs): an mpsc channel and a broadcast channel; spawn `receiver(rx, broadcast_rx)`; count
  0..10, even numbers to mpsc, odd to broadcast, a sleep between. Receiver: `loop { tokio::select! { Some(n) =
  rx.recv() => ..., Ok(n) = broadcast_rx.recv() => ..., } }`. The left side is a pattern, like a match arm. His gripe:
  broadcast gives a Result, mpsc an Option. No promise of equal balance between the channels, so not for a huge
  barrage; good for "a quit channel plus a data channel": flexible pipeline nodes that also obey control messages.
  Mostly he uses select for timeouts in production.
  (note: real runs: 10 messages, then 1 of 8 runs PANICKED: "all branches are disabled and there is no else branch".
  When main ends, both senders are dropped, both recv calls give None/Err, no pattern matches. Whether the receiver
  gets to look before the runtime shuts down is a race. Fix: an `else => break` arm (select_else.rs): "both channels
  closed, receiver stops".)
- Select is complicated inside: all branches start, on one thread you do not control which starts first ("better hope
  they are yielding"). Tasks can be cancelled from outside at any point until they give their value, and Tokio cleans
  up; a thread can hardly be cancelled from outside (it has to stop itself). Select is the easiest way to use that.

## 2.3.13 3.12 Pinning (16:47)
- Pinning: putting an async data type in a fixed place in memory so it can be used safely while other tasks run. Rust
  must know the memory you work on asynchronously is not moved, changed under you or deleted. Box = pointer to heap
  memory; pin the box and its content cannot move or go away until the pin is removed.
- Recursion: fib_sync.rs, `fn fibonacci(n: u32) -> u32` calling itself twice: fine (call stack; just do not overflow
  it). Real run: fibonacci(10) = 55.
- Make it async with .await on each call: error "recursion in an async fn requires boxing ... must be rewritten to
  return a boxed dyn Future ... consider using the async-recursion crate".
  (note: today's message, E0733: "recursion in an async fn requires boxing", "a recursive `async fn` call must
  introduce indirection such as `Box::pin` to avoid an infinitely sized future". No crate mentioned.)
- BoxFuture from the futures crate (`use futures::future::{BoxFuture, FutureExt}`), return `BoxFuture<'static, u32>`
  ('static: lives as long as needed). He gets more errors and stops: "you start to realise you are in deep trouble";
  every 0 and 1 would need boxing too. (note: finished version fib_boxfuture.rs: wrap the whole body in
  `async move { ... }.boxed()`: fibonacci(10) = 55.)
- The async-recursion crate: `cargo add async-recursion`, put `#[async_recursion]` on the function, change nothing
  else; the macro does the boxing and pinning. (note: not cached on this PC, so no run; the compiler's own advice
  works without any crate: `Box::pin(fibonacci(n - 1)).await` (fib_boxpin.rs): fibonacci(10) = 55.)
- Pinning is a "wouldn't it be nice if this wasn't here" topic, but nobody has found a way to keep speed, no garbage
  collector and safety without it. Tokio and crates try to make it easier.
- Second case: `let future = async { println!("Hello, world") }; future.await;` works. Take a `&mut` to it (to pass
  it to your own manager code, keep a list of futures, reorder them, run some) and await that: error "cannot be
  unpinned, consider using Box::pin". Rust cannot be sure it stays in place.
  (note: today's E0277 reads "`&mut {async block}` is not a future", "the trait `Unpin` is not implemented".)
- `tokio::pin!(future);` and the error goes away: under the hood a pin and a lot of syntax; the future is fixed in
  memory until the pin goes out of scope. Common with select on dynamic sources and when writing your own streams.
  Real run: Hello, world.
- Box::pin by hand (pinning/main.rs): `async fn one()` prints One, `async fn two()` prints Two;
  `fn call_one_of_them(n: u32) -> Pin<Box<dyn Future<Output = ()>>>`: a pin, a box (size known at run time), dyn
  (depends on what goes in), a Future with an Output type (match the functions' return type). `match n { 1 =>
  Box::pin(one()), 2 => Box::pin(two()), _ => panic!("invalid choice") }`. Needs `use std::pin::Pin;` and
  `use std::future::Future;`. The command pattern: load work dynamically, plugins, in async you cannot avoid
  pinning. Real run: One, Two, then a panic "invalid choice" for 3.
- Helpers: tokio's pin macro for most cases, async-recursion for recursion, async-trait for async traits, pin-project
  and pin-project-lite (which Tokio uses inside). "The Rust pinning system is ugly"; he still looks it up. Whole
  projects without one pin; stream-heavy, dynamic-select code pins a lot, and he hides it behind a facade in library
  code. Looking things up is fine. "It's hard for all of us."
