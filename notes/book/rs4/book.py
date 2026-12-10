"""The Settings Binder and the Radio Room: Book 26. Rust as a Service (Part 6), lessons 5.0-5.4 and 6.0-6.12: .env
files, the config crate, configuration over HTTP, clap, gRPC with tonic: the protocol file, the build, server,
client, streaming, authentication, tracing, when to use it (items 6.5.1-6.5.5, 6.6.1-6.6.12).

Source: the captured videos 6.5.2-6.5.5, 6.6.2-6.6.12 and text pages 6.5.1, 6.6.1 (every detail in notes.md). Every
output box is a real run on this PC: python notes/book/rs4/code/ws_run.py (dotenvy 0.15.7, config 0.15.26, clap 4.6,
axum 0.8.9, reqwest 0.13, tonic 0.14.2 with tonic-prost, prost 0.14.6, protoc 36).
Build: python notes/book/rs4/book.py
"""
import html
import pathlib
import re
import statistics
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, svg, text  # noqa: E402

b = Book("The Settings Binder and the Radio Room - Rust as a Service, lessons 5.0-6.12", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "26_rust_as_a_service_settings_radio.pdf"
WS = HERE / "code" / "ws"


def k(s):
    return f"<code>{E(s)}</code>"


def _rows(path):
    return (WS / path).read_text(encoding="utf-8").rstrip("\n").splitlines()


def src(path, first=1, last=None, label=None):
    """Lines first..last of a file under ws/; last=None means up to the first line that is exactly '}'."""
    rows = _rows(path)
    if last is None:
        last = next(i for i in range(first, len(rows) + 1) if rows[i - 1] == "}")
    part = rows[first - 1:last]
    lbl = label or f"WRITTEN ({path.split('/')[-1]}, lines {first}-{last})"
    return f'<div class="lbl">{E(lbl)}</div><div class="code">{E(chr(10).join(part))}</div>'


def line_of(path, pat):
    return next(i for i, r in enumerate(_rows(path), 1) if re.search(pat, r))


def outbox(name, label="THE MACHINE SAYS (real run)", first=None, last=None):
    rows = b.out_text(name).splitlines()
    if first or last:
        rows = rows[(first or 1) - 1:last]
    rows = [r for r in rows if not re.fullmatch(r"\s*\|?\s*", r)]
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


def compiler(name, first=None, last=None):
    return outbox(name, "THE COMPILER SAYS (real run)", first, last)


def box_of(rows, label="THE MACHINE SAYS (real run)"):
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


def lines_between(name, start, end=None):
    rows = b.out_text(name).splitlines()
    i = next(n for n, r in enumerate(rows) if re.search(start, r))
    j = next((n for n, r in enumerate(rows[i + 1:], i + 1) if end and re.search(end, r)), len(rows))
    return [r for r in rows[i:j] if r.strip()]


def panel(title, txt="", *blocks, after=""):
    s = '<div class="scene">' + (f"<h3>{E(title)}</h3>" if title else "")
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Radio Room · Chapter {n}", title, video, story)


def plc(s):
    b.raw(f'<div class="scene"><h3>{PLC}</h3><p>{s}</p></div>')


def today(s):
    b.raw(f'<div class="road"><b>Today\'s road</b><p class="small" style="margin:0.5mm 0 0 0;">{s}</p></div>')


def find(name, pat):
    m = re.search(pat, b.out_text(name))
    if not m:
        raise SystemExit(f"{name}: no match for {pat!r}")
    return m


def short_meta(l):
    """Debug-printed tonic requests carry every header; keep the message, cut the rest."""
    return re.sub(r"Request \{ metadata: MetadataMap \{ headers: \{.*?\} \}, message: (.*?), extensions: .*",
                  r"Request { metadata: ..., message: \1, extensions: ... }", l)


# ---- facts from the real runs ---------------------------------------------------------------------------------
ENV = b.out_text("envfile_run")
assert "Error parsing line: 'from file', error at line index: 5" in ENV
assert ENV.count("from file") >= 4
CFG = b.out_text("config_run")
for s in ('{"test": "test"}', 'missing configuration field "test"', '"test": "42"', "invalid type: map",
          "70000", "port 80 is reserved"):
    assert s in CFG, s
HTTP_T = [float(x) for x in re.findall(r"printed ([\d.]+) s after", b.out_text("http_run"))]
assert len(HTTP_T) == 2 and '"test_setting": "test"' in b.out_text("http_run")
assert "70000 is not in 0..=65535" in b.out_text("clap_run")
assert "cannot find function `compile_protos` in crate `tonic_build`" in b.out_text("tonic_course")
DEPS = find("tonic_deps", r"everything: (\d+)   in the program itself: (\d+)   only for building .*?: (\d+)")
GEN_LINES = int(find("tonic_generated", r"hello\.rs: (\d+) lines").group(1))
assert "0a, 05, 54, 6f, 6e, 69, 63" in b.out_text("tonic_wire")
assert "127.0.0.1 port 50051 -> refused" in b.out_text("tonic_ipv4")
assert "useless conversion" in b.out_text("tonic_clippy")
assert b.out_text("stream_run").count("RESULT=") == 45
assert "SendError" in b.out_text("stream_quit") and "(45 RESULT lines" in b.out_text("stream_quit")
AUTH = b.out_text("auth_run")
assert AUTH.count("Unauthenticated") == 2 and "Unimplemented" in AUTH
TRACE = b.out_text("trace_run")
TRACE_DEBUG = sum(" DEBUG " in l for l in TRACE.splitlines())
SPEED = b.out_text("speed_run")
_g = [float(x) for x in re.findall(r"gRPC\s+[\d.]+ ms in all,\s+([\d.]+) µs", SPEED)]
_r = [float(x) for x in re.findall(r"REST \+ JSON\s+[\d.]+ ms in all,\s+([\d.]+) µs", SPEED)]
assert len(_g) == len(_r) == 6
G_SEQ, G_ALL = statistics.mean(_g[0::2]), statistics.mean(_g[1::2])
R_SEQ, R_ALL = statistics.mean(_r[0::2]), statistics.mean(_r[1::2])
assert R_SEQ < G_SEQ and G_ALL < R_ALL, (G_SEQ, R_SEQ, G_ALL, R_ALL)

b.raw("<style>.out { overflow-wrap: anywhere; }</style>")

# ============================================================================== COVER
b.cover("The Settings Binder and the Radio Room",
        "Arun's fourth week: a sticker on the machine, a settings binder fed from three places, switches on the front "
        "panel, and a radio room where every call follows a printed call sheet (Rust as a Service: .env, config, "
        "clap, gRPC with tonic: calls, streams, call signs, the radio log)",
        svg(700, 300,
            box(20, 30, 180, 70, [".env", "the sticker"], r=6),
            box(20, 115, 180, 70, ["APP_ variables", "the operator's note"], r=6),
            box(20, 200, 180, 70, ["settings.toml", "the binder"], r=6),
            arrow(200, 150, 270, 150, "config"),
            box(270, 105, 140, 90, ["one MyConfig", "port 3001"], r=6),
            box(470, 30, 210, 110, ["the call sheet", "hello.proto", "SayHello(HelloRequest)"], r=6),
            box(470, 175, 210, 95, ["the radio room", "[::1]:50051", "7 bytes a call"], r=6),
            arrow(575, 140, 575, 175, ""),
            text(350, 292, "settings from everywhere, calls in a language both ends agreed on", 13, italic=True)),
        "Black and white, for printing. Every box marked real run came from this PC.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The fourth of five books for Herbert Wolverson's Rust as a Service. The building writes down "
      "what it does; now it learns where its settings come from and how to talk to other buildings by radio. The "
      "videos used config 0.13, clap 4.4, axum 0.7, reqwest 0.11 and tonic 0.10; this PC runs config 0.15, clap 4.6, "
      "axum 0.8.9, reqwest 0.13 and tonic 0.14. Every settings program built unchanged. The gRPC programs needed one "
      "line changed in each build file (chapter 5). Every 'Today's road' box is something the runs showed that the "
      "video did not.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["the sticker on the machine", "a " + k(".env") + " file, " + k("dotenvy"), "the commissioning sheet in the door"],
    ["the operator's note", "an environment variable, " + k("std::env::var"), "an HMI override"],
    ["the settings binder", "the " + k("config") + " crate: sources in order", "the recipe with its defaults"],
    ["the binder sent by head office", "an HTTP source, " + k("AsyncSource"), "the MES downloading a recipe"],
    ["the switches on the front panel", k("clap") + ": subcommands, arguments", "the drive's start parameters"],
    ["the call sheet", "a " + k(".proto") + " file", "the agreed telegram layout"],
    ["the radio set built from the sheet", "code generated by " + k("build.rs"), "the generated IO map"],
    ["a running commentary", "a gRPC stream", "cyclic data instead of one read"],
    ["the call sign", "a bearer token in an interceptor", "the HMI password level"],
    ["the radio log", "tracing with " + k("trace_fn"), "the drive's communication trace"],
])

