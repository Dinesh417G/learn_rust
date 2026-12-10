# Plan: Part 6 Rust as a Service (items 6.0.1-6.10.1) as story books 23-27

Student 2026-12-10: "Okay continue to next book". Rule: show this plan, then start on the student's go.

Part 6 = 60 videos, 6 h 12 min, plus 7 text pages (6.0.1, 6.2.1, 6.2.4, 6.3.1, 6.5.1, 6.6.1, 6.7.1). No review PDFs,
no quizzes. Course code: `ardan/ArdanRustService/code` (axum 0.7, tonic 0.10, opentelemetry 0.21, utoipa 4,
config 0.13, clap 4.4). Every example is rebuilt and run on today's crates; each change shows as a "Today's road" box.

| Book | Items | Videos | Story picture (working title) | Crates |
|---|---|---|---|---|
| 23 | 6.0.1, 6.1.1, 6.2.1-6.2.11: intro, minimal server, service stack, extractors, state and layers | 11, ~64 min | the service counter: a request slip, the clerk (handler), the forms the clerk reads (extractors), the shared ledger (state) | cached: axum 0.8.9, tower-http 0.6, tokio |
| 24 | 6.2.12-6.2.24: nested routers, calling other services, status codes, IntoResponse and errors, static files, header auth, middleware, layers | 13, ~68 min | the back office: departments (nested routers), the phone to the depot (reqwest), the stamp on the reply (status codes), the guard at the door (auth middleware) | cached: axum, tower-http, reqwest 0.13 |
| 25 | 6.3.1-6.3.8, 6.4.1: tracing, Axum spans, logs to file and JSON, OpenTelemetry, OpenAPI | 8, ~58 min | the logbook and the catalogue: every job's time card (spans), the printed parts catalogue (OpenAPI) | DOWNLOAD: opentelemetry family, utoipa (+ a trace viewer image if the video uses one) |
| 26 | 6.5.1-6.5.5, 6.6.1-6.6.12: .env, config crate, config over HTTP, Clap; gRPC: Tonic, streaming, auth, tracing, when to use it | 15, ~95 min | the settings card and the radio link: .env = the sticker on the machine, config = the settings binder, gRPC = the company radio with a fixed call sheet (.proto) | DOWNLOAD: tonic, prost, dotenvy (protoc 36 installed); config 0.15, clap cached |
| 27 | 6.7.1-6.7.4, 6.8.1-6.8.3, 6.9.1-6.9.6, 6.10.1: WebSockets, deployment (native, Docker), service design, scaling, wrap-up | 13, ~88 min | the open line and the new branch: a WebSocket = the phone left off the hook, deployment = opening a branch workshop, design = the company map | cached: tokio-tungstenite 0.29; Docker build needs a base image DOWNLOAD |

## Rules (same as Books 18-22)
- Capture each video at 1.75x, audio only, into `ardan/capture/<id>` (gitignored); transcript; RMS check.
- Text pages read, their points in notes.md. 6.0.1 may gate the videos: mark it complete only at the student's yes.
- notes.md with every point + "(note: ...)" for today's differences; real runs in `notes/book/<b>/code/ws` (ws_run.py);
  a server is started, called with real requests (curl or reqwest), stopped; every box is real output.
- Story: Arun and the Old Mechanic, Herbert Wolverson is the teacher in these videos; vehicle pictures; "On the PLC
  panel" per chapter (REST = the HMI asking the PLC; state = the global variable list; middleware = the safety
  relay before the drive; gRPC = a fixed-format fieldbus telegram; WebSocket = a cyclic connection).
- Epilogue: what goes into rcnc S8 (GET /axes, POST /job, browser HMI, operator token, spans per layer, gRPC
  command channel, live positions over WebSockets, Docker image).
- Downloads only on the student's word (books 25, 26, 27).
- Disk: D: had 11 GB free on 2026-12-10. One ws per book; `cargo clean` it after the book is sent (outputs, notes,
  sources and the PDF stay). Check `df -h /d` before each build.
- No ticks: capture playback is not the student's watch.

