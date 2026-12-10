# Book 26 notes: Rust as a Service, lessons 5.0-5.4 + 6.0-6.12 (items 6.5.1-6.5.5, 6.6.1-6.6.12)

Teacher: Herbert Wolverson. Captures `ardan/capture/6.5.2` ... `6.6.12` (1.75x, audio, transcribed). Text pages 6.5.1
and 6.6.1 read. Course code `ardan/ArdanRustService/code/config/*` (dotenvy 0.15.7, config 0.13, axum 0.7, reqwest
0.11, clap 4.4) and `grpc/*` (tonic 0.10, prost 0.12, tonic-build 0.10). Real runs: `code/ws_run.py`, outputs
`code/*.out`. Today: dotenvy 0.15.7, config 0.15.26, clap 4.6.6, axum 0.8.9, reqwest 0.13, async-trait 0.1.92,
tonic 0.14.2 + tonic-prost 0.14.5 + tonic-prost-build 0.14.9, prost 0.14.6, tokio-stream 0.1.19 (downloads at the
student's word, 2026-12-10 "Run bye rituals and proceed to book26"). No Ardan gate this time: Modules 3-4 were
already complete from the Book 25 capture playback. No ticks.

## 6.5.1 5.0 Handling Service Configuration (text)
- Configuration in a service world is complicated. Sources: environment variables (very common, often required in
  Kubernetes and Docker), configuration files, HTTP (some orchestration systems hand out configuration that way),
  the command line (also for bootstrapping, e.g. adding the first users of an auth stack).
- Services need their active configuration during setup and at run time; in a modular monolith each service may
  handle much of its own configuration.

## 6.5.2 5.1 Environment Variables with .env (8:34)
- Intro (same as the text): hopefully not much hard-coded, never your secrets in the code. Environment variables:
  e.g. a cluster where the database is only reachable by a name that changes per environment; Docker / the cluster
  feeds the right variable in as part of DevOps.
- Files: local or shared over the network. HTTP: unified management by orchestration systems ("that gets
  complicated too, but worth knowing"). Command line: for small services; e.g. a flag to create the first admin user
  instead of defaulting to admin/admin; or "run the server, but only listen on this IP".
- Configuration at run time: in a modular monolith each part has its own config; "don't rebuild the Windows
  Registry", a giant configuration for everything. Cleaner if each service manages its own config, especially when
  the people who build a service also operate it.
- Convention in Docker, Rust and other service environments: files named `.env` hold environment variables, so you
  don't type a giant string of variables on every run.
- Crate `dotenvy`. There is also `dotenv`, which works the same way but is no longer maintained; dotenvy took over,
  slightly cleaned up and modernised. "Tiny dependency, you could write it in an hour, but everyone uses this one."
- `let _ = dotenvy::dotenv();`: ignore the result: it is fine if there is no .env, the variable may be set anyway.
- dotenv() looks in the current directory "and parent folders"; a file named .env with lines NAME=something sets
  each as an environment variable.
- `std::env::var("TESTVAR")`, "acts like a hash map ... gives you an option". (note: it returns a
  `Result<String, VarError>`, not an Option; the `unwrap_or_else(|_| ...)` closure takes the error.)
- If the setting must be present: unwrap/expect with a message "you must set TESTVAR". Else a default with
  `unwrap_or_else(|_| "default".to_string())`.
- Runs: nothing set -> `default`; `TESTVAR=hello cargo run` -> `hello`; a .env with "TESTVAR=from file" ->
  "it's loaded ... you got it from the file". "The absolute basics."
- (note, real runs `envfile_run`: the .env line as said, `TESTVAR=from file`, gives `default` on dotenvy 0.15.7:
  an unquoted value with a space does not parse, `Error parsing line: 'from file', error at line index: 5`, and the
  course's `let _ =` hides the error. In quotes, `TESTVAR="from file"`, it loads (a # comment after it is fine). A
  variable already set wins over the .env (dotenv() never overwrites). From two folders deeper the parent's .env is
  found.)

## 6.5.3 5.2 The Config Crate (11:38)
- One variable per setting overwhelms you fast; don't write a clever system that lists them all: crate `config`
  "takes care of most of the needs you will ever have". cargo add config, default features.
- Feature flags: async (to fetch configuration from elsewhere, see HTTP), case conversion (a variable set lower or
  upper case still works), file formats JSON, RON, TOML, YAML (and more): it doesn't care which you use.
- Builder pattern: `Config::builder()`, start from a clean slate, add a list of sources.
- `.add_source(config::File::with_name("settings").required(false))`: a file called settings in any supported
  format; not required, so with no file it carries on. required(true) is the default.
- `.add_source(config::Environment::with_prefix("APP"))`: every variable starting `APP_` is loaded as a setting
  (APP_DATABASE = database URL, APP_TEST...). Prefixes keep modules of a bigger system from stomping on each
  other's names.
- `.build()` assembles the sources and returns a Result: unwrap (loading settings is critical). It gives a reader,
  not the settings.
- `settings_reader.try_deserialize::<HashMap<String, String>>()`: maps whatever was found into the type you give
  (turbofish); unwrap, it may not fit. A HashMap is a good start to see what arrives; a struct is the strong way
  (field names without the prefix).
- Runs: no variables -> `{}` ("quite a lot of dependencies: every file format"); `TEST=test` -> still `{}`;
  `APP_TEST=...` -> a setting `test`; more variables -> more keys; .env works too; a settings.toml with
  `test_toml = "from toml"` -> both ("we're still getting test from file because I left the .env").
- TOML: "Tom's own markup language", the near universal standard for Rust programs, "reminds me of the old Windows
  INI files".
- Strong typing: `cargo add serde -F derive`; `#[derive(Debug, Deserialize)] struct MyConfig { test_toml: String,
  test: String }`; replace the HashMap with MyConfig. It doesn't matter where a value comes from (variable, .env,
  file): it all ends in one struct.
- Nesting: same rules as any serde struct; a field `network_config: NetworkConfig` lines up with a TOML heading
  `[network_config]`.
- His habit: strongly typed, plus a `validation` function at the end that checks what was received before the
  program continues.
- (real runs `config_run`: as in the video, `{}`, `{}`, `{"test": "test"}`, two keys; .env + settings.toml ->
  `{"test_toml": "from toml", "test": "from_file"}`. The same key from a variable as well -> the variable wins (added
  later). MyConfig printed. Missing `test` -> panic `missing configuration field "test"`. A number `test = 42` into
  HashMap<String, String> -> `"42"` (config turns it into a string). A `[network_config]` section into the flat
  HashMap -> panic `invalid type: map, expected a string for key network_config`; into the nested struct it works.
  port = 70000 into u16 -> `invalid type: 64-bit unsigned integer 70000, expected an unsigned 16 bit integer for key
  network_config.port`. port 80 passes serde and is caught by our validate(). A variable named
  `APP_NETWORK_CONFIG.PORT` reaches inside the section.)

## 6.5.4 5.3 Loading Config via HTTP (7:16)
- More complicated: async requests, and a web server somewhere that feeds the configuration.
- The config crate gives most of it but not all: "they haven't implemented the HTTP protocol themselves", you
  write a bridge with reqwest.
- Crates: config, tokio (full: an async client needs a runtime), axum, reqwest (with JSON), and async-trait.
- async-trait: a workaround because earlier Rust did not support async functions in traits; "the compiler now does,
  but support is a little unfinished, the full version should come in the next couple of months". (note: async fn
  in traits is stable since Rust 1.75, December 2023; config 0.15 still declares AsyncSource with #[async_trait], so
  the crate is still needed here: the course file builds unchanged.)