# ============================================================================== CH 1  6.5.1 + 6.5.2
chap(1, "The sticker on the machine", "text 6.5.1 Handling Service Configuration · video 6.5.2 Environment "
                                      "Variables with .env (8:34)",
     "'Settings come from everywhere,' said Herbert. 'Variables that Docker or the cluster hands you, files, a "
     "server on the network, the command line. And never, ever your secrets in the code.'")
panel("Four places a setting can come from",
      "Environment variables, very common in Docker and Kubernetes: the database's name changes per installation, "
      "and the cluster feeds in the right one. Files, local or shared. HTTP, for orchestration systems that hand out "
      "settings. The command line: 'listen only on this address', or a flag that creates the first admin user instead "
      "of admin/admin. In a building with several departments, each one keeps its own settings: \"don't rebuild the "
      "Windows Registry.\"")
panel("The sticker: a .env file",
      "A file named " + k(".env") + " holds " + k("NAME=value") + " lines, so nobody types a long string of variables "
      "before every run. The crate " + k("dotenvy") + " reads it (" + k("dotenv") + " did the same and is no longer "
      "maintained). " + k("let _ =") + " throws the result away: no .env is fine, the variable may be set anyway. "
      + k("std::env::var") + " returns a " + k("Result") + "; a default comes from " + k("unwrap_or_else") + ".",
      src("settings/src/bin/envfile.rs", 2), box_of(lines_between("envfile_run", r"no \.env, TESTVAR not set",
                                                                   r"^$")))
