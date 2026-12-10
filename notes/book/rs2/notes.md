# Book 24 notes: Rust as a Service, lessons 2.8-2.21 (items 6.2.12-6.2.24)

Source: captures `ardan/capture/6.2.12` ... `6.2.24` (2026-12-10, 1.75x, all clean on the first take; 6.2.13 was
still recording when a reply was read aloud: its transcript was checked, no leak). Teacher: Herbert Wolverson.
Course code: `ardan/ArdanRustService/code/rest_service` (simple_nested, simple_nested_state, hyper_client,
status_codes, axum_error_handling, static_content, axum_headers, axum_header_layer, axum_header_layer_inject,
axum_compression, axum_service_builder; axum 0.7, tower 0.4, tower-http 0.5, reqwest 0.11).
Real runs: `code/ws_run.py` (parts nest, client, status, responses, static, auth, merge, layers) on axum 0.8.9,
tower 0.5.3, tower-http 0.6, reqwest 0.13 (default features off, `json` on), offline. The lock file started as
Book 8's (want 0.3.2 is not in the cache; 0.3.1 is). Every server started with ws/ as its folder, asked, stopped.

Every "(note: ...)" below is a real difference seen on this PC.

## 6.2.12 2.8 Nesting Multiple Routers (5:37)
- Unless the system is very simple you offer several services in one container; picture two teams, each with a
  service, rolled out together: "more of a modular monolith than individual nano services". It may be just you:
  isolate code, think modularly.
- The server so far is messy: shared state, one router doing a mixture of things: a maintenance headache (change a
  part, change main too). First step: handlers into modules and files; then separate services: nesting and merging.
- `fn service_one() -> Router` (a regular fn, "not async, but it could be"): `Router::new().route("/", get(|| async {
  Html("Service One".to_string()) }))`: the async closure syntax; a handler inline is fine when it is trivial.
- `.nest("/1", service_one())`: the base URL; calling the function builds the other router and nests it. /1 says
  Service One. Then service_two at /2.
