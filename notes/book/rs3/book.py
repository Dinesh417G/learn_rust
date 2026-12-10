"""The Logbook and the Catalogue: Book 25. Rust as a Service (Part 6), lessons 3.0-3.7 and 4.0: tracing, Tower's trace
layer, timing spans, request spans, logs to a file and to JSON, OpenTelemetry, OpenAPI (items 6.3.1-6.3.8, 6.4.1).

Source: the captured videos 6.3.2-6.3.8, 6.4.1 and text page 6.3.1 (every detail in notes.md). Every output box is a
real run on this PC: python notes/book/rs3/code/ws_run.py (axum 0.8.9, tracing-subscriber 0.3.23, opentelemetry 0.33,
utoipa 6, Jaeger 2.13 in Docker).
Build: python notes/book/rs3/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, svg, text  # noqa: E402

b = Book("The Logbook and the Catalogue - Rust as a Service, lessons 3.0-4.0", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "25_rust_as_a_service_logbook_catalogue.pdf"
BIN = HERE / "code" / "ws" / "service" / "src" / "bin"


def k(s):
    return f"<code>{E(s)}</code>"


def _rows(name):
    return (BIN / f"{name}.rs").read_text(encoding="utf-8").rstrip("\n").splitlines()


def src(name, first=1, last=None, label=None):
    """Lines first..last of a program; last=None means up to the first line that is exactly '}' (a whole fn)."""
    rows = _rows(name)
    if last is None:
        last = next(i for i in range(first, len(rows) + 1) if rows[i - 1] == "}")
    part = rows[first - 1:last]
    lbl = label or f"WRITTEN ({name}.rs, lines {first}-{last})"
    return f'<div class="lbl">{E(lbl)}</div><div class="code">{E(chr(10).join(part))}</div>'


def line_of(name, pat):
    return next(i for i, r in enumerate(_rows(name), 1) if re.search(pat, r))


def outbox(name, label="THE MACHINE SAYS (real run)", first=None, last=None):
    rows = b.out_text(name).splitlines()
    if first or last:
        rows = rows[(first or 1) - 1:last]
    rows = [r for r in rows if not re.fullmatch(r"\s*\|?\s*", r)]
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


def compiler(name, first=None, last=None):
    return outbox(name, "THE COMPILER SAYS (real run)", first, last)


def panel(title, txt="", *blocks, after=""):
    s = '<div class="scene">' + (f"<h3>{E(title)}</h3>" if title else "")
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Logbook · Chapter {n}", title, video, story)


def plc(s):
    b.raw(f'<div class="scene"><h3>{PLC}</h3><p>{s}</p></div>')


def today(s):
    b.raw(f'<div class="road"><b>Today\'s road</b><p class="small" style="margin:0.5mm 0 0 0;">{s}</p></div>')


def find(name, pat):
    m = re.search(pat, b.out_text(name))
    if not m:
        raise SystemExit(f"{name}: no match for {pat!r}")
    return m


# ---- facts from the real runs ---------------------------------------------------------------------------------
def lines_between(name, start, end=None):
    rows = b.out_text(name).splitlines()
    i = next(n for n, r in enumerate(rows) if re.search(start, r))
    j = next((n for n, r in enumerate(rows[i + 1:], i + 1) if end and re.search(end, r)), len(rows))
    return [r for r in rows[i:j] if r.strip()]


def box_of(rows, label="THE MACHINE SAYS (real run)"):
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


LV = b.out_text("levels_run")
first_block = lines_between("levels_run", r"service --bin levels   \(RUST_LOG not set\)", r"RUST_LOG=info")
assert len(first_block) == 4 and "ERROR" in first_block[-1], first_block
assert "INFO plain_levels: Starting server" in LV
TIMES = {}
for part in ("debug", "release"):
    blk = b.out_text("timing_run").split("$ cargo run")[1 if part == "debug" else 2]
    TIMES[part] = sorted(float(x) for x in re.findall(r"time\.busy=([\d.]+)µs", blk))
assert len(TIMES["debug"]) == len(TIMES["release"]) == 5
LOAD = b.out_text("otel_load")
assert "2000 answers" in LOAD and "2003 traces" in LOAD
assert '"type": "array"' in b.out_text("openapi_run") and '"$ref": "#/components/schemas/HelloWorld"' in b.out_text("openapi_fixed")


def us(xs):
    return ", ".join(f"{x:g}" for x in xs)


# ============================================================================== COVER
b.cover("The Logbook and the Catalogue",
        "Arun's third week: a logbook on every desk, a time card for every job, a ticket number on every note, an "
        "archive room, a line to head office, and a printed catalogue of everything the counter sells (Rust as a "
        "Service: tracing, spans, logs to files and JSON, OpenTelemetry, OpenAPI)",
        svg(700, 300,
            box(20, 40, 190, 110, ["the logbook", "INFO  WARN  ERROR"], r=6),
            box(20, 170, 190, 110, ["the time card", "busy 62.9 µs"], r=6),
            arrow(210, 160, 290, 160, "spans"),
            box(290, 100, 160, 120, ["head office", "port 4317"], r=6),
            box(490, 40, 190, 240, ["the catalogue", "GET /", "HelloWorld", "message: string", "try it out"], r=6),
            text(350, 292, "the same building, now writing down what it does", 13, italic=True)),
        "Black and white, for printing. Every box marked real run came from this PC.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The third of five books for Herbert Wolverson's Rust as a Service. The counter and the back "
      "office work; now the building learns to write down what it does, to time it, and to tell the world what it "
      "sells. The videos used tracing-subscriber 0.3.18, tower-http 0.5, opentelemetry 0.21 and utoipa 4; this PC runs "
      "tracing-subscriber 0.3.23, tower-http 0.7.1, opentelemetry 0.33.1 and utoipa 6.0. Most course programs built "
      "unchanged; the OpenTelemetry one did not, and chapter 6 shows the rebuilt version. Every 'Today's road' box is "
      "something the runs showed that the video did not.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["a line in the logbook", "an event: " + k("info!(...)") + ", " + k("error!(...)"), "an alarm or message line"],
    ["the clerk who reads the logbook", "a subscriber: " + k("tracing_subscriber"), "the HMI's alarm viewer"],
    ["ink colour: red, amber, black, pencil", "levels ERROR, WARN, INFO, DEBUG", "alarm classes"],
    ["the switch on the logbook desk", "the variable " + k("RUST_LOG"), "the alarm class filter"],
    ["the time card: clock in, clock out", "a span; " + k("#[instrument]"), "a cycle-time measurement"],
    ["the ticket number on every note", "a request id in the span", "the batch or part number"],
    ["the archive room in another building", k("tracing_appender") + ", a writer thread", "the data logger card"],
    ["the printed form", "JSON lines", "CSV export"],
    ["head office's control room", "OpenTelemetry, a collector on port 4317", "the plant SCADA historian"],
    ["the printed parts catalogue", "OpenAPI: Swagger UI, Redoc", "the device description file (GSD, EDS)"],
])

# ============================================================================== CH 1  6.3.1 + 6.3.2
chap(1, "The logbook", "text 6.3.1 Tracing · video 6.3.2 Minimal Example (5:48)",
     "'A service that tells you nothing is a black box,' said Herbert. 'Errors, warnings, which addresses were asked "
     "for, how long things took. You met tracing in Foundations. This time we go deeper.'")
panel("Two crates: one writes, one reads",
      k("tracing") + " emits events; " + k("tracing-subscriber") + " receives them and does something with them. A "
      "library should emit and let its user decide: ignore the debug lines, print them, send them to a database. The "
      "old " + k("log") + " crate has largely been replaced, and most of the async world already emits tracing events. "
      + k("tracing_subscriber::fmt::init()") + " sets up the default subscriber; " + k("info!") + " works like "
      + k("println!") + " but writes a line into the logbook. The video's handler, with one line in each colour of ink:",
      src("levels", line_of("levels", r"^async fn handler")))
b.raw('<div class="scene"><p>In the video: date and time, a green INFO, the crate that wrote it, the message. '
      "Red for " + k("error!") + ". DEBUG lines stay hidden until " + k("RUST_LOG=debug") + ". And the macro does not "
      "even format the text of a line nobody will see. Here are the same program's runs, this PC:</p>"
      + box_of(first_block + lines_between("levels_run", r"service --bin levels   RUST_LOG=debug", r"plain_levels"))
      + "</div>")
today("Without " + k("RUST_LOG") + " this program wrote only the red line: no 'Starting server', no INFO, no WARN. "
      "The same code in a package of its own writes INFO and above, as in the video:</p>"
      + box_of(lines_between("levels_run", r"plain --bin plain_levels   \(RUST_LOG not set\)", r"RUST_LOG=info"))
      + outbox("levels_features")
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">The difference is one feature. Chapter 6 needs "
      + k("env-filter") + "; with it, " + k("fmt::init()") + " reads " + k("RUST_LOG") + " through an "
      + k("EnvFilter") + " whose default is ERROR. Without it the default is INFO. A feature switched on for one "
      "program changed another program's logbook. Set " + k("RUST_LOG") + " yourself and nothing is left to chance.")
plc("The logbook is the alarm and message list of the HMI; the levels are its alarm classes, and " + k("RUST_LOG")
    + " is the class filter on the viewer. The program raises every message; the viewer decides what the operator sees.")

# ============================================================================== CH 2  6.3.3
chap(2, "The workshop's own notes", "video 6.3.3 Logging Axum/Tower (3:14)",
     "'Axum and Tower keep notes all the time,' said Herbert. 'Nobody reads them. Subscribe and add one layer, and "
     "you see everything they do.'")
panel("One layer: TraceLayer",
      "tower-http's " + k("trace") + " feature holds its tracing support. " + k(".layer(TraceLayer::new_for_http())")
      + " adds the default HTTP tracer, which writes at DEBUG level, so the run sets " + k("RUST_LOG=debug") + ".",
      src("tower_trace", 12, 14, "WRITTEN (tower_trace.rs, lines 12-14)"), outbox("tower_run"))
b.mentor("On the way in: started processing. Our own line. On the way out: finished, the latency, the status. The "
         "favicon nobody defined gets its 404 too. On a busy server this is an overwhelming amount of data: switch it on "
         "to debug, not in production.")
today("Two small changes since the video. Our own INFO line now sits inside the " + k("request{method=GET uri=/ ...}")
      + " span the layer opened, and tower-http 0.7 adds a third line for a reply with a body: " + k("on_eos: end of "
      "stream") + ". With " + k("RUST_LOG=info") + " all of Tower's lines disappear again and only our three INFO lines remain (run "
      + k("tower_info.out") + ").")
plc("Like switching on the drive's internal diagnostic buffer: every state change of the communication is there, which "
    "helps on the bench and floods the line in production.")

# ============================================================================== CH 3  6.3.4
chap(3, "The time card", "video 6.3.4 Timing Spans (5:29)",
     "'A span is a job with a start and an end,' said Herbert. 'Clock in, do the work, clock out. Now you know how long "
     "it took. Tracing makes a decent light profiler.'")
panel("A logbook in your own layout",
      "The builder " + k("tracing_subscriber::fmt()") + " replaces the default: compact lines, file and line number "
      "(more useful than the crate name), thread ids (handy for named threads, less so in async code), no target, and "
      + k("with_span_events(FmtSpan::CLOSE)") + ": one line each time a span ends. "
      + k("set_global_default") + " makes it the logbook for the whole program.",
      src("timing", 10, 27, "WRITTEN (timing.rs, lines 10-27)"))
panel("The time card itself: #[instrument]",
      "A procedural macro on the handler: it opens a span when the handler starts and closes it when it ends. The "
      "close line carries the time the function was busy and the time it waited.",
      src("timing", 43, 47, "WRITTEN (timing.rs, lines 43-47)"),
      box_of(lines_between("timing_run", r"cargo run --bin timing", r"--release")[:6]))
b.mentor("Herbert's numbers on his laptop: 111 µs in debug, 41 µs in release. Statistics from many time cards are what "
         "matter: if 900 of 1000 jobs are quick, what happened to the other 100?")
today(f"Five requests each, this PC. Debug, busy: {us(TIMES['debug'])} µs. Release: {us(TIMES['release'])} µs. The "
      "fastest release request needed about half the time of the fastest debug one, and the idle time dropped from "
      "about 17 to about 5 µs, but one release request took longer than any debug one. Five time cards are not a "
      "measurement; a few thousand are, and that is what chapter 6 sends to head office.</p>"
      + box_of(lines_between("timing_run", r"--release")[:6]) + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">")
plc("A span is the cycle-time measurement on a station: start bit, done bit, the time in between. One cycle says "
    "little; the histogram over a shift says where the line loses time.")

# ============================================================================== CH 4  6.3.5
chap(4, "The ticket number", "video 6.3.5 Axum Spans (5:51)",
     "'Fifty jobs at once and one logbook,' said Herbert. 'Whose note is whose? Staple a ticket number to every job, "
     "and every note about it carries the number.'")
panel("A span of your own for every request",
      k("make_span_with") + " takes a closure that receives the request and returns a span: level INFO, the name "
      "\"request\", the method, address and version picked out of the request, and a fresh "
      + k("uuid::Uuid::new_v4()") + " (" + k("cargo add uuid -F v4") + "; version 4 is the random one). A new id "
      "per request costs a little time: \"nothing in this world is free.\"",
      src("axum_spans", 35, 47, "WRITTEN (axum_spans.rs, lines 35-47)"), outbox("spans_run"))
b.mentor("The note 'Serving Hello World' and the closing time card carry the same ticket. If that handler had called "
         "thirty other functions, all thirty notes would carry it too: grep for one ticket and read one job's story "
         "out of a logbook where fifty jobs are mixed.")
plc("The ticket number is the part number carried through every station's record: the traceability that lets you "
    "pull one part's history out of the whole line's data.")

# ============================================================================== CH 5  6.3.6 + 6.3.7
chap(5, "The archive room", "videos 6.3.6 Logging to a File (5:12) · 6.3.7 Structured Logging to JSON (2:19)",
     "'On Linux, systemd keeps whatever you print,' said Herbert. 'Sometimes you want your own file, with your own "
     "rules for when to start a new one.'")
panel("A clerk in another room: tracing-appender",
      "The writing happens on a thread of its own; events travel there through a channel and are written in batches, "
      "so the program does not wait for the disk (log more than the disk can take and the channel fills up). "
      + k("rolling::hourly(\"test.log\", \"prefix.log\")") + ": a folder, a file prefix, a new file every hour, no "
      "clean-up. Also daily, minutely, never. " + k("non_blocking") + " returns the writer and a guard.",
      src("to_file", 4, 15, "WRITTEN (to_file.rs, lines 4-15)"), outbox("files_run"),
      after="Nothing in the terminal: every line went to the file, named after the hour in UTC. The colour codes "
            "came along (shown here as \\x1b): fine for " + k("cat") + " and " + k("less") + ", noise for anything "
            "else. Keep " + k("_guard") + " alive: when it is dropped, the last lines are written.")
panel("The printed form: JSON",
      k("cargo add tracing-subscriber -F json") + ", then " + k(".json()") + " on the builder: one machine-readable "
      "line per event, with timestamp, level, fields and target, ready for a database or an analysis service.",
      src("to_json", 9, 12, "WRITTEN (to_json.rs, lines 9-12)"), outbox("json_run", first=4))
b.mentor("Most of the time, roll the file: a log that grows for ever and that everyone has forgotten is a full disk "
         "waiting to happen. Whether the program writes files or prints to standard output for Linux to keep is the "
         "house's rule, not yours.")
plc("The appender is the data logger with its own buffer: the PLC cycle drops a record into the buffer and goes on; "
    "the logger writes it to the card. JSON is the CSV export the quality department can load.")

# ============================================================================== CH 6  6.3.8
chap(6, "The line to head office", "video 6.3.8 OpenTelemetry & 3.7.1 Hello Telemetry (18:28)",
     "'OpenTelemetry is fast becoming the standard,' said Herbert. 'Speak it, and any back end can listen: SigNoz, "
     "which I like, or whatever your company runs.'")
panel("The course program and today's crates",
      "The video runs SigNoz in Docker (its install script pulls several containers) and sends to it on port 4317. The "
      "program needs " + k("opentelemetry") + ", " + k("opentelemetry_sdk") + ", " + k("opentelemetry-otlp") + " (over "
      "gRPC with Tonic) and " + k("tracing-opentelemetry") + " (a subscriber layer that turns tracing spans into "
      "OpenTelemetry data). \"My goodness, that's a lot of imports\", including " + k("use opentelemetry_sdk::trace "
      "as sdktrace;") + ": a rename to avoid yet another thing called trace. On this PC:",
      compiler("otel_course", last=24))
today("OpenTelemetry for Rust has changed its setup almost every release; the video already warned it was new. "
      "Today's form: an exporter built with " + k("SpanExporter::builder().with_tonic()") + " (crate feature "
      + k("grpc-tonic") + "), a " + k("SdkTracerProvider") + " that batches spans to it, the service name in a "
      + k("Resource") + ", and " + k("provider.shutdown()") + " at the end so the last batch leaves. Traces only: "
      "the course also built metric and log pipelines, but nothing fed them.")
b.raw('<div class="scene">' + src("otel_today", 10, 35, "WRITTEN (otel_today.rs, lines 10-35)") + "<p>Main is the "
      "same as in chapter 4: the request span with its ticket number, and the handler with " + k("#[instrument]")
      + ". The registry passes DEBUG and above to head office: every detail, and network traffic for each one.</p></div>")
panel("Head office's control room",
      "SigNoz needs ClickHouse and several containers. The robot started Jaeger instead: one container that takes "
      "the same OpenTelemetry data on 4317 and shows it on 16686. Three requests, then Jaeger's own API:",
      outbox("otel_run"),
      after="One trace per request: the " + k("request") + " span with its ticket number and tower-http's notes, and "
            "inside it the " + k("handler") + " span with 'Saying Hello'. Nothing in the program knows it is Jaeger "
            "and not SigNoz.")
panel("Load: is anything dropped?",
      "Herbert drove 500, 1000, 2000, then 5000 requests a second at his laptop with the load tool ali. At 5000 the "
      "terminal showed the occasional OpenTelemetry error: his small collector could not keep up, the bounded channel "
      "was full, and spans were dropped. That is deliberate: \"far better to drop telemetry messages\" than to fill the "
      "memory until the system kills the service. The service keeps answering; the collector never knows what it "
      "missed. The robot's test, 2000 requests from 50 threads:", outbox("otel_load"),
      after="Every request has a trace: nothing dropped at about 4000 a second on this PC. And note the two clocks: "
            "the client waited around 11 ms per request, the server's own span says about 0.1 ms. Herbert: look at "
            "both sides.")
today("No collector at all:</p>" + outbox("otel_nocollector") + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">"
      "The service answers, and not one line says the spans went nowhere. The silence Herbert warned about.")
plc("OpenTelemetry is the line from the machine to the plant historian. When the historian is too slow or offline, "
    "the machine keeps producing and the historian simply has a gap; nobody on the shop floor notices unless someone "
    "watches the historian too.")

# ============================================================================== CH 7  6.4.1
chap(7, "The parts catalogue", "video 6.4.1 OpenAPI Documentation (11:40)",
     "'Now other people have to use your service,' said Herbert. 'Give them a catalogue that a machine can read. "
     "Swagger and Redoc, under OpenAPI, and a dozen languages can generate the client code from it.'")
panel("The catalogue lives in the source: utoipa",
      "Herbert reads the crate's name as \"Utopia misspelled\". " + k("#[derive(OpenApi)]") + " on an empty struct "
      "lists every handler (" + k("paths") + "), every exposed type (" + k("components(schemas(...))") + "), modifiers "
      "(for example a required auth header) and tags. " + k("#[derive(ToSchema)]") + " reads the struct like Serde "
      "does. " + k("#[utoipa::path(...)]") + " on the handler names the method, the path (it does not read the router) "
      "and every possible response. Two merges serve the catalogue as Swagger UI and as Redoc.",
      src("openapi", line_of("openapi", r"#\[derive\(OpenApi\)\]"), line_of("openapi", r"route\(\"/\", get\(handler\)\)"),
          "WRITTEN (openapi.rs, main)"),
      src("openapi", line_of("openapi", r"^#\[derive\(Serialize, ToSchema\)\]"), len(_rows("openapi"))))
b.raw('<div class="scene">' + outbox("openapi_run", first=1, last=4) + "<p>The catalogue itself, as the program "
      "serves it (the Swagger page is built from this):</p>" + box_of(lines_between("openapi_run", r'"paths"',
                                                                                       r'"tags": \[$')[:22]) + "</div>")
today("Look at the 200 reply: " + k('"type": "array"') + ". In " + k("body = [HelloWorld]") + " the square brackets "
      "mean 'a list of HelloWorld', but the handler sends one object, " + k('{"message":"Hello, World!"}') + ". The "
      "catalogue promised the wrong shape, and code generated from it would expect a list. Without the brackets, and "
      "with the video's second field:</p>" + outbox("openapi_fixed")
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">The catalogue only knows what the attributes say: the "
        "compiler checks the Rust, nobody checks the promise. Also from the run: the title and version come from "
      + k("Cargo.toml") + " (" + k("service") + ", " + k("0.1.0") + "), and " + k("/swagger-ui") + " answers 303 to "
      + k("/swagger-ui/") + ".")
b.mentor("Add a field, rebuild, refresh: Swagger and Redoc show it at once. That is the point: one place to keep it up "
         "to date. It is no versioning plan (you still need v1 and v2), and send your users a message when it changes: "
         "nobody refreshes the Swagger page every five minutes.")
plc("OpenAPI is the device description file: the GSD or EDS that tells the engineering tool what a device offers, "
    "so nobody types the modules in by hand. If the file says 4 bytes and the device sends 2, the tool believes the "
    "file.")

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the third week</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">The logbook now has a ticket number on every line, the archive room fills one file an hour, "
      "head office sees every job, and the catalogue hangs at the counter. 'Next week,' said Herbert, 'the settings "
      "binder and the company radio.' Those need new parts from the depot first.</p></div>")
b.table(["rcnc, stage S8: the machine as a service", "From this week"], [
    ["a span per printed layer (recoat, expose, lower), so the log says how long each step took", "3"],
    ["a job id on every log line of a build, from the first layer to the last", "4"],
    ["the event log as JSON lines in a daily rolling file, colours off", "5"],
    [k("RUST_LOG") + " set in the service file, never left to a crate's default", "1"],
    ["build traces sent to Jaeger beside the LinuxCNC simulator; the service runs on when Jaeger is down", "6"],
    ["an OpenAPI catalogue for " + k("GET /axes") + " and " + k("POST /job") + ", checked against real replies", "7"],
])
b.wisdom("Write everything down, number every job, keep the archive tidy, and never trust a catalogue you have not "
         "compared with the real parts.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the week</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    [k("tracing") + ", " + k("tracing-subscriber"), "write events / read and handle them", "1"],
    [k("info!") + ", " + k("warn!") + ", " + k("error!") + ", " + k("debug!"), "an event at one level", "1"],
    [k("RUST_LOG"), "the variable that picks which levels and crates show", "1"],
    [k("env-filter") + " feature, " + k("EnvFilter"), "filtering by RUST_LOG; its default is ERROR", "1"],
    [k("TraceLayer::new_for_http()"), "tower-http's ready-made request tracing", "2"],
    [k("tracing_subscriber::fmt()"), "the builder for your own log layout", "3"],
    ["span", "a piece of work with a start and an end, and its time", "3"],
    [k("#[instrument]"), "a span around a whole function", "3"],
    [k("FmtSpan::CLOSE"), "write a line with busy and idle time when a span ends", "3"],
    [k("make_span_with"), "build your own span for each request", "4"],
    ["request id, " + k("Uuid::new_v4()"), "a random ticket number on every note of one request", "4"],
    [k("tracing_appender::rolling"), "a log file that starts afresh each hour, day or minute", "5"],
    [k("non_blocking") + ", guard", "write on another thread; the guard flushes at the end", "5"],
    [k(".json()"), "one JSON object per log line", "5"],
    ["OpenTelemetry, OTLP", "the standard way to ship traces, metrics and logs", "6"],
    ["collector (SigNoz, Jaeger)", "the server that stores and shows them; port 4317", "6"],
    [k("tracing-opentelemetry"), "the layer that turns spans into OpenTelemetry data", "6"],
    [k("SdkTracerProvider") + ", batch exporter", "collects spans and sends them in batches", "6"],
    ["bounded channel, dropped spans", "when the collector is slow, telemetry is lost, not the service", "6"],
    ["OpenAPI, Swagger UI, Redoc", "a machine-readable API catalogue and two ways to read it", "7"],
    [k("utoipa") + ", " + k("#[derive(OpenApi)]"), "write the catalogue in the source", "7"],
    [k("#[derive(ToSchema)]"), "describe a type in the catalogue", "7"],
    [k("#[utoipa::path(...)]"), "describe one handler: method, path, responses", "7"],
    [k("body = [T]") + " vs " + k("body = T"), "a list of T / one T", "7"],
])

b.render(HERE / "logbook_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