b.mentor("Herbert's third run had a .env with the line 'TESTVAR equals from file', and the program printed it.")
today("Typed as it sounds, that line does not load:</p>" + box_of(lines_between("envfile_run", r"as the video says it",
                                                                              r"value in quotes"))
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">An unquoted value may not contain a space, and "
      + k("let _ =") + " threw the parse error away: the program quietly fell back to 'default'. With quotes it "
      "works, a comment after it is fine, a variable that is already set wins over the file, and a .env two folders "
      "up is found:</p>" + box_of(lines_between("envfile_run", r"value in quotes"))
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">Herbert's file must have read differently on screen. Ignore "
      "the result if you like, but not the error: print it once at start-up.")
plc("The .env is the commissioning sheet taped inside the cabinet door. An operator's override on the HMI (the "
    "variable) beats the sheet. And a sheet with a smudged line is worse than no sheet: the machine silently runs on "
    "its factory defaults.")

# ============================================================================== CH 2  6.5.3
chap(2, "The settings binder", "video 6.5.3 The Config Crate (11:38)",
     "'One variable per setting gets out of hand fast,' said Herbert. 'Don't write a clever system that looks for "
     "all of them. Someone already did: the config crate.'")
panel("A binder with tabs, read in order",
      k("Config::builder()") + " starts empty; each " + k("add_source") + " adds a tab: a file called "
      + k("settings") + " in any format it knows (TOML, JSON, YAML, RON, INI...), not required, then every variable that "
      "starts with " + k("APP_") + ", with the prefix cut off. " + k("build()") + " gives a reader; "
      + k("try_deserialize") + " pours everything into the type you name. A HashMap first, to see what arrives:",
      src("settings/src/bin/config_minimal.rs", 5), outbox("config_run", first=1, last=17))
b.mentor("Prefixes keep the departments apart: APP_ for this one, something else for the next, and nobody's "
         "DATABASE overwrites anybody else's. The tab added last wins: here the variable beat the file.")
panel("Strongly typed: MyConfig",
      k("cargo add serde -F derive") + ", a struct with " + k("#[derive(Debug, Deserialize)]") + ", and the HashMap "
      "becomes MyConfig. Where a value came from no longer matters. Herbert's habit: strong types, plus a validation "
      "function that checks the settings before the program goes on.",
      src("settings/src/bin/config_typed.rs", 5, 9),
      box_of(lines_between("config_run", r"config_typed   \(the video", r"^$")
             + lines_between("config_run", r"nothing gives", r"RUST_BACKTRACE")))
today("What the binder does with surprises:</p>" + box_of(
    lines_between("config_run", r"a number in the file", r"^$")
    + [l for l in lines_between("config_run", r"\[network_config\] section, read into the flat", r"RUST_BACKTRACE")
       if not l.startswith("  thread")])
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">A number turns into the string \"42\" without complaint; a "
      "section does not fit a flat map. Herbert's nested struct takes it, and the two checks catch different things: "
      "serde refuses what cannot be a " + k("u16") + ", " + k("validate()") + " refuses what is a u16 but wrong.</p>"
      + src("settings/src/bin/config_nested.rs", 6, 24, "WRITTEN (config_nested.rs, lines 6-24: not in the video's code, "
                                                         "built from its words)")
      + box_of(lines_between("config_run", r"config_nested   \(the same file") + [""]
               + lines_between("config_run", r"port = 70000")))
