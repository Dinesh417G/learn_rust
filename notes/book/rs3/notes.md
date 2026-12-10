# Book 25 notes: Rust as a Service, lessons 3.0-3.7 + 4.0 (items 6.3.1-6.3.8, 6.4.1)

Teacher: Herbert Wolverson. Captures `ardan/capture/6.3.2` ... `6.4.1` (1.75x, audio, transcribed). Text page 6.3.1 read.
Course code `ardan/ArdanRustService/code/tracing/*`, `openapi/axum_openapi` (axum 0.7, tower-http 0.5, opentelemetry 0.21,
utoipa 4). Real runs: `code/ws_run.py`, outputs `code/*.out`. Today: axum 0.8.9, tower-http 0.7.1, tracing 0.1.44,
tracing-subscriber 0.3.23, tracing-appender 0.2.5, uuid 1.29, opentelemetry 0.33.1 (+ sdk, otlp with grpc-tonic,
semantic-conventions), tracing-opentelemetry 0.34, utoipa 6.0, utoipa-swagger-ui 10.0.2, utoipa-redoc 7.0.
Ardan gate: the Tracing videos were locked until all 25 items of module 2 were marked complete; marked at the
student's yes (2026-12-10), the loop also marked the extra link page "ardanlabs.com" after 2.21. No ticks.

## 6.3.1 3.0 Tracing (text)
- You often need to store log data: errors and warnings, URLs visited, performance data. Touched in Foundations;
  now deeper, for a web service.

## 6.3.2 3.1 Minimal Example (5:48)
- Tracing is like logging (log messages) but deeper: performance analysis, events to different destinations.
- The `log` crate was popular for a long time; the last couple of years superseded by `tracing` +
  `tracing-subscriber`. Most of the async world already emits tracing events, ready to read.
- Goal: make the service "great, discoverable and observable".
- `tracing` = the crate to emit events; `tracing-subscriber` = the crate to receive them and do something with them.
  A library emits events but should not force its consumer's handling: the consumer decides (ignore debug, log
  them a certain way, send them to a database). Here we write both ends.
- `tracing_subscriber::fmt::init()`: the completely default subscriber; hooks up a lot behind the scenes.
- `info!` works like `println!` (a format macro) but emits an event into the tracing system at level INFO.
- Output: date and time in ISO format, green INFO, the crate (target) that emitted it, the message. All of it can be
  customised.
- `error!("Serving Hello World")`: red. Also `warn!`, `info!`, `debug!`. Use debug sparsely: not shown by default.
  Tracing looks at the environment variable RUST_LOG; set it to debug and the debug line appears. By default INFO
  and above.
