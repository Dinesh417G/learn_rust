# Book 27 notes: Rust as a Service, lessons 7.0-10.0 (items 6.7.1-6.7.4, 6.8.1-6.8.3, 6.9.1-6.9.6, 6.10.1)

Teacher: Herbert Wolverson. Captures `ardan/capture/6.7.2` ... `6.10.1` (1.75x, audio, transcribed). Text page 6.7.1
read. Course code `ardan/ArdanRustService/code/wss/*` (axum 0.7.4 + ws, tokio-tungstenite 0.21, futures-util 0.3.30)
and `no_workspace/deploy_bookstore` (axum 0.7.4, config 0.13.4, sqlx 0.7.3, reqwest 0.12.4, tower 0.4, tower-http 0.5,
Rust 1.75 in its Dockerfile). Manual pages `manual/src/ws_*.md`, `svc_deploy_*.md`, `design_*.md`, `wrap.md`.
Real runs: `code/ws_run.py`, outputs `code/*.out`. Today: axum 0.8.9 (feature ws, which pulls tokio-tungstenite
0.29), tokio-tungstenite 0.29.0, futures-util 0.3.34, and for the bookstore moved to today (`code/bookstore_today`):
config 0.15.26, sqlx 0.8.6, reqwest 0.13, tower 0.5.3, tower-http 0.6.10 (all already in the cargo cache). The
course's own bookstore (`code/bookstore`, unchanged) was built in Docker exactly as in the video: images
rust:1.75.0-alpine, tonistiigi/xx:1.3.0, alpine:3.18 pulled, and cargo inside the build downloaded the locked crates
(at the student's word, 2026-12-10 "Run bye rituals and continue to book 27", the word for the Docker base image
download). No Ardan gate: modules 5-6 show 4/5 and 11/12 (their text pages unmarked) and the 7.x videos still play.
No ticks.

## 6.7.1 7.0 Web Sockets (text)
- Sometimes you want a connection more like a plain TCP connection: as seen in Rust Foundations it can save a lot of
  speed and bandwidth, but you write a whole protocol from scratch.
- gRPC is a middle ground: the connection is reused, the protocol mostly done for you, fairly painless.
- Sometimes you need to stream a lot of data to a client and want more control over the protocol: WebSockets,
  especially for large volumes of data shown in a browser.
- Axum has WebSocket support built in, but it is quite unlike regular REST requests.

## 6.7.2 7.1 Minimal Echo Server (8:52)
- So far REST as the high-level API protocol; gRPC is more mid-level, starts much like a TCP connection you manage;
  Rust Foundations did a naked TCP protocol. WebSockets sit in between.
- Like a TCP socket: you connect and send data back and forth. Unlike TCP: directly available to JavaScript in the
  browser, and message-oriented. No protocol of your own saying how many bytes come, read the size, read the
  message: WebSockets do that for you. A message you send arrives whole, or not at all.
- Streaming a lot of data to the browser: WebSockets are often much more efficient. Service to service: gRPC is
  often easier. WebSockets give control (build your own protocol) without going all the way down to TcpListener,
  accepting, and sending socket bytes yourself.
- Recommends watching Foundations' TCP server / client section first; very similar.
- Cargo.toml: axum with the feature flag `ws`. Without it there is no WebSocket support at all. It uses a library
  called tungstenite underneath; axum hides it.
- main: tokio main, a Router with `/ws` -> `ws_handler` and `/` -> `site`, bind 127.0.0.1:3001.
- `site` returns HTML: `include_str!("echo.html")` built into the binary.
- `ws_handler`: "very different from what you've had to do with REST so far". A WebSocket starts as a regular HTTP
  request whose headers ask to upgrade the connection to a socket; the server accepts the upgrade and now there is a
  socket for two-way talk. New extractor `WebSocketUpgrade` (from `axum::extract`); to perform the upgrade:
  `ws.on_upgrade(...)` with a function that will handle the socket.
- Upgrading spawns a new task, like channels and TCP servers: that task is dedicated to that client; one async task
  per connected client, mostly waiting (for the client to send something or to say it disconnected). 100 users =
  100 tasks; Tokio scales to thousands and thousands.
- `handle_socket(mut socket: WebSocket)`: acts like a channel or a stream (it is a stream).
  `while let Some(Ok(msg)) = socket.recv().await`: Some = connected, Ok = no error; print "Got message", send the
  message back.
