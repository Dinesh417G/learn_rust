# Book 23 notes: Rust as a Service, lessons 1.0 and 2.0-2.7 (items 6.0.1, 6.1.1, 6.2.1-6.2.11)

Source: captures `ardan/capture/6.1.1`, `6.2.2`, `6.2.3`, `6.2.5` ... `6.2.11` (2026-12-10, 1.75x, all clean on the
first take; transcript times are capture times: x 1.75 for the player's clock). Text pages 6.0.1, 6.2.1 and 6.2.4
read (`ardan/capture/<id>/README.txt`); 6.0.1 marked complete at the student's go (it gates the videos). Teacher:
Herbert Wolverson. Course code: `ardan/ArdanRustService/code/rest_service` (axum 0.7.3/0.7.4, tokio 1.35).
Real runs: `code/ws_run.py` (parts hello, path, query, headers, state, layers) on axum 0.8.9 + tokio 1.x (cached,
offline); axum's `macros` feature (axum-macros 0.5.1, cached) for `#[axum::debug_handler]`. Every server is started,
asked by the runner (raw socket, urllib, curl 8.23) and stopped. Port 3001 as in the videos.

Every "(note: ...)" below is a real difference seen on this PC.

## 6.0.1 Rust as a Service (text page)
- Course materials: github.com/thebracket/ArdanRustService. Blurb: Rust in service-oriented architectures: REST
  servers, data handling, error management, modularisation; tracing, automated OpenAPI docs, configuration for
  environments, gRPC and WebSockets; a test service in a container; service design, deployment, scaling.
- Outline: 1 Introduction; 2 Building a REST Service (2.0-2.21); 3 Tracing; 4 OpenAPI; 5 Configuration; 6 gRPC;
  7 Web Sockets; 8 Deployment; 9 Service Design; 10 Wrap Up.
- (note: the outline's section 3 lists Foundations Module 3 titles (Tokio futures, blocking tasks, unit testing,
  errors, file I/O); the real lessons are Timing Spans, Axum Spans, Logging to a File, Structured JSON, OpenTelemetry.
  The outline also has no 9.3; the lesson list has 9.3 Combining Services into a Modular Monolith.)

## 6.1.1 1. Introduction (5:58)
- Adopting Rust into a company's existing service architecture, or building one on Rust from the start. Architectures
  vary by company (what you have, what you need, your workload), so much is in the abstract: the building blocks to
  make services fast, efficient and safe (no data you should not expose, no data races, data not corrupted).
- The road map: a REST server (JSON over HTTP, "pretty ubiquitous"): a minimal HTTP server, then state (immutable and
  mutable), service layers (more state, or adapt queries as they pass, so authentication is not rewritten over and
  over), routers returned by parts of the program and nested (a modular monolith; move a part out into a microservice
  "because we suddenly found ourselves with a million users", or keep it small and modular), error handling, built-in
  middleware (CORS, compression, concurrency limits), HTTP headers, other layer services.
- Tracing, "better called observability": what is failing when, how much load; not "a hundred million log items" with
  the one you need "somewhere around line 900,000". Early: lots of debug information; later: key performance metrics
  and errors. Logging, timing parts of the program (where the latency is), logging to stdout, files, JSON, then
  OpenTelemetry for a full observability stack; KPIs "keep your managers happy", what to scale out, what to fix.
- OpenAPI documentation generated from the REST API, the docs in the same file as the code, no separate XML files.
- Service configuration, from a single host to large clusters. gRPC with protobufs and Tonic (the middle ground:
  Foundations already did raw TCP servers), streaming, with Axum or as a separate service. WebSockets (well supported
  by the browser: live metrics for a dashboard), a server, a Rust client, serialising data into the pipeline.