- main: `tokio::spawn(load_settings())` (a task, usually on another thread; spawn_local if it must not cross
  threads), then the test server: an Axum router whose root GET returns `test_setting = "test"` (he says JSON; it is
  a TOML line), bound to localhost 3001.
- load_settings: sleeps 1 s so the web server has started, then the previous program plus
  `.add_async_source(HttpSource { uri: "http://localhost:3001/", format: FileFormat::Toml })`, `.build().await`.
- HttpSource: "the bad news: you implement it yourself. Good news: cut and paste, I use the same one every time".
  `impl AsyncSource for HttpSource` with `async fn collect`: reqwest get, text, the format's parse into the map.
- Errors: `ConfigError::Foreign(Box::new(e))`: the Box<dyn Error> idea from Foundations, wrapped in their enum so
  native and foreign errors share one type. "Clever, not the most readable."
- Run: an amalgamation: test_setting from the web, test from the .env, test_toml from the settings file.
- The order of the sources decides who wins: environment first then file = the file overrides the environment.
- (real runs `http_run`: `{"test_setting": "test"}` 1.5 s after the start (the 1 s sleep + localhost trying ::1
  first). With settings.toml and APP_ variables that also set test_setting -> `{"test_setting": "test", "test_toml":
  "from toml", "test": "from_env"}`: the HTTP source, added last, wins.)