## Done
- Book 27 DONE 2026-12-10: `books/27_rust_as_a_service_live_line_container.pdf` (25 p, The Live Line and the Shipping
  Container: live line = WebSocket, asking for a direct line = the HTTP upgrade (101), caller from another building =
  tokio-tungstenite client, order form = JSON enum Request, moving in natively = release exe + static_html, shipping
  container = two-stage Dockerfile, bill of lading = compose.yaml, the locker that stays = the volume, departments =
  service modules with setup_service, reception desk = main.rs, doors = pub / pub(crate)). Notes
  `notes/book/rs5/notes.md`, real runs `notes/book/rs5/code` (ws_run.py parts echo, json, road, native, docker,
  design; browser_catch.py for json.html in Chrome; extra bins polite, points, badjson, package loadtest, nofeature,
  course_client; `bookstore` = the course's project unchanged, `bookstore_today` = moved to axum 0.8.9, config 0.15,
  sqlx 0.8.6, all cached). Docker at the student's word ("Run bye rituals and continue to book 27"): images
  rust:1.75.0-alpine, tonistiigi/xx:1.3.0, alpine:3.18, plus the locked crates cargo fetched inside the build. No
  Ardan gate. Finds: Message::Text now holds Utf8Bytes (E0308, one .into()); localhost client 2.14 s vs 127.0.0.1
  0.12 s; a proper Close makes the echo panic with SendAfterClosing (the video's reload error); Rust client 16.4
  (debug) / 35.3 (release) points/ms, Chrome 3.43; bookstore compiles unchanged on today's crates, then 3 start-up
  panics (:id, nest at root -> merge, nest_service at root -> fallback_service); the manual's 3 native steps miss the
  config (missing field listen_address); a parent .env made it listen on 0.0.0.0 (firewall dialog, Cancel); the book
  desk's lock lets any token in (wrong URL /api/auth, answer never read) and the user list shows plain passwords;
  Dockerfile CRLF from git autocrlf -> `set: illegal option -`; Docker build 109 s, compile 1m45s, image 34.9 MB,
  2.1 MiB idle; load 1000 connections: Docker 17,448 / 10,674 req/s, native 28,445 / 29,734 (and ~24k TIME_WAIT);
  the localhost hop 310 ms native (reqwest ::1 fallback) vs 3.7 ms own DB, 7.5 vs 2.6 ms in Docker; missing_docs on a
  binary = 1 warning, as a lib 6, pub(crate) leaves 2 and shows ListenPort/require_remote_token unused. Rust as a
  Service complete in books 23-27. No ticks.
- Book 26 DONE 2026-12-10: `books/26_rust_as_a_service_settings_radio.pdf` (25 p, The Settings Binder and the Radio
  Room: sticker = .env, operator's note = env var, settings binder = config crate, binder from head office = HTTP
  AsyncSource, front-panel switches = clap, call sheet = .proto, radio set = generated code, running commentary =
  stream, call sign = bearer token interceptor, radio log = trace_fn). Notes `notes/book/rs4/notes.md`, real runs
  `notes/book/rs4/code` (ws_run.py; extra bins envfile_why, config_typed, config_nested, hello_tonic-wire,
  tonic_stream-quitter, tonic_auth-notoken/-badclient, package speed). Downloads at the student's word ("Run bye
  rituals and proceed to book26"): tonic-prost(-build) 0.14, tonic-build 0.14.9, prost-build/types 0.14.6, config's
  parsers. No Ardan gate (modules 3-4 already complete from the Book 25 playback). Finds: `TESTVAR=from file`
  (unquoted space) fails to parse and `let _ =` hides it; a number becomes "42" in HashMap<String,String>, a
  [section] crashes the flat map; the HTTP source added last wins; clap refuses 70000 before main runs (0.0.0.0
  bind raised a Windows firewall prompt, closed with Cancel = block); course build.rs E0425 on tonic 0.14
  (tonic_prost_build now); 91 crates, 24 build-only; HelloRequest = 7 bytes vs 16 JSON; HTTP/2 is TCP (not UDP) and
  tonic sits on hyper/h2/axum; [::1] refuses 127.0.0.1; clippy: useless .into(); client hanging up mid-stream panics
  the server task (SendError), server lives on; wrong/no token -> Unauthenticated, other proto package ->
  Unimplemented, token in clear text over http; 12 h2 DEBUG lines per call; gRPC vs REST+JSON on loopback: one at a
  time REST faster (~60 vs ~80 us), 2000 at once gRPC ~3x faster.
- Book 25 DONE 2026-12-10: `books/25_rust_as_a_service_logbook_catalogue.pdf` (18 p, The Logbook and the Catalogue:
  logbook = tracing events, time card = span / #[instrument], ticket number = request id, archive room =
  tracing-appender, printed form = JSON, head office = OpenTelemetry collector, parts catalogue = OpenAPI). Notes
  `notes/book/rs3/notes.md`, real runs `notes/book/rs3/code` (ws_run.py). Downloads at the student's word: opentelemetry
  0.33 family, tracing-opentelemetry 0.34, utoipa 6 + swagger-ui 10 + redoc 7, tower-http 0.7, Jaeger 2.13 image.
  Ardan gate: module 2 (25 items) marked complete at the student's yes so the Tracing videos open (the loop also marked
  the link page "ardanlabs.com"). Finds: env-filter feature in the workspace makes fmt::init() default to ERROR only;
  course OTel code does not build on 0.33 (ported: SpanExporter + SdkTracerProvider); Jaeger instead of SigNoz; 2000
  requests at ~4000/s, all 2000 traces arrived; no collector = silent; `body = [HelloWorld]` documents an array while
  the handler sends one object.
- Book 24 DONE 2026-12-10: `books/24_rust_as_a_service_back_office.pdf` (20 p, The Back Office: departments = nested
  routers, phone to the depot = reqwest, stamp = StatusCode / IntoResponse, shop window = ServeDir, guard = auth
  middleware, guard's note = injected Extension, packing bench = tower/tower-http layers). Notes `notes/book/rs2/notes.md`,
  real runs `notes/book/rs2/code` (ws_run.py). Finds: `.nest("/")` panics (use merge); merged routers with the same
  route panic "Overlapping method route"; localhost call ~315 ms vs 127.0.0.1 ~3 ms; `.layer` auth turns an unknown
  address into 401, `.route_layer` keeps 404; zstd picked over br though br is smaller; ConcurrencyLimitLayer(2) did
  not hold (all 6 in 1 s), GlobalConcurrencyLimitLayer(2) did (1,1,2,2,3,3 s).
- Book 23 DONE 2026-12-10: `books/23_rust_as_a_service_service_counter.pdf` (18 p, The Service Counter). Notes
  `notes/book/rs1/notes.md`, real runs `notes/book/rs1/code` (ws_run.py, axum 0.8.9 with the `macros` feature,
  offline; one real Chrome visit). Road-today finds: `/book/:id` panics at start-up; `Option<Query<_>>` is E0277
  (use `Result<Query<_>, QueryRejection>`); h2 not in the default build (55 crates); fetch_add-then-load shows
  duplicate visitor numbers under 200 parallel requests (1-7 per run), keeping fetch_add's return fixes it; a missing
  Extension layer builds and answers 500; two same-type layers: the first added wins silently. ws cleaned (1.7 GB).