- Then a complete working service architecture (a modular monolith) to examine; deploying it standalone, in Docker,
  or in a big cluster, and how each affects latency and performance ("if you're picking Rust, you're probably very
  performance conscious"). Last: service design in the abstract, templates that work again and again; design is a
  function of what your company needs: no one-size-fits-all.

## 6.2.1 2.0 REST Service (text page)
- Start with a simple REST service on Tokio and Axum. Covered in Foundations, so "we'll blast through pretty
  quickly". Objective: get you making and consuming REST services; the basis for much of the lesson.

## 6.2.2 2.1 Minimal HTTP Server (9:09)
- Builds a basic minimal HTTP server to establish the stack: Axum and Tokio. "This is just the start."
- `cargo new http_server`; main.rs prints hello world; Cargo.toml has no dependencies: a clean slate.
- `cargo add tokio -F full` (all features; in a real deployment, turn features down if you worry about size).
  `cargo add axum`: "the web server stack, built by the same people who built Tokio", among the top five performing
  HTTP servers (they change places regularly). Default features; one of them is `tokio`: disable it if you use
  another async runtime.
- `#[tokio::main]` makes main async; async = optimising for IO rather than CPU, Tokio manages many tasks.
- `use axum::{response::Html, routing::get, Router};`: `Html` is the response type (pure HTML); `get` catches GET
  requests; every Axum project needs at least one router: the link between the URL and what your program does.
- `Router::new().route("/", get(handler))`: the builder pattern. That is the minimum for Axum itself.
- Axum does nothing without the network; Tokio's async `TcpListener::bind("127.0.0.1:3001")` (not the std one):
  "bind" is the OS socket operation; binding is async, so `.await`; it can fail (port in use, bad address): `unwrap`
  here, a real program handles it, unless not running the server is fatal anyway.
- Print where it listens (`listener.local_addr()`) so whoever runs it knows where to point the browser.
- `axum::serve(listener, app).await.unwrap()`: inverts control: Axum now listens and runs requests into your
  handlers; awaiting it pauses the rest of main while the server runs; spawn it for the background.
- `async fn handler() -> Html<&'static str> { Html("<h1>Hello, World!</h1>") }`: every handler is async ("a lot of
  waiting goes on"); `Html` is generic.
- `cargo run` builds Tokio, Axum, Hyper, H2 and more; localhost:3001 says Hello World. About 15 lines. "If all you
  want to do is serve static text, that's all you need, stop watching now."
- (note: on axum 0.8.9 the course file builds unchanged. `cargo tree` counts 55 different crates; hyper, hyper-util,
  tower, http, mio, serde_json are in, h2 is NOT: axum 0.8's default features have http1 only; the video's H2 came
  from axum 0.7's build. GET / is 200 text/html; charset=utf-8, 22 bytes; GET /nothing-here is 404 with an empty body;
  POST / is 405 with an empty body.)
- (note: the "port might be in use" case run for real: a second copy panics at hello.rs:10:10 with `Os { code: 10048,
  kind: AddrInUse, message: "Only one usage of each socket address (protocol/network address/port) is normally
  permitted." }`.)

## 6.2.3 2.2 Understanding the Service Stack (6:58)
- 14 lines "including white space" but the stack does a lot. Bottom: Tokio, the async runtime that schedules tasks,
  "a lot like Go's green thread system", with work stealing, single- or multi-threaded.
- Hyper on top: HTTP services, parsing and formatting every header and option, strongly typed, very fast; used by all
  three popular Rust web servers (Axum, Actix, Rocket); usable standalone but designed as a building block.
- Tower on top: middleware: timeouts, concurrency limits, authentication layers, your own layers, dependency
  injection; "a lot of the actual power" that makes Axum easy for enterprise applications.
- The life of a request: the browser formats a GET request: address, host, user agent, accepted types, languages,
  compression, referrer, cookies: "quite a bit of text". It opens a TCP connection to localhost:3001; your bound
  socket wakes up; Axum spawns a new async task (not a thread) for the client; TCP's three-way handshake; the request
  crosses the network as plain bytes.
- Axum hands the bytes to Hyper: it parses cookies, encodings, decorates the request. Then Tower runs each enabled
  layer (authentication, per-browser behaviour, security by origin, decompressing an encoded request). Then the
  router matches the URL and calls your handler. "You didn't write anything. That's what the stack is doing for you."
- After the handler: outbound layers (compression, HTTPS), Hyper formats the result into TCP-friendly bytes, the task
  talking to the client sends them back to the browser.
- Every hand-off crosses an await boundary: "this may take a moment", switch to other pending requests: the system
  yields very often, so one slow layer does not pause the rest: high throughput.
- (note: the bytes run for real on a raw socket: sent `GET / HTTP/1.1`, `Host`, `Connection: close`; back came
  `HTTP/1.1 200 OK`, `content-type: text/html; charset=utf-8`, `content-length: 22`, `connection: close`, `date: ...`,
  a blank line, `<h1>Hello, World!</h1>`. Bytes that are not HTTP (`hello there`) got `HTTP/1.1 400 Bad Request` with
  an empty body: Hyper answered; the handler never ran.)

## 6.2.4 2.3 Extractors (text page)
- The minimal route `.route("/", get(handler))` with a handler that takes no parameters: it asks for no extra
  information about the request. `Html<>` is a response. Extractors tell you more about the request; they run in the
  Request part of the life cycle.

## 6.2.5 2.3.1 Path Extraction (5:43)
- The basic extractor: the route already "extracts" the URL, but nothing more, so the results are static.
- `/book/{number}` loads that book (no database yet: "a bookstore. I like reading books"). `axum::extract` has many
  extractors: query parameters, the URL, JSON and POST bodies.
- `use axum::extract::Path;` `.route("/book/:id", get(path_extract))`: the function name has no link to the route
  except the router ("no magic"); pick one that makes sense a month later.
- `:id` is a placeholder: whatever is there is extracted and handed to the handler. The parameter
  `Path(id): Path<u32>` is destructuring in a function parameter ("doesn't get used very often").
- Strongly typed: a string or 3.14 in place of the id and "the handler will not be called". `Html(format!("Hello,
  {}!", id))`. localhost:3001/book/12 says Hello 12.
- (note: the course's `"/book/:id"` panics at start-up on axum 0.8.9, path_old.rs:8:10: "Path segments must not
  start with `:`. For capture groups, use `{capture}`. If you meant to literally match a segment starting with a
  colon, call `without_v07_checks` on the router." The 0.8 route is `"/book/{id}"`.)
- (note: what the caller gets when the handler is not called: /book/word, /book/3.14, /book/-1 and /book/4294967296
  are 400 text/plain "Invalid URL: Cannot parse `word` to a `u32`" (and so on); /book/4294967295 (u32::MAX) is
  "Hello, 4294967295!"; /book/ and /book/12/extra are 404.)

## 6.2.6 2.3.2 Query Extraction (4:10)
- Path extraction is common; older and more complicated systems often use query strings.
- `use axum::extract::Query;` route `/book` with no placeholder: take whatever query string comes, then decide;
  common because many different things get passed.
- `Query(params): Query<HashMap<String, String>>` (`std::collections::HashMap`): key-value strings; query one key,
  or iterate all. `Html(format!("{:#?}", params))`: dump it back pretty-printed.
- `/book?id=12&foo=bar`: both shown. Keep adding parameters, "limited only by what the browser will let you send".
  Used more on the browser side; server to server usually POSTs a big JSON request.
- (note: `{:#?}` of a HashMap printed colour, id, foo: not the order sent (id, foo, colour). The same order came
  back after a restart in this run (std's RandomState seeds per process, so it can change; this run did not show a
  change). No query string: `{}`, the handler still runs. `?id=12&id=13`: only "13" survives (a HashMap keeps one
  value per key: the last). `name=Arun%20Kumar&note=a+b` arrives decoded: "Arun Kumar", "a b".)

## 6.2.7 2.3.3 Header Extraction & 2.3.4 More Extractors (6:29)
- Headers are often handled through layers, but a bespoke request may look at them: customise the reply, or an
  authentication decision.
- `use axum::http::header::HeaderMap;`: a different namespace because HeaderMap is used both on extraction and on the
  response ("a repurposeable type"). It is a map of the headers you were sent.
- `async fn header_extract(headers: HeaderMap) -> Html<String>`: no destructuring: the type alone (it acts as both
  through the trait system). `format!("{:#?}", headers)`.
- In Firefox: host, user-agent (Mozilla 5.0), accept (HTML, XHTML, XML, images...), accept-language en-US,
  accept-encoding gzip/deflate/br, keep-alive, upgrade-insecure-requests. REST APIs often add their own headers to
  pass metadata (later).
- Axum's docs list "a truly exhaustive" set of extractors: the whole body as a String or Bytes, the full Hyper
  `Request`, JSON deserialised to a strong type (recommended when predictable) or a serde_json value.
- Combine as many as you want: path + header + query + JSON body in one handler.
- Optional: wrap one in `Option`: Some(the HashMap) if there is a query string, None if not.
- (note: urllib sends only accept-encoding identity, host, user-agent Python-urllib/3.13, connection close; curl 8.23
  sends host, user-agent curl/8.23.0, accept */*, plus our `x-operator: arun` which arrives like any other.)
- (note: a real browser, Chrome 158 on this PC (headers_browser.out, read off the page): 15 headers: host,
  connection keep-alive, three sec-ch-ua client hints (browser, mobile ?0, platform "Windows"),
  upgrade-insecure-requests 1, user-agent "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ... Chrome/158.0.0.0 ...", accept
  text/html,application/xhtml+xml,application/xml;q=0.9,image/jxl,image/avif,image/webp,..., three sec-fetch headers,
  accept-encoding gzip, deflate, br, zstd, accept-language en-GB,en-US;q=0.9,en;q=0.8. No cookie: none set for
  127.0.0.1.)
- (note: combo.rs: `HeaderMap`, `Path<u32>`, `Query<HashMap>` in one handler: "book 7, query {"colour": "red"},
  user-agent Some("rcnc-hmi/0.1")".)
- (note: `Option<Query<HashMap<String, String>>>` does NOT build on axum 0.8.9: E0277 "the trait bound `fn(Option<
  Query<...>>) -> ... {query_extract}: Handler<_, _>` is not satisfied", with "Consider using
  `#[axum::debug_handler]`". In axum 0.8 `Option<T>` needs `OptionalFromRequestParts`, which `Query` does not have.
  What builds: `Result<Query<HashMap<String, u32>>, QueryRejection>`: /book -> Ok({}), /book?id=12 -> Ok({"id": 12}),
  /book?id=twelve -> Err "Failed to deserialize query string: id: invalid digit found in string".)

## 6.2.8 2.4 Add a Simple Tower Layer: State (7:19)
- Most APIs: accept data, do something, reply. Often you must remember something: a counter, configuration to talk to
  databases, database pools. State "blows up web servers" because there are many ways. Axum has two; the simplest,
  for a small self-contained system: State.
- `axum::extract::State` and `std::sync::Arc` (atomic reference counter: one value; clone = a pointer + count up;
  drop = count down; no references: freed. "Garbage collection light" without the GC pass: deterministic).
  Arc is the common wrapper: state is cloned into each handler, and cloning an Arc is "almost free" ("hundreds of
  nanoseconds"), one copy of the state, no duplication.
- `struct MyConfig { config_string: String }`; `let shared_config = Arc::new(MyConfig { config_string: "My Config
  String".to_string() });` read-only for now, injected into any handler that needs it, no global variables.
- Router: `.with_state(shared_config)`; the router offers it to any function that asks.
- Handler: `State(config): State<Arc<MyConfig>>` -> `Html(format!("<h1>{}</h1>", config.config_string))`.
- Anything that is fine inside an Arc can go in. One caveat: one `with_state` per router; a very large program wants
  layers; a smaller router with the same state in many handlers: State.
- (note: unchanged on 0.8.9: "<h1>My Config String</h1>". Forgetting `.with_state(...)` is a compile error, at
  `axum::serve`: E0277 "the trait bound `Router<Arc<MyConfig>>: Service<IncomingStream<'a, TcpListener>>` is not
  satisfied": a router that still needs state cannot be served.)

## 6.2.9 2.5 Add a Simple Tower Layer (Mutable State) (6:17)
- So far immutable: the easiest with Rust's rule: many readers or one writer. Writers need synchronisation against
  partial reads and writes, corruption, data races; "if you accidentally create a data race, it will not compile",
  and that holds for web services too.
- Interior mutability: not a Mutex around MyConfig; a counter field. A `u32` "is not going to be shared" (not a safe
  type); a Mutex would do; for a counter an atomic is easy: `counter: AtomicUsize` (std::sync::atomic), `new(0)`.
- `config.counter.fetch_add(1, Ordering::Relaxed)`: Relaxed is fine for a counter: the order of additions does not
  matter. Orderings in detail "in a future class"; if order matters use a stricter one like SeqCst; they come from the
  C++ standard, documented there in the most detail.
- "Recreate the GeoCities sites of old" (heard as "GSD sites"): `<h1>You are visitor number: {}</h1>` with `counter.load(Relaxed)`. Refresh:
  it counts up; "no chance of a race condition".
- Bigger state: a Mutex around the whole thing, or many separate locks (`more_data: Mutex<Foo>`, repeated) so each
  handler locks only what it needs. Caveat: lock the whole MyConfig and every handler waits for that lock.
- Enough for a small site or nano services; often you need more: layers.
- (note: three visits in a row: 1, 2, 3. But 200 requests at the same moment, three runs: the pages showed 199, 193
  and 199 different numbers: some numbers twice (e.g. [58]; [14, 67, 92, 98, 100, 111, 179]), the one below each
  never (57; 13, 66, ...). The counter never lost a visit (highest 200 every time): the fetch_add and the load are
  two steps, and another visitor can add in between. Keeping the number fetch_add returns (`fetch_add(1) + 1`):
  200 different numbers in all three runs, none twice, none missing.)
- (note: the plain `u32` tried for real: `config.counter += 1` through the Arc is E0594 "cannot assign to data in an
  `Arc`" with "trait `DerefMut` is required to modify through a dereference, but it is not implemented for
  `Arc<MyConfig>`".)

## 6.2.10 2.6 Multiple States (8:56)
- State's limit: one per router. In a big program one huge interior-mutable state means locking problems and
  shared development of it across teammates and teams. Better: many small state objects, request only the ones you
  want, lock only those.
- Axum does this with layers, partly provided by Tower: `axum::Extension` ("how Axum interacts with Tower"):
  extensions are data inserted and pulled out in handlers, or whole layers you write (later).
- Extensions must be cloneable: wrap them in an Arc (or derive Clone if you really want copies).
- `MyCounter { counter: AtomicUsize }` (renamed from MyConfig), `#[derive(Clone)] MyConfig { text: String }`;
  `shared_counter`, `shared_text`, both in Arcs.
- `.layer(Extension(shared_counter)).layer(Extension(shared_text))` instead of with_state (you can mix extension
  data, extension layers and state; one kind here for cleanliness). Tower sees a layer that injects the data.
- Handler: `Extension(counter): Extension<Arc<MyCounter>>, Extension(config): Extension<Arc<MyConfig>>`: the
  complicated generic signature matches what you expect; Tower clones the data and hands it over, in the layers part
  of the request diagram.
- "You are dynamic visitor # 1": counter mutable, config immutable, no locking, thread safe.
- Database pools in a layer; several databases: one strong type each (`struct Database1(pool)`), because Axum matches
  layers by type. "Please use a better name": my products database, my books database, never database 1, database 2
  ("six months time ... no idea what you were doing").
- (note: unchanged on 0.8.9: "You are dynamic visitor # 1", "# 2".)
- (note: one layer left out still BUILDS; the request gets 500 text/plain "Missing request extension: Extension of
  type `alloc::sync::Arc<missing_layer::MyCounter>` was not found. Perhaps you forgot to add it? See
  `axum::Extension`." State is checked by the compiler, Extension only when a request arrives.)
- (note: two layers of the SAME type (`Arc<String>` books, then products): the handler was handed "the books
  database", the first `.layer` added. The later `.layer` wraps outside and runs first, the inner one inserts last
  and wins. Matching by type picks one silently: hence the strong types.)
- (note: the counter without an Arc and without Clone: 2 errors: E0277 Handler not satisfied at `get(handler)`, and
  E0277 "`MyCounter: Clone` is not satisfied" at `.layer`. With `#[axum::debug_handler]` on the handler a third
  appears pointing at the parameter `Extension<MyCounter>` itself: "the trait `Clone` is not implemented for
  `MyCounter`".)

## 6.2.11 2.7 Quick Recap on State and Layers (2:44)
- A router is the primary connection to Axum: request in, what you want done. Routers hold state objects to inject;
  routers offer layers: code you execute (you will write some) or data to inject.
- State: lightweight, shared globally. Extension data: more focused, many smaller pieces spread across the app.
- Routers can contain routers, each with its own state, the two not seeing each other: a flexible hierarchy for team
  development (later in the class).
- No exceptions to Rust's safety rules: you still need synchronisation and the Send rules: "the safety isn't
  optional. You're stuck with it. It's also something that you benefit from."
- Avoid cloning memory per visitor: wrap state in an Arc (Send + Sync, immutable access). Mutable: an atomic, a
  Mutex, an RwLock: outside (`Arc<Mutex<MyData>>`) or inside (`Arc<MyData>` with atomic / Mutex fields).
