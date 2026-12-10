"""The Back Office: Book 24. Rust as a Service (Part 6), lessons 2.8-2.21: nested and merged routers, calling other
services, status codes, IntoResponse and errors, static files, header auth, middleware, injection, router layers
(items 6.2.12-6.2.24).

Source: the captured videos 6.2.12-6.2.24 (every detail in notes.md). Every output box is a real run on this PC:
python notes/book/rs2/code/ws_run.py (axum 0.8.9, tower 0.5.3, tower-http 0.6, reqwest 0.13).
Build: python notes/book/rs2/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, svg, text, truck  # noqa: E402

b = Book("The Back Office - Rust as a Service, lessons 2.8-2.21", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "24_rust_as_a_service_back_office.pdf"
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
    b.chapter(f"The Back Office · Chapter {n}", title, video, story)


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
LOCAL_MS = [int(x) for x in re.findall(r"\((\d+) ms\)", b.out_text("client_run"))]
IP_MS = [int(x) for x in re.findall(r"\((\d+) ms\)", b.out_text("client_ip"))]
assert min(LOCAL_MS) > 250 and max(IP_MS) < 50
assert "no longer supported" in b.out_text("nest_root") and "Overlapping method route" in b.out_text("merge_clash")
assert "E0308" in b.out_text("responses_two_types")
SIZES = {e: int(n) for e, n in re.findall(r"Accept-Encoding: (\S+(?:, \S+)*)\s+->\s+200, (\d+) bytes", b.out_text("layers_compression"))}
PLAIN = int(find("layers_compression", r"\(none sent\)\s+->\s+200, (\d+) bytes").group(1))
assert SIZES["br"] < SIZES["zstd"] < SIZES["gzip"] and "content-encoding: zstd" in b.out_text("layers_compression")
LIM = b.out_text("layers_limit")
assert "1.0  1.0  2.0  2.0  3.0  3.0" in LIM


def mb(n):
    return f"{int(n):,}"


# ============================================================================== COVER
b.cover("The Back Office",
        "Arun's second week: departments behind the counter, a phone line to the depot, a stamp on every reply, a "
        "shop window, a guard at the door and a packing bench for parcels on the way out (Rust as a Service: nested "
        "routers, calling services, status codes, errors, static files, middleware and layers)",
        svg(700, 300,
            box(20, 30, 200, 120, ["Department 1", "/1"], r=6),
            box(20, 165, 200, 120, ["Department 2", "/2"], r=6),
            box(250, 90, 170, 130, ["the guard", "x-request-id?"], r=6),
            arrow(420, 155, 480, 155, "401 / pass"),
            box(480, 30, 200, 120, ["the packing bench", "gzip br zstd"], r=6),
            truck(500, 190, 0.6, ""),
            text(350, 292, "the same counter, now with a building behind it", 13, italic=True)),
        "Black and white, for printing. Every box marked real run came from this PC.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The second of five books for Herbert Wolverson's Rust as a Service. Last week the counter "
      "opened. This week the building behind it fills up: departments with their own desks, a phone to call another "
      "workshop, a stamp that says how the job went, a shop window for printed sheets, a guard who checks the pass, "
      "and a packing bench that shrinks the parcel before it goes out. The videos used axum 0.7, tower 0.4, "
      "tower-http 0.5 and reqwest 0.11; this PC runs axum 0.8.9, tower 0.5.3, tower-http 0.6 and reqwest 0.13. Every "
      "course program built unchanged; every 'Today's road' box is something the runs showed that the video did "
      "not.</p></div>")
b.table(["In the story", "In Rust (Axum, Tower)", PLC], [
    ["a department with its own desks", "a function that returns a " + k("Router") + ", nested at " + k("/1"),
     "a program organisation unit per machine section"],
    ["one door, several departments", k(".merge(...)"), "two POUs on one network"],
    ["the phone to the depot", k("reqwest::get(...)"), "a read request to another PLC"],
    ["the stamp on the reply", k("StatusCode") + ": 200, 401, 404, 418, 500, 503", "the status word"],
    ["any kind of reply, one promise", k("impl IntoResponse"), "a common output interface"],
    ["the job slip: done, or the reason", k("Result<impl IntoResponse, StatusCode>"), "OK bit plus error code"],
    ["the shop window", k("ServeDir") + " as the fallback service", "the HMI's file server"],
    ["the guard at the door", "middleware: " + k("middleware::from_fn(auth)"), "the safety relay before the drive"],
    ["the guard's note for the desk", k("req.extensions_mut().insert(...)"), "a permissive bit passed down"],
    ["the packing bench", "tower-http layers: compression, CORS; tower: concurrency limits", "the comms settings"],
])

# ============================================================================== CH 1  6.2.12 + 6.2.13
chap(1, "Departments behind the counter", "videos 6.2.12 Nesting Multiple Routers (5:37) · 6.2.13 Nested Routers "
     "with State (5:36)",
     "'Look at your counter,' said Herbert. 'One router doing everything, shared state, a pile of handlers. Change "
     "one part and you touch main. Picture two teams, each with a service, rolled out together. That's more of a "
     "modular monolith than nano services, and it's very common. It might just be you.'")
panel("A department is a function that returns a router",
      "Each service is a plain function (not async, \"but it could be\") that builds its own " + k("Router") + ". "
      "The handler can sit inside as an async closure when it is this small. Main calls the functions and "
      + k(".nest") + "s each router under a base address: the department's own route " + k("/") + " becomes "
      + k("/1") + ".", src("nested", 5, 9, "WRITTEN (nested.rs, lines 5-9)"), src("nested", 20), src("nested", 25),
      outbox("nest_run"))
b.mentor("A module per service, in its own file, exposing one function that returns a router. Each team keeps "
         "control of the API it shows the world, and the building needs only one front door: one port.")
today("Two things the video did not try. " + k("/1/") + " with a trailing slash is a 404: the department answers at "
      + k("/1") + " exactly. And a department nested at the root does not start:</p>" + outbox("nest_root")
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">The message names the fix; chapter 5 uses it.")
panel("Whose ledger? State in a department",
      "The shared counter and text sit as " + k("Extension") + " layers on the top router; service one's handler "
      "asks for the counter though its own router adds no layer. Layers belong to Tower, not to one router, so the "
      "data reaches every department below. Then service one gets a ledger of its own, " + k("MyState(5)") + ", "
      "behind " + k(".with_state(MyState(5))") + " in its router. The video's handler, rebuilt:",
      src("nested_state", line_of("nested_state", r"^async fn sv1_handler")),
      outbox("nest_state"))
b.mentor("One tally for the whole building, one ledger per department. Keep state local to your API unless "
         "it is really shared; then give it a module of its own.")
plc("A nested router is a program organisation unit for one section of the machine: its own local variables (State), "
    "while the global variable list (the Extension layers at the top) is visible to every unit below.")

# ============================================================================== CH 2  6.2.14
chap(2, "The phone to the depot", "video 6.2.14 Calling Other Services (5:35)",
     "'Sometimes your service is a customer too,' said Herbert. 'It has to call another service before it can "
     "answer. Same pattern as in Foundations.' He picked up the workshop phone and dialled his own number.")
panel("A service that calls a service",
      k("/inc") + " adds one to the counter and answers with the old value as " + k("Json") + ". The handler on "
      + k("/") + " calls " + k("/inc") + " over HTTP with reqwest (" + k("cargo add reqwest -F json") + "), awaits the "
      "reply (the rest of the server keeps running), parses the body as a number, and shows it. A full HTTP round trip "
      "to itself: normally the other service is somewhere else (\"if you're both on the same machine it's probably "
      "quicker to just call the function\").",
      src("client", line_of("client", r"^async fn increment")), src("client", line_of("client", r"^async fn handler")),
      outbox("client_run"))
today("Look at the times in brackets: about " + f"{min(LOCAL_MS)}-{max(LOCAL_MS)}" + " ms for one local call. The "
      "same program with " + k("127.0.0.1") + " in place of " + k("localhost") + ":</p>" + outbox("client_ip")
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">The server listens on 127.0.0.1 only. " + k("localhost")
      + " also means ::1, the IPv6 address, where nobody answers; 300 ms fits hyper-util's 'happy eyeballs' wait before "
      "it tries the next address. Dial the number the depot actually answers.")
b.mentor("Herbert's other point: get, post, put, delete, the same verbs as in Axum. And reqwest runs on hyper too, "
         "so the client and the server share one HTTP engine.")
plc("The phone call is a read request to another controller. Writing the station name instead of its address costs "
    "a name lookup and, here, a wrong first guess on every single call.")

# ============================================================================== CH 3  6.2.15-6.2.17
chap(3, "The stamp on the reply", "videos 6.2.15 Returning Status Codes (2:44) · 6.2.16 Using IntoResponse and "
     "Error Handling with IntoResponse (11:51) · 6.2.17 Quick Recap (2:24)",
     "'So far everything worked,' said Herbert. 'Nice positive thinking. The real world disagrees. Tell the "
     "customer what went wrong, don't tell them what they shouldn't know, and use the stamps HTTP already has.'")
panel("A reply that is only a stamp",
      k("axum::http::StatusCode") + " is an enum of every HTTP status, \"including I'm a teapot, which is one of the "
      "more curious status codes\". Returning HTML was always a 200 plus the content.",
      src("status", line_of("status", r"^async fn handler")), src("status", line_of("status", r"^async fn teapot")),
      outbox("status_run"))
panel("One promise, many kinds of reply: IntoResponse",
      "A function that returns " + k("StatusCode") + " can never succeed. StatusCode, Html and Json all implement "
      "Axum's trait " + k("IntoResponse") + ", so a handler may promise " + k("impl IntoResponse") + " and return any "
      "one of them. But only one: the type is fixed when the program is built. Herbert's \"unreachable code\" with two "
      "kinds of reply:", src("two_types", line_of("two_types", r"^async fn handler")),
      compiler("responses_two_types", last=15),
      after="Rust is not a dynamic language: no looking up types at run time in a high-throughput service.")
panel("The job slip: Result",
      "So the good path and the bad path go into a " + k("Result") + ": " + k("Ok") + " with anything that is a "
      "response, " + k("Err") + " with a status code (Axum lets StatusCode act as an error). The same shape as every "
      "other Rust function.", src("responses", line_of("responses", r"^async fn error_handler")))
panel("The question mark, with map_err",
      "No anyhow, no boxed errors: " + k("map_err") + " turns each failure into the server's error type, then "
      + k("?") + " bails out. The clock can fail (" + k("duration_since") + " returns a Result: \"this actually bit me "
      "recently\", a process started at boot before the clock was set). A division by the seconds modulo 3 gives an "
      + k("Option") + ", so " + k("ok_or") + " turns None into the error. The closure is also the place to log what "
      "really happened.", src("responses", line_of("responses", r"^async fn maybe_error\(")),
      outbox("responses_run", first=10, last=17))
panel("A stamp with a note",
      "A tuple " + k("(StatusCode, &'static str)") + " adds words for the customer. Herbert's notes in the video were "
      "\"your clock is bad\" and \"you divided by 0\"; the course file says:",
      src("responses", line_of("responses", r"^async fn maybe_error_verbose")),
      outbox("responses_run", first=18))
b.mentor("Seven calls half a second apart, and the second hand decides: % 3 = 0 is a 500, 1 is 100, 2 is 50. The "
         "plain StatusCode sends an empty body; the tuple sends the note. Log the detail for yourself, send the "
         "customer only what helps them.")
panel("The recap (6.2.17)",
      "Routers bundle the application and offer State and extension layers; nested routers make multi-tenant "
      "services; reqwest calls other services; " + k("IntoResponse") + " cleans up the signatures; " + k("Result")
      + " with a status code, or a status code and text, is the bad path; " + k("map_err") + " logs and converts "
      "without losing " + k("?") + ", so there is no big blob of error handling every few lines.")
plc("The status code is the status word of a function block: done, or which error. " + k("Result") + " is the OK "
    "bit with an error code next to it; " + k("map_err") + " translates a device's own fault number into the line's "
    "fault list.")

# ============================================================================== CH 4  6.2.18
chap(4, "The shop window", "video 6.2.18 Serving Static Content with Tower (4:52)",
     "'Remember the road of a slip,' said Herbert. 'The layers stood before the router. That's because a layer can "
     "be a router itself.' He pointed at the shop window, where the printed price sheets hung.")
panel("A fallback that serves files",
      "A fallback service catches every address no route matched. tower-http (\"if you use Tower and you're working on "
      "a web, you'll use Tower HTTP\") has " + k("ServeDir") + ", behind its " + k("fs") + " feature flag (everything in "
      "tower-http is gated; there is " + k("full") + ", \"quite unnecessary\"). The files are read from the folder "
      + k("web") + " beside the program, not built into it: the UI people's build, or plain HTML.",
      src("static_files", 6, 9, "WRITTEN (static_files.rs, lines 6-9)"), outbox("static_run", last=21))
today("The file's name is the route: " + k("/demo.html") + " works, " + k("/web/demo.html") + " does not, and " + k("/")
      + " is a 404 (no index.html). Two addresses that try to climb out of the window, sent as raw bytes so nothing "
      "tidies them on the way:</p>" + outbox("static_run", first=24) + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">"
      "Both 404: the " + k("Cargo.toml") + " beside " + k("web/") + " stayed private.")
plc("ServeDir is the file server in the HMI panel: it shows what is in its folder, and nothing above it.")

# ============================================================================== CH 5  6.2.19-6.2.22
chap(5, "The guard at the door", "videos 6.2.19 Simple Header-Based Authentication (4:13) · 6.2.20 Header-Based "
     "Auth with Middleware (8:02) · 6.2.21 Middleware Auth with Injection (5:53) · 6.2.22 Selectively Applying "
     "Layers (2:17)",
     "'Most REST traffic proves who it is with a header,' said Herbert. 'A token: a really big, glorified password. "
     "It says who you are and what you may do, and carries no secrets itself.'")
panel("The clerk checks the pass himself",
      "First the plain way: the handler reads " + k("HeaderMap") + ". To show both ends, main also spawns a task that "
      "waits a second and calls the server with reqwest, adding " + k("x-request-id: 1234") + ".",
      src("header_auth", line_of("header_auth", r"^async fn header_handler")), outbox("header_auth"))
b.mentor("The clerk only reads the pass: 'bad' got a 200 too. And thirty handlers would need thirty copies of the "
         "check. A guard at the door instead.")
panel("A guard: middleware from a function",
      k(".route_layer(middleware::from_fn(auth))") + " wraps a plain async function into a Tower layer. The shape "
      "is always the same: any extractors (the header map here), the whole " + k("Request") + ", and last " + k("next")
      + ". The guard never calls the next layer by name: " + k("next.run(req).await") + " passes the request on, "
      "whatever comes next. Anything else is refused with 401. (Passwords in source: \"an example, not a production "
      "piece of software\".)", src("mw_auth", line_of("mw_auth", r"^async fn auth")), outbox("mw_auth"))
panel("route_layer or layer",
      "Notice " + k("/nothing-here") + ": a 404 with the pass and without it. " + k("route_layer") + " guards only "
      "routes that matched. The same guard with " + k(".layer") + ":", outbox("mw_layer", first=19),
      after="Now an unknown address without a pass is a 401: the guard stands before the router and turns the "
            "stranger away before anyone looks for the page.")
panel("The guard's note for the desk: injection",
      "The request is owned by the guard (it was moved in), so with " + k("mut req") + " the guard may change it. "
      "It puts its own type into the request's extensions; the handler asks for it with " + k("Extension") + " and "
      "contains no header or password code at all. " + k("AuthHeader") + " derives Clone (it is cloned into the "
      "handler) and needs no Arc: one small note per request, gone when the reply is sent.",
      src("mw_inject", 55, 78, "WRITTEN (mw_inject.rs, lines 55-78)"), outbox("mw_inject", first=6))
panel("Public and private on one front: merge",
      k(".nest") + " adds a prefix; " + k(".merge") + " pulls two routers together on the same addresses. Herbert's "
      "two routers first wanted the same route:", outbox("merge_clash"),
      after="\"It won't let you make this mistake.\" With " + k("/other") + " they merge, and that is the pattern for "
            "guarded and open pages side by side:")
b.raw('<div class="scene">' + src("public_private", 13, 19, "WRITTEN (public_private.rs, lines 13-19)")
      + outbox("merge_public_private") + "</div>")
plc("Middleware is the safety relay in front of the drive: the drive's own program never checks the door switch, "
    "because nothing reaches it while the relay is open. The injected note is the permissive bit the relay passes "
    "down with the enable.")

# ============================================================================== CH 6  6.2.23 + 6.2.24
chap(6, "The packing bench", "videos 6.2.23 Router Layers (7:05) · 6.2.24 Layer Recap (1:58)",
     "'Layers work on the way out too,' said Herbert. 'No nginx in front of you? Then shrink the parcel yourself.' "
     "He dropped a very thick book on the bench: War and Peace. 'I admit I have not read all of it.'")
panel("Compression as one line",
      k("CompressionLayer::new()") + " with tower-http's " + k("compression-full") + ": every encoding browsers use "
      "(\"most of them these days use Brotli\", older ones deflate or gzip). The handler serves the whole of War and "
      "Peace, built into the program with " + k("include_str!") + ". In Herbert's browser: 1.87 MB, about 600 KB "
      "on the wire.", src("compression", 6, 9, "WRITTEN (compression.rs, lines 6-9)"), outbox("layers_compression"))
today(f"War and Peace is {mb(PLAIN)} bytes. Brotli made it the smallest "
      f"({mb(SIZES['br'])}), then zstd ({mb(SIZES['zstd'])}), gzip ({mb(SIZES['gzip'])}). A browser that offers "
      "gzip, br and zstd gets zstd, not the smallest: the layer prefers zstd when the client offers it, and today's "
      "Chrome offers it (Book 23 saw its accept-encoding: gzip, deflate, br, zstd).")
panel("A bench of layers: ServiceBuilder",
      "More from tower and tower-http: " + k("CorsLayer") + " (cross-origin rules, \"it can also be quite the pain\"), "
      + k("ConcurrencyLimitLayer") + " (never more than 100 at once), and timeouts, rate limits, load balancing, "
      "metrics. " + k("ServiceBuilder") + " bundles them, so a router takes one " + k("service.into_inner()")
      + ".", src("service_builder", 7, 19, "WRITTEN (service_builder.rs, lines 7-19)"),
      outbox("layers_service_builder"))
b.mentor("The browser's question before a cross-site POST, the OPTIONS request, got its answer from the CORS layer: "
         "any origin, GET and POST. Your handler was never asked.")
panel("Does the limit hold?",
      "A limit of 100 is hard to see, so the robot tried 2, with a handler that takes one second, and sent six "
      "requests at the same moment:", src("limit", 9, 11, "WRITTEN (limit.rs, lines 9-11)"), outbox("layers_limit"),
      after="With the plain layer all six came back after one second: the limit never held. tower's own docs say "
            "why it can happen: " + k("ConcurrencyLimitLayer") + " \"enforces a per-service concurrency limit\" (every "
            "time the layer is applied it makes a new counter), while the global one's counter \"can be shared across "
            "multiple services\". Axum built more than one layered service for these six requests. "
            + k("GlobalConcurrencyLimitLayer") + " gave the waves of two the video promised: 1, 1, 2, 2, 3, 3 seconds.")
today("The course's ServiceBuilder uses the plain " + k("ConcurrencyLimitLayer::new(100)") + ". Measure a limit "
      "before you trust it; on this stack the global layer is the one that held.")
panel("A layer for the way out",
      "\"Exactly the same as writing a layer for a request\": let the handler run first, then change the reply. A stamp "
      "on every parcel:", src("stamp", line_of("stamp", r"^async fn stamp")), outbox("layers_stamp"))
panel("The recap (6.2.24)",
      "A router per application or part; nest several; merge routers so one set of addresses can have different layers; "
      "every service produces a router, pulled in at the top, nobody reaches into another team's work. State and "
      "extension layers, reqwest to other services, " + k("IntoResponse") + ", status codes with or without words, "
      "your own middleware for token auth, and tower and tower-http for compression, timeouts, CORS, rate and "
      "concurrency limits. \"I've used this stack in production many times now ... very robust and very solid and "
      "very fast.\"")
plc("The packing bench is the communication settings of a fieldbus port: compression is the telegram packing, CORS "
    "the list of allowed partners, the concurrency limit the number of connections the port accepts. And like any "
    "setting: test it on the machine, not in the manual.")

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the second week</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">The guard locked the door, the packing bench was swept, and the phone to the depot now "
      "dialled 127.0.0.1. 'Next week,' said Herbert, 'the logbook: what every desk did, and how long it took.' That "
      "one needs new parts from the depot first.</p></div>")
b.table(["rcnc, stage S8: the machine as a service", "From this week"], [
    ["one router per machine section (" + k("/axes") + ", " + k("/job") + ", " + k("/laser") + "), nested in main",
     "1"],
    ["the controller calls the drive simulator's service (by its IP, not by name)", "2"],
    [k("POST /job") + " returns " + k("Result") + ": 202 accepted, or 409 with \"machine not homed\"", "3"],
    ["the browser HMI as static files in " + k("web/") + ", served by " + k("ServeDir"), "4"],
    ["the operator token checked by middleware on the motion router only; status pages stay public", "5"],
    ["the operator's name injected for the event log", "5"],
    ["compressed layer previews; a global limit on simultaneous job uploads, measured", "6"],
])
b.wisdom("Give each department its own router, dial the address that answers, let the guard stand at the door, and "
         "measure every limit before you trust it.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the week</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    [k(".nest(\"/1\", router)"), "put a router under an address prefix", "1"],
    [k(".merge(router)"), "join two routers on the same addresses", "5"],
    ["modular monolith", "one program in clear parts that could move out later", "1"],
    ["router-local state", k(".with_state") + " inside a nested router, unseen by the others", "1"],
    [k("reqwest::get") + ", " + k(".json::<T>()"), "call another service; read its JSON reply", "2"],
    [k("localhost") + " vs " + k("127.0.0.1"), "a name with two addresses vs the address itself", "2"],
    [k("StatusCode"), "every HTTP status as an enum (418 I'm a teapot included)", "3"],
    [k("impl IntoResponse"), "any one reply type, chosen when the program is built", "3"],
    [k("Result<impl IntoResponse, StatusCode>"), "a reply or an error status", "3"],
    [k("map_err") + ", " + k("ok_or"), "turn an error or a None into the server's error, then " + k("?"), "3"],
    [k("(StatusCode, &str)"), "an error status with words for the customer", "3"],
    ["E0308", "mismatched types: here if and else return different replies", "3"],
    [k("fallback_service") + ", " + k("ServeDir"), "serve files for any address no route matched", "4"],
    ["feature flag", "an optional part of a crate, switched on in Cargo.toml", "4, 6"],
    ["token", "a long secret in a header that says who you are", "5"],
    ["middleware, " + k("from_fn"), "a plain async fn turned into a Tower layer", "5"],
    [k("Next") + ", " + k("next.run(req)"), "pass the request on to whatever comes next", "5"],
    [k("route_layer") + " vs " + k("layer"), "guard matched routes only / guard every request", "5"],
    [k("extensions_mut().insert"), "put your own data into the request for later", "5"],
    ["401 Unauthorized", "the guard's refusal", "5"],
    [k("CompressionLayer"), "shrink replies: gzip, deflate, br, zstd", "6"],
    [k("CorsLayer"), "which other sites may call you, and with which methods", "6"],
    [k("ConcurrencyLimitLayer") + ", " + k("GlobalConcurrencyLimitLayer"), "per-service count / one shared count",
     "6"],
    [k("ServiceBuilder"), "a bundle of layers applied as one", "6"],
])

b.render(HERE / "back_office_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