## 6.5.5 5.4 CLI configuration with Clap (10:07)
- Clap was used in Foundations; the de facto standard for command line parsing in Rust. Two ways: derive
  (Foundations: enums and structs, decorated) and the builder (this time, procedurally). Same result.
- cargo add clap, default features: color, error context, help, std (can work without the standard library),
  suggestions (mistype a parameter and it suggests the similar one), usage.
- Clap is at heart a pattern matcher: `let matches = Command::new("simple_http_server").version("0.1.0")
  .author("Herbert").subcommand(Command::new("serve").about("Starts the server").arg(...).arg(...)).get_matches()`.
  A cargo feature could pull the version from Cargo.toml; not used.
- Arg "address": short 'a', long "address", value_name, help. Bind to 0.0.0.0 or `::` (IPv6) if you want.
  Arg "port": also `.value_parser(value_parser!(u16))`: clap parses, and an invalid u16 errors out before your
  program sees it. Same binary in several containers: different ports and addresses.
- `get_matches()` reads the arguments into a map; `matches.subcommand_matches("serve")` -> Some(args) or None.
  `get_one("address").cloned().unwrap_or("127.0.0.1".to_string())`; port `*matches.get_one("port").unwrap_or(&3001)`.
  No serve: print "Run with --help for details".
- serve(): the familiar Axum router; he fixes the listening println to show the real address.
- Runs: `cargo run -- --help` (the double dash passes arguments past cargo); `serve` -> listening on 3001;
  `serve --help`; `serve -a 0.0.0.0 -p 3002` -> "the Mac firewall complains", now any computer on the office
  network can connect.
- Advice: .env + config for flexible sources; each router its own prefix and settings file name; HTTP config
  rarely; wrap the server launch in clap for deployment flexibility; or just put address and port in config. "Rust
  is about minimising boilerplate; that's why I grumble every time I find some."