- echo.html: a text box and a Send button; `new WebSocket("ws://localhost:3001/ws")`, handlers onopen, onmessage,
  onclose, onerror print to the console; Send sends the box's text up as a WebSocket message.
- Run in Firefox with the console: "hello world" comes straight back. Refresh: it opens again. The server printed
  "Got message: hello world", then "Got message:" with nothing, then an error: the loop never handled errors, the
  socket code just unwrapped; it got a message that was not an error, tried to send it back and the socket was
  already closed. Does not really matter: Tokio cleans that task up, nothing leaked, just a pointless error message;
  you'd handle it more gracefully.
- Summary: upgrade the socket, write a handler; TCP-like behaviour, message-oriented instead of byte-oriented, on
  both client and server.
- (note, today: the course code builds unchanged on axum 0.8.9 with `features = ["ws"]` (`code/ws/ws_echo`).
  Leave the feature out (`cargo add axum`) and it stops at E0432: `could not find ws in extract`, `no
  WebSocketUpgrade in extract` (`ws_nofeature.out`).)
- (note, today: clippy flags `ws.on_upgrade(move |sock| handle_socket(sock))` as a redundant closure: pass
  `handle_socket` itself (`ws_clippy.out`).)
- (note, today: the dance seen with curl (`ws_echo_run.out`): a plain GET of /ws gets `400 Bad Request`, body
  `Connection header did not include 'upgrade'`; with the four headers (Connection: Upgrade, Upgrade: websocket,
  Sec-WebSocket-Version: 13, Sec-WebSocket-Key) the server answers `101 Switching Protocols` and
  `sec-websocket-accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=` (the key hashed with the protocol's fixed string).)
- (note, today: the video's error at the reload, reproduced without a browser: the `polite` client sends Hello,
  gets it back, then closes properly. The server prints `Got message: Hello`, then `Got message:` (empty: the Close
  message has no text), tries to echo the Close back and panics: `called Result::unwrap() on an Err value: Error {
  inner: Protocol(SendAfterClosing) }`. The client never gets its goodbye answered: `Connection reset without
  closing handshake`. The server itself keeps running.)

## 6.7.3 7.2 A native WS client (3:11)
- You may want a client that is not a browser, e.g. WebSocket-to-WebSocket between services. Leave the echo server
  running; the client uses tungstenite, the library axum uses, on the client side.
- Dependencies: tokio, tokio-tungstenite, futures-util ("one stream function in there that is extremely handy",
  covered in Foundations; you'll often include it in async programs).
- `main` returns `Result<(), Box<dyn std::error::Error>>`, like anyhow: anything fails, print the error, end.
- `tokio_tungstenite::connect_async("ws://localhost:3001/ws")`: with HTTPS it is `wss://` instead of `ws://`. `?`.
  Returns a tuple: the stream and a response; the response is not needed (no extra information in the upgrade).
- `Message` is a type in tungstenite (message-oriented): `Message::Text("Hello".to_string())`,
  `ws_stream.send(message).await?`, then `while let Some(msg) = ws_stream.next().await` print "Received".
- Run: sends hello, receives hello, the server keeps running; the same server as for the browser.
- (manual: you have to Ctrl-C to exit, there is no bail-out.)
- (note, today: tokio-tungstenite 0.29: `Message::Text` holds `Utf8Bytes` now, so the course line stops at E0308
  `expected Utf8Bytes, found String` (`ws_course_client.out`). One `.into()` fixes it (`code/ws/ws_client`).)
- (note, today: the course client asks for `localhost`; on this Windows PC its first Received comes 2.14 s after
  start, the same client on 127.0.0.1 gets it after 0.12 s: localhost tries ::1 first, the server listens on
  127.0.0.1 only, and Windows takes about 2 s to refuse (the same wait as Book 26's tonic client). The client never
  ends by itself: the runner stopped it after 4 s.)

## 6.7.4 7.3 JSON (7:12)
- Plain text is often enough, but you may want structured data in and out of your code, serialize and deserialize,
  which pushes you to JSON (browsers speak it).
- Cargo.toml adds serde (feature derive) and serde_json: we do some of the deserializing ourselves; it is up to us
  what data we expect and where.
- Same router as before (/ws and /). Two types: `enum Request { NextPoint, Quit }` ("I love sending enumerations on
  protocols": this command, that command, room to add detail) and `struct Point { x: f32, y: f32 }`; derive
  Serialize, Deserialize.
- `site` serves json.html. `ws_handler` unchanged. `handle_socket`: a local `tick`; receive, `to_text`,
  `serde_json::from_str` into Request, match: NextPoint -> cos/sin of tick times tick/10 (a spiral), to_string,
  `socket.send(response.into())`, tick += 0.01, past 4000 back to 0. Quit -> break, which drops the socket: the
  client gets an on-close.
- Important for design: `handle_socket` runs separately for every client, so plain local variables are per-connection
  state for as long as the connection lives. E.g. authenticate once with a message, keep an "I am authenticated" /
  who-am-I variable; no interceptors or layers on every message.
- json.html: a 600 x 600 canvas; on open send `{ NextPoint: null }`; on each point: move to the centre (+300),
  colour cycling through red, draw one pixel, count; under 200,000 ask for the next, else show iterations, time and
  points/ms and send Quit.
- Run in release mode: every pixel is a network request, but unlike REST no reconnect, one continuous connection;
  the spiral spins out ("beautiful moire patterns"; one of his favourite graphics demos from 8-bit days). Thousands of
  requests without opening a new socket each time. gRPC could do it too, but WebSockets are directly in the browser:
  update graphs, zoom in on detail, stream lots of data.
- (note, today: the JSON server builds unchanged on axum 0.8.9 (`socket.send(response.into())` still works:
  String into Message).)
- (note, today: the page's job done by a Rust client (`points`): 200,000 questions, one connection
  (`ws_json_run.out`): debug server + client 12,213 ms = 16.38 points/ms; release 5,667 ms = 35.29 points/ms. The
  first points `{"x":0.0,"y":0.0}`, `{"x":0.0009999499,"y":0.000009999832}`; 3,600,000 bytes of questions and
  5,865,733 bytes of points went over the wire.)
- (note, today: the course's json.html itself, in Chrome on this PC (opened by the teacher's browser tool): `Iterations:
  200000 Time: 58351 Speed: 3.43 points/ms`; the canvas is a red-and-black disc of moire rings
  (`browser_json.out`, `browser_json.png`). The browser draws every point and posts every question from JavaScript:
  ten times slower than the Rust client on the same server.)
- (note, today: after Quit the client sees `ResetWithoutClosingHandshake`: the break drops the socket without the
  closing handshake, the "on close error" of the video.)
- (note, today: serde takes the bare string `"NextPoint"` as well as `{"NextPoint":null}`. Unquoted `NextPoint` is not
  JSON: the server task panics (`expected value, line 1, column 1`), the client's connection is reset, the server
  keeps serving others.)

## 6.8.1 8.0 Service Deployment (5:52)
- No two companies deploy the same way, even with Docker Swarm or Kubernetes ("I've yet to run into two Kubernetes
  setups that are exactly the same"), and that is fine: tailor it to your organisation, what you can manage and
  support. Hard to teach as one size fits all; and if you chose Rust for performance and low overhead, one size
  isn't even good.
- Levels (manual table): direct to OS, direct to VM, Docker, Docker Compose (Kubernetes left to the experts).
- Direct to the OS, no virtualization: without question the fastest (short of writing your own OS: possible, not
  recommended). His network-heavy services that look at every packet: bare metal handled 40 Gbit/s while examining
  every packet for telemetry; the same on a virtual system struggled to get much above 12. But you maintain or rent
  physical hardware: more expensive than VMs. How the VM system is tuned matters too: rent from someone who knows.
- Direct to a VM (DigitalOcean, Amazon and similar): not in control of the hardware, a contained virtual space,
  probably shared with other users unless you pay for exclusive access; guaranteed CPU time, RAM, quotas. Modern VM
  overhead is much smaller than it used to be (CPU-accelerated); won't limit a basic transaction system, will limit
  something really low level pounding the hardware.
- Docker directly on a physical machine: relatively low overhead; containers on Linux are faster than most VM setups.
  Docker inside a VM (what he sees a lot: Kubernetes or Swarm on rented VMs): two levels of indirection. A system call
  that touches hardware: the container checks you may, passes it to the VM, the VM passes it to the host and back. A
  minuscule time, but with hundreds of thousands or millions of calls the host makes a huge difference.
- Especially relevant for Rust: Rust often comes in for one performance problem. How much hardware do you spend on
  blazing performance, how much do you need, versus containers? Depends entirely on your needs. "As everything in IT,
  it's a trade-off. There's no right answer, no silver bullet."
- Small companies: quick answers, not heavily loaded: start a VM, scale up later; no giant Kubernetes cluster for two
  customers. Design decisions affect deployment, deployment decisions affect performance.

## 6.8.2 8.1 Build a Test Service & 8.2 Native Host Deployment (9:17)
- The bookstore system (in the curriculum and its GitHub) as a template: one service with smaller ones inside, broken
  into manageable chunks; `.env` mocks environment variables for testing; auth and bookstore services each with
  their own configuration (could be separate teams), their own databases (new types tell the pools apart), a secure
  section behind a token layer; `static_html` full of HTML and JavaScript as the client. Draws the class together;
  built so a team can grow it into a modular monolith rather than micro (or "pico") services.
- Layout: main, service_config, folder modules auth and bookstore; deliberately: each could be its own crate,
  exposing its functions without affecting other modules.
- main: `tracing_subscriber::fmt::init()`, load the service configuration, the bookstore and auth set themselves up
  and return routers, listen address and port from the settings, bind, a ServiceBuilder with a very permissive CORS
  layer ("to make it easy to write web forms") and `ServeDir` (tower-http static serving) on the folder named in the
  configuration; master router: CORS layer, nest auth at `/api/v1/auth`, nest the bookstore, an Extension with the
  service settings (any service can read the global settings), nest the static service.
- service_config: listen address, listen port, static content; load .env, a settings file if present, else
  variables prefixed APP_, deserialize.
- auth module: the same pattern: its own configuration, a database pool (as in Foundations and his Axum CRUD webinar),
  routes list/get/delete/add/update users behind a token requirement, and a second router without the token for
  login ("you should not have to already have a token to log in"). Bookstore the same. main kept as small as possible:
  teams don't tread on each other's feet, no "PR wars on GitHub".
- Listens on 3001 ("my port number of choice"). Migrations load sample books; an admin login "I use the wonderful
  admin admin".
- The most important non-default setting: `APP_STATIC_CONTENT`, the folder to serve. To deploy elsewhere:
  `cargo build --release`: every optimization for the live version, no debug information, "let it optimize, let it
  trim". Release builds take longer, fine, you release less often than you test. LTO (from Foundations) can help;
  depends how critical performance is.
- His release build: 1 min 10 s (Rust Analyzer scanning at the same time). The executable contains everything except
  static_html: statically linked, no libraries or dependencies needed. Copy it and the static content to the server,
  set a config file or .env saying where the static content is (he runs it with `APP_STATIC_CONTENT=` a relative
  path; on a server probably an absolute one). systemd takes a couple of minutes if you want a service.
- (manual: 1. build release, 2. copy deploy_bookstore to the target folder, 3. copy static_html there. No runtimes:
  everything is baked into the executable. Native is the highest-performing option; the same steps apply inside a VM.)
- (note, today: the course code moved onto today's crates compiles WITHOUT changes (one old warning: `field 0 is
  never read` on ValidUser), then stops at start-up three times, one panic each (`road_run.out`): `Path segments must
  not start with ':'. For capture groups, use {capture}` (auth/mod.rs:18); after `{id}`/`{token}`: `Nesting at the
  root is no longer supported. Use merge instead.` (auth/mod.rs:30, `.nest("/", secure_router)`); after `.merge`:
  `Nesting at the root is no longer supported. Use fallback_service instead.` (main.rs:35, `.nest_service("/",
  static_content)`, which panics after "Listening on" was already printed).)
- (note, today: the release exe is 7,523,328 bytes. The manual's three steps alone are not enough: in a folder with
  only the exe and static_html it stops with `Error: missing configuration field "listen_address"`: the .env stayed
  behind. With the five variables set it answers 0.30 s after start in about 11-15 MB of memory; the deploy folder
  then holds auth.db (24,576 bytes) and bookstore.db (20,480 bytes) (`native_run.out`).)
- (note, today: our first deploy folder sat inside the project (bookstore_today/target/deploy): dotenvy walked up and
  found the project's .env two floors up, the program listened on 0.0.0.0:3001 and Windows raised its firewall
  dialog; closed with Cancel, inbound stays blocked (`native_parent_env.out`). The runner now deploys into a folder
  with no .env above it.)
- (note, today: two real faults in the course's bookstore, same natively and in Docker: the admin user list hands out
  the password in plain text (`[{"id":1,"username":"admin","password":"admin"}]`); and the book desk's lock lets any
  token in: `require_remote_token` asks `http://localhost:<port>/api/auth/is_token_valid/<token>` but the auth desk is
  nested at `/api/v1/auth`, so the answer is always 404, and the code never looks at the answer anyway (`_body`).
  `POST /api/v1/books/add` with `Token: nonsense` -> 200 and the book is stored. Without a Token header: 401.)

## 6.8.3 8.3 Docker Deployment (7:54)
- Native deployment is straightforward; static building is handy: no dependencies to worry about. One exception: if
  you use axum's HTTPS support you must ship OpenSSL or build with rustls. Most deployments he has seen put a load
  balancer (nginx or similar) in front that handles the SSL certificates. Doing SSL yourself: the axum GitHub repo has
  detailed examples, from Let's Encrypt to self-signed; depends on your organisation.
- Docker has first-class Rust support: `docker init` asks for the language (Rust), the Rust builder (the default
  works unless you need a specific version), the port (it detected 3001 "somehow"); writes a Dockerfile and a
  compose.yaml.
- The Dockerfile is large because it is a two-stage build: stage one downloads a Rust environment and builds the
  program; only the result is copied into a relatively minimal image that runs it.
- Changes: after the `adduser` line (uid 10001) add `RUN mkdir -p /db` (with chown to appuser) as the place for the
  database, which compose makes persistent ("so we don't lose our database every time we restart Docker, that would
  be bad"); and `COPY static_html /bin/static_html` next to the copied server; expose the port, run the server.
- compose.yaml: add an `environment` section: listen on 0.0.0.0, "because if you listen on localhost, you're listening
  on localhost inside the container and nothing from the outside is going to get to it"; port 3002 to match the
  `ports` entry; APP_STATIC_CONTENT=/bin/static_html; AUTH_DB_FILENAME=/db/auth.db, BOOKSTORE_DB_FILENAME=
  /db/bookstore.db (in a real deployment maybe elsewhere, or something bigger than SQLite, "but SQLite is a fine
  database"); the volume `db` mounted at /db and listed under `volumes`.
- `docker compose up`: took a while, partly because on his M1 MacBook Air Linux has to be virtualized too (on Linux
  itself no VM, just a container). Containers built, migrations run, listening on 3002; works in the browser; Docker
  Desktop shows no errors.
- Resources: close to zero CPU, very little memory, idle. Clicking around shows on the graph. Load test with `oha`
  (transcript "Ali") on the root with a thousand connections on his MacBook: thousands and thousands of connections,
  very predictable latency; SQLite hitting the disk every time, no caching; CPU briefly up to 30% at a couple of
  thousand requests per second; negligible RAM. "That is why you would choose Rust for your enterprise service
  deployment": low utilization, efficient, fast, solid; Docker is simple and leads into other container setups.
- (note, today: on this Windows PC the course's Dockerfile first fails at its build step: `/bin/sh: set: line 0:
  illegal option -`. Git (core.autocrlf=true) checked the file out with CRLF line ends, and the `set -e\r` of the
  RUN heredoc reaches Alpine's shell with the `\r` on it (`docker_crlf.out`). With LF line ends it builds.)
- (note, today: the build as in the video, Rust 1.75.0 on Alpine with musl: pulls rust:1.75.0-alpine (layers of
  216.89 MB, 55.34 MB, 3.41 MB), tonistiigi/xx:1.3.0, alpine:3.18, installs clang, lld, musl-dev, git; cargo downloads
  the locked crates and compiles 192 crates; `Finished release [optimized] target(s) in 1m 45s`; 109 s in all. The
  image `bookstore-server:latest` is 34.9 MB; /bin/server inside is 17,165,016 bytes (not stripped); Windows'
  native exe 7,523,328 bytes (`docker_build.out`).)
- (note, today: compose up answers 0.5 s later; the same API tour as natively, same two faults; `docker stats`:
  0.00% CPU, 2.148 MiB memory; /db holds auth.db and bookstore.db owned by appuser; `docker compose down` then `up`
  again: a new container, the same volume, the added book is still there (`docker_run.out`).)

- (note, today: the video's load test, done with our own `loadtest` (1000 tasks, each on its own kept-alive
  connection, 5 s; `oha` is not installed). In Docker (Docker Desktop on Windows, through its port forwarding): the
  page `/` 17,448 requests/s, median 53 ms; `/api/v1/books` (SQLite every time) 10,674 requests/s, median 89 ms; no
  errors; memory 2.1 MiB before, 12.6 MiB after (`docker_run.out`). Natively on Windows: `/` 28,445 requests/s,
  `/api/v1/books` 29,734 requests/s with 50 errors; memory about 15 MB before, 26 MB after (`native_run.out`).
  Afterwards Windows had about 24,000 connections in TIME_WAIT: the next program could not open a port (WinError
  10048) until they drained, a few minutes later.)

## 6.9.1 9.0 Service Design (5:08)
- So far the nuts and bolts (REST, gRPC, WebSockets, code layout); little on design: Rust is still new and some of
  this is being figured out; and Ardan has excellent service design classes (Bill's, mostly Go) whose philosophy
  (layout, dividing work among people, scaling, gluing) applies to Rust too.
- Why Rust at all? Pedantic language, good tooling, speed and safety. A service that mostly reads a database, formats
  some text and sends it on: your service probably isn't the latency point; use any language (Go, C#, Python...). As
  you scale and hit bottlenecks (too many resources, can't keep up, bad latency), Rust fits: small fast services
  handling lots of transactions. Typically Rust enters for that one problem point. Safety helps too: massively
  concurrent jobs, data in good shape.
- Scale: a tiny company with a few hundred or thousand transactions a day: any language works, go with what you know.
  Growing: an architecture that supports growth, telemetry to see pain points, eventually scale out. Web scale: the
  company already tells you what to do.
- Coming up: laying out individual services (modules and crates, clarity, design for your team, flexibility, API
  stability "both the blessing and the curse"); architectures: monolith, modular monolith, microservices,
  nanoservices, balanced against needs, cost and how the company works (microservices sometimes needed for scale,
  sometimes political: teams work apart without lots of meetings); maintainability and observability. More
  philosophical, less code.
- (manual list: designing individual services: module and crate structure, writing for clarity, tailoring the design
  to your team, flexibility, API stability; service architecture: monolith, modular monolith, microservices,
  nanoservices, designing for your need and your cost structure; maintainability; observability.)

## 6.9.2 9.1 Understanding Your Company Architecture (9:54)
- Consulting lesson: program architecture and company architecture are intertwined, and should be: they support
  each other. Bad: a program architecture picked because "you heard it's fantastic" on a company not set up for it:
  years of churn and pain, trouble with growth or never getting to growth.
- Microservices are often a political, not a technical decision: many teams, ownership divided by team, less churn,
  teams operate independently, even without the scale that needs them. Swing to microservices, even nanoservices,
  and lately back to modular monoliths, which solve the same political problem (chunks per team; somebody still
  deploys the whole). Instrument it and you see which part is slow and break that out. A microservices inventor,
  asked when you need them: "oh, you'll know".
- Most companies don't have Amazon's problem of buying data centres for the Christmas surge. Early on: few customers;
  don't front-load infrastructure debt hoping revenue comes.
- Breaking things up to break up silos: true but political (e.g. the old single DBA group where a change took months);
  lots of small databases are possible in a monolith too.
- Be realistic: LibreQoS (open source, long-term statistics for ISPs) started on a $25 a month DigitalOcean droplet,
  now $31 a month with storage, about 10,000 customers' data, under $50 a month in all ("an extra pizza every
  month"). Conversely multi-million-dollar companies struggling to scale. Understand who you are, your objective, your
  actual problems.
- Examples (manual table): sole developer: keep it simple, scale not the priority, avoid spaghetti, modular monolith
  as discipline. Small startup: move fast, keep costs low, modular monolith; telemetry to show growth and spot pain
  (latencies slowly decaying). Rapidly expanding: hiring, crazy time; modular monolith still works but starts being
  divided (often politically); telemetry vital; eventually maintenance mode until the next product. Web scale (Google,
  Azure, Amazon): enormous, global; not taught here; services readily divided so many people work independently;
  the larger you get the less agile unless careful.
- (manual: "there are all manner of stories of 'we built a huge Kubernetes architecture...'"; rarer: "we launched,
  had a million customers in a week and failed because we couldn't scale".)

## 6.9.3 9.2 Designing Individual Services (14:11)
- The bookstore as the example: fully working but "not quite best practices" (not split into crates). A template
  that "has worked for me over and over again".
- Pick a structure up front to save hours of refactoring; Rust makes refactoring fairly easy anyway.
- Two services (auth, bookstore) plus static HTML: a common starting setup. Each service stands alone in its own
  module; main includes the module, calls its initialization, nests it into the API, fires up.
- A module is almost exactly a separate crate: `cargo new --lib`, move the module's contents there; it can live in a
  git repo (cargo downloads from git) or a file server. Divides responsibility; with careful `pub` gives firm API
  boundaries without separate programs and the overhead of extra containers.
- Inside each service: `migrations` (sqlx; history of the database, a snapshot for a new database; apply
  automatically or as a deployment task; programmatic: be very careful not to blow away important data: "everybody's
  broken production at least once"); `configuration` (the config pattern: files, environment, both; service-specific);
  `db`; `web_service`; `mod.rs` (lib.rs as a crate): links the folders and exposes `setup_service` returning a Router
  (maybe a configuration call). Document it well: it is the externally accessible API. What is pub there others may
  use; breaking changes need discipline: deprecation, knowing who uses it, telling them.
- setup_service is async (configuration may come from elsewhere; database connections are async): load
  configuration; database pools (URL from configuration, never hard-coded passwords); one router needing a token and
  one not, linked together, return one Router (or one gRPC service). Result type: anyhow (easy combining, a lovely
  `bail!`) or thiserror for specific errors.
- What isn't there: no axum initialization, no network listening: that belongs at the top level, the gateway (maybe
  two copies of axum on different ports: the business of whoever deploys, not of the service).
- Per-service configuration: a strongly typed struct named for the service (AuthConfiguration) to avoid confusion;
  an associated constructor `load`; Result; load .env; the config crate (but a separated crate may choose another
  source). Strong types force the items you want, allow defaults, and document what exists ("no diving into a hash
  map: what did I name that?").
- Per-service database: common in containerized setups; equally common: one big database server with many
  databases. SQLite "scales surprisingly well". A new-typed pool (`AuthDb`): layers inject by type, so several pools
  are told apart by name: "please inject the auth DB"; no head-scratching bug of a perfect query run on the wrong
  database. Obtain the pool, perform migrations, API functions (login, add a token, CRUD).
- Functions reached over the web may also be called directly in a monolith: separate implementation from the public
  interface.
- Layers for other systems: `require_token` (header, check the token in the database; a great place for caching
  under load), public and exported so the bookstore uses it. Making a web call to localhost inside the same program
  wastes performance: "It still takes a few microseconds to make that connection". Offer the same functions for
  direct calls when that coupling is needed; often worth avoiding the coupling.
- (manual, auth_layers: shared with `pub mod`, a future scaling hazard: to move it out you'd make an
  `auth_client_layers` crate whose layer calls the auth API over the network (REST, gRPC).)
- (note, today: the book desk's own call is exactly that web call to localhost: on this PC, one add with a token takes
  about 310 ms against 3.7 ms for the auth desk checking its own database (`native_run.out`): reqwest asks
  `localhost`, tries ::1 first, nobody listens there, and falls back to 127.0.0.1 after its 300 ms wait. Every
  book-desk check costs that, and the answer is not even read.)

- (note, today: in Docker the same phone call costs 7.5 ms against 2.6 ms (`docker_run.out`): inside the Linux
  container a refused ::1 is refused at once, so localhost falls back quickly.)

## 6.9.4 9.3 Combining Services into a Modular Monolith (3:42)
- The top level: auth and bookstore are modules (or crates via Cargo.toml), independent except for the shared
  auth_layers ("it makes sense for the authentication to be controlled by the people who write the authentication
  module").
- A top-level service config: listen address, port, static content folder; strongly typed, loaded the same way.
- main: tracing subscriber (to the screen here; maybe structured logging, OpenTelemetry, a database); load the global
  config; set up each hosted service in turn (if they have no dependencies and you want fast start-up, run them
  concurrently with join; these were fast enough); listen address from the config; the static content service (CORS,
  ServeDir; "maybe I should have set up compression"); the router; launch axum. gRPC: a top-level function gets each
  module's service and serves them; several servers launched in one place.
- Result: services separated, coupling clearly labelled; responsibility areas easy to divide politically and easy to
  find; UI separate from the backend; the backend divided by responsibility ("even if you're a full-stack developer");
  an API approach: no module depends on another's innards ("the inevitable utility folder" aside); nobody relying on
  a bug of yours by calling directly into your code.
- (manual: keep the single call site simple; gRPC spawned there too; easy to split modules into crates or repos.)

## 6.9.5 9.4 Service Exposure (3:42)
- Two levels. In-code exposure: only expose what you're OK with being called from outside; implementation details
  must not become the API. External exposure: if services mostly call each other, make sure the publicly reachable
  ones are only those you want called: people find undocumented APIs ("the toothpaste has escaped the tube. It's
  never going back in"); otherwise ossification: in 20 versions the old Win32 CreateWindow, CreateWindowEx,
  CreateWindowEx2. Limit the entry points, version them, document them.
- `pub` only for what should be public; `pub(crate)`: public inside your crate, not outside it (a great way to stop
  implementation leaking from a library); private is the default (current module only). Things often need to be
  public so parts of your library reach each other; you may only expose at the top lib level, but one lazy
  `pub use my_module::*` and everything public for internal use is public for everyone. Use pub(crate) anyway as an
  extra level of protection.
- Put `#![warn(missing_docs)]` at the top of your lib.rs and keep it: a warning for every public function and type
  without documentation: document the ones that should be public, and the warning tells you "I accidentally
  published this".
- (manual: in the bookstore nothing is private to the outside world; services that aren't public: keep them off
  public APIs, on the local network, or behind a token that can't be generated from outside.)
- (note, today: on the bookstore as it is (a program, main.rs) the lint gives one warning only, `missing documentation
  for the crate`: nothing in a binary is public to anyone. Made a library (src/lib.rs with a doc line and
  `pub mod auth;`): six warnings, the module auth, the module auth_layers, setup_service, the struct ValidUser,
  require_token, require_remote_token. With `pub(crate) mod auth_layers;` two remain, and three new ones appear:
  `struct ListenPort is never constructed`, `function require_remote_token is never used`, `field 0 is never read`:
  inside the auth library nobody uses them; they exist only for the bookstore (`design_docs.out`).)

## 6.9.6 9.5 Scaling Out (7:32)
- Rust services are fast and small: in most cases you have time. What bites when you scale out: state, latency,
  accidental coupling, and the question raging daily on Reddit: do I need microservices?
- State: auth as is wouldn't scale: all data in one private SQLite database. Easy fix: a real database or cluster,
  shared by all instances as the source of truth. A cache? Redis maybe; or just a little hash map of currently valid
  tokens with expiry times and a thread that expires them: massively faster than a network call to Redis, and tokens
  are small. But will the load balancer send a user to the same authenticator each time? If not, a local cache
  misses and you make more auth calls than expected. State is the biggest thing that influences scalability (PHP and
  ASP.NET session variables); hence stateless setups, a bit of state passed with each request: less a conversation,
  more back and forth, much easier to scale. Sometimes state can't be avoided.
- Latency: in a regular REST service most latency is waiting: the database, readers, the client still sending, an AWS
  bucket. Async handles waiting well but it adds up. Service A too busy, run three; service B now calls them over the
  network instead of a local call: first find which A (a load balancer or DNS request), get the data, assemble, send.
  For async not a big deal; for the user a few more microseconds or milliseconds, adding up.
- His convention story: one service call triggered a total of 34 other calls through the architecture, all of which
  had to resolve before assembling the answer. Rust reduces processing latency, but processing isn't the issue: the
  34 requests are. Telemetry, on a wide scale, shows the big picture: maybe un-modularize a little, pull things
  together so a popular call resolves quickly with locality. State comes into that too.
- (manual, latency: five layers each calling auth = five times the load on auth and five waits; authenticate at the
  gateway, then pass a private "already authenticated" token. Aside: a large architecture where every call needed a
  service locator call and re-authenticated: 20 calls deep, terrible performance.)
- Accidental coupling: when you scale up you quickly find the part you got wrong. A cool utility call everybody started
  using: move it to shared code, or a library every service links; or two services rely on each other so tightly
  that separating won't work: merge them and scale the merged result, or rewrite.
- Microservices, monoliths, modular monoliths: read the near-infinite Reddit debates; depends on what you have and
  need, your company architecture, your program and network architecture. Ardan Consulting is happy to talk.

## 6.10.1 10.0 Wrap Up (0:54)
- End of the starter class Rust as a Service: the tools to slot Rust into an existing service-oriented architecture,
  through REST, gRPC or WebSockets, talking to browsers or business-to-business to other services, a little on
  architectures, mostly the tools to fit into whatever architecture you work with. Thanks; get in touch by email or
  Twitter; see you at conventions.
- (manual, wrap.md: "Thank you for taking this class! Wrap content goes here." A placeholder.)
