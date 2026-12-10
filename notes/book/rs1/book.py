"""The Service Counter: Book 23. Rust as a Service (Part 6), lessons 1.0 and 2.0-2.7: the introduction, the
minimal HTTP server, the service stack, the path, query and header extractors, State, mutable state and Extension
layers (items 6.0.1, 6.1.1, 6.2.1-6.2.11).

Source: the captured videos 6.1.1, 6.2.2, 6.2.3, 6.2.5-6.2.11 and the text pages 6.0.1, 6.2.1, 6.2.4 (every detail in
notes.md). Every output box is a real run on this PC: python notes/book/rs1/code/ws_run.py (axum 0.8.9, tokio 1),
plus one real Chrome visit (headers_browser.out).
Build: python notes/book/rs1/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, car, svg, text  # noqa: E402

b = Book("The Service Counter - Rust as a Service, lessons 1.0-2.7", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "23_rust_as_a_service_service_counter.pdf"
WS = HERE / "code" / "ws"
BIN = "service/src/bin/"


def k(s):
    return f"<code>{E(s)}</code>"


def src(name, keep=None, label=None):
    rows = (WS / BIN / f"{name}.rs").read_text(encoding="utf-8").rstrip("\n").splitlines()
    first = 1
    if keep:
        first = keep[0]
        rows = rows[keep[0] - 1:keep[1]]
    lbl = label or f"WRITTEN ({name}.rs, lines {first}-{first + len(rows) - 1})"
    return f'<div class="lbl">{E(lbl)}</div><div class="code">{E(chr(10).join(rows))}</div>'


def outbox(name, label="THE MACHINE SAYS (real run)", first=None, last=None, tight=True):
    rows = b.out_text(name).splitlines()
    if first or last:
        rows = rows[(first or 1) - 1:last]
    if tight:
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
    b.chapter(f"The Service Counter · Chapter {n}", title, video, story)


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
CRATES = find("hello_tree", r"\((\d+) different crates\)").group(1)
assert "h2           NOT in the build" in b.out_text("hello_tree")
assert "AddrInUse" in b.out_text("hello_port_busy")
assert "400 Bad Request" in b.out_text("hello_lifecycle")
assert "must not start with `:`" in b.out_text("path_old")
assert "E0277" in b.out_text("query_option") and "E0594" in b.out_text("state_plain")
RACE = re.findall(r"pages showed (\d+) different numbers", b.out_text("state_race"))
assert RACE[3:] == ["200", "200", "200"] and min(map(int, RACE[:3])) < 200
assert "500" in b.out_text("layers_missing") and "books database" in b.out_text("layers_same_type")
BROWSER_HDRS = len([l for l in b.out_text("headers_browser").splitlines() if l.startswith('    "')])

# ============================================================================== COVER
b.cover("The Service Counter",
        "Arun's first week behind the counter of a busy workshop: the window opens, the slips come in, the clerk "
        "reads them, and a tally on the wall counts every customer (Rust as a Service: introduction, the minimal "
        "HTTP server, the service stack, extractors, State and Extension layers)",
        svg(700, 300,
            box(30, 40, 200, 170, ["the window", "port 3001"], r=6),
            box(60, 120, 140, 60, ["GET /book/12"], mono=True, r=2),
            arrow(230, 125, 300, 125, "slip"),
            box(300, 60, 170, 130, ["the clerk", "(the handler)"], r=6),
            arrow(470, 125, 540, 125, "reply"),
            box(540, 40, 140, 170, ["Hello, 12!"], mono=True, r=6),
            box(300, 215, 170, 50, ["tally: 200"], mono=True, r=2),
            car(40, 230, 0.55, ""),
            text(350, 292, "every slip is bytes in and bytes out; the stack does the reading", 13, italic=True)),
        "Black and white, for printing. Every box marked real run came from this PC.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The first of five books for Herbert Wolverson's Rust as a Service. Foundations already "
      "built a web server in a few lines; this course goes much deeper: how a company runs Rust services, one "
      "building block at a time. This book is the counter: the server opens its window, a request slip comes in, "
      "the clerk reads the boxes on it, and some things are remembered from one customer to the next. The videos "
      "used axum 0.7; this PC runs axum 0.8.9, and every 'Today's road' box is a real difference seen here. Every "
      "server in this book was started, asked by a small robot over the network (a raw socket, Python, curl and "
      "once a real Chrome), and stopped again.</p></div>")
b.table(["In the story", "In Rust (Axum)", PLC], [
    ["the counter window on the street", k("TcpListener::bind(\"127.0.0.1:3001\")"), "the HMI's IP and port"],
    ["the request slip", "an HTTP request: plain bytes on a TCP connection", "a read request telegram"],
    ["the receptionist who reads the slip", "Hyper, the HTTP layer", "the comms driver"],
    ["the checks before the clerk", "Tower layers", "the safety relay before the drive"],
    ["the board: which desk does which job", k("Router") + " and " + k(".route(...)"), "the CASE on the job number"],
    ["the clerk at the desk", "the handler, an " + k("async fn"), "the FB that answers"],
    ["the boxes on the slip", "extractors: " + k("Path") + ", " + k("Query") + ", " + k("HeaderMap"),
     "the telegram's fields"],
    ["the ledger on the wall", k("State") + " in an " + k("Arc"), "the global variable list"],
    ["the tally counter", k("AtomicUsize"), "a counter that one scan writes in one step"],
    ["a tray handed to each desk", k("Extension") + " layers", "parameters wired into one FB only"],
])

# ============================================================================== CH 1  6.1.1 + 6.2.1 + 6.2.2
chap(1, "The counter opens", "videos 6.1.1 Introduction (5:58) · 6.2.2 Minimal HTTP Server (9:09) · text "
     "pages 6.0.1, 6.2.1",
     "'Every company runs its services its own way,' said Herbert. 'So I can't hand you one answer. I can hand you "
     "the building blocks: services that run fast, run efficiently and run safely, so you don't expose data you "
     "shouldn't, and you don't get data races.' The Old Mechanic nodded. 'A counter first. Then the paperwork.'")
panel("The road through the course",
      "The plan of the whole course, as Herbert tells it. A REST server first (JSON over HTTP, \"pretty "
      "ubiquitous\"): a minimal one, then state, then service layers so you don't rewrite authentication over and "
      "over, then routers that nest, so a big program stays a modular monolith until \"we suddenly found ourselves "
      "with a million users\" and one part moves out into its own service. Then error handling, the built-in "
      "middleware, headers. Then tracing, \"better called observability\": not a hundred million log lines with the "
      "one you need \"somewhere around line 900,000\", but the numbers that show where the latency is and what to "
      "fix. Then OpenAPI docs written next to the code, configuration from one host to a cluster, gRPC with Tonic, "
      "WebSockets for live dashboards, a complete service to examine and deploy (alone, in Docker, in a cluster), "
      "and last, service design: templates that work again and again, fitted to what your company needs.")
b.table(["Book", "Lessons", "The picture"], [
    ["23 (this one)", "1.0, 2.0-2.7", "the counter: the server, the slip, the clerk, the ledger"],
    ["24", "2.8-2.21", "the back office: departments, the phone to the depot, the stamp, the guard"],
    ["25", "3.x, 4.0", "the logbook and the catalogue: spans, logs, OpenTelemetry, OpenAPI"],
    ["26", "5.x, 6.x", "the settings card and the radio link: configuration, gRPC"],
    ["27", "7.x-10.0", "the open line and the new branch: WebSockets, deployment, design"],
])
today("The course's outline page (6.0.1) lists five Foundations titles under Tracing (Tokio futures, blocking tasks, "
      "unit tests, errors, file I/O); the real Tracing lessons are timing spans, Axum spans, logging to a file, JSON "
      "and OpenTelemetry. Book 25 follows the lessons, not the outline.")
panel("Fourteen lines and a window",
      "An empty project, then two crates: " + k("cargo add tokio -F full") + " (every feature while learning; turn "
      "them down later if size matters) and " + k("cargo add axum") + ", the web stack from the people who built "
      "Tokio, usually among the five fastest HTTP servers. The " + k("tokio::main") + " macro makes " + k("main")
      + " async: the program waits on the network far more than it computes. A " + k("Router") + " says which "
      "function answers which address (the builder pattern again); Tokio's own " + k("TcpListener") + " binds the "
      "window to 127.0.0.1 port 3001 (bind is the name of the OS call, and it is awaited because the OS answers "
      "later); a printed line tells whoever runs it where to point the browser; and " + k("axum::serve")
      + " turns control over to Axum, which from now on calls your handler for every request.",
      src("hello"), outbox("hello_run"))
b.mentor("The handler is async too: it says nothing about the network, but every handler waits on something sooner "
         "or later. And look at the 404 and the 405: you wrote neither. The stack answered them.")
today(f"The course file builds unchanged on axum 0.8.9. The build pulls in {CRATES} different crates: hyper, "
      "hyper-util, tower, http, mio, serde_json are among them, h2 (HTTP/2) is not. In the video the build went past "
      "H2; axum 0.8 turns on HTTP/1 only by default.")
panel("When the window is already taken",
      "Herbert's " + k("unwrap") + " after " + k("bind") + " stands for the cases a real program must handle: the "
      "port in use, an address that is not valid. Here a second copy was started while the first still held the "
      "port:", outbox("hello_port_busy"),
      after="On Windows the code is 10048, " + k("AddrInUse") + ". For a service that cannot run without its port, "
      "stopping right there is a fair answer; the message says exactly why.")
plc("The listener is the HMI's IP address and port: one program owns it. The second copy is a second PLC on the "
    "same address: it does not share, it faults. " + k("axum::serve") + " is the cyclic task you start once; from "
    "then on the runtime calls your code, you do not call it.")

# ============================================================================== CH 2  6.2.3
chap(2, "What happens to a slip", "video 6.2.3 Understanding the Service Stack (6:58)",
     "'Fourteen lines,' said Arun, 'and it already answers three kinds of request.' 'Because three layers of people "
     "stand behind your clerk,' said Herbert. 'Let's follow one slip from the street to the desk and back.'")
b.raw(svg(700, 250,
          box(20, 20, 140, 46, ["the browser"], r=6),
          box(20, 190, 660, 46, ["Tokio: the runtime, tasks, the socket (green threads with work stealing)"], r=4),
          box(20, 140, 660, 40, ["Hyper: bytes <-> a typed HTTP request (also under Actix and Rocket)"], r=4),
          box(20, 90, 660, 40, ["Tower: the layers (auth, timeouts, limits, compression)"], r=4),
          box(330, 20, 150, 46, ["Router"], r=6),
          box(530, 20, 150, 46, ["your handler"], r=6),
          arrow(160, 43, 330, 43, "the slip (bytes)", ly=36),
          arrow(480, 43, 530, 43)))
panel("The slip's road",
      "The browser writes the request: the address, the host, who it is, what it accepts, which languages, "
      "whether it takes compression, where it came from, its cookies: \"quite a bit of text\". It opens a TCP "
      "connection to port 3001; the bound socket wakes up; Axum starts a new task for this customer (a task, not a "
      "thread). The slip arrives as plain bytes. Hyper reads them into a typed request. Tower runs every layer you "
      "switched on. The router matches the address and calls your handler. On the way back: the outbound layers "
      "(compression, HTTPS), Hyper turns the answer into bytes, the task sends them. \"You didn't write anything. "
      "That's what the stack is doing for you.\"")
panel("The slip itself, byte for byte",
      "The same road, without a browser: the robot opened a plain TCP connection and typed the request by hand. "
      "Every byte that came back is shown, the line ends written as \\r\\n.",
      outbox("hello_lifecycle", "THE MACHINE SAYS (real run)", 1, 9),
      after="The status line, three headers Hyper added on its own (the type, the length, the date), a blank "
            "line, then your 22 bytes.")
panel("A slip in the wrong language",
      "Then two words that are not HTTP at all:", outbox("hello_lifecycle", "THE MACHINE SAYS (real run)", 11),
      after="Hyper answered 400 Bad Request and closed. Your handler never ran: the receptionist sent the customer "
            "away at the door.")
b.mentor("Every hand-over on that road is an await. Await means: this may take a moment, serve someone else. That is "
         "how one small program keeps thousands of customers moving.")
plc("Tokio is the PLC's task scheduler, Hyper is the comms driver that unpacks the telegram, Tower is the row of "
    "permissives before the output, and the handler is the one function block that answers. A malformed telegram is "
    "rejected by the driver, long before your FB sees it.")

# ============================================================================== CH 3  6.2.4-6.2.6
chap(3, "Reading the boxes on the slip", "text page 6.2.4 · videos 6.2.5 Path Extraction (5:43) · 6.2.6 Query "
     "Extraction (4:10)",
     "'So far your clerk gives every customer the same card,' said Herbert. 'Static. Let's make him read the slip. "
     "Say we run a bookstore, I like reading books, and the customer asks for book number twelve.'")
panel("The registration number on the slip: Path",
      "The handler of chapter 1 takes no parameters: it asks for nothing about the request. An extractor is a "
      "parameter that asks: it runs in the request part of the road, before your code. " + k("Path") + " reads a "
      "piece of the address. The route marks the piece with a placeholder; the parameter " + k("Path(id): Path<u32>")
      + " destructures it (destructuring in a parameter, \"doesn't get used very often\") and says what type it "
      "must be. The function's name has no link to the route but the router: no magic.",
      src("path"))
today("The course writes the placeholder " + k("/book/:id") + ". On axum 0.8.9 that program builds, then stops at "
      "start-up:</p>" + outbox("path_old") + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">The 0.8 spelling is "
      + k("/book/{id}") + ", the one in the listing above.")
panel("What the customer gets when the box is wrong",
      "Herbert: give it a word or 3.14 \"and the handler will not be called\". The robot tried, and read what came "
      "back:", outbox("path_run", first=3))
b.mentor("The clerk never saw word, 3.14, -1 or the number one past the largest u32. Axum sent them back with a 400 "
         "and the reason, and the clerk's code has no checks at all. The type is the check.")
panel("The ticked options: Query",
      "Older and more complicated systems pass a query string: " + k("?id=12&foo=bar") + ". The route names no "
      "placeholder; the handler takes " + k("Query(params): Query<HashMap<String, String>>") + " and decides what "
      "to do with whatever came. Herbert dumps it back with " + k("{:#?}") + ". Browsers use it a lot; server to "
      "server usually posts a big JSON request instead.",
      src("query", (20, 25)), outbox("query_run", first=3, last=23),
      after="Stopped and started again, the server gave the first dump in the same order: colour, id, foo.")
b.mentor("Four things the dump told us that the video did not. The order is the map's, not yours: id, foo, colour "
         "came back as colour, id, foo. No query at all is an empty map, and the clerk still runs. A key sent twice "
         "keeps only the last value. And %20 and + arrive as spaces: Axum decoded them.")
plc("Path is a telegram field at a fixed position with a fixed type: wrong type, the driver rejects the telegram. "
    "Query is a list of optional named parameters, like a recipe with only the values the operator changed.")

# ============================================================================== CH 4  6.2.7
chap(4, "The envelope and every box at once", "video 6.2.7 Header Extraction & More Extractors (6:29)",
     "'The slip comes in an envelope,' said Herbert, 'and the envelope is covered in stamps the customer never "
     "noticed putting there.' He held up his own: 'host, user agent, what I accept, my language, my compression.'")
panel("The stamps on the envelope: HeaderMap",
      "Headers are usually handled by layers, but a bespoke handler may read them to shape the reply or to decide "
      "about access. " + k("HeaderMap") + " lives in " + k("axum::http::header") + ", not with the extractors, "
      "because it works on both sides: on the slip and on the reply. No destructuring this time: the type alone "
      "asks for it.", src("headers", (18, 23)))
panel("Three customers, three envelopes",
      "Python and curl send a few stamps each; curl carried one of our own, " + k("x-operator: arun") + ", and it "
      "arrived like any other:", outbox("headers_run", first=2))
panel("And a real browser",
      f"Then Chrome on this PC opened the same address. The page showed {BROWSER_HDRS} stamps:",
      outbox("headers_browser", "THE MACHINE SAYS (real run, read off the Chrome page)"),
      after="Herbert's Firefox sent the same kinds: the browser, what it accepts, the language, the compressions. "
            "Chrome adds client hints (" + k("sec-ch-ua") + ") and fetch metadata (" + k("sec-fetch-*") + "). No "
            "cookie: nobody has set one for 127.0.0.1.")
panel("Every box at once",
      "Axum's docs list \"a truly exhaustive\" set of extractors: the whole body as text or bytes, Hyper's whole "
      "request, JSON straight into a strong type (Herbert's advice when the shape is predictable). And one handler "
      "can take as many as it wants:", src("combo", (16, 26)), outbox("headers_combo", first=2))
panel("A box the customer may leave empty",
      "Last, Herbert wraps the query in an " + k("Option") + ": Some with the map when there is a query string, None "
      "when there is not. The same handler, on this PC:", src("query_option", (20, 28)),
      compiler("query_option", last=11))
today("In axum 0.8 an " + k("Option<T>") + " extractor needs " + k("T") + " to say what 'missing' means (the trait "
      + k("OptionalFromRequestParts") + "), and " + k("Query") + " does not. What builds is the " + k("Result")
      + ": Ok with the map, or Err with the reason it could not be read. And a missing query string is not an error "
      "at all: it is an empty map.</p>" + src("query_result", (15, 22)) + outbox("query_result")
      + "<p class=\"small\" style=\"margin:0.5mm 0 0 0;\">With " + k("u32") + " values, " + k("id=twelve") + " lands in "
      "Err; the clerk decides what to say instead of a bare 400.")
plc("The envelope's stamps are the telegram header: source address, length, type. A field the operator may leave out "
    "needs a rule for 'not there': a default value, or an explicit 'not set' flag, never a guess.")

# ============================================================================== CH 5  6.2.8 + 6.2.9
chap(5, "The ledger on the wall", "videos 6.2.8 Add a Simple Tower Layer: State (7:19) · 6.2.9 Mutable State "
     "(6:17)",
     "'A counter that forgets every customer is not much of a counter,' said the Old Mechanic. 'Somewhere it has to "
     "remember: the settings, the way to the parts store, how many came in today.' 'State,' said Herbert. 'It is "
     "what blows up web servers, because there are so many ways to do it. Axum gives you two. The simple one first.'")
panel("One ledger, many readers: State in an Arc",
      "The settings go in a struct, the struct in an " + k("Arc") + ": one copy, and every clone is a pointer and "
      "an atomic count, \"almost free\", hundreds of nanoseconds. When the last pointer goes, the value is freed: "
      "\"garbage collection light\", with no collector. " + k(".with_state(...)") + " hangs the ledger on the "
      "router, and any handler that asks with " + k("State(config): State<Arc<MyConfig>>") + " gets it: no global "
      "variables.", src("state", (6, 16)), src("state", (28, 30)), outbox("state_run"))
panel("If the ledger is never hung up",
      "The handler asks for State but the router never got " + k(".with_state") + ". The compiler stops it, at "
      + k("axum::serve") + ":", compiler("layers_no_state"),
      after="A " + k("Router<Arc<MyConfig>>") + " is a router that still owes its handlers a value of that type. "
            "Only a router that owes nothing can be served.")
b.mentor("Herbert's caveat: one with_state per router. For a small program with the same settings everywhere it is "
         "the right tool. For a big one, wait for chapter 6.")
panel("A tally on the wall: a counter in the state",
      "Rust's rule holds for servers too: many readers, or one writer. A plain number cannot be shared for "
      "writing. Herbert's first sentence was \"if we try to make that, say, a U32\", and here is what happens when "
      "you do:", compiler("state_plain"),
      after="An " + k("Arc") + " only lends shared references. So the counter becomes an " + k("AtomicUsize")
            + ": interior mutability, a number that can be changed through a shared reference, safely.")
panel("You are visitor number...",
      "The GeoCities counter, rebuilt: " + k("fetch_add(1, Ordering::Relaxed)") + " adds one, " + k("load")
      + " reads it for the page. Relaxed is enough for a counter, because the order of the additions does not change "
      "the total. (The other orderings come from the C++ standard; Herbert keeps them for a later class.)",
      src("state_mut", (29, 34)), outbox("state_mut_run", first=2))
panel("Two hundred customers at the same moment",
      "One after the other it counts 1, 2, 3. Then the robot sent 200 requests at exactly the same moment, three "
      "times over, and collected the number every page showed:", outbox("state_race", first=1, last=10),
      after="The tally never lost a customer: the highest number is 200 every time. But some pages showed the same "
            "number twice, and the number below it never. The add and the read are two steps: between them, another "
            "customer's add slips in. Both see the later total.")
panel("Keep the ticket you were handed",
      k("fetch_add") + " already returns the value it replaced. Keep that, add one, and each visitor has a "
      "number nobody else can get:", src("state_ticket", (20, 23)), outbox("state_race", first=11),
      after="Three runs, 200 different numbers every time. No lock, no race; just one step instead of two.")
b.mentor("Herbert said there is no chance of a race, and for the tally he is right: no visit is lost, nothing is "
         "torn. The race is in the page. Atomic makes one operation safe; two atomic operations in a row are not one "
         "atomic operation.")
panel("When the ledger gets big",
      "Bigger state: a " + k("Mutex") + " around the whole thing, or many small locks inside it, one per piece, so "
      "each handler locks only what it needs. Lock the whole ledger and every other handler queues behind you.")
plc("The ledger is the global variable list. The tally is the classic double-scan bug: one rung adds, the next rung "
    "reads, and an interrupt task adds in between. On a PLC you read the result of the same instruction that did the "
    "add; " + k("fetch_add") + "'s return value is exactly that.")

# ============================================================================== CH 6  6.2.10 + 6.2.11
chap(6, "A tray for each desk", "videos 6.2.10 Multiple States (8:56) · 6.2.11 Quick Recap on State and Layers "
     "(2:44)",
     "'One ledger for the whole company,' said Herbert, 'and every department wants to write in it. Now you have "
     "locks, queues and three teams arguing over one struct. Better: small trays, each with one thing in it, and "
     "every desk takes only the trays it needs.'")
panel("Two trays: Extension layers",
      k("Extension") + " is how Axum talks to Tower: data inserted on the way in and pulled out by the handler (or, "
      "later, whole layers you write yourself). Each piece goes in its own " + k("Arc") + " (extensions must be "
      "cloneable), each gets its own " + k(".layer(Extension(...))") + ", and the handler asks for each by type. Tower "
      "clones the pointers and hands them over in the layers part of the road from chapter 2.",
      src("multi_state", (7, 27)), src("multi_state", (38, 47)), outbox("layers_run", first=2))
panel("A tray nobody put out",
      "Leave one " + k(".layer") + " out. With State, the compiler stopped us. With Extension:",
      outbox("layers_missing"),
      after="It builds, it starts, and the first customer gets a 500. State is checked when you build; Extension "
            "only when a request arrives. The message is good; the timing is not.")
panel("Two trays of the same kind",
      "Herbert: Axum matches the trays by type, so give each database its own strong type, \"please use a better "
      "name\" than database 1 and database 2. Here two " + k("Arc<String>") + " trays, the books database first, the "
      "products database second:", src("same_type", (8, 14)), outbox("layers_same_type"),
      after="The handler got the books database, and nothing warned anyone. Each " + k(".layer") + " wraps the ones "
            "before it, so the last one added runs first; the first one added puts its tray down last, on top. One "
            "type, one tray: the other is silently gone.")
panel("A tray that cannot be copied",
      "Extensions must be cloneable. A counter without " + k("Arc") + " and without " + k("Clone") + ":",
      compiler("layers_no_clone", last=8),
      after="The handler error says nothing about Clone. The message itself suggests " + k("#[axum::debug_handler]")
            + " (it needs Axum's " + k("macros") + " feature). Put on the handler, it adds a message that points at "
            "the parameter:")
b.raw('<div class="scene">' + compiler("layers_no_clone_debug", first=6) + "</div>")
panel("The recap (6.2.11)",
      "A router connects a request to what you want done. It holds state to inject, and it offers layers: code that "
      "runs, or data to inject. State: light and shared by the whole router. Extension data: smaller, focused "
      "pieces, spread where they are needed. Routers can hold routers, each with its own state, unseen by the "
      "other: a hierarchy for teams, later in the course. And no exceptions to Rust's rules just because it is a web "
      "server: the state goes in an " + k("Arc") + " so it is not copied per customer, and anything that changes "
      "needs an atomic, a " + k("Mutex") + " or an " + k("RwLock") + ", outside (" + k("Arc<Mutex<MyData>>")
      + ") or inside (" + k("Arc<MyData>") + " with atomic or locked fields). \"The safety isn't optional. You're "
      "stuck with it. It's also something that you benefit from.\"")
plc("Extension layers are parameters wired into one function block's inputs instead of a global list: each FB sees "
    "only what it is given. Two inputs of the same type and no names is the classic wiring mistake: the FB reads "
    "whichever wire was landed last.")

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the first week</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">Arun turned the sign on the window to Closed and killed the last server by hand. 'Tomorrow,' "
      "said Herbert, 'the back office: departments behind the counter, a phone to the depot, a stamp on every reply, "
      "and a guard at the door.' The Old Mechanic was already drawing: a counter window, and behind it a printer.</p>"
      "</div>")
b.table(["rcnc, stage S8: the machine as a service", "From this week"], [
    ["the controller's HMI port: one listener, its address printed at start", "1"],
    [k("GET /axes") + " answers from a handler; wrong addresses and methods get 404 and 405 for free", "1, 2"],
    [k("GET /axes/{name}") + " with a typed " + k("Path") + ": " + k("/axes/q") + " is refused before your code runs",
     "3"],
    ["optional settings in the query (" + k("?units=um") + "), with a rule for 'not there'", "3, 4"],
    ["an " + k("x-operator") + " header read in one handler (the operator token comes in Book 24)", "4"],
    ["the machine's state (positions, layer number) in an " + k("Arc") + " behind " + k("with_state"), "5"],
    ["the layer counter as an atomic, the number taken from the same " + k("fetch_add") + " that moved it", "5"],
    ["separate trays for the drive status and the job queue, each its own type", "6"],
])
b.wisdom("Let the type check the slip, take your number from the same step that counted you, and give every tray "
         "its own name.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the week</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["REST, JSON over HTTP", "services that answer HTTP requests, usually with JSON", "1"],
    ["modular monolith", "one program in clear parts, any of which can move out later", "1"],
    ["observability", "seeing what a running service does: logs, timings, metrics", "1"],
    [k("axum"), "the web framework on top of Tokio, Hyper and Tower", "1"],
    [k("Router") + ", " + k(".route()"), "the table from address and method to handler", "1"],
    [k("TcpListener::bind"), "take a port on an address; fails if it is in use", "1"],
    [k("axum::serve"), "hand the listener and the router to Axum, which runs them", "1"],
    ["handler", "an async fn that answers one route", "1"],
    [k("Html<T>"), "a response sent as text/html", "1"],
    ["404, 405, 400, 500", "not found / wrong method / bad request / server error", "1-6"],
    ["Hyper", "the HTTP layer: bytes to a typed request and back", "2"],
    ["Tower", "the middleware layers between Hyper and the router", "2"],
    ["await boundary", "a point where the task may wait and others run", "2"],
    ["extractor", "a handler parameter that reads part of the request", "3"],
    [k("Path<T>"), "a typed piece of the address; " + k("{id}") + " in the route (0.7: " + k(":id") + ")", "3"],
    [k("Query<T>"), "the query string, " + k("?a=1&b=2") + ", into a map or a struct", "3"],
    [k("HeaderMap"), "every header of the request (or of a reply)", "4"],
    [k("Result<Query<T>, QueryRejection>"), "a query that may fail, with the reason", "4"],
    [k("#[axum::debug_handler]"), "a macro for clearer handler errors (feature " + k("macros") + ")", "6"],
    [k("State<T>") + ", " + k(".with_state()"), "one shared value for a router, checked by the compiler", "5"],
    [k("Arc<T>"), "one value, many cheap pointers, freed when the last goes", "5"],
    [k("AtomicUsize") + ", " + k("fetch_add") + ", " + k("load"), "a number changed safely through a shared reference",
     "5"],
    [k("Ordering::Relaxed"), "no ordering promise beyond the operation itself: enough for a tally", "5"],
    ["interior mutability", "changing something through a shared reference, safely", "5"],
    ["E0594", "cannot assign to data in an " + k("Arc"), "5"],
    [k("Extension<T>"), "data put on the request by a layer, matched by type, checked at run time", "6"],
    [k(".layer()"), "wrap the router in a Tower layer; the last added runs first", "6"],
])

b.render(HERE / "service_counter_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
