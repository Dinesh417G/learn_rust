# Ultimate Rust Foundations, Module 3 "Async", lessons 3.13-3.16: discussion notes (Book 9)

Student's word 2026-12-08 ("Book 9"). Plan: `notes/book/f3_plan.md`.
These are the last four videos of Module 3 (items 2.3.14-2.3.17), plus the Module 3 Review PDF (2.3.18) and Quiz
(2.3.19) as a side page. Captured 2026-12-09 from the Ardan player at 1.75x, audio only (raw transcripts in the
gitignored `ardan/capture/2.3.14`-`2.3.17`). Every point of each video, in my own words, for discussion. Every output
quoted is a real run on this PC (`code/ws_run.py`, Rust 1.96, tokio 1.54, tracing 0.1.44, tracing-subscriber 0.3.23,
sqlx 0.8.6 + sqlx-cli 0.9.0, axum 0.8.9, image 0.25.9). The video was made on axum 0.6: where today's axum differs,
the code here is the 0.8 spelling and the old one is shown as a real compiler or start-up error.
"(note: ...)" marks something I checked on today's Rust that the video does not say, or says differently.

## 2.3.14 3.13 Tokio Tracing (22:55)
- Big servers always log. You want to pick the level: warnings and errors in production, a debug flood while
  developing, info for things like "process starting" (his habit: keep those).
- History: two or three years ago everybody used the `log` crate with log levels; now the ecosystem is moving to
  `tracing`. Similar, more options, better architected, easier to say where the logs go. Not Tokio-specific: works
  in sync and async code, with extras for async.
- His usual stack: tokio + anyhow (anyhow catches whatever main throws and prints it). "A pretty common step":
  anyhow, tokio, tracing, tracing-subscriber.
- Tracing comes in two parts:
  - `tracing`: what libraries use to emit messages (info, warn, error ...). Format-agnostic: it only gets the
    message into the logging system.
  - `tracing-subscriber`: a running application needs a subscriber that receives the messages. Subscribers can be
    swapped to send messages where you need them. Its features: `env-filter` (set `RUST_LOG=info`, `RUST_LOG=warn`
    in the environment to choose how much comes out), `json` (structured logging), `local-time` (default times are
    UTC/GMT), `regex` filtering. More crates extend it further.
- You can have several subscribers listening to different parts of the program; a registry decides what goes where.
  He starts simple.
- Two lines to start: `tracing_subscriber::FmtSubscriber::new()` (FMT = format, abbreviated as everywhere else)
  makes a subscriber with defaults; it does nothing until `tracing::subscriber::set_global_default(subscriber)?`
  makes it receive everything and print to the screen. That call can fail, anyhow's `?` handles it.
- Popular crates (Axum, sqlx ...) have tracing baked in (sometimes behind a feature): you start seeing "this SQL query
  took this long", "I ran this SQL". Debug level is extremely chatty.
- Events: normally `use tracing::{info, warn, error}`; he writes the full path to be clear:
  `tracing::info!("Starting up")`, `tracing::warn!("Are you sure this is a good idea?")`,
  `tracing::error!("Something went horribly wrong")`.
- The build pulls in a surprising number of dependencies: ANSI colour support, channels and slab-based storage in the
  background to avoid allocating. Low overhead, so almost everything can log without losing performance.