- Pattern: a module per service, in its own file, exposing a function that returns a router; main combines them. The
  teams work independently and still control the API they expose; one web server up front ("conserving scarce TCP
  ports").
- (note: course file unchanged on 0.8.9: /1 Service One, /2 Service Two; /1/ (trailing slash) is 404, / and /3 404.
  Nesting at "/" panics at start-up: "Nesting at the root is no longer supported. Use merge instead.")

## 6.2.13 2.9 Nested Routers with State (5:36)
- How do nested routers meet state? Shared text and shared counter stay as Extension layers on the top router;
  service1's closure is replaced by a handler that asks for `Extension<Arc<MyCounter>>`; service1's router does not
  add that layer. "Your first inclination may be that this won't work": with a State object that would be the case;
  but layers are added to Tower, not to the router, so they reach the nested routers too. "This is part of the reason
  why state exists": State is local to your service's router; extension data is shared.
- /1 keeps counting with the visitor counter: the layer is shared. Then a router-local state: `struct MyState(i32)`
  (a tuple type, "just going to store the number five"), `.with_state(Arc::new(MyState(5)))` inside service_one,
  handler takes `State(state)` and uses `state.0`, plus the global counter.
- You can add layers inside sub-routers; layers meant to be global go at the top: more obvious; don't intercept
  "somebody else's requests" with dependency injection. Keep shared state local to your API unless genuinely shared;
  then maybe a third module that both refer to; "if you need to change it, then you need to have a discussion".
- (note: course file simple_nested_state differs from the video (MyState { n } per service, no layers); the book
  rebuilds the video's version: / visitor 1, /1 "my state 5, visitor 2", /1 visitor 3, /2 "my state 2", / visitor 4:
  one counter for everyone, each service its own state.)

## 6.2.14 2.10 Calling Other Services (5:35)
- Sometimes a client too: a service that calls other web services while assembling its answer; same pattern as
  Foundations.
- Code: `Counter { count: AtomicUsize }` in an Arc as State; route /inc adds one and returns the previous value as
  `Json(current_value)` ("because usize is a primitive" nothing else needed). `cargo add reqwest -F json`.
- Handler: prints "Sending GET request", `reqwest::get("http://localhost:3001/inc").await.unwrap().json::<i32>()
  .await.unwrap()`; awaiting lets the rest run, throughput unaffected; `.json` parses the body ("I should probably
  really have both of those be usizes"); "Remote Counter: {current_count}". It calls itself over HTTP; normally the
  other service is elsewhere ("if you're both on the same machine it's probably quicker to just call the function").
- Run: Remote Counter 0; the console shows "Sending GET request" and "/inc service called". Other verbs: post, put,
  delete, same as Axum. reqwest is high performance and also uses hyper: no duplicated code, all async.
- (note: unchanged on axum 0.8.9 + reqwest 0.13: Remote Counter 0, 1, 2; /inc asked directly gives JSON `3`
  (application/json, 1 byte). Each round trip through "localhost" took 313-318 ms; the same handler calling
  127.0.0.1 took 1-11 ms. The server listens on 127.0.0.1 only; "localhost" also means ::1 (IPv6), where nobody
  listens. 300 ms fits hyper-util's happy-eyeballs wait before the second address is tried.)

## 6.2.15 2.11 Returning Status Codes (2:44)
- So far everything assumed success ("a nice positive thinking"). Errors happen: tell the client what went wrong,
  without leaking internal details, using HTTP's built-in status codes.
- `use axum::http::StatusCode`; `async fn handler() -> StatusCode { StatusCode::SERVICE_UNAVAILABLE }`. An enum of
  every status code, "including I'm a teapot ... never quite figured out what exactly it's for ... it's in the HTTP
  standard". Half the time you return service unavailable or internal server error, the 500s. Returning HTML is
  really status 200 in the header plus the content.
- (note: 503 with an empty body; /teapot 418, the raw status line "HTTP/1.1 418 I'm a teapot".)

## 6.2.16 2.12 Using IntoResponse and 2.13 Error Handling with IntoResponse (11:51)
- A function returning StatusCode always reports failure: no good path. StatusCode, Html, Json all implement Axum's
  trait `IntoResponse`; declare `-> impl IntoResponse` and return any of them.
- "Some unreachable code" returning two different types: Rust's strict typing: the type is fixed at compile time
  (not a dynamic language, no vtable lookups in a high-throughput service).
- Use Result: `Result<impl IntoResponse, StatusCode>` (a concrete type is fine too); Axum wraps StatusCode so it works
  as an error. `Err(StatusCode::SERVICE_UNAVAILABLE)` or `Ok(Json(42))`: "life, the universe and everything". Aligns
  the server with Rust's good path / bad path; different status codes for different errors; log the real cause
  (tracing, later) without leaking it.
- The `?` operator without anyhow or boxed errors: `map_err` to the server's error type. Example:
  `SystemTime::now().duration_since(UNIX_EPOCH)`: it is fallible ("this actually bit me recently": a process
  started at boot, before the clock was set); `.map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?`; several lines can
  go in the closure to log the event.
- `% 3` of the seconds, then `100u64.checked_div(seconds_wrapped)`: an Option, so `.ok_or(StatusCode::
  INTERNAL_SERVER_ERROR)?` ("and the lovely ok_or_else"). Fails every third second. `Ok(Json(divided))`.
- Run: 50, 100, internal server error.
- A tuple `(StatusCode, &'static str)` adds a message: "your clock is bad" / "you divided by 0" in the video (the
  course file says "Time went backwards!" / "Division by zero"). Human-readable text for the user, a status code,
  and a spot to log detail for the developer.
- (note: course file unchanged: /html, /json 32, /error 503. /maybe seven times half a second apart: second % 3 = 0
  gave 500 with an empty body, 1 gave 100, 2 gave 50; /verbose gave "Division by zero" with its 500. The two-type
  function is E0308 "`if` and `else` have incompatible types", expected `Html<&str>`, found `Json<{integer}>`.)

## 6.2.17 2.14 Quick Recap on Nesting, Making Calls and Responses (2:24)
- Routers bundle the application, offer State and extension layers; injectable into handlers; no lost safety; strong
  typing. Nest routers for multi-tenant services; reqwest to call other REST services; IntoResponse cleans up
  signatures; Result with a status code or (status, text) for the bad path; map_err to log and convert without
  losing `?` (no big blob of error handling every few lines). Next: middleware and your own layers.

## 6.2.18 2.15 Serving Static Content with Tower (4:52)
- Layers sat before the router in the diagram because a layer can act as a router. Tower's fallback service catches
  any route that did not match: a way to serve static HTML. tower-http "usually, if you use Tower and you're working
  on a web" has `ServeDir`. Mix dynamic content with static content (the UI people's React build, or simple HTML).
- `.route("/static", get(static_handler))` + `.fallback_service(ServeDir::new("web"))`. `cargo add tower-http -F fs`:
  tower-http gates everything behind feature flags (there is `full`, "quite unnecessary"). A folder `web` next to
  where it runs, holding demo.html (doctype, head, body, "demo" in big letters and in a paragraph). Loaded from disk,
  not embedded.
- /demo.html works: the route is built from the file name. /demo2.html fails: no 404 handler defined yet.
- (note: unchanged on tower-http 0.6: /demo.html 200 text/html (no charset, 118 bytes, the file as is); /demo2.html,
  /, /web/demo.html 404. Paths that climb out of web/ sent as raw bytes (`/../Cargo.toml`, `/..%2FCargo.toml`):
  404, the Cargo.toml next to web/ never served.)

## 6.2.19 2.16 Simple Header-Based Authentication (4:13)
- Headers are one of the most common ways to authenticate REST traffic: web tokens, or a token list, one per
  customer; the token is a secret, "a really big, glorified password", identifying the user and their rights, with no
  secret data inside.
- Back to the minimal demo; `tokio::spawn(make_request())`: a separate task ("usually on a separate thread, but
  that's not guaranteed"), the server carries on. `header_handler(headers: HeaderMap)`: if `x-request-id` is there,
  print it, else "x-request-id not found".
- make_request sleeps one second, then reqwest calls itself with header `x-request-id: 1234`, reads `.text()`, prints
  it: both ends shown. Commented out: "not found".
- Not ergonomic: 30 functions each checking the header. A layer.
- (note: unchanged: the server prints "x-request-id: 1234"; asked from outside with "bad" it says "x-request-id:
  bad" with 200: the handler shows it, it checks nothing.)

## 6.2.20 2.17 Simple Header-Based Auth with Middleware (8:02)
- Middleware to intercept the request, check the header, refuse. `.route_layer(middleware::from_fn(auth))`: "the
  slightly cryptic syntax": build a Tower layer around my function; Tower does the boilerplate.
- make_request sends 1234, then "bad".
- Middleware pattern: zero or more extractors (HeaderMap works here too), the `Request` (Hyper's whole request),
  and last `next: Next` (built on a "complicated type called BoxCloneService"; don't worry yet). Layers run in order;
  each gets the next one from Axum; you never call other layers by name.
- Header present and equal to "1234" (no passwords in source in real life: "an example, not a production piece of
  software") -> `Ok(next.run(req).await)`: the whole request passed down the chain, awaited (in the real world a
  database or Redis lookup). Otherwise `Err((StatusCode::UNAUTHORIZED, "invalid header".to_string()))`.
- Run: 1234 shows the id; "bad" never reaches the handler: "invalid header". No header: also invalid (the TODO in
  the file is already true). About 10 lines; everything under that router is protected. Public parts go in another
  router without the layer, combined.
- (note: unchanged: 1234 -> 200, bad -> 401 "invalid header", none -> 401. `route_layer` runs only for routes that
  matched: /nothing-here is 404 with or without the header. The same guard with `.layer`: /nothing-here with 1234
  is 404, without a header 401: the guard runs before the router finds there is no such page.)

## 6.2.21 2.18 Middleware Auth with Injection (5:53)
- Middleware can inject data: valid or not, then "what rights do I have?"; another layer can take that data;
  extractors pull it out. A layer cake: security, accounts and the API's real work split between people.
- `#[derive(Clone)] struct AuthHeader { id: String }`: clonable because it is cloned into the handler; no Arc this
  time: an individual message per request, freed when done ("be careful not to send hundreds of megabytes").
- `mut req: Request`: you own the request (moved to you), so mark it mutable and change it; changes persist to the
  next layer. `req.extensions_mut().insert(AuthHeader { id })`, then `next.run(req).await`.
- Handler: `Extension(auth): Extension<AuthHeader>` -> "x-request-id: {auth.id}": no header map or auth code in it.
- Layers also work on output. Whatever layers are attached to a route run for everything in it: divide routers so
  expensive or irrelevant layers are not called.
- (note: unchanged: 1234 -> 200 "x-request-id: 1234" (from the injected value), bad and none -> 401.)

## 6.2.22 2.19 Selectively Applying Layers (2:17)
- Not every layer across the whole service. Nest adds a URL prefix; sometimes one URL pattern combines several
  routers: `merge`.
- Two routers with the same route: "it won't let you make this mistake". With /other: merge pulls them together (nest
  applies a stub, merge does not). / Hello World, /other Hello World 2. The basic pattern for protected and public
  parts on the same base URLs.
- (note: the clash on 0.8.9 panics at start-up: "Overlapping method route. Handler for `GET /` already exists". The
  public/private pattern run for real: / public 200; /secret 401 without the header, 200 with 1234; /nothing-here
  404.)

## 6.2.23 2.20 Router Layers (7:05)
- Layers also change responses on the way out. tower-http's `CompressionLayer` if no Apache or nginx sits in
  front. `cargo add tower-http -F compression-full`: every compression browsers support ("most of them these days use
  Brotli", older ones deflate or gzip).
- The handler embeds War and Peace (Project Gutenberg, `include_str!`) as Html ("I admit I have not read all of
  it"). In the browser's developer tools: 1.87 MB, only ~600 KB transferred.
- More tower-http layers: `CorsLayer` (cross-origin restriction; "it can also be quite the pain"):
  `allow_methods([GET, POST])`, `allow_origin(Any)`; tower's `ConcurrencyLimitLayer::new(100)`: never more than 100
  at once (10, 1000, whatever works). Also timeouts, rate limits, load balancing, metrics and tracing.
- A response layer is written like a request layer ("replace request with response"): modify on the way out, even
  turn it into an error if it holds secret data.
- `ServiceBuilder::new().layer(...).layer(...).layer(...)` bundles layers; the router takes `service.into_inner()`;
  e.g. "my default service layer".
- (note: course files unchanged on tower-http 0.6 / tower 0.5. War and Peace is 1,905,694 bytes; gzip 698,902;
  deflate 698,890; br 644,307; zstd 673,443; asked "gzip, br, zstd" the layer picked zstd, not the smallest (br).
  Every reply carries `vary: accept-encoding`. CORS preflight (OPTIONS with an Origin) answered 200 with
  `access-control-allow-origin: *` and `access-control-allow-methods: GET,POST`.)
- (note: ConcurrencyLimitLayer::new(2) on the router with a 1-second handler: six requests at the same moment all
  came back after 1.0-1.1 s, three runs: the limit never held. GlobalConcurrencyLimitLayer::new(2): 1, 1, 2, 2, 3, 3
  seconds, three runs. tower 0.5.3's own docs: ConcurrencyLimitLayer "enforces a per-service concurrency limit"
  (each time the layer is applied it makes a new semaphore); GlobalConcurrencyLimitLayer's semaphore "can be shared
  across multiple services". So Axum built more than one layered service for these six requests. The course's
  ServiceBuilder with ConcurrencyLimitLayer::new(100) is the same plain layer.)
- (note: a response-side middleware, `next.run(req).await` first, then `headers_mut().insert(...)`: the reply came
  back with `x-served-by: rcnc-counter-1`.)

## 6.2.24 2.21 Layer Recap (1:58)
- A router per application or part; nest several; merge routers so parts of one URL space get different layers;
  a modular monolith: each service produces a router, pulled in at the top, no reaching into another team's work.
  State and extension layers; reqwest to call services; IntoResponse; status codes with or without a description;
  your own middleware for token auth; tower and tower-http for compression, timeouts, CORS, rate and concurrency
  limits. "I've used this stack in production many times now ... very robust and very solid and very fast."
