# Ultimate Rust Foundations, Module 5 "Build a network service", lessons 5.5-5.8 + reviews: discussion notes (Book 14)

Student's word 2026-12-09 ("Okay do it", after the Book 14 list). Plan: `notes/book/f5_plan.md`. Captured 2026-12-09 from
the Ardan player at 1.75x, audio only (raw transcripts in the gitignored `ardan/capture/2.5.6`-`2.5.9`, all four clean
on the first take with the keep-alive fix). Review PDFs read through the pdf.js viewer: Module 5 Review (2.5.10, 9
pages) and Full Final Review (2.6.1, 72 pages). The two quizzes (2.5.11, 2.6.2) were not opened: they are the
student's. Every point of each video, in my own words; the code in `code/ws` is mine, written from the videos'
description (the curriculum's files and its HTML are not copied). Every output quoted is a real run on this PC
(`code/ws_run.py`, Rust 1.96, edition 2024, Windows 11; crates from the local cache, plus bincode, downloaded at the
student's word). "(note: ...)" marks what I checked on today's Rust that the video does not say, or says differently.

## 2.5.6 5.5 Setting the Collector ID (5:09)
- Every reading so far carries collector id 0: no way to tell which collector sent what. In a database that is a
  disaster: metrics, but nobody knows whose. Customers would not be happy.
- The u128 was chosen for UUIDs: big, random, almost never repeated.
- In the collector crate: `cargo add uuid` with the features `v4` (random UUIDs, as the manual says) and `fast-rng`
  (a quick random source; it is big and may be taken away later). The crate has a huge number of options (zero copy,
  bindings, ...).
- `get_uuid() -> u128`, pasted from the uuid docs and extended: if a file called `uuid` exists in the collector's
  folder, read it to a string and parse it into a u128; otherwise make a new v4 UUID, convert it to a u128, write it
  to the file as text and return it. So a collector keeps its id across restarts and its metrics stay together. The
  familiar pattern: file there, use it; not there, create it and save it for next time.
- main: `let uuid = get_uuid();` first (that also tests it); the reading thread now gets the uuid as well as the
  transmitter; `collect_data` takes `collector_id: u128` and fills it in. Field init shorthand: when the variable has
  the field's name, write `collector_id` instead of `collector_id: collector_id`.
- Warning: on a very small embedded system fast-rng is heavier than you expect; do not copy it verbatim there.
  Real run (`uuid.out`): run 1 in an empty folder prints `collector id 4590...9668` and leaves a file `uuid`; run 2 in
  the same folder prints the same id. (note: the file holds the id as a decimal u128, 38 digits.)

## 2.5.7 5.6 Web Service Mk 1 (27:31)
- Next: do something with the data. sqlx with SQLite again, as in earlier projects.
- `.env` in the server folder: `DATABASE_URL` = sqlite, file `collection.db` (any name). `sqlx database create` in the
  server folder makes the file (and proves the URL is read). `sqlx migrate add initial` makes a migrations folder and
  an empty first file.
- The SQL, kept simple ("simple SQL is good SQL"): create table if not exists `timeseries`: id (auto-numbered primary
  key: a synthetic key that means nothing), collector_id as variable-length text (the UUID turned into text), received
  as a timestamp (Unix seconds, as SQLite keeps them), total and used memory as unsigned bigint (64-bit), average CPU as
  float: roughly the protocol's fields. SQL is not the best store for time series (InfluxDB, time-series extensions of
  Postgres); good enough on our own machine. `sqlx migrate run` applies it; he sees the shared-memory file and the
  write-ahead log appear. (note, real run `db_setup.out`: `Applied 20261209080919/migrate initial`, and only
  `collection.db` is there: no -shm or -wal files, as in Book 9.)
- He pins the sqlx version of the curriculum: a newer release came out after he wrote the code, and he will not teach
  something that might not work. (note: sqlx 0.8.6 here; sqlx-cli 0.9.0.)
- Crates: uuid again, without features (only turning numbers into UUID text, not making them), dotenvy, sqlx.
- main: `dotenvy::dotenv()?`, read `DATABASE_URL` from the environment (crash if missing), `SqlitePool::connect(&url)
  .await?` (async).
- The pool goes to the data collector as a parameter (`cnn`, a common abbreviation; `Pool<Sqlite>` = `SqlitePool`, an
  alias). Pools are made to be cloned: clone one for the collector service (Axum will get one too), and the collector
  clones it again into every new connection, because every connection needs the database. If the pool runs out of
  connections the next one waits: self-pacing. With a flood of data, make sure the database can keep up (out of scope).
- new_connection: decode as before, then `match` on the result: `(timestamp, CollectorCommandV1::SubmitData { ... })`
  (one arm only for now, but it pulls out every field). The u128 id becomes `Uuid::from_u128(id).to_string()`. One big
  INSERT listing the columns, `.bind` each value (id, timestamp, total, used, CPU), `.execute(&pool).await`; on an error
  print it. (note: my INSERT binds the two u64 memory values `as i64`: SQLite integers are signed 64-bit.)
- "Never press up-arrow and enter without looking at what is on the screen": he ran the wrong thing once.
- Run server, then collector: the database file changes at once, a `uuid` file appears, no SQL errors: data is
  growing.
- Now a web service to look at it: `cargo add axum` in the server project. Imports: SocketAddr, Router, get. After
  spawning the data collector, main starts Axum: a route, `.layer(Extension(pool))` (the same pool, cloned to the
  collector and inserted into Axum: it multiplexes nicely; add services as needed), bind, serve, await (he still
  unwraps; `?` would be better).
- `#[derive(FromRow, Debug)] struct DataPoint { id: i32, collector_id: String, received: i64, total_memory: i64,
  used_memory: i64, average_cpu: f32 }` mirrors the table. The chrono crate could turn the Unix timestamps into dates;
  not needed now.
- First `show_all`: `fetch` as a stream and await each row (a good async citizen: other collectors are not paused while
  a big table is read), printing each row on the console. Needs `futures::TryStreamExt` ("one of the holes in my
  memory: I can never spell that"), so `cargo add futures`. Route `/api/all`. Not for production: millions of rows.
- Running it: the queued collector "built up 120 items and blasted them in". In the browser `localhost:3000/api/all`
  (the root has no page yet) shows nothing: the rows went to his console, and printing them made a CPU spike that
  disturbed his video recording.
- Better: JSON. `cargo add serde -F derive` (serde_json is not needed: Axum does it), derive Serialize on DataPoint,
  `show_all` returns `Json<Vec<DataPoint>>`, simpler with `fetch_all(&pool).await.unwrap()` (borrow the pool). In the
  browser: very fast, a long list; the UUID, timestamps going up, memory, CPU.
  Real run (`web_api.out`, `web_run.out`): two collectors for about 27 s; `/api/all` gives 49 rows; the streamed
  version (my `/api/print`) prints the same 49 rows as `DataPoint { ... }` lines on the server's console.
- `show_collectors`: a struct Collector (id, collector_id, last seen) and SQL that selects each distinct collector with
  its newest timestamp; route `/api/collectors` (routes on several lines are easier to read). Still about 70 lines for
  the whole web service, the data collector call included. (note: my SQL is `SELECT collector_id, MAX(received) AS
  last_seen FROM timeseries GROUP BY collector_id`. Real run: the two collectors, each with its last_seen.)
- `collector_data`: the pool from the Extension, Axum's `Path` extractor takes the UUID from the URL as a String;
  `SELECT * FROM timeseries WHERE collector_id = ... ORDER BY received`. Route `/api/collector/:uuid`. Rust-analyzer
  offered the wrong Path import; building showed the right one, `axum::extract::Path` ("Rust is smarter than
  rust-analyzer"). Test: copy a UUID from `/api/collectors` and paste it into the URL: filtered and sorted.
  (note: axum 0.8 writes the route `/api/collector/{uuid}`; the old `/:uuid` panics at start-up, as found in Book 9.
  Real run: 25 rows of collector A, oldest first.)
- Nothing new in all of it: everything was learnt before, now put into practice. Next: show the data.

## 2.5.8 5.7 Web Server (11:09)
- One server now does three jobs in one Tokio program: the collectors' TCP door, a JSON web service, and (now) a
  user-facing website.
- Route `/` to an `index` function: async, returns `Html<String>`: `Path::new("src/index.html")`, read with
  `tokio::fs::read_to_string(path).await.unwrap()`, return `Html(content)`. Import `axum::response::Html`.
- `src/index.html`: from a Bootstrap example (he got "a little bit of help with this"; "not the greatest HTML author"),
  a navbar and an async JavaScript function `loadCollectors` that builds a table of every collector. JavaScript also
  uses Unix time, so the last-seen time converts straight into local time. Each row links to `collector.html`.
- The same handler again, `collector`, reading `src/collector.html` (normally write something generic; here cut and
  paste). The UUID in the address is not extracted in Rust: JavaScript reads it and asks the API. Route
  `/collector.html`.
- The collector page first shows a table of all the raw data (almost instant), but no graph. Add Apache ECharts (free,
  open source) from a CDN with its integrity hash ("not something I want to copy from one screen to another"); people
  into HTML would use npm instead. Two divs (CPU graph, RAM graph) in the container; the JavaScript fills them. A bit of
  jQuery ("old school"). No restart needed for HTML changes: the file is read from disk on every request.
  (note: my pages are plain HTML and JavaScript, ECharts from a CDN, no Bootstrap or jQuery; the id travels as
  `collector.html?uuid=...`. Real screenshots by headless Edge: `web_index.png`, `web_collector.png`; the CPU line
  jumps at the end while Edge itself starts, as his did while compiling.)
- Summing up the capstone: collector (threads, a channel, a queue, retries), a very small ingestor into a database, a
  JSON web service, a web front end in JavaScript calling the REST API, graphs. Optional extras follow in the course
  (two-way communication: telling a collector what to do, messier, outside the plan); the project can be called
  complete: "your binary is less than a megabyte". (note, real run `size.out`: collector.exe 319,488 bytes in release.)

## 2.5.9 5.8 Let's Use Less Bandwidth (6:53)
- About 130 bytes a message is already fine, but JSON is expensive: 12345 takes 5 characters as text and fits in a
  few bytes as a number. bincode (he says "from Mozilla") plugs into serde: serde does not care about the format as
  long as there is a plug-in for it.
- shared_data's Cargo.toml: add bincode with the feature i128 (not included by default, and the id is a u128); comment
  out serde_json: neither collector nor ingestor uses JSON now.
- encode: `let payload_bytes = bincode::serialize(command).unwrap();` instead of the JSON string; renamed from
  `json_bytes` so the name is not tied to a format. decode: `bincode::deserialize(payload)` instead of
  `serde_json::from_slice`. The frame around it does not change.
- Unit test still round-trips. Rebuild collector and server (both use the library). Re-enable the "Encoded n bytes"
  print in the collector: 56 bytes, every time, because the types are encoded exactly. From about 130 to 56: almost 100
  bytes saved per message.
- His conviction: if you can use a binary protocol, do; bandwidth is finite and some places have little of it. Rust
  makes changing the format easy; it saves other people's bandwidth and your data-centre bill.
  Real runs: `sd_test.out` ok; `web_run.out` `Encoded 56 bytes` from both collectors; `compare.out`: the unit test's
  reading 112 bytes as JSON, 56 as bincode; a reading with a real UUID 169 bytes as JSON (the u128 is 38-39 digits of
  text), still 56 as bincode. `sd_frame.out`: the 40-byte payload = 4 bytes enum variant, 16 id, 8 + 8 memory, 4 CPU;
  bincode's numbers are little-endian (1234 = `[210, 4, ...]`) inside our big-endian header (`[4, 210]`).
- (note, real run `cr_bincode3.out`: `cargo add bincode` today picks 3.0.0, whose whole lib.rs is a
  `compile_error!("https://xkcd.com/2347/")`. Its README says development stopped after a doxxing and harassment
  incident and points to alternatives (wincode, postcard, rkyv). This book uses bincode 1.3.3, the video's API.)

## 2.5.10 Module 5 Review (PDF, 9 pages)
- One page per lesson 5.0 to 5.8: a short summary, key concepts, key takeaways. Same content as the videos; it spells
  bincode "Bin Code" and Tokio "Tokyo", and says the collector's queue "makes provisions for" the thundering herd.

## 2.5.11 Module 5 Quiz
- Not opened: the student's.

## 2.6.1 Full Final Review (PDF, 72 pages)
- The five module reviews joined in one file: Module 1 Getting Started pages 1-15, Module 2 Fearless System Thread
  Concurrency 16-36, Module 3 Async/Await Concurrency 37-53, Module 4 Memory & Resource Management 54-63, Module 5 Build
  a Network Service 64-72. In this book series: books 4-14.

## 2.6.2 Ultimate Rust Foundations Final Exam
- Not opened: the student's.