plc("The config crate is the recipe handling: defaults from the recipe file, overridden by what the operator "
    "entered, in a fixed order. validate() is the plausibility check before a recipe is accepted: the value fits "
    "the data type, but is it a value this machine may run?")

# ============================================================================== CH 3  6.5.4
chap(3, "The binder sent by head office", "video 6.5.4 Loading Config via HTTP (7:16)",
     "'Some orchestration systems hand out settings over HTTP,' said Herbert. 'The config crate does most of it. The "
     "bad news: you write the HTTP part yourself. The good news: you copy it, I use the same one every time.'")
panel("A source that fetches",
      "The program starts a tiny Axum server on 3001 that answers " + k('test_setting = "test"') + " (a line of TOML; "
      "Herbert calls it JSON), and a task that waits a second and then builds the binder with one more tab: "
      + k("add_async_source(HttpSource {...})") + ", built with " + k(".await") + ".",
      src("settings/src/bin/config_http.rs", 35, 44, "WRITTEN (config_http.rs, lines 35-44)"),
      src("settings/src/bin/config_http.rs", 59, 74, "WRITTEN (config_http.rs, lines 59-74)"),
      after=k("ConfigError::Foreign(Box::new(e))") + " is the Box-of-any-error from Foundations, wrapped in the "
            "crate's own enum: \"clever, not the most readable.\"")
b.raw('<div class="scene">' + outbox("http_run") + "<p>The tab added last wins: " + k("test_setting") + " came from "
      "the file, a variable and the web, and the web's answer is the one in the map. Change the order of the "
      + k("add_source") + " calls and you change who wins.</p></div>")
today("Herbert added the crate " + k("async-trait") + " because async functions in traits were \"a little unfinished, "
      "the full version in the next couple of months\". They are stable since Rust 1.75 (December 2023), but config "
      "0.15 still declares " + k("AsyncSource") + " with " + k("#[async_trait]") + ", so the crate is still needed: "
      f"the course file built unchanged. The map arrived {HTTP_T[0]:.1f} s after the start: one second of waiting, "
      "and " + k("localhost") + " tried ::1 first before 127.0.0.1 answered, as in Book 24.")
plc("Head office's binder is the MES downloading the recipe to the line. Useful, but the line now depends on the MES "
    "answering: here, a server that is down means " + k("unwrap()") + " stops the program at start-up.")

# ============================================================================== CH 4  6.5.5
chap(4, "The switches on the front panel", "video 6.5.5 CLI configuration with Clap (10:07)",
     "'In Foundations we used clap's derive,' said Herbert. 'This time the builder, so you know both. Same result.'")
panel("Command, subcommand, arguments",
      "Clap is a pattern matcher: " + k("Command::new") + " with a version and an author, a subcommand " + k("serve")
      + " with an " + k("address") + " (-a) and a " + k("port") + " (-p). " + k("value_parser!(u16)") + " makes clap "
      "parse the port and refuse anything that is not a u16 before your code sees it. " + k("get_matches()") + " reads "
      "the command line; " + k("subcommand_matches(\"serve\")") + " is Some or None.",
      src("settings/src/bin/config_clap.rs", line_of("settings/src/bin/config_clap.rs", r"let matches"),
          line_of("settings/src/bin/config_clap.rs", r"get_matches"), "WRITTEN (config_clap.rs, the command)"),
      src("settings/src/bin/config_clap.rs", line_of("settings/src/bin/config_clap.rs", r"if let Some\(matches\)"),
          line_of("settings/src/bin/config_clap.rs", r"Run with --help") + 1,
          "WRITTEN (config_clap.rs, what was asked)"))
b.raw('<div class="scene">' + box_of(lines_between("clap_run", r"config_clap -- --help", r"-- --version")
                                    + lines_between("clap_run", r"-- serve --help", r"serve -p 70000"))
      + box_of(lines_between("clap_run", r"serve -a 0\.0\.0\.0")) + "</div>")
b.mentor("The double dash passes the rest to your program, not to cargo. 0.0.0.0 means every network card: Herbert's "
         "Mac firewall complained, and here Windows put up its own Security window (closed with Cancel). His advice for "
         "the week: .env plus config, a prefix per department, HTTP only when the house asks, clap around the start.")
today("The author 'Herbert' never shows: the default help leaves it out (" + k("--version") + " prints "
      + k("simple_http_server 0.1.0") + "). And the switches guard themselves:</p>"
      + box_of([l for l in lines_between("clap_run", r"serve -p 70000", r"config_clap -- serve$")[:-1]]
               [:lines_between("clap_run", r"serve -p 70000").index(
                   next(l for l in lines_between("clap_run", r"serve -p 70000") if "--port abc" in l))]
               + lines_between("clap_run", r"-- srve", r"config_clap -- serve$")[:-1])
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">Exit code 2 each time, and a suggestion for every typo: "
        "that is the 'suggestions' feature Herbert listed.")