- Output: date and time stamp in UTC, the level coloured, the program (target) name, the message. Under systemd the
  output is captured and rotated for you; crates exist if you have to rotate yourself.
  Real run (`trace_basic.out`):
  `2026-12-08T22:22:07.749045Z  INFO tracing_demo: Starting up` / `WARN ... Are you sure this is a good idea?` /
  `ERROR ... Something went horribly wrong`. (His target read "log span", his project's name; ours is tracing_demo.)
- Configure the format with the builder (`tracing_subscriber::fmt()` ... `.finish()`): `.compact()` (less verbose,
  fits the window), `.with_file(true)` (the file that emitted the line: handy for developers, maybe off when you
  ship, you would be describing your source to the customer), `.with_line_number(true)`, `.with_thread_ids(true)`
  (remember naming Tokio threads), `.with_target(false)` (drop the program name; leave it on and it shows).
  Real run (`trace_configured.out`):
  `INFO ThreadId(01) tracing_demo\src\bin\configured.rs:13: Starting up`. File and line are in the form VS Code
  lets you Ctrl+click straight to.
- So: two lines, or about seven to configure.
- Turn colour off sometimes: not every log system strips the ANSI codes, you get weird characters in saved files.
  (note: `.with_ansi(false)` is the switch.)
- JSON (structured logging): add feature `json` to tracing-subscriber, put `.json()` right after `fmt()`. Nothing
  else needed, but customisable. Real run (`trace_json.out`):
  `{"timestamp":"2026-12-08T22:22:07.866606Z","level":"INFO","fields":{"message":"Starting up"},"target":"json"}`.
- Search crates.io for tracing: log rotation, other formats, logging straight into a database, OpenTelemetry.
- (note, real run `trace_env.out`, the env-filter feature he mentions: `EnvFilter::from_default_env()` with
  `RUST_LOG` not set prints only the ERROR line; `RUST_LOG=warn` prints WARN + ERROR; `RUST_LOG=debug` adds
  `DEBUG env_level: a flood of detail` and the INFO line. Unset is not "everything", it is "errors only".)
- Instrumentation, tracing's other big feature, for big enterprise systems with many parts: where is my code
  running, in what order, how long does each part take?
  - `#[tracing::instrument]` on a function (he uses async `hello_world` that prints hello): tracing wraps each call
    in a span. Macros also make spans at run time (`info_span!`, `warn_span!`, `error_span!`, `debug_span!`).
  - A span times the execution, notes start and end. Not printed by default: `.with_span_events(FmtSpan::ENTER |
    FmtSpan::EXIT)` ("format span", a type from `tracing_subscriber::fmt::format::FmtSpan`; the compiler's "consider
    importing" told him the path; rust-analyzer had not been switched on).
  - You can instrument sync functions too.
  - ENTER and EXIT are the moments the span is entered and left; CLOSE is when the span finishes, with more
    information: his run `close time.busy=517µs time.idle=274µs`. Part of the idle time is debug mode switching
    tasks; it shows the overhead of async.
  - Add `tokio::time::sleep(Duration::from_secs(1))` ("seconds, not nanos: one nanosecond won't help"): busy stays
    short, idle grows by the sleep. Busy = this function doing work, idle = waiting on something else.
  - Instrument as many functions as you like; the parent span shows its own total and how long it sat idle while
    children ran. Idle time high? Instrument the children it calls. Timing without separate benchmarks or a profiler.
  - Real run (`trace_spans.out`): `hello_world: close time.busy=91.7µs time.idle=28.2µs`;
    `sleepy_hello: close time.busy=90.4µs time.idle=1.00s`; with `fields(number = %n)`:
    `doubler: enter n=4 number=4`. (note: an async span is entered and left once per poll: hello_world shows
    enter/exit twice, sleepy_hello three times, once before the nap and twice after it.)
- Swap the subscriber for an OpenTelemetry subscriber plus a URL: Tokio sends all these events into the enterprise
  telemetry system, together with the non-Rust apps. Good for large distributed systems; for one app a log file
  with these numbers is often enough.
- Third option while debugging: tokio-console (still in development). A real-time htop-like view of the async app.
  Needs `rustflags = ["--cfg", "tokio_unstable"]` in the cargo config (he does not demo it: it is global for the
  workspace and everything recompiles), the `console-subscriber` crate in place of the normal subscriber, and
  `cargo install tokio-console`. The program then listens on port 6669; run tokio-console and it connects.
  - His screenshot: production code doing traffic shaping for an internet service provider. Every async task listed
    with span timings: busy, scheduled, idle, poll count, target; arrow keys switch to resources (timers, sync,
    oneshot channels: "send one message and never another").
  - One task: lost its waker; total 3 min 48 s alive over weeks, busy 34 µs, scheduled 19 µs, mostly idle. Poll time
    percentiles: P50 94 µs, but P99 839 µs. The cause of the slow writes to InfluxDB was a bad network cable.
    800 µs was "bordering on unacceptable" for them (real-time logging); for many enterprise apps it would be fine.
    Scheduler percentiles: about every 19 µs, never late.
  - (note: `console-subscriber` is not in this PC's offline cargo cache; no run of it here.)
- Summary: fmt, console and OpenTelemetry subscribers, database and structured loggers give you everything for
  telemetry. Info for normal activity, warnings for "not sure this is bad", errors; level from an environment
  variable with env-filter; spans to time parts of the program. Still write a real benchmark when improving an
  algorithm. Tokio console or OpenTelemetry graphs show outliers, bad for cadence-based data collection, harmless if
  inside your time budget. "One of the better implemented parts of the Tokio stack."

## 2.3.15 3.14 Working with Databases (34:12)
- Talking to databases is hard to avoid in any server. Mostly SQL, sometimes NoSQL (he has been using InfluxDB a
  lot). Rust supports most of the ones he needed. This lesson: sqlx, "very much the gold standard" for talking to
  databases directly. Database-specific crates exist too, but sqlx is the full package with a nice workflow.
- Setup: tokio, anyhow, async main returning `anyhow::Result` (easy bail-out), and the `futures` crate (for one
  example later).
- sqlx is picky about features: a runtime (it works with other runtimes; with Tokio it gets a few enhancements), a TLS
  stack (he uses the operating system's native TLS for the encrypted connection: `runtime-tokio-native-tls`), and a
  database: `sqlite`, so nobody installs a heavy database server for the class. More than one database is allowed,
  but fewer features = smaller binary. He pastes a fixed version because `cargo add` printed a strange message about
  feature syntax ("to be fixed in 0.7").
  (note: today the line is `sqlx = { version = "0.8", features = ["runtime-tokio", "sqlite"] }`; TLS is a separate
  feature and SQLite needs none.)
- `dotenv`: systems are usually configured by environment variables (a test service and a production service point
  at different databases). dotenv reads a `.env` file and treats its lines as environment variables.
  (note: the `dotenv` crate is unmaintained; the runs here use its fork `dotenvy`, same call `dotenvy::dotenv()`.)
- `cargo install sqlx-cli`: a command-line tool (built with Clap, like the first class's CLI) that automates
  database creation and migrations.
- `.env` in the top folder ("dot env"; dot-files are hidden on Unix, not on Windows):
  `DATABASE_URL="sqlite:hello_db.db"`. For a real server you find out your connection string. `sqlx database create`
  makes the database: `hello_db.db` appears. Real run (`db_setup.out`): the command prints nothing, the file is there.
- Migrations, the common pattern in big applications: an initial step creates the database; "no database ever
  survives first contact with reality", so more migrations follow. sqlx keeps a migrations table and only runs the
  new ones, building the database up to what the program expects. Changing schemas without losing data is for an SQL
  class.
- `sqlx migrate add initial`: creates `migrations/` with a time-stamped `..._initial.sql` holding the comment
  "Add migration script here". Writing the SQL is up to you; he pastes from the curriculum: `CREATE TABLE IF NOT
  EXISTS messages (id INTEGER PRIMARY KEY NOT NULL, message TEXT NOT NULL)` (he prefers synthetic keys that mean
  nothing, so joins are decoupled from meaning), then inserts 1 Hello World!, 2 Hello Galaxy!, 3 Hello Universe!.
  Real run (`db_setup.out`): `Creating migrations\20261208222209_initial.sql` (the stamp is UTC time).
- `sqlx migrate run` brings the database up to the current level. His: "applied ... took 7 ms", and the SQLite
  shared-memory and write-ahead-log files appeared, "a good clue that SQLite is working". Real run
  (`db_migrate_run.out`): `Applied 20261208222209/migrate initial (454.8µs)`. (note: here no `-shm` / `-wal` files
  appear, not after the migration and not after the programs ran (`db_files.out`); the database works anyway: those
  files belong to WAL journal mode, which today's sqlx-cli does not leave behind.)
- SQLite with no database URL runs purely in memory: the database lives exactly as long as the program.
- Reading from Rust:
  - `dotenv::dotenv()?` reads the file into the environment; with no `.env` file the existing environment variables
    are used the same way. `std::env::var("DATABASE_URL")?` reads the URL back out, so a value set by the service
    start-up wins over the development file. DATABASE_URL is only a convention, but everybody uses it.
  - `sqlx::SqlitePool::connect(&db_url).await?` (full path for clarity): sqlx pools connections by default. The pool
    is like an Arc, like cloneable channels: clone it and hand it to everything that talks to the database.
  - The hard way first: `sqlx::query("SELECT id, message FROM messages")` (he names the columns instead of `*`, so
    he knows their order). A query does nothing yet. `.map(|row: sqlx::sqlite::SqliteRow| { let id: i64 =
    row.get(0); let message: String = row.get(1); (id, message) })`: the row type is written for clarity; leave it
    out and Rust infers it from the pool (a Postgres pool gives a Postgres row). Strong types so the type system is
    not confused: a SQLite integer is i64. `.fetch_all(&pool).await?` goes out to the database and fills a Vec;
    `fetch_all` wants an executor, which can be the pool. Needs `use sqlx::Row` for `get`.
  - The first build compiles SQLite itself, "a giant C program" wrapped in Rust; later builds are quick.
    Real run (`db_by_hand.out`): `1: Hello World!` / `2: Hello Galaxy!` / `3: Hello Universe!`.
- `FromRow`: `#[derive(Debug, FromRow)] struct Message { id: i64, message: String }`. Field names must match the
  names the SELECT returns (in joins, rename with `AS`). `sqlx::query_as::<_, Message>("SELECT id, message FROM
  messages").fetch_all(&pool).await?`: the first type parameter is almost always `_`; no map, sqlx maps for you.
  Easier and very fast. Real run (`db_from_row.out`): `[Message { id: 1, message: "Hello World!" }, ...]`.
- Aside: sqlx is not an ORM. For one: Diesel (very powerful, the Hibernate-like Java experience: define types, data
  comes in as strong types, push changes back; originally not async, now `diesel-async`) or SeaORM.
- Streams instead of fetch_all: fetch_all grabs everything, which costs two pauses: the database's own work (can't
  avoid it: write good queries and indexes) and turning every row into a Message inside a Vec, paying memory twice.
  Often you want one at a time, yielding often. `.fetch(&pool)` instead of `.fetch_all`: the type is a pinned boxed
  dyn stream ("when you work with streams, pinning happens"); sqlx does the hard work. `while let Some(message) =
  message_stream.try_next().await?` (`try_next` comes from the futures crate: like `next` but tells you what failed;
  recommended at least while building). `fetch_one` when you expect exactly one result. Single user: same output.
  Real run (`db_stream.out`): three `Message { ... }` lines.
- Automate migrations: `sqlx::migrate!("./migrations").run(&pool).await?` after the pool exists (it needs the pool).
  Already-run migrations are skipped. Add `sqlx migrate add more_messages`, insert more rows; run the program and the
  new rows appear. Ship the binary with the migrations and the database updates itself; or use it just to update a
  development server's schema. "A process for working with your database", not only SQL.
  Real run (`db_migrate_add.out`): `Creating migrations\20261208222211_more_messages.sql`; then the program shows 6
  messages (`db_main.out`); `sqlx migrate info` (`db_migrate_info.out`): `.../installed initial`,
  `.../installed more messages`. A second run migrates nothing and prints the same 6.
  (note: `migrate!` reads the folder at compile time; a `build.rs` with `cargo:rerun-if-changed=migrations` makes
  cargo rebuild when a migration is added, as the sqlx docs advise.)
- Writing: `sqlx::query` also runs INSERT, DELETE, UPDATE and stored procedures: a generic "send to the database",
  answered only by worked / didn't. `async fn update_message(id: i64, message: &str, pool: &Pool<Sqlite>) ->
  anyhow::Result<()>`:
  - Type alias for the pool if you dare to develop on one database and run on another. His experience: develop on
    the same kind of database as production ("if you're building for Postgres, test with Postgres"); SQL that runs on
    Postgres can fail badly on SQL Server or Oracle, and you only find out when it bites.
  - anyhow lets you map sqlx's error to whatever a big library wants. He likes keeping queries as constants.
  - `UPDATE messages SET message = ? WHERE id = ?`: `?` placeholders are bound to values, so no SQL injection (the
    xkcd kid "Bobby Drop Tables").
  - His habit: write `WHERE id = ?` first, then the middle. He once ran an UPDATE without WHERE and spent 20 minutes
    restoring a backup after replacing every article on a major news site with the word "quilting". "Don't be me."
  - `.bind(...)` fills anonymous placeholders in order. `.execute(pool).await?` (pool already a reference: no `&` on
    a reference).
  - His first run changed nothing: he bound the id first and the message second, but the first `?` is the message.
    Swapped, message 4 became "Updated Message". Real run of his first order (`db_bind_wrong.out`):
    `rows changed: 0`, no error at all: SQLite compared the id column with the text.
- Tracing again: at debug level sqlx adds a lot of logging and spans. He recommends instrumenting your own query
  functions instead (instrument lets you choose which parameters reach the log), or logging the query yourself in a
  generic system, so you decide what is logged; sqlx is trimming its messages after complaints about the volume.
  Real run (`db_traced.out`): default level shows nothing from sqlx; `RUST_LOG=debug` shows
  `DEBUG sqlx::query: summary="SELECT id, message FROM …" ... rows_returned=6 elapsed=492.3µs`.
- Wrap-up: not an SQL class. Diesel for an ORM feel; SeaORM is opinionated (numeric id on every table). sqlx covers
  almost every case; he runs it in production, many others do, paid support exists. It combines beautifully with
  Tokio and with Axum, next.

## 2.3.16 3.15 Axum (18:55)
- All the building blocks are there: database, tracing, instrumentation, async services. What's missing is a web
  service. The Tokio team builds Axum (A-X-U-M), fast becoming a preferred choice for web and REST: consistently in
  the top of the TechEmpower web benchmarks, "blazing fast". Built on tower and hyper, so it has dependency injection
  and is flexible. Small enough that he runs it as the controller of small traffic-shaping boxes at ISPs; big enough
  for large deployments with tens of thousands of requests. Straightforward: real web services in almost no time.
- `cargo add axum`. Default features: form decoding, the HTTP versions, JSON serialisation, Tokio underneath, and
  logging of what comes out of tower (with tracing + a subscriber it tells you what is going on). Optional: header
  tools, more HTTP versions, multipart forms, detailed tracing, WebSockets. "A very complete all-in-one stack",
  updated "furiously and fast".
- Like many web servers: make a router and keep adding routes with the builder: `Router::new().route("/",
  get(say_hello_text))`: GET on `/` returns what the function returns. Listen on 127.0.0.1 (localhost) port 3000:
  `axum::Server::bind(&addr).serve(app.into_make_service()).await.unwrap()` (into_make_service does the work behind
  it; unwrap because no anyhow here). It keeps running.
  (note: axum 0.8 has no `axum::Server`: real compiler error (`web_old_server.out`):
  `error[E0433]: cannot find `Server` in `axum``. Today: `let listener = tokio::net::TcpListener::bind(addr).await?;
  axum::serve(listener, app).await?;`.)
- `async fn say_hello_text() -> &'static str { "Hello, world!" }`. Many return types are possible. "16 lines of code
  for a top-performing web server." Tower, a generic service wrapper built layer on layer, brings dependencies and
  will help with dependency injection. Browser: localhost:3000 shows Hello, world! About as long as Node.js or Go:
  router, routes, start. Real run (`web_hello.out`): `GET /text  200  content-type: text/plain; charset=utf-8`
  `Hello, world!`.
- Handlers: `axum::response::Html`. Responses come pre-baked (or build your own, later); they encode the data in the
  requested format (JSON: anything Serialize). `async fn say_hello_html() -> Html<&'static str> {
  Html("<h1>Hello, world!</h1>") }`: the data must be wrapped in the response type. The browser is told the MIME type
  is HTML and renders the H1. Real run: `GET /html  200  content-type: text/html; charset=utf-8`.
- `include_str!("hello.html")`: bakes the file into the program at compile time (path relative to the source file).
  Slightly longer compiles as files grow. Real run: `GET /included` 670 bytes, the page "Greetings, oh lovely world".
- Most likely you serve files from disk (unless tight embedded, shipped as one file): `let path =
  std::path::Path::new("src/hello.html");` written in full because Axum has its own, completely different `Path`
  type (an extractor). The program runs from the project folder, so it reaches into `src/`. `let content =
  tokio::fs::read_to_string(path).await.unwrap();` (Tokio handles the IO: a good async citizen). Return type becomes
  `Html<String>`. Every request reads the file (with luck from the memory cache). Caching layers: a service later,
  or Redis. Templating engines: many (PHP Smarty style and others), no clear winner yet, several fit designers well.
- JSON: `cargo add serde -F derive`; `#[derive(Serialize)] struct HelloJson { message: String }`; `async fn
  say_hello_json() -> axum::Json<HelloJson> { axum::Json(HelloJson { message: "Hello, World!".to_string() }) }`
  (the course code's text; `.to_string()` because the field is a String). Route `/json` with `get(...)` (get, put, update, delete ... all exist; Axum stores the
  function pointer with "a bit of magic"). Debug mode won't break speed records; release does. Add parameters and you
  have most of a CRUD system. Real run: `GET /json  200  content-type: application/json` `{"message":"Hello,
  World!"}`.
- POST: the same, wrap in `post(...)` because that is the verb: `.route("/post", post(say_hello_post))`. A page with
  a paragraph and a `do_post()` that uses `fetch` to POST and writes the answer into the paragraph (you don't POST by
  hand). Real run: `POST /post  200` `Hello, POST!`; a path with no route: `GET /nothing-here  404` (0 bytes).
- Axum works very well with sqlx. The rest of the module: one decent-size app that pulls everything together: upload
  images, make thumbnails automatically, keep them in a database, a small display page.

## 2.3.17 3.16 Let's Build a Thumbnail Server (1:12:25)
- Modules 2 and 3 covered threads and most of async, sqlx, Axum, joining, channels. "The best way to internalize
  something is to build a functional web service": the capstone, built along the same notes the students have, less
  live typing, more pasting and explaining. Good for the day job or an interview.
- Design (photo-sharing mini services were popular before Google Photos took over):
  - `/`: thumbnails of every uploaded image, a form at the bottom to pick an image, tag it and upload.
  - `/images`: a JSON list of all images; the page's JavaScript uses it to render.
  - POST `/upload`: multipart form upload: stream it, save to disk, update the database.
  - `/image/<id>`: the image; `/thumb/<id>`: its thumbnail.
  - POST `/search`: a tag, a query, only the matching images.
- Dependencies, one new: tokio (full), serde (derive; JSON here, any format possible), axum with feature `multipart`,
  anyhow, dotenv, futures (stream helpers), tokio-util (one of its IO streams), image (a specialised image crate: one
  function loads, thumbnails, saves). sqlx with runtime-tokio-native-tls and sqlite.
  (note: here `image` is built with `default-features = false, features = ["jpeg"]`: its default features need crates
  not in this PC's offline cache. JPEG is all the server uses.)
- Skeleton: `#[tokio::main] async fn main() -> anyhow::Result<()>`.
- Database: `.env` with `DATABASE_URL="sqlite:images.db"` (any name). With an absolute path, extra macros can check
  your SQL at compile time; he skips that because everyone's paths differ. `sqlx database create`: images.db appears.
  `sqlx migrate add initial`, pasted SQL: `CREATE TABLE IF NOT EXISTS images (id INTEGER PRIMARY KEY NOT NULL, tags
  TEXT NOT NULL)`: a synthetic id; a search matches if the tag text is in tags.
  (note, real run `thumbs_nodb.out`: start the server before `sqlx database create` and it stops at once:
  `Error: error returned from database: (code: 14) unable to open database file`.)
- main, heavily commented "because this is the capstone": `dotenv::dotenv()?` (not async, can fail);
  `std::env::var("DATABASE_URL")?`; `sqlx::SqlitePool::connect(&db_url).await?` (builds the pool, connects, keeps
  connections ready; he first wrote the type without calling `connect`, "batting for zero");
  `sqlx::migrate!("./migrations").run(&pool).await?` (a reference, no clone). First compile is slow: image is a large
  crate. His run: the shared-memory and WAL files appeared, the table exists.
- New: Axum's dependency injection (Axum uses tower for it). Layers hold something shared (wrapped in an Arc or
  similar, "a great deal tomorrow") or something built to be shared, like a database pool, so each route can ask for
  it. `Router::new().route("/", get(test)).layer(Extension(pool))`. Bind localhost:3000 as before (`?` or unwrap: either
  way the program quits if it goes wrong).
  - `async fn test(Extension(pool): Extension<sqlx::SqlitePool>) -> String`: first the name inside the parentheses,
    then the type, always `Extension<what you share>`. "Almost magical": Axum fills it on every call. How the
    changing signatures work: "really complicated generics"; Tim McNamara (Tim Clicks) has a video on it, "wear a
    seatbelt". `sqlx::query("SELECT COUNT(id) FROM images").fetch_one(&pool).await.unwrap()`, then
    `result.get::<i64, _>(0)` (turbofish instead of a typed let), `format!("{count} images in the database")`. No
    error handling in routes yet (a Result can become an HTTP 500). He lets rust-analyzer write his use lines ("I'm
    not an encyclopedia"). Browser: 0 images; database and router work. Ctrl+C to quit: no shutdown built yet.
    Real run (`thumbs_count.out`): `0 images in the database`; after the uploads of this run: `4 images in the
    database`.
- index.html pasted from the curriculum: title "My Awesome Thumbnail Server", a div for thumbnails, a horizontal rule
  ("ugly, I know"), an upload form with `enctype="multipart/form-data"`, a text field for tags, a file field, a submit
  button. `index_page` loads `src/index.html` with tokio and returns `Html<String>`, the same as the Axum lesson; the
  `test` route is commented out (keep it for testing the database). He breaks the routes over lines against rustfmt,
  more are coming. No CSS: "focus on making it work".
- Upload, step 1: extractors are part of Axum: from the path (ids), from posted forms, here from a multipart form
  (`axum::extract::Multipart`, from the `multipart` feature; needed for the browser's default file upload). The
  multipart body is a stream of fields: `while let Some(field) = multipart.next_field().await.unwrap()`, print the
  name and the byte count, answer "Ok". Route `.route("/upload", post(uploader))`. He uploads his laptop maker's logo:
  tags 0 bytes, image about 158 K. Real run (`thumbs_echo.out`, the same echo uploader): `tags is 9 bytes`,
  `image is 57980 bytes`, answer `Ok`.
- Upload, step 2: keep `tags` and `image` as Options; go through every field (multipart sends each field as its own
  chunk so the image bytes are clearly separated). Match on the name: unknown -> `panic!`. While developing a panic
  shows you missed something; in production make it an error-level log line, not a program that "self-destructs as
  soon as somebody uploads something it doesn't recognise". Tags: `String::from_utf8(data.to_vec()).unwrap()`
  (browsers send valid UTF-8; `from_utf8_lossy` if you need to). Image: the bytes. `if let (Some(tags), Some(image)) =
  (tags, image)` destructures both at once; else `panic!("Missing field")`.
- `insert_image_into_database(pool: &Pool<Sqlite>, tags: &str) -> anyhow::Result<i64>` (verbose names: "literate
  code"). Images are not stored in the database ("usually faster to use the file system"), only metadata: id and tags.
  `INSERT INTO images (tags) VALUES (?) RETURNING id`, `.bind(tags)`, `.fetch_one(pool)`: SQLite makes the id and
  RETURNING hands it back; binding means no worry about apostrophes or SQL injection (on a public system you would
  still filter unacceptable tags). `Ok(row.get(0))`: the return type tells `get` it wants an i64.
- In the uploader: `insert_image_into_database(&pool, &tags).await.unwrap()`. A planted error: he put the
  `Extension` parameter after the `Multipart`: "Axum greatly prefers it if you put your extensions first". Then
  "consider borrowing the pool", and await before unwrap.
  Real build (`thumbs_extractor_order.out`): `error[E0277]: the trait bound `fn(Multipart, Extension<Pool<...>>) -> ...
  {uploader}: Handler<_, _>` is not satisfied`, with a note to try `#[axum::debug_handler]`. (note: the multipart
  form reads the whole request body, so it must be the last parameter.)
- `save_image(id: i64, bytes: &[u8]) -> anyhow::Result<()>`: `std::path::Path::new("images")` spelled out (Axum's
  Path is coming); if it does not exist or is not a directory, `tokio::fs::create_dir_all` (makes a whole tree). "Always
  check your preconditions." `base_path.join(format!("{id}.jpg"))`: join knows the OS separator (Windows backslash,
  Linux slash, old Macs colon). Named .jpg whatever it is: his upload was probably a PNG; the image crate trusts the
  header, not the extension. Exists already? `anyhow::bail!("File already exists")`: never lose data. Then
  `tokio::fs::write(image_path, bytes).await?`. Called with `&image`: a borrowed Vec is a slice of all of it (`[..]`
  ranges pick part).
- `get_image(Path(id): Path<i64>) -> impl IntoResponse`, "our longest function, full of boilerplate": Axum's `Path`
  extractor hands the id from the route straight to the function; `impl IntoResponse` is resolved at compile time.
  `HeaderMap` helps build headers. File name `images/{id}.jpg`; `Content-Type: image/jpeg`, `Content-Disposition`
  with the file name. `Response::builder()...body(StreamBody::new(ReaderStream::new(file)))`: tokio-util's
  ReaderStream turns any reader (a file) into a stream, Axum sends it chunk by chunk: a 90s modem gets 56 K at a time,
  fibre gets it at once, "self-pacing". Route `/image/:id`, "the first route with a dynamic component"; the extractor
  converts the text: `/image/herbert` is not a number, you get an error message.
  (note: axum 0.8 has no `StreamBody`: `axum::body::Body::from_stream(ReaderStream::new(file))`. Routes capture with
  `{id}`: real run (`thumbs_old_route.out`) of `"/image/:id"` panics at start-up: `Path segments must not start with
  `:`. For capture groups, use `{capture}`. If you meant to literally match a segment starting with a colon, call
  `without_v07_checks` on the router.` The course code builds a HeaderMap and never uses it; the port leaves it out.)
- Round trip: upload the logo tagged "logo": "Ok"; `images/1.jpg` exists; `/image/1` shows it. "The beginnings of your
  very own Google Photos." Real run (`thumbs_run.out`): `GET /image/1  200  content-type: image/jpeg  (57980 bytes)`,
  `content-disposition: filename=images/1.jpg`.
- Thumbnails: `fn make_thumbnail(id: i64) -> anyhow::Result<()>`, deliberately synchronous: image can do some async
  now, but it stands for legacy code without async, to use what was learned about mixing threads and async. Source
  `images/{id}.jpg`, target `images/{id}_thumb.jpg` (often another folder). `std::fs::read` the whole file (streams
  save little: you need most of an image before processing). `image::guess_format(&bytes)` reads the header;
  `load_from_memory_with_format`, else try `load_from_memory`. `image.thumbnail(100, 100)`: "in the real world you'd
  look at the aspect ratio; we just make it 100 by 100". `save` picks the format from the extension: the thumbnail
  really is a JPEG.
  (note, real run `thumbs_files.out`: `thumbnail()` keeps the aspect ratio already, it fits the picture inside
  100 x 100: 1600 x 1200 -> 100 x 75, 1200 x 1600 -> 75 x 100, 640 x 360 -> 100 x 56.)
- `fill_missing_thumbnails(pool: &Pool<Sqlite>) -> anyhow::Result<()>`: back in async; not called from Axum, so a plain
  reference to the pool. A stream of `SELECT id FROM images` (yields, does not slow other work), `while let Some(row) =
  rows.try_next().await?`, `row.get::<i64, _>(0)` (no struct for one field). Thumbnail file missing?
  `spawn_blocking(move || make_thumbnail(id)).await??`: two `?`: one for "could not start the blocking task", one for
  make_thumbnail's own error. Called in main before Axum starts: "never a bad idea to have a safety net". His run: the
  logo got its thumbnail at start-up. Real run (`thumbs_refill.out`): delete `2_thumb.jpg`, restart, it is back before
  the server listens.
- In the uploader after save_image: `spawn_blocking(move || { make_thumbnail(new_image_id).unwrap(); });`, not
  awaited, "not an error": the task runs in the background and the handler answers at once. Many of these? A couple
  of dedicated threads fed by a channel would be more efficient. His second upload: an icon from another project.
  (note, real run `thumbs_race.out`: ask for `/thumb/4` right after the upload and the thumbnail is not written yet:
  the handler panics `NotFound` and the browser gets no answer; 1.5 s later it is 200, 2810 bytes.)
- `/images`: `#[derive(Deserialize, Serialize, FromRow, Debug)] struct ImageRecord { id: i64, tags: String }`.
  `list_images(Extension(pool)) -> Json<Vec<ImageRecord>>`: `query_as::<_, ImageRecord>("SELECT id, tags FROM images
  ORDER BY id").fetch_all(&pool).await.unwrap().into()`. Injection, query, JSON: "let Axum figure out the rest".
  Real run: `[{"id":1,"tags":"red truck"},{"id":2,"tags":"yellow bus"},{"id":3,"tags":"blue car"}]`.
- `/thumb/:id`: "ordinarily I'd tell you not to repeat yourself": copy of get_image with the thumbnail file name
  (could be made generic).
- The page: a script `getImages()` fetches `/images` and builds a div per image with its tags, a link to the image and
  the thumbnail as the picture. His run: broken thumbnails; the image links worked. The error page said "cannot find
  the file specified", from `Result::unwrap` around line 146: the thumbnail function opened the wrong file name;
  fixed to `{id}_thumb.jpg`. Real run of the same kind of panic (`thumbs_missing.out`, `/image/99`): `panicked at
  thumbs\src\main.rs:121:55 ... NotFound`; the browser gets no answer, and the next request is served normally: a
  panic kills only that request's task.
- After upload: `redirect.html`, "Image Uploaded!" and back to `/` after one second, which reloads the thumbnails.
  The uploader now returns `Html<String>` read from `src/redirect.html` (await before unwrap). Generic helper
  possible.
- Search: a second form on index.html, POST to `/search` with a `tags` text field. `#[derive(Deserialize)] struct
  Search { tags: String }`; `search_images(Extension(pool), Form(form): Form<Search>) -> Html<String>`: Axum's form
  deserialisation (not multipart, a plain form); a form that does not match is rejected with an error for you.
  `format!("%{}%", form.tags)`: % on both sides is the SQL wildcard, "tags containing this text". `SELECT id, tags
  FROM images WHERE tags LIKE ? ORDER BY id`, bind, fetch_all; build one link + thumbnail per record with
  `push_str(&format!(...))`; read `search.html` and replace `{results}`: "our own mini templating engine". The front
  page is client-side rendered, search results server-side: both kinds seen. Route `.route("/search",
  post(search_images))`, import `axum::Form`. His search for "logo" found the logo. Real run (`thumbs_run.out`): POST
  `tags=truck` returns the page with `<a href="/image/1"><img src='/thumb/1' /></a>`.
- What was achieved, in 233 lines: database with migrations run at start; a thumbnail per upload in real time;
  catch-up for older images in the background; multipart uploads; synchronous work on a system thread so the async
  flow stays fast; posted forms; server-side rendering; queries to JSON; search. "Rust is really productive when you
  get going." Homework: shorten it with generic versions. In release mode it serves hundreds of people; HTML skills
  make it prettier. End of module 3: "everything you need to start building useful web services and command-line
  applications". Module 4: theory, the Rust memory model, "making sure you don't tie yourself in knots".
- (note, real run `thumbs_heavy.out`, not in the video: a 6.8 MB photo upload fails: the server panics at
  `field.bytes().await.unwrap()` with `MultipartError { source: failed to read stream }` and the browser sees the
  connection reset. Axum limits a request body to 2 MB by default. `thumbs_echo.out`: the echo uploader with
  `.layer(DefaultBodyLimit::max(10 * 1024 * 1024))` takes the same photo: `image is 6827536 bytes`.)

## 2.3.18 Module 3 Review PDF and 2.3.19 Module 3 Quiz (side page)
Read 2026-12-09 from the Ardan player (PDF.js text, 17 pages: one page per lesson 3.0-3.16, each with a summary, key
takeaways and key concepts). Own-words summary. The quiz page shows "Question 1 of 5", not taken yet: only question 1
was read, nothing was answered or submitted (the quiz is the student's).
- 3.0 Overview: system threads are run by the OS and preempted; async tasks need an executor, which can be small;
  libraries such as async-std give async versions of the standard library.
- 3.1 Hello async/await: async fns pause and resume; await waits for a future; futures can be collected in a Vec and
  run with join_all. A runtime lets you enter an async context and hands it the main thread.
- 3.2 Tokio: new_current_thread (one thread) or new_multi_thread, many knobs (stack size, thread names);
  `#[tokio::main]` is the easy start.
- 3.3 Awaiting, yielding, spawning: join! runs several futures and returns a tuple; spawn starts a background task;
  yield_now lets others run (cooperative).
- 3.4 Blocking tasks: long synchronous work goes to spawn_blocking so the runtime is not blocked.
- 3.5 Unit testing: `#[tokio::test]` builds a runtime for each test; tests fast, focused, deterministic.
- 3.6 Errors: Result, ?, anyhow (bail!), thiserror for your own error enums.
- 3.7 File I/O: tokio::fs::File, tokio::io::BufReader, line by line, mirroring std.
- 3.8 Network I/O: reqwest (HTTP + JSON); Tokio TCP client and server with async readers and writers.
- 3.9 Channels: mpsc (many senders, one receiver) and broadcast (every receiver hears; clone/subscribe for more).
- 3.10 Shared state: atomics are the same as in sync code; mutexes protect shared data.
- 3.11 select!: first future to finish wins, the rest are cancelled; timeouts, first answer of many (DNS).
- 3.12 Pinning: a value that must not move in memory; Box::pin; the async_recursion crate; avoid manual pinning, use
  the macros. (note: Book 8 found today's compiler suggests Box::pin itself and works without async_recursion.)
- 3.13 Tracing: structured logging with levels, spans that time functions and show idle time.
- 3.14 Databases: sqlx: queries, mapping to structs, streaming; migrations applied in order "and can be rolled back
  if necessary" (note: the video only adds and runs migrations; rollback needs reversible migrations, `sqlx migrate add
  -r`, not shown).
- 3.15 Axum: routes for GET and POST, HTML and JSON responses, forms.
- 3.16 Thumbnail server: everything together: database, file upload and serving, a small web UI, dependency
  injection through tower (Extension), image processing into thumbnails.
- Quiz question 1: "Which of the following is NOT a characteristic of system threads?" Choices: managed by the OS;
  preemptively multitasked; cooperatively multitasked; can be used to schedule work. Discussion: Book 7 chapter 1,
  threads are preempted by the OS, async tasks are the cooperative ones.