- The macro does not run the formatting until it knows the event is emitted: no wasted cycles on strings never shown.
- (note: real run `levels_run.out`. In this workspace the default subscriber shows ONLY the error line when RUST_LOG
  is not set: no "Starting server", no info, no warn. With RUST_LOG=info it matches the video. The same code in a
  package of its own (`plain`) shows INFO and above without RUST_LOG, as in the video. Cause, `levels_features.out`:
  the workspace switched on tracing-subscriber's `env-filter` feature (the OpenTelemetry lesson needs it), and with
  that feature `fmt::init()` builds its filter with `EnvFilter::from_default_env()`, whose default is ERROR. Without
  the feature it falls back to INFO. One feature flag added for another program changed this program's log.)

## 6.3.3 3.2 Logging Axum/Tower (3:14)
- Axum and Tower use tracing throughout; subscribe and add a built-in layer and you get detailed debug information on
  everything Tower is doing.
- tower-http feature `trace` (all its tracing support). `.layer(TraceLayer::new_for_http())`: one line, the default
  HTTP tracer, announcements at DEBUG level, so RUST_LOG=debug.
- Run: listening, GET called, version HTTP/1.1; `tower_http::trace::on_request` started processing request; our
  "Serving Hello World"; `on_response` finished processing request, latency 0 ms ("not that impressive"), status 200.
  The browser also asked for favicon: processed, no handler, 404.
- Warning: on a busy server this is an overwhelming amount of data. Turn it on when debugging, not in production unless
  you must trace everything; better ways to see latencies come later.
- (note: real run `tower_run.out`: tower-http 0.7 prints the same lines and one more, `on_eos: end of stream
  stream_duration=0 ms`, for the 200 reply (none for the empty 404). Our info line now sits inside the
  `request{method=GET uri=/ version=HTTP/1.1}` span. With RUST_LOG=info the Tower lines vanish (`tower_info.out`).)

## 6.3.4 3.3 Timing Spans (5:29)
- You may not like the default output: use the builder `tracing_subscriber::fmt()` for control.
- `.compact()` abbreviated output; `.with_file(true)`, `.with_line_number(true)` say where the event came from (better
  than "came from http_server"); `.with_thread_ids(true)` (not usually needed; good with named threads in threaded,
  not async, code); `.with_target(false)` (no full module path when file and line are shown);
  `.with_span_events(FmtSpan::CLOSE)`; `.finish()`, then `tracing::subscriber::set_global_default(subscriber)`
  ("override all of the existing setup").
- A span = the time an operation takes: starts the timer, the work runs, the span ends, you know how long. Tracing as
  a light profiler; gathered by a system you get real statistics ("900 times out of 1000 it runs quickly, what's up
  with the last 100?"); latency spikes matter when you scale.
- `#[instrument]` on the handler: a procedural macro that makes a span when the handler runs and ends it when it
  finishes. Combine with Axum's information or turn that off and time just your own code.
- Run without extra levels: our data only. Timestamp, INFO, thread id, file name and line ("rs:28"). Great for
  debugging; maybe not if customers ever read the log file.
- Close event: the whole function with its Axum interactions ran in 111 µs, idle 19.9 of those, in debug mode. In
  release: 41 µs. Async always offers a context switch; "thousands and thousands" of users on a MacBook Air M1.
- (note: the course file `axum_spans_own` is lesson 3.4's; 3.3 as in the video = `timing.rs`: same builder,
  plain `TraceLayer::new_for_http()`, `#[instrument]` on the handler. Real run `timing_run.out`.)

## 6.3.5 3.4 Axum Spans (5:51)
- Trace the whole trip through Axum without relying on tower-http's debug output, customised: a little boilerplate.
- Same subscriber; the change is the layer: `TraceLayer::new_for_http().make_span_with(|request: &Request<Body>| {...})`,
  a closure that receives the request. `cargo add uuid -F v4` (v4 = random generation). Return `tracing::span!` at
  level INFO named "request" with fields method, uri, version (picked from the request) and a request_id.
- The unique id: search the logging system for it; through multiple layers and systems the id stays the same for the
  request, so the trace shows which request did what. Costs a little speed (a new UUID per request): a trade-off.
  "Nothing in this world is free." Compiles getrandom, a fast random generator.
- Run at INFO: our fields, "Serving Hello World", the request id on the event and on the span's timing (busy, idle).
  Favicon: "we wasted 58 microseconds on not having a favicon".
- Request ids in a text file get messy (grep works); structured logging or OpenTelemetry are better ways. If the
  function called 30 others, every log line carries the id: filter one request out of the interleaved log.
- (note: real run `spans_run.out`: `Serving Hello World method=GET uri=/ version=HTTP/1.1 request_id=2deba592-...`,
  close busy 104 µs idle 71.8 µs; favicon busy 18.2 µs idle 46.0 µs, a different id, ThreadId(12) vs ThreadId(03).)

## 6.3.6 3.5 Logging to a File (5:12)
- Standard out is sometimes right: systemd on Linux puts it in the journal. Writing a file directly gives roll-over
  options, backups before roll-over.
- `tracing-appender`: saving to disk runs in a separate thread, events sent over a channel, buffered, so the program
  does not slow down for disk writes. Log more than the disk can take and the channel fills and things slow down; a
  good compromise for reasonable load.
- `tracing_appender::rolling::hourly("test.log", "prefix.log")`: a folder and a file prefix; roll over hourly, no
  cleanup. `tracing_appender::non_blocking(file_appender)` gives the writer and a guard. `.with_writer(non_blocking)`.
- Run: folder test.log, file `prefix.log.2024-02-19-21` (UTC hour). ANSI formatting left on: colour codes in the file,
  fine with cat or less, messy otherwise; often turn them off for disk.
- Options in `rolling`: daily, hourly, minutely, never; blocking, non-blocking. Most of the time roll: an infinitely
  growing log file you forget about is not great. tracing to disk or stdout to Linux: the organisation's choice.
- (note: real run `files_run.out`: file `prefix.log.2026-12-10-06` (06 UTC = 11:47 IST), 92 bytes, escape codes
  shown as \x1b. The terminal shows nothing at all. The `_guard` must live: it flushes the file when dropped.)

## 6.3.7 3.6 Structured Logging to JSON (2:19)
- ANSI codes on disk are messy. Structured logging: events as JSON (or XML...). tracing-subscriber has JSON built in:
  `cargo add tracing-subscriber -F json`; `.json()` on the builder: machine-readable instead of human-readable.
- Output: timestamp in ISO format, level, a fields structure (timing spans add close time, busy, idle), target. Easier
  for database-based log analysis.
- (note: real run `json_run.out`: `{"timestamp":"2026-12-10T06:17:47.622031Z","level":"INFO","fields":{"message":
  "Starting server"},"target":"to_json"}`, 117 bytes.)

## 6.3.8 3.7 OpenTelemetry & 3.7.1 Hello Telemetry (18:28)
- OpenTelemetry is rapidly becoming the standard for tracing distributed applications; the Axum stack's support is
  decent and evolving fast. Plan: an OpenTelemetry server in Docker on the laptop, then instrument the program.
- SigNoz (S-I-G-N-O-Z), one of many free OpenTelemetry servers; he likes its dashboards. Use whatever you or your
  company like: OpenTelemetry is the standard for delivering the data; support it and you support pretty much any
  back end. Install: clone the repo, run the install script, wait while Docker downloads the components; UI on
  http://localhost:3301; sample data included (delete in production); the "hello_world" application already there.
- Instrumenting is "a slightly longer process than I would like", being worked on; wrap it in a small internal library
  shared between projects. Dependencies: opentelemetry (features metrics, logs), opentelemetry_sdk, opentelemetry-otlp
  (ships through gRPC with Tonic, a later section), opentelemetry-http, tracing-opentelemetry (a tracing subscriber
  that turns tracing messages into OpenTelemetry data and submits them), plus axum, tokio, tracing, tower-http, uuid
  (a unique id per request, as before). Copy the dependencies from the curriculum.
- "My goodness, that's a lot of imports." `use opentelemetry_sdk::trace as sdktrace;`: renaming an import to avoid a
  name collision (so many things are called trace) and to type less.
- The app itself is what we know: Router, the same TraceLayer make_span_with request span, listen, serve, a handler
  with #[instrument] saying hello. The instrumentation is larger than the program: boilerplate, copy and adapt.
- `global::set_text_map_propagator(TraceContextPropagator::new())`: "a long-winded way" of making OpenTelemetry the
  default recipient. Endpoint string: port 4317 on localhost (the server's default). init_tracer; a telemetry layer
  (another layer that sends data off); `tracing_subscriber::registry()` with DEBUG and above (everything; in
  production trim it: network traffic per transaction); init; metrics provider; log provider.
- init_tracer: a new pipeline (OTLP pipes data through a gRPC channel), an exporter (the network traffic), the trace
  config with the service name ("hello_world"; yours: "my really cool application that makes new billions"),
  install. Same again for metrics and logs. Cut and paste; it may change, it is new.
- Run: Hello World; in SigNoz the hello_world application, last hour, a spike from earlier: real-time metrics.
- Load test with ali (a Go program: steady request rate, round-trip times, status codes highlight failures). 500 a
  second on a MacBook Air M1: mostly under 350 µs, worst 2 ms while warming up. SigNoz latency roughly in line; the
  client sees more (opening a TCP connection is not free; the server measures only its own handling). Look at both
  client side and server side. 1000/s: still 200s, latency hardly up. 2000/s: some spikes (sockets on a small Mac),
  90% under 400 ms round trip [sic], no server error. 5000/s: still no errors, but in the terminal the occasional
  "OpenTelemetry trace error": sending faster than the small dockerised server can receive. Sending telemetry = putting
  data in a channel mapped to a gRPC connection; the channel is bounded; full = telemetry messages dropped. Better to
  drop than store them in RAM until the OOM killer takes the application. The server keeps working; you just don't get
  all the metrics. SigNoz has no idea it missed data: watch the service side too.
- Because each request has a unique id, every request is mapped out individually; 88,817 GET requests at that moment.
- Telemetry (OpenTelemetry, Prometheus...) is customised heavily per enterprise: what to log, what is important,
  real-time dashboards or automated alerts. Axum, Tower, Hyper and gRPC are all very observable; the engineer trades
  the slowdown of collecting data against how much data is needed.
- (note: today's crates: the course file does not build on opentelemetry 0.33 (`otel_course.out`): TraceError,
  LogError, ExportConfig, runtime (now behind `experimental_async_runtime`), MeterProvider, logs::Config,
  new_pipeline, new_exporter are gone. Port `otel_today.rs`: `SpanExporter::builder().with_tonic().with_endpoint(..)
  .build()`, `SdkTracerProvider::builder().with_batch_exporter(exporter).with_resource(Resource::builder()
  .with_service_name("hello_world").build()).build()`, `provider.tracer("hello_world")`, `global::set_tracer_provider`,
  `provider.shutdown()` at the end; opentelemetry-otlp needs feature `grpc-tonic`. Traces only: the course built
  metrics and log pipelines but nothing fed them.)
- (note: viewer: SigNoz needs ClickHouse and several containers; the run used Jaeger all-in-one 2.13.0 (one
  container, OTLP gRPC on 4317, UI and API on 16686). `otel_run.out`: services hello_world, jaeger; 3 traces; one
  trace = 2 spans: `request` 537 µs with method, uri, request_id, busy_ns/idle_ns, code file and line, and the
  tower-http events (started, finished, end of stream) as span logs; `handler` 14 µs with event "Saying Hello".)
- (note: load `otel_load.out`: 2000 GET from 50 threads in 0.5 s (about 4000 a second), all 200; client round trip
  median 11 ms (Python's client), server `request` span median 105 µs; all 2000 traces arrived in Jaeger: nothing
  dropped at this rate. `otel_nocollector.out`: with no collector the service still answers 200 and prints nothing
  about the lost spans: the silence the video warns about.)

## 6.4.1 4.0 OpenAPI Documentation (11:40)
- Make your API usable by others: standards Swagger and Redoc under OpenAPI describe the whole API in a format tools
  read; generators for TypeScript, JavaScript, Java, Go build client code so consumers don't type all the types.
- Dependencies: axum, tokio, serde, and utoipa ("Utopia misspelled"): documentation written in the source; at run time
  it builds a Swagger or Redoc interface, always up to date as long as the inline docs are. Docs for service developers.
- Router: `.merge(SwaggerUi::new("/swagger-ui").url("/api-docs/openapi.json", ApiDoc::openapi()))` and
  `.merge(Redoc::with_url("/redoc", ApiDoc::openapi()))` (both only to show both), and `/` -> handler.
- `HelloWorld { message: String }`, the handler returns it as Json.
- `#[derive(OpenApi)] struct ApiDoc;` with `#[openapi(paths(handler), components(schemas(HelloWorld)), modifiers(),
  tags((name = "Test System", description = "A really simple API")))]`: list every handler in paths; every exposed
  type in schemas; modifiers e.g. for a layer requiring an authentication header; tags fill the documentation. The
  derive adds `ApiDoc::openapi()` that feeds the Swagger/Redoc builders.
- `#[derive(Serialize, ToSchema)]`: ToSchema reads the same structure as Serde, field names, doc comments.
- `#[utoipa::path(get, path = "/", responses((status = 200, description = "Say Hello to the World", body =
  [HelloWorld])))]`: it does not read the router, you give the method and path; list all possible responses; "the body
  will be a single JSON entry of the type HelloWorld".
- Run, localhost:3001/swagger-ui: the API listed, GET expands, parameters, responses, example value; schemas
  (HelloWorld: message string); arrays become JavaScript arrays of objects. "Try it out": runs curl, shows the URL,
  reply and headers; header requirements can be set. Swagger is near universal (node world); Redoc does the same,
  searchable; he finds Swagger more comfortable.
- Add a second field `hello_again`, rebuild, refresh: the schema updates itself (Swagger and Redoc). Not a versioning
  solution (v1, v2 still needed). Still send consumers an email or Slack message: nobody refreshes the Swagger page
  every five minutes.
- (note: the course file built unchanged on utoipa 6 / utoipa-swagger-ui 10 / utoipa-redoc 7 (the swagger-ui build
  downloaded the Swagger UI zip). `openapi_run.out`: openapi 3.1.0, info title "service" and version 0.1.0 taken from
  Cargo.toml, empty license name; the 200 reply's schema is `type: array, items: $ref HelloWorld`: the square brackets
  in `body = [HelloWorld]` mean "a list of", while the handler really sends one object
  `{"message":"Hello, World!"}`. /swagger-ui answers 303 to /swagger-ui/ (734 bytes), /redoc 1198 bytes.
  `openapi_fixed.out`: `body = HelloWorld` gives `$ref HelloWorld` directly; with hello_again the schema lists both
  fields as required and the reply carries both.)