plc("The switches on the front panel are the drive's start parameters. A drive refuses a parameter out of range "
    "with a fault number; clap refuses 70000 with '70000 is not in 0..=65535' before the program even starts.")

# ============================================================================== CH 5  6.6.1-6.6.3
chap(5, "The call sheet", "text 6.6.1 gRPC · videos 6.6.2 Hello Tonic (6:34) · 6.6.3 Project Definition and Build "
                          "(8:25)",
     "'A lot of REST looks like calling a function somewhere else,' said Herbert. 'Google made that a protocol: gRPC. "
     "Both sides agree on a call sheet, and the code for both sides is written for you.'")
panel("The call sheet: hello.proto",
      "Protobuf, version 3. A " + k("package") + ", a " + k("service") + " with one " + k("rpc") + ", and two "
      + k("message") + "s, like C structs. The file is often the documentation itself: no Swagger needed. Tonic is the "
      "Tokio team's gRPC, a cousin of Axum and Tower.",
      src("hello_tonic/proto/hello.proto", 1, 14, "WRITTEN (hello.proto)"))
today("Two things Herbert said that today's runs answer differently. \"HTTP2 is actually UDP\": HTTP/2 runs on TCP "
      "(it is HTTP/3 that uses UDP); the server's request in chapter 6 names " + k("TcpConnectInfo") + ". \"Tonic "
      "doesn't need hyper\": tonic is built on hyper and h2, and every request carries axum's "
      + k("UrlParams") + ". And " + k("= 1") + " does not mean 'required': it is the field's number on the wire. "
      "Nothing is required in proto3; an empty name is simply not sent:</p>" + outbox("tonic_wire")
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">Seven bytes: 0a = field 1, a string; 05 = five letters; "
        "then 'Tonic'. The same request in JSON, " + k('{"name":"Tonic"}') + ", is 16 bytes.")
panel("The radio set is built from the sheet",
      "Two programs in one package (" + k("[[bin]]") + " sections for a server and a client), tokio, tonic, prost (the "
      "Rust side of protobuf), and a build dependency that runs the protobuf compiler. You need " + k("protoc")
      + " installed. A " + k("build.rs") + " next to Cargo.toml runs before every build. The course's, on today's "
      "crates:", src("course_tonic/build.rs", 1, 4, "WRITTEN (the course's build.rs)"), compiler("tonic_course"))
today("Tonic 0.14 moved the code generator for prost into new crates: " + k("tonic-prost-build") + " at build time, "
      + k("tonic-prost") + " at run time. One word in build.rs changes, everything else stays as the video wrote it. "
      "Herbert warned in lesson 6.9 that tonic would change; this is the change.</p>"
      + src("hello_tonic/build.rs", 2, 5, "WRITTEN (build.rs today)") + outbox("tonic_deps"))
b.raw('<div class="scene"><p>Herbert\'s generated hello.rs had 294 lines; today\'s has ' + str(GEN_LINES) + ". A "
      "module " + k("greeter_client") + " with a " + k("GreeterClient") + ", a module " + k("greeter_server") + " with "
      "a trait " + k("Greeter") + " to fill in, compression options, Tower services underneath, and the two messages "
      "as plain structs:</p>" + outbox("tonic_generated", "THE GENERATED FILE (real build)") + "<p>Most of the crates "
      "are for the build only: " + DEPS.group(3) + " of the " + DEPS.group(1) + " never reach the program. And the "
      "client's 'channel' is not a channel like in Foundations: it is one HTTP/2 connection kept open.</p></div>")
plc("The .proto is the telegram layout two PLCs agree on before they talk: byte 0 is this, byte 1 is that. Both "
    "engineering tools generate their data blocks from the same layout, and nobody maps a register by hand.")

# ============================================================================== CH 6  6.6.4 + 6.6.5
chap(6, "The first call", "videos 6.6.4 Hello Tonic - The Server (8:28) · 6.6.5 The Client (5:03)",
     "'The generated code takes care of all the network pain,' said Herbert. 'You write the part that does "
     "something.'")