- (real runs `clap_run`: --help shows no author line (the default template leaves it out); --version prints
  `simple_http_server 0.1.0` (the Command name), Usage shows `config_clap.exe`; `-p 70000` -> `70000 is not in
  0..=65535`, exit code 2; `--port abc` -> `invalid digit found in string`; `srve` -> tip `serve`; `--prot` -> tip
  `--port`. On Windows the 0.0.0.0 bind brought up a Windows Security (firewall) window, like the video's Mac.)

## 6.6.1 6.0 gRPC (text)
- Many REST APIs look like remote procedure calls. A full reqwest handler and shared data types works but is
  laborious, more so for clients in other languages. Google invented gRPC: protobuf defines the protocol, framework
  code is generated. Rust is not on the officially blessed list yet; the Tokio team built tonic.

## 6.6.2 6.1 Hello Tonic (6:34)
- Recap: Axum, Tokio, config, tracing, layers, state + Foundations' databases = big functional services. Most
  services he meets are REST, but not every API: many use gRPC / protobufs.
- APIs that look like procedure calls running remotely (across a data center): Google Remote Procedure Call.
  Writing a full request handler for little calls is inefficient; better keep one connection and pass data back
  and forth.
- "gRPC these days uses HTTP2. That's actually UDP, although UDP pretending to be TCP." (note: HTTP/2 runs on
  TCP; it is HTTP/3 that runs on QUIC over UDP. The tonic server's request extensions in `tonic_run` say
  `TcpConnectInfo`, and `trace_run` shows the h2 crate's HTTP/2 frames.)
- Tonic is from the Tokio people, the cousin of Axum and Tower. "It doesn't need hyper because it's not using
  HTTP as the basis." (note: tonic 0.14 is built on hyper and h2, and its router is axum's: every request in
  `tonic_run` carries `axum::routing::url_params::UrlParams`.)
- Protobuf: a well defined standard for describing a protocol, compiled into many languages, so client or server
  come quickly. Often the .proto file IS the documentation (no big Swagger/Redoc), plus notes.
- New project, folder `proto`, file `hello.proto`: `syntax = "proto3";` (the current standard, what tonic uses),
  `package hello;`, `service Greeter { rpc SayHello (HelloRequest) returns (HelloReply); }`. C-like semicolons.
- Messages = structures serialised over the wire; an efficient binary serialisation, "certainly more efficient
  than JSON". `message HelloRequest { string name = 1; }`, `message HelloReply { string message = 1; }`.
  "= 1 specifies that it is required and it's the first field." (note: in proto3 the number is the field's tag on
  the wire; nothing is required: an empty name is simply not sent. `tonic_wire`: `HelloRequest { name: "Tonic" }`
  = 7 bytes `0a 05 54 6f 6e 69 63` (tag 1 + type, length 5, the letters), `name: ""` = 0 bytes. The same in JSON,
  `{"name":"Tonic"}`, is 16 bytes.)
- Arrays and lists are supported; kept simple. "Congratulations, you have defined your first protocol."

## 6.6.3 6.2 Hello Tonic - Project Definition and Build (8:25)
- To compile a .proto you need the protobuf compiler installed: Linux `apt install protobuf` (Debian/Ubuntu),
  otherwise a package called protobuf, or download from the protobuf site (URL in the curriculum). He is on a
  MacBook Air M1: `brew install protobuf` ("took a while").
- Cargo.toml done the tonic guide's way, to keep the example self-contained: package hello_tonic with two `[[bin]]`
  sections, helloworld-server (src/server.rs) and helloworld-client (src/client.rs), instead of main.rs. More than
  one program in one Cargo project. Live systems usually separate client and server.
- Dependencies: tokio (all async; gRPC fits async, mostly waiting on remote calls; heavy threaded work can still
  go through spawn_blocking or channels; "tonic really wouldn't work very well without async"); tonic (the gRPC
  system); prost ("a protobuf structure compiler ... effectively a lexer for protobuf"); build dependency
  tonic-build: finds your protocol, calls the compiler, uses prost to generate the tonic code.
- build.rs next to Cargo.toml: any project may have one; it runs first on cargo build / cargo run; your chance to
  generate things. Here: `tonic_build::compile_protos("proto/hello.proto")?; Ok(())`.
- "This builds quite a few dependencies ... most will be stripped out by tree shaking. Compiling protobuf is quite
  a task." First build: error "could not find src/client.rs and src/server.rs" (not written yet) but build.rs ran.
- hello.rs lands in a build folder whose path changes ("each build gets a unique ID"); he found it with find:
  294 lines of Rust generated for you.
- Generated: module greeter_client, a GreeterClient struct holding a channel ("RPC is designed for you to stay
  connected, and channels are built into Rust ... the built-in channel syntax"), endpoint building, compression
  encodings (compress messages above a certain size), a say_hello function: "glad I didn't type all this".
  Module greeter_server: the server side stub as a trait using async_trait; you implement it; prost and tonic make
  no assumptions about what your code does. tonic::codegen::Service: tonic also uses Tower services, so Axum
  style layers work later.
- (notes: today `tonic_build::compile_protos` is gone: tonic 0.14 moved prost code generation into the new crates
  tonic-prost-build (build) and tonic-prost (run time); the course build.rs on tonic-build 0.14 = E0425
  `tonic_course`. Changing the line to `tonic_prost_build::compile_protos` and adding tonic-prost builds everything.
  protoc here: libprotoc 36.0, installed earlier. `tonic_deps`: 91 crates in all, 67 in the program, 24 only for
  generating code (build dependencies never reach the program; that, not tree shaking, is why). `tonic_generated`:
  301 lines from the 14-line hello.proto; `#[async_trait]` still sits above `pub trait Greeter`. tonic's Channel is
  an HTTP/2 connection (tonic::transport::Channel), not a std/tokio channel. Compression is off unless asked for
  (send_compressed/accept_compressed): the replies in `tonic_run` carry no grpc-encoding header.)

## 6.6.4 6.3 Hello Tonic - The Server (8:28)
- Rename main.rs to server.rs; an empty client.rs so the build and rust-analyzer don't complain.
- `use tonic::{transport::Server, Request, Response, Status};`: request in, response out, status = worked or not,
  like Axum.
- Including generated code: Rust macros can include a file (like #include in C/C++); tonic wraps it:
  `pub mod hello_world { tonic::include_proto!("hello"); }`. Keep it in a module so your namespace doesn't explode.
- `use hello_world::greeter_server::{Greeter, GreeterServer}; use hello_world::{HelloReply, HelloRequest};`:
  whatever the service is called, it creates <Name>Server.
- `#[derive(Debug, Default)] pub struct MyGreeter {}`: the holder the trait is implemented on, "effectively the
  base class".
- `#[tonic::async_trait]`: "at the time of writing Rust had only just stabilised async traits; very little of the
  ecosystem has caught up; most likely you won't use async traits without a helper crate until the next edition".
  (note: the 2024 edition came and tonic 0.14 still generates #[async_trait] traits.)
- `async fn say_hello(&self, request: Request<HelloRequest>) -> Result<Response<HelloReply>, Status>`: the IDE
  fills the signature; it must match exactly.
- Body: println "Got a request: {:?}"; `HelloReply { message: format!("Hello {}!", request.into_inner().name)
  .into() }`; into_inner gets past the wrapping to the plain struct; ".into() because message wraps the string a
  little ... actually we could probably drop that into". (note: the field is a plain String; `tonic_clippy`:
  `useless conversion to the same type: std::string::String`.)
- `Ok(Response::new(reply))`. "The 200-odd lines generated take care of all the network pain."
- main: `let addr = "[::1]:50051".parse()?;` "IPv6, which will also listen on localhost on IPv4"; 50051 because
  nothing else used it. `MyGreeter::default()`. `Server::builder().add_service(GreeterServer::new(greeter))
  .serve(addr).await?`; awaiting keeps the server running; tokio::spawn it if you want to do other things.
  (note: `tonic_ipv4`: with the server on [::1], a connection to [::1]:50051 is accepted and one to
  127.0.0.1:50051 is refused after 2 s: [::1] is IPv6 loopback only. To take both, bind `[::]` or `0.0.0.0`.)

## 6.6.5 6.4 Hello Tonic - The Client (5:03)
- client.rs: the same `pub mod hello_world { tonic::include_proto!("hello"); }`; use GreeterClient and
  HelloRequest.
- `let mut client = GreeterClient::connect("http://[::1]:50051").await?;`: mutable because it keeps state;
  connect may fail (no server) and returns an error.
- `tonic::Request::new(HelloRequest { name: "Tonic".into() })`; `client.say_hello(request).await?`: "treat it like
  a local object" even though it goes through a channel and the network, "which will default to HTTP2"; await so
  other tasks run while you wait.
- "21 lines of code to create a compressed HTTP2 connection to a server which could be anywhere, run a function
  remotely, bring the reply back."
- Two terminals: `cargo run --bin helloworld-server`, then `cargo run --bin helloworld-client`. The response shows
  metadata (content-type application/grpc, date, grpc-status 0 = worked), message HelloReply "Hello Tonic!",
  extensions (none). Server: "Got a request", metadata, user-agent tonic, the message.
- "21 lines of client and 40 of server: a really high performance gRPC system ... often a lot faster than making
  a full REST request over and over if you're doing RPC-style data."
- (real runs `tonic_run`: the same lines; the server's extensions name `TcpConnectInfo` and axum's `UrlParams`.
  `tonic_noserver`: `tcp connect error ... (os error 10061)`, exit code 1. `speed_run` (release, loopback, 2000
  calls): one after another REST + JSON (HTTP/1.1 keep-alive) was faster than gRPC; 2000 at once gRPC over one
  HTTP/2 connection was about three times faster.)

## 6.6.6 6.5 gRPC Streaming and 6.6 Protocol Definition (4:18)
- The real strength of gRPC over REST: streaming large amounts of data and continuous work on results, e.g.
  progressively filling markers on a map (Google does), a generator doing maths and sending replies as they come.
  Streams go either way: server to client or client to server. Built right in; tonic models it nicely.
- New package tonic_stream, the same bin layout (client and server in one project, "tidy in the repo"). Same
  dependencies plus tokio-stream: streaming helpers, e.g. iterators to streams, less boilerplate, helpful macros.
- streaming.proto: `syntax = "proto3"; package streaming; service streaming { rpc Squares(Start) returns (stream
  Square); }`: "returns, and this is different, a stream": messages keep coming until it says it's done.
  `message Start { int32 n = 1; }` ("normally use a better name"), `message Square { int32 n = 1; }`.
- build.rs: the same, compiling streaming.proto. Generated "around 309 lines": structs Start and Square, the
  client, compression support, the server, the async traits.

## 6.6.7 6.7 gRPC Streaming - The Server (5:03)
- server.rs: the same boilerplate (Server, Request, Response, Status) plus `tokio_stream::wrappers::ReceiverStream`:
  a convenient wrapper for a tonic stream.
- `pub struct StreamingService {}`; `#[tonic::async_trait] impl Streaming for StreamingService`.
- `type SquaresStream = ReceiverStream<Result<Square, Status>>;`: streams are strongly typed: a Square or an
  error code.
- `async fn squares(&self, request: Request<Start>) -> Result<Response<Self::SquaresStream>, Status>`: the trait
  fixes the signature; the IDE fills it.
- Closer to Foundations' own TCP server: the connection stays open until we finish.
- `let (tx, rx) = tokio::sync::mpsc::channel(4);`: bounded, 4 items at a time, "so you can't flood a ton of
  requests in, have the server run out of memory and crash".
- `tokio::spawn(async move { for i in 0..request.into_inner().n { tx.send(Ok(Square { n: i * i })).await.unwrap();
  } })`: its own task, serving as long as the stream lives; when the loop ends the last sender drops, the channel
  closes, and that closes the stream.
- `Ok(Response::new(ReceiverStream::new(rx)))`: the client gets the receiving end and reads the answers as the
  maths is done.
- main: `[::1]:10000`, print "Square Server listening on", `StreamingServer::new(StreamingService {})`, serve,
  await.
- (real run `stream_quit`: a client that asks for 1000 squares, reads 3 and hangs up makes the server task panic:
  `called Result::unwrap() on an Err value: SendError { .. }` at the `tx.send(..).await.unwrap()`. Only that task
  dies: the ordinary client straight after still gets its 45 results. The bound of 4 also means the server works
  only 4 squares ahead of a slow reader.)

## 6.6.8 6.8 gRPC Streaming - The Client (3:24)
- client.rs: `pub mod streaming { tonic::include_proto!("streaming"); }`, `StreamingClient::connect(
  "http://[::1]:10000").await.unwrap()`.
- "Loop 10 times and request squares up to 10": many requests without paying for a new TCP connection each time.
  `for n in 1..10`: `tonic::Request::new(Start { n })`, `client.squares(request).await.unwrap().into_inner()` (past
  the headers to the stream), `while let Some(result) = stream.message().await.unwrap()`: Some = a message, None =
  the stream is finished; print.
- "16 lines of code" for a streaming client. Two windows: server on 10000, then the client: requests up to 8, up
  to 7 ... each result printed.
- Uses: progressively resolving data on the server, mapping, rendering complex graphics bit by bit, filling a
  dashboard, metrics.
- (note: `1..10` stops before 10: 9 requests (1 to 9) and 45 results in `stream_run`; the server prints one
  "Got a request" per request, all over one connection.)

## 6.6.9 6.9 Recap So Far (1:36)
- Protobuf is a widely shared standard: to consume an existing protocol, fetch the .proto, put it in place, hook it
  to the build, and the client or server needs little code. You can also stream across client-server boundaries.
- Warning: tonic is quite new and under development; Axum is mature. Tonic is likely to change a little; he will
  try to keep the repo up to date; the basic outline probably won't change much, details may.
- Pin tonic to exactly the version you use (`=`), and upgrade in a test environment first, before you "cargo run
  and discover that things broke".
- (note: it did change: tonic 0.10 -> 0.14 moved the prost code generator out (tonic-prost-build, tonic-prost);
  the outline (proto, build.rs, include_proto!, the generated traits) stayed exactly as he said.)

## 6.6.10 6.10 Authentication (8:09)
- Like Axum, layers can share information and intercept data on the way through. But the gRPC protocol has
  authentication built in: if it can be adapted to your needs, better use it than write your own.
- The say-hello example, unmodified: proto (Greeter, SayHello, HelloRequest, HelloReply; package tonic_auth), the
  server's Greeter impl untouched. One new function, check_auth (from the tonic documentation's tutorial, "very easy
  to follow").
- `fn check_auth(req: Request<()>) -> Result<Request<()>, Status>`: like an Axum layer; tonic calls them
  interceptors; a request passes one interceptor and goes on to the next, like Tower/Axum layers, following the
  gRPC standards. `()`: "the type doesn't really matter".
- `MetadataValue`: tonic's type for the headers travelling with the data. `let token: MetadataValue<_> = "Bearer
  some-secret-token".parse().unwrap();` ("no one will ever guess that"). `match req.metadata().get("authorization")
  { Some(t) if token == t => Ok(req), _ => Err(Status::unauthenticated("No valid auth token")) }`.
- Enable it: `GreeterServer::with_interceptor(greeter, check_auth)` instead of new; several interceptors possible;
  then add_service as before. Like Axum, several services in one server; "not really URL based, so no nesting and
  long URLs".
- Client: build the channel by hand: `Channel::from_static("http://[::1]:50051").connect().await?` (normally hidden
  in the client constructor); the same token; `GreeterClient::with_interceptor(channel, move |mut req:
  Request<()>| { req.metadata_mut().insert("authorization", token.clone()); Ok(req) })`: a closure that runs on
  every outgoing request: write the auth code once. Using the client stays the same.
- Runs: auth server, auth client: a response; the server's metadata shows authorization: Bearer some-secret-token.
  Take the insert out of the client: `Error: Status unauthenticated, "No valid auth token"`.
- (real runs `auth_run`: the same three outcomes, plus a wrong token -> Unauthenticated, and the hello client (proto
  package `hello`) against this server -> `Unimplemented`: the package name is part of the call's path
  (/hello.Greeter/SayHello is not /tonic_auth.Greeter/SayHello). The server prints the token in clear text, and the
  channel is plain `http://`: anyone on the path can read it; a real token wants TLS.)

## 6.6.11 6.11 Tracing (4:01)
- Everything about tracing still applies: logs, structured logs, OpenTelemetry. Instrument gRPC with spans; send
  them to OpenTelemetry or the screen.
- The hello tonic greeter; main: tracing_subscriber::fmt with max level DEBUG, compact, file, line numbers, thread
  ids, target off, span events CLOSE, set as global default: "nothing changed from the end of the tracing section".
- New: `Server::builder().trace_fn(|_| tracing::info_span!("hello_server"))`: built into tonic, a span around the
  server's handling. On the Greeter impl only `#[tracing::instrument]` added; println!s could become info!/debug!.
- Run: the client is unchanged; the server shows say_hello with busy/idle time (the instrument), and because of
  trace_fn and "tonic already emitting trace events", complete debug information about the connection: window size,
  frame size, headers. "Extremely thorough"; that is why you rarely print at debug level. Tame it for production or
  you get huge log files nobody reads. Tracing works in sync and async Rust.
- (real run `trace_run`: 12 DEBUG lines for one call, all from the h2 crate (`<registry>\h2-0.4.20\...`: the HTTP/2
  frames Settings, WindowUpdate, Headers, Data), then `hello_server:say_hello: close time.busy=30.8µs` and
  `hello_server: close time.busy=301µs`. Note for the runner: a port check before the client shows up in this log as
  a connection "forcibly closed by the remote host", so this run waits 2 s instead.)

## 6.6.12 6.12 When to use gRPC (2:56)
- Recap: server, client, protocol, generated Rust ("takes away most of the tedium"), authentication, streaming or
  single calls, tracing: the same logging and telemetry options as Axum.
- When gRPC, when REST? REST: the huge advantage that the vast majority use it. JSON is chatty ("better than XML")
  and not a compact binary protocol, but REST APIs are well documented (Swagger, Redoc): find another group's API
  and be running in no time. REST is the lingua franca.
- gRPC: tight procedure calls when you really optimise: compressed data, overall performance, low latency, "eliding
  the cost you get from REST of making new connections every time". "A busy web page with 30 images makes 30
  different connections, all short-lived"; gRPC fixes that.
- gRPC costs a little more programming time and saves execution time; it suits streaming (stream changes to a
  dashboard instead of asking again and again). Both are good standards; pick what fits your enterprise.
- (real run `speed_run`, release build, loopback, 2000 calls: one after another REST + JSON (reqwest keeps its
  HTTP/1.1 connection alive, so no new connection per call) was faster than gRPC; 2000 at once gRPC was about three
  times faster: all calls share one HTTP/2 connection. Request bodies 7 bytes (protobuf) and 16 (JSON). So the win
  is many calls in flight and streaming, not one call.)