panel("The server: fill in the trait",
      k("tonic::include_proto!(\"hello\")") + " pulls the generated file into a module of its own, so the "
      "names don't spill everywhere. " + k("MyGreeter") + " is the empty struct the trait goes on. "
      + k("#[tonic::async_trait]") + " because, Herbert said, async traits had only just been stabilised. "
      + k("into_inner()") + " gets past the wrapping to the plain HelloRequest.",
      src("hello_tonic/src/server.rs", line_of("hello_tonic/src/server.rs", r"#\[tonic::async_trait\]")),
      src("hello_tonic/src/server.rs", line_of("hello_tonic/src/server.rs", r"#\[tokio::main\]")))
panel("The client: call it like a local function",
      k("GreeterClient::connect") + " (mutable: it keeps state), a " + k("tonic::Request") + " around a HelloRequest, "
      + k("say_hello(...).await?") + ". Herbert counts 21 lines of client and 40 of server.",
      src("hello_tonic/src/client.rs", line_of("hello_tonic/src/client.rs", r"#\[tokio::main\]")),
      box_of(lines_between("tonic_run", r"hello_tonic-client")[1:]))
today("Three more claims, three real answers. \"[::1] also listens on localhost on IPv4\":</p>" + outbox("tonic_ipv4")
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">[::1] is the IPv6 loopback only; for both, bind " + k("[::]")
      + " or " + k("0.0.0.0") + ". \".into() because message wraps the string a little\":</p>"
      + outbox("tonic_clippy", "THE INSPECTOR SAYS (cargo clippy, real run)", last=4)
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">The field is a plain String. And with no server running, the "
        "client's " + k("?") + " ends the program with the connection error:</p>" + outbox("tonic_noserver"))
plc("The server is the slave with its address and its data block; the client is the master's request. Listening on "
    "[::1] and asking on 127.0.0.1 is like wiring the master to port 2 of a switch where the slave sits on port 1 of "
    "another one: both are 'local', and they never meet.")

# ============================================================================== CH 7  6.6.6-6.6.9
chap(7, "The running commentary", "videos 6.6.6 gRPC Streaming and Protocol Definition (4:18) · 6.6.7 The Server "
                                  "(5:03) · 6.6.8 The Client (3:24) · 6.6.9 Recap So Far (1:36)",
     "'The real strength of gRPC is streaming,' said Herbert. 'Ask once, and the answers keep coming: markers on a "
     "map, results of a long calculation, a dashboard that fills itself.'")
panel("One word on the call sheet: stream",
      "A new package with " + k("tokio-stream") + " for the helpers. The rpc " + k("Squares") + " takes a Start and "
      "returns " + k("stream Square") + ": messages keep coming until the server says it is done.",
      src("tonic_stream/proto/streaming.proto", 1, 15, "WRITTEN (streaming.proto)"))
panel("The server: a channel behind the stream",
      "The stream's type is spelled out: a " + k("ReceiverStream") + " of " + k("Result<Square, Status>") + ". A "
      "bounded channel of 4, so a flood cannot eat the memory; a spawned task computes the squares and sends them; when "
      "the loop ends the sender drops, the channel closes, and so does the stream. The client gets the receiving end.",
      src("tonic_stream/src/server.rs", line_of("tonic_stream/src/server.rs", r"type SquaresStream"),
          line_of("tonic_stream/src/server.rs", r"ReceiverStream::new\(rx\)"),
          "WRITTEN (server.rs, inside impl Streaming)"))
srows = b.out_text("stream_run").splitlines()
first_client = [l for l in srows if l.strip().startswith(("Requesting", "RESULT"))][:4]
panel("The client: read until None",
      "Nine requests (" + k("1..10") + " stops before 10; Herbert said ten) over one connection; "
      + k("stream.message().await") + " gives Some(square) until the stream ends.",
      src("tonic_stream/src/client.rs", line_of("tonic_stream/src/client.rs", r"#\[tokio::main\]")),
      box_of(["$ cargo run --bin tonic_stream-client   (the first 4 of 54 lines; the server prints one "
              "'Got a request' per request)"] + first_client))
today("What happens when a listener switches off in the middle of the commentary? A client that asks for 1000 squares, "
      "reads 3 and hangs up:</p>" + box_of([l for l in b.out_text("stream_quit").splitlines()[1:]
                                         if l.strip() and "RUST_BACKTRACE" not in l])
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">The " + k("unwrap()") + " on " + k("tx.send") + " panics "
        "when nobody listens any more. Only that task dies: the next client is served normally. In real code, stop the "
        "loop when " + k("send") + " fails instead of unwrapping it.")
b.mentor("Recap warning: tonic will change; pin the exact version, upgrade in a test environment first.")
plc("A stream is cyclic data instead of one acyclic read: the HMI subscribes once and the values keep arriving. When "
    "the HMI drops the connection, the sending task in the PLC must notice and stop, not fault.")

# ============================================================================== CH 8  6.6.10
chap(8, "The call sign", "video 6.6.10 Authentication (8:09)",
     "'gRPC has authentication built in,' said Herbert. 'If it fits your needs, use it rather than invent your "
     "own.'")
panel("The server: an interceptor checks every call",
      "The Greeter itself is untouched. One function, " + k("check_auth") + ", sees each request before the service "
      "does, like an Axum layer: the metadata (headers) must carry " + k("authorization: Bearer some-secret-token")
      + ", or the call ends with " + k("Status::unauthenticated") + ". " + k("GreeterServer::with_interceptor")
      + " fits it in front.",
      src("tonic_auth/src/server.rs", line_of("tonic_auth/src/server.rs", r"^fn check_auth"),
          line_of("tonic_auth/src/server.rs", r"let svc = GreeterServer::with_interceptor"),
          "WRITTEN (server.rs, check_auth and the start of main)"))
panel("The client: the call sign on every call",
      "The channel is built by hand, and " + k("with_interceptor") + " takes a closure that runs on every outgoing "
      "request and inserts the token: written once, used by every call.",
      src("tonic_auth/src/client.rs", 15, 22, "WRITTEN (client.rs, lines 15-22)"))
b.raw('<div class="scene">' + box_of([short_meta(l) if "Got a request" in l else l
                                      for l in b.out_text("auth_run").splitlines() if l.strip()]) + "</div>")
today("Herbert's last run took the token line out: Unauthenticated, as here. Two more from this PC: a wrong token gets "
      "the same answer, and the hello client from chapter 6 gets " + k("Unimplemented") + ", because the proto's "
      "package is part of the call's address (" + k("/hello.Greeter/SayHello") + " is not "
      + k("/tonic_auth.Greeter/SayHello") + "). And look at the server's line: the token arrives in clear text over "
      + k("http://") + ". Anyone on the path can read it. A real token needs TLS on the channel.")
plc("The call sign is the HMI's password level: every write must carry it. Sent unencrypted it is a Modbus TCP write "
    "with the password in the telegram: it keeps out the honest mistakes, not the people listening on the wire.")

# ============================================================================== CH 9  6.6.11
chap(9, "The radio log", "video 6.6.11 Tracing (4:01)",
     "'Everything you know about tracing still applies,' said Herbert. 'Logs, JSON, OpenTelemetry. One new thing: "
     "tonic has a trace function built in.'")
panel("The same logbook, one new line",
      "The subscriber from the tracing week (DEBUG, compact, file and line, thread ids, span close events). On the "
      "server builder, " + k("trace_fn") + " opens a span " + k("hello_server") + " around each call; "
      + k("#[tracing::instrument]") + " on " + k("say_hello") + " adds its own.",
      src("tonic_tracing/src/server.rs", line_of("tonic_tracing/src/server.rs", r"Server::builder\(\)"),
          line_of("tonic_tracing/src/server.rs", r"\.await\?;"), "WRITTEN (server.rs, the end of main)"))
trows = []
for l in TRACE.splitlines():
    if not l.strip():
        continue
    l = re.sub(r"\d{4}-\d\d-\d\dT(\d\d:\d\d:\d\d\.\d+)Z", r"\1", l)
    l = re.sub(r"<registry>\\h2-[\d.]+\\src\\[^:]+:\d+: ", "h2: ", l)
    trows.append(short_meta(l) if "Request {" in l and "close" not in l else
                 re.sub(r" self=MyGreeter request=Request \{.*", " self=MyGreeter request=...", l))
b.raw('<div class="scene">' + box_of(trows, "THE MACHINE SAYS (real run; dates and h2's file paths shortened)")
      + "</div>")
today(f"{TRACE_DEBUG} DEBUG lines for one call, and every one of them comes from the " + k("h2") + " crate, the HTTP/2 "
      "engine under tonic: the Settings, WindowUpdate, Headers and Data frames Herbert pointed at. Then the two time "
      "cards: say_hello busy for microseconds, the whole call a few hundred. One more lesson for the robot: knocking "
      "on the port to see if the server was up showed in this log as a connection 'forcibly closed', so this run waits "
      "two seconds instead.")
b.mentor("Thorough enough for any debugging, and far too much for production: tame it to INFO, or you fill log files "
         "nobody will ever read.")
plc("The radio log is the drive's communication trace: every telegram on the bus with its time. You switch it on to "
    "find a fault, and off again before it fills the memory.")

# ============================================================================== CH 10  6.6.12
chap(10, "Radio or counter?", "video 6.6.12 When to use gRPC (2:56)",
     "'So when gRPC and when REST?' said Herbert. 'I get asked that a lot.'")
panel("Herbert's answer",
      "REST is the lingua franca: everybody speaks it, the APIs are documented with Swagger and Redoc, you are running "
      "in no time. JSON is chatty (\"better than XML\"), not a compact binary protocol. gRPC is for tight procedure "
      "calls when performance matters: compressed data, low latency, \"no new connection every time\" (\"a busy web "
      "page with 30 images makes 30 short-lived connections\"), and streams instead of asking again and again. It "
      "costs a little more programming time. Both are good standards.")
today("The robot put both in one program on this PC: the hello service as gRPC and as REST + JSON (Axum), one client "
      "each, 2000 calls one after another, then 2000 at once, three times:</p>" + outbox("speed_run", first=1, last=8)
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">"
      f"Averages over the three runs, one after another: gRPC {G_SEQ:.0f} µs a call, REST {R_SEQ:.0f} µs. All at "
      f"once: gRPC {G_ALL:.0f} µs, REST {R_ALL:.0f} µs. A single call is not faster by gRPC: the REST client also "
      "keeps its connection open, so there is no new connection per call. The win is many calls in flight: gRPC "
      "carries them all over one HTTP/2 connection, and 7 bytes instead of 16 on the way. Measure your own case "
      "before you pick.")
plc("REST is the acyclic request: ask, wait, read, one at a time, and every device understands it. gRPC with streams "
    "is closer to cyclic IO: one connection set up once, many messages in flight. A single read is no quicker; a "
    "busy line is.")

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the fourth week</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">The building reads its settings from the sticker, the binder and the switches, and it can "
      "call the next building on the radio. 'One week left,' said Herbert. 'A live line to the browser, and then we "
      "box the whole building up and ship it.'</p></div>")
b.table(["rcnc, stage S8: the machine as a service", "From this week"], [
    ["machine limits in " + k("machine.toml") + ", overridable by " + k("RCNC_") + " variables", "2"],
    [k("validate()") + ": refuse a Z travel beyond the plate before the controller starts", "2"],
    [k("rcnc serve --address --port") + " with clap; bind the HMI network, not 0.0.0.0", "4, 6"],
    ["a " + k("machine.proto") + " for the HMI command channel: Jog, Home, StartBuild", "5, 6"],
    ["axis positions streamed per layer to the HMI; stop sending when the HMI hangs up", "7"],
    ["an operator token in an interceptor, and TLS on the channel", "8"],
    ["calls traced at INFO in production, DEBUG only on the bench", "9"],
])
b.wisdom("Write each setting down once, read it from wherever the plant keeps it, check it before you run, and agree "
         "on the call sheet before you pick up the radio.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the week</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    [k(".env") + ", " + k("dotenvy::dotenv()"), "a file of NAME=value lines loaded as variables", "1"],
    [k("std::env::var"), "read one environment variable; a Result", "1"],
    [k("config::Config::builder()"), "a settings reader built from sources", "2"],
    [k("File::with_name") + ", " + k("Environment::with_prefix"), "a settings file / every APP_ variable", "2"],
    [k("try_deserialize::<T>()"), "pour the settings into a HashMap or a struct", "2"],
    ["validation function", "check the settings before the program goes on", "2"],
    [k("AsyncSource") + ", " + k("add_async_source"), "a settings source that has to wait (HTTP)", "3"],
    [k("async-trait"), "async functions in traits, for crates that still use it", "3"],
    [k("clap") + ": " + k("Command") + ", " + k("Arg") + ", subcommand", "a command line described in code", "4"],
    [k("value_parser!(u16)"), "clap parses and refuses before your code runs", "4"],
    ["gRPC, protobuf", "remote procedure calls with a binary call sheet", "5"],
    [k(".proto") + ", " + k("message") + ", " + k("rpc") + ", field number", "the call sheet and its parts", "5"],
    [k("build.rs"), "a program that runs before the build", "5"],
    [k("tonic-prost-build") + ", " + k("protoc"), "turn the .proto into Rust", "5"],
    [k("tonic::include_proto!"), "pull the generated code into a module", "6"],
    [k("#[tonic::async_trait]"), "the generated service trait you fill in", "6"],
    ["[::1], 127.0.0.1, [::]", "IPv6 loopback, IPv4 loopback, every IPv6 address", "6"],
    [k("stream") + ", " + k("ReceiverStream"), "answers that keep coming over one call", "7"],
    ["interceptor, metadata, " + k("Status::unauthenticated"), "check every call's headers before the service", "8"],
    [k("trace_fn"), "a span around every call on the server", "9"],
    ["HTTP/2, h2", "the connection under gRPC: many calls in flight at once", "9, 10"],
])

b.render(HERE / "radio_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
