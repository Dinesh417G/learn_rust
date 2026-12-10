"""The New Machine on the Old Line: Book 28. Part 7 webinar 7.1.1 Introducing Rust into your Company Ecosystem
(Herbert Wolverson, 56 min): why and where Rust fits, how to start without a forklift, Rust in a service-oriented
architecture (web server, JSON, SQLite, timing, raw TCP), message queues, Rust inside Python and Go, legacy C.

Source: the captured webinar 7.1.1, the slide deck and the course code (every detail in notes.md). Every output box is
a real run on this PC: python notes/book/w1/code/ws_run.py (axum 0.8.9, sqlx 0.8.6, reqwest 0.13, bincode 1.3.3, cc).
PyO3 (0.18.3 and 0.30.1, maturin 1.16) and Go 1.27.5 were added on 2026-12-10 at the student's word (parts py and
go); cgo needs gcc, which this PC lacks, so Go loads the Rust DLL at run time.
Build: python notes/book/w1/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, svg, text  # noqa: E402

b = Book("The New Machine on the Old Line - webinar: Introducing Rust into your Company Ecosystem", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "28_webinar_rust_in_company_new_machine.pdf"
CODE = HERE / "code"
COURSE = HERE.parents[2] / "ardan" / "ArdanLabs_RustInYourEnterprise"


def k(s):
    return f"<code>{E(s)}</code>"


def _rows(path):
    p = CODE / path if (CODE / path).exists() else COURSE / path
    return p.read_text(encoding="utf-8").rstrip("\n").splitlines()


def src(path, first=1, last=None, label=None):
    """Lines first..last of a file under code/ (or the course repo); last=None: up to the first line that is '}'."""
    rows = _rows(path)
    if last is None:
        last = next(i for i in range(first, len(rows) + 1) if rows[i - 1] == "}")
    part = rows[first - 1:last]
    lbl = label or f"WRITTEN ({path.split('/')[-1]}, lines {first}-{last})"
    return f'<div class="lbl">{E(lbl)}</div><div class="code">{E(chr(10).join(part))}</div>'


def box_of(rows, label="THE MACHINE SAYS (real run)"):
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


def outbox(name, label="THE MACHINE SAYS (real run)", first=None, last=None):
    rows = b.out_text(name).splitlines()
    if first or last:
        rows = rows[(first or 1) - 1:last]
    rows = [r for r in rows if not re.fullmatch(r"\s*\|?\s*", r)]
    return box_of(rows, label)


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
    b.chapter(f"The New Machine · Chapter {n}", title, video, story)


def plc(s):
    b.raw(f'<div class="scene"><h3>{PLC}</h3><p>{s}</p></div>')


def today(s, *blocks, after=""):
    if blocks or after:
        s = s + "</p>" + "".join(blocks) + (more(after) if after else '<p style="margin:0">')
    b.raw(f'<div class="road"><b>Today\'s road</b><p class="small" style="margin:0.5mm 0 0 0;">{s}</p></div>')


def more(s):
    return f'<p class="small" style="margin:0.5mm 0 0 0;">{s}'


def find(name, pat):
    m = re.search(pat, b.out_text(name))
    if not m:
        raise SystemExit(f"{name}: no match for {pat!r}")
    return m


# ---- facts from the real runs ---------------------------------------------------------------------------------
assert "could not find `Server` in `axum`" in b.out_text("road_course_hello")
assert "extern blocks must be unsafe" in b.out_text("road_crust24")
assert "unsafe attribute used without unsafe" in b.out_text("road_say_hello24")
LINES = {m.group(1): int(m.group(2)) for m in re.finditer(r"(\S+/src/main\.rs)\s+(\d+) lines", b.out_text("road_lines"))}
assert LINES["course_hello/src/main.rs"] == 16 and LINES["hello_world/src/main.rs"] == 12
assert LINES["hellojson_webservice/src/main.rs"] == 24 and LINES["hellodb_webservice/src/main.rs"] == 35
assert LINES["tcp_server/src/main.rs"] == 48 and LINES["tcp_server_client/src/main.rs"] == 44
assert "Hello, world!" in b.out_text("hello_world_run") and '{"message":"Hello, World!"}' in b.out_text("hello_json_run")
assert "set `DATABASE_URL` to use query macros online" in b.out_text("db_no_url")
assert "(code: 14) unable to open database file" in b.out_text("db_no_file")
assert "Applied 20230505161820/migrate initial" in b.out_text("db_relative")
assert "(code: 14) unable to open database file" in b.out_text("db_relative")
assert '"Hello Universe!"' in b.out_text("db_run")
assert "code: 14" in b.out_text("db_elsewhere") and "exit code 101" in b.out_text("db_elsewhere")
TR = b.out_text("timed_release")
T_DB_LOCAL, T_DB_IP, T_PLAIN = [int(x) for x in re.findall(r"Average time: (\d+) µs", TR)]
W_LOCAL, W_IP, W_PLAIN = [float(x) for x in re.findall(r"whole run: ([\d.]+) s", TR)]
assert T_DB_LOCAL == T_DB_IP and W_LOCAL > W_IP and T_PLAIN < T_DB_IP
T_DEBUG = int(find("timed_debug", r"Average time: (\d+) µs").group(1))
J_DEBUG, J_REL = [int(x) for x in re.findall(r"Average time: (\d+) nanoseconds", b.out_text("json_timing"))]
TCP = b.out_text("tcp_run")
T_TCP = [int(x) for x in re.findall(r"Average time: (\d+) µs", TCP)]
W_TCP = float(find("tcp_run", r"whole run: ([\d.]+) s").group(1))
assert TCP.count("Unable to read size: Kind(UnexpectedEof)") == 2
WARN = b.out_text("warnings")
assert "irrefutable `if let` pattern" in WARN and "unused variable: `message`" in WARN
assert "2 passed" in b.out_text("crust_test")
BIG = b.out_text("crust_big")
assert "attempt to multiply with overflow" in BIG and "3 passed" in BIG
FFI = b.out_text("ffi_python")
ROUNDS = re.findall(r"round (\d): python print ([\d.]+) us, rust call ([\d.]+) us", FFI)
assert len(ROUNDS) == 3
LIB_BYTES = find("ffi_python", r"say_hello\.lib\s+([\d,]+) bytes").group(1)
DLL_BYTES = find("ffi_python", r"say_hello\.dll\s+([\d,]+) bytes").group(1)


PY_SPEED = [float(a.replace(",", "")) / float(b_) for a, b_ in
            re.findall(r"round 2: sum of i\*i % 7 below 10,000,000 = [\d,]+: Python ([\d,]+) ms, Rust ([\d.]+) ms",
                       b.out_text("py_speed"))]
assert len(PY_SPEED) == 1 and "Hello, world!" in b.out_text("py_course")
assert "no method named `add_wrapped`" in b.out_text("py_course_on_030")
assert b.out_text("py_maturin").rstrip().endswith("Hello, world!")
assert 'C compiler "gcc" not found' in b.out_text("go_cgo")
GO_FIRST = find("go_dll", r"round 1: go print \S+, rust call (\S+)").group(1)
GO_AVG = re.findall(r"average of 10000: go print (\S+), rust call (\S+)", b.out_text("go_dll"))
assert len(GO_AVG) == 4


def lines_of(name, start, end=None):
    rows = b.out_text(name).splitlines()
    i = next(n for n, r in enumerate(rows) if re.search(start, r))
    j = next((n for n, r in enumerate(rows[i + 1:], i + 1) if end and re.search(end, r)), len(rows))
    return [r for r in rows[i:j] if r.strip()]


b.raw("<style>.out { overflow-wrap: anywhere; }</style>")

# ============================================================================== COVER
b.cover("The New Machine on the Old Line",
        "Arun's company already runs a whole fleet of systems. Where does one new Rust machine go, how does it plug "
        "into the old ones, and how do you swap an old part without stopping the line? (webinar: Introducing Rust "
        "into your Company Ecosystem)",
        svg(700, 300,
            box(20, 30, 150, 70, ["the web counter", "axum + JSON"], r=6),
            box(20, 120, 150, 70, ["the records room", "SQLx + SQLite"], r=6),
            box(20, 210, 150, 60, ["the direct pipe", "TCP + bincode"], r=6),
            box(275, 90, 150, 110, ["the new machine", "Rust"], r=6),
            arrow(170, 65, 275, 120, ""),
            arrow(170, 155, 275, 145, ""),
            arrow(170, 240, 275, 175, ""),
            box(530, 20, 150, 60, ["the Python shop", "PyO3"], r=6),
            box(530, 110, 150, 60, ["the Go shop", "C door"], r=6),
            box(530, 200, 150, 70, ["the old relay cabinet", "legacy C + tests"], r=6),
            arrow(425, 120, 530, 50, ""),
            arrow(425, 145, 530, 140, ""),
            arrow(425, 175, 530, 230, ""),
            text(350, 292, "one machine at a time, never the whole line in one night", 13, italic=True)),
        "Black and white, for printing. Every box marked real run came from this PC.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The first of five books for the bundle's webinars. This one is a single hour, recorded live "
      "with questions in the chat: Herbert Wolverson on where Rust goes in a company that already has a fleet of "
      "systems. His code is from May 2023 (axum 0.6, sqlx 0.6, reqwest 0.11, pyo3 0.18, edition 2021). This PC "
      "runs it on axum 0.8.9, sqlx 0.8.6 and reqwest 0.13; the course code is kept where it still builds. The Python "
      "and Go parts were run later the same evening (PyO3, maturin and Go downloaded at the student's word). Every 'Today's road' box is something the runs "
      "showed that the webinar did not.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["the new machine", "one Rust program in an existing system", "a new drive on an old line"],
    ["the itch", "the one slow or crashing part Rust should fix first", "the station that limits the cycle"],
    ["the forklift", "rewriting everything at once", "replacing the whole line in one shutdown"],
    ["the web counter", k("axum") + " + " + k("tokio"), "the HMI web server"],
    ["the waybill", k("serde") + " + " + k("Json<T>"), "a fixed telegram layout"],
    ["the records room", k("sqlx") + ": migrations, pool, " + k("query_as!"), "recipe table on the SD card"],
    ["the direct pipe", "raw TCP, size first, " + k("bincode"), "a cyclic fieldbus frame"],
    ["the notice board", "Kafka, ZeroMQ, RabbitMQ", "a shared mailbox of messages"],
    ["the adapter plate", "PyO3: Rust as a Python module", "a gateway card for another bus"],
    ["the standard coupling", k('extern "C"') + ", " + k("#[no_mangle]") + ", C strings", "the 24 V / 4-20 mA everybody speaks"],
    ["the old relay cabinet", "legacy C wrapped by " + k("cc") + " and tested", "old relay logic being moved into the PLC"],
])

# ============================================================================== CH 1
chap(1, "Why a new machine?", "webinar 7.1.1 Introducing Rust into your Company Ecosystem, 0:00-5:50 · slides 1-6",
     "'Unless you're a start-up that just put up its first server,' said Herbert, 'you already have a whole bunch of "
     "systems. The question I get all the time: I want some Rust. Where do I put it, how does it work with what we've "
     "got, and how do I do it without breaking everything if it turns out a bad idea?'")
panel("Seat belts fitted at the factory",
      "Safety first. No buffer overflows, no use-after-free: the old weak spots that plagued projects for years. C++ "
      "has safety features too, but you opt in to them; in Rust they are on by default, and you opt out only where "
      "performance needs it. From Go or Java you already have much of the safety, but not the protection against "
      "<b>data races</b>: Rust checks every place two threads could share data without care, 'unbelievably thorough'. "
      "It once caught data that crossed a thread boundary and came back while his code assumed it was still there.")
panel("Speed, and no sweeper in the cab",
      "Rust compiles to native code through LLVM with heavy optimisation. None of the examples today is optimised, "
      "and they are still fast. At TechEmpower's web benchmarks five of the top ten servers were Rust; he uses Axum "
      "and Rocket. There is no garbage collector: memory is taken only when you ask. A collected language is like a "
      "truck whose driver stops at random to sweep the cab: 90 % of the trips are fast, and a few have long pauses. "
      "Rust's latency is predictable, which is why it is talked about for safety-critical work like a car's brakes. "
      "In LibreQoS, code that talks to the Linux kernel was ported from C to Rust: about 25 Gbit/s of traffic shaped "
      "in software.")
panel("The knobs are there when you need them",
      "You can take control of memory allocation, threads, stack size and buffers; if you don't, sensible defaults. "
      "And the people: Stack Overflow's most loved language year after year; expressive (much done in little code you "
      "can still read in six months); a large ecosystem of crates, a blessing and a curse, because the hard part is "
      "knowing which are good. Together: productive.")
plc("A new drive on an old line is chosen for what it does that the old ones can't: a safe torque-off that is wired "
    "in, not an option card; a cycle time that does not jitter. Rust's case is the same: safety on by default, "
    "predictable timing.")

# ============================================================================== CH 2
chap(2, "Where it fits, and no forklift", "webinar 7.1.1, 5:50-8:00 · slides 7-9",
     "'A faster truck doesn't help,' said the Old Mechanic, 'if it spends the day waiting at the loading dock.'")
panel("Where Rust shines",
      "When you need raw performance. A handful of transactions now and then? Any language will keep up. If the "
      "problem is <b>CPU-bound</b> (crunch numbers, collect data, fast), Rust is a great fit. If it is <b>I/O-bound</b> "
      "(waiting on others), Rust may help a little, but a program that spends 99 % of its time waiting for a database "
      "is not sped up: Rust doesn't make the database faster. Rust also fits where many things run at once ('fearless "
      "concurrency', threads or green threads), where latency must be predictable (brakes, a financial transaction a "
      "user waits for), and where safety matters for customer-facing programs people will try to break.")
panel("Find an itch, and scratch it with Rust",
      "Look at the systems you have and find the spot that annoys you: slow, crashing, or just disliked, ideally one "
      "Rust is suited to. Get a little time from your manager, solve that problem, test it, run it side by side in "
      "production and show what it did, and how productive you were. A small, low-risk trial.")
panel("Avoid forklifting",
      "Do not replace the whole system in one go: he has seen companies do it and usually regret it. Replace parts "
      "one at a time, carefully; once you are sure, take bigger chunks. 'You'll have a much easier time explaining to "
      "a manager that you'd like to take a small risk than that you'd like to rewrite everything the company has done "
      "for the last X years.'")
plc("Nobody replaces a whole line in one weekend shutdown. One station gets the new drive, runs beside the old ones for "
    "a month, and the numbers decide the next station. The bottleneck station first: a faster drive on a station that "
    "waits for parts changes nothing.")

# ============================================================================== CH 3
chap(3, "The web counter in 16 lines", "webinar 7.1.1, 8:00-10:00 · slides 10-11",
     "'Service-oriented doesn't have to mean microservices,' said Herbert. 'Services of any size, from a fairly big "
     "monolith down to nano-services that do one thing, talking to each other over the network.'")
panel("Tokio and Axum",
      "Two crates do the work. <b>Tokio</b> is green threading: a few system threads, and on them many async tasks "
      "taking turns. When a request waits on a database, its task pauses and the thread serves others. <b>Axum</b> "
      "is the web layer, from the Tokio project, fast and updated often; he recommends it for everything server-side: "
      "serialization, dependency injection, even WebSockets and streaming video. " + k("#[tokio::main]") + " rewrites "
      + k("main") + " with sensible defaults; a Router sends " + k("/") + " to a handler that returns the text.",
      src("ws/course_hello/src/main.rs", 1, 16, "WRITTEN (the course's helloworld_webservice/src/main.rs, 16 lines)"))
today("On today's Axum the course's file does not build:</p>" + compiler("road_course_hello")
      + more("Axum 0.7 removed " + k("axum::Server") + ". Today you open the listener with Tokio and hand it to "
             + k("axum::serve") + ", and the file shrinks to " + str(LINES["hello_world/src/main.rs"]) + " lines:</p>")
      + src("ws/hello_world/src/main.rs", 1, 12, "WRITTEN (hello_world/src/main.rs, today's version)")
      + outbox("hello_world_run", first=2, last=8))
plc("The web counter is the HMI's web server: one route per page, one handler per route. The task that waits on a "
    "slow answer does not block the others, like an HMI that keeps updating while one page waits for the PLC.")

# ============================================================================== CH 4
chap(4, "The waybill", "webinar 7.1.1, 10:00-11:45 · slide 12",
     "'Nobody needs Hello World beyond learning,' said Herbert. 'JSON has become the lingua franca of services.'")
panel("Serde",
      k("serde") + " is the de facto standard for turning Rust data into a format and back, and it talks to nearly "
      "every format he has needed. With its " + k("derive") + " feature one line, " + k("#[derive(Serialize)]")
      + ", writes all the code that turns a struct into JSON; " + k("Deserialize") + " reads JSON into a strongly "
      "typed struct with few copies. The handler returns " + k("Json<HelloJson>") + ": Axum turns it into the reply. "
      "Strong types mean the JSON is always valid. Nest structs as deep as you like, as long as every part is "
      "serializable; he saw it slow down around 3 GB of JSON: 'if you're sending that much, maybe JSON isn't what you "
      "need'.",
      src("ws/hello_json/src/main.rs", 11, 20, "WRITTEN (hello_json/src/main.rs, lines 11-20, as in the course)"))
today("'Ten more lines', said the slide; the course file has " + str(LINES["hellojson_webservice/src/main.rs"])
      + " lines, 8 more. Today's version is " + str(LINES["hello_json/src/main.rs"]) + ":</p>"
      + outbox("hello_json_run", first=2, last=8))
plc("A waybill has a fixed layout that both the depot and the customer know. JSON with a derived struct is that: the "
    "program cannot send a waybill with a field missing, like a telegram whose layout is a declared struct, not "
    "bytes stuck together by hand.")

# ============================================================================== CH 5
chap(5, "The records room", "webinar 7.1.1, 11:45-16:05 · slides 13-14",
     "'The vast majority of setups like this also need a database,' said Herbert. 'Fortunately Rust is very good at "
     "that too.'")
panel("SQLx and its migrations",
      k("sqlx") + " is the de facto standard: SQLite, Postgres, Microsoft SQL Server and more. It is not an ORM, but "
      "it has migrations: install " + k("sqlx-cli") + ", run " + k("sqlx migrate add initial") + ", write the SQL "
      "(a table " + k("messages") + " with an id and a message, and three rows: Hello World, Hello Galaxy, Hello "
      "Universe). " + k("sqlx migrate run") + " applies whatever is new and remembers what it has applied. The "
      "database's address goes in " + k("DATABASE_URL") + ", in the environment or in a " + k(".env") + " file "
      "('don't commit your database secrets to GitHub; that will make you unpopular').")
panel("The pool as a dependency",
      k("SqlitePool::connect") + " opens a pool (about five connections by default, many tuning knobs); "
      + k('sqlx::migrate!("./migrations")') + " runs new migrations at start-up; " + k(".layer(Extension(pool))")
      + " hands the pool to every handler that asks for it: dependency injection. If all connections are busy, a "
      "handler waits its turn.",
      src("ws/hello_db/src/main.rs", 25, 31, "WRITTEN (hello_db/src/main.rs, lines 25-31, as in the course)"),
      after="The macro is the magic: at <b>compile time</b> " + k("query_as!") + " sends the query to the database "
      "and checks the SQL and the types. Ask for a column that isn't there, or a type that doesn't match, and the "
      "program does not build. Not for dangerous queries that change data, though: those would run at every "
      "compile; check the syntax with the macro, then switch to the plain function.")
today("Four tries on this PC before the counter answered. No address at all:</p>" + compiler("db_no_url", 2, 3)
      + more("An address, but the file isn't there yet. Then the README's steps, " + k("sqlx database create")
             + " and " + k("sqlx migrate run") + ", in the crate's folder, and still:</p>")
      + box_of(lines_of("db_relative", r"sqlx migrate run", r"--> ")[:3])
      + more("Cargo compiles from the workspace folder, and the macro opens " + k("hello_db.db")
             + " from there, not from the crate's folder. That is why Herbert's slide shows a full path, "
             + k("sqlite:C:/Users/Herbert/...") + ". With the full path:</p>")
      + box_of(lines_of("db_run", r"curl -i", r"\(the server")[0:1] + lines_of("db_run", r"^\s*\[\{")[:1])
      + more("And the program started in a folder without the file stops at once, because " + k("connect")
             + " opens a database, it does not create one:</p>")
      + box_of([r for r in b.out_text("db_elsewhere").splitlines() if "panicked" in r or "Err" in r or "exit" in r]))
plc("query_as! is the recipe check at download time: the PLC project is compiled against the recipe table's real "
    "layout, so a recipe field renamed in the database stops the download, not the machine at 3 a.m. And a relative "
    "path is a recipe file 'in the current folder': which folder depends on who started the program.")

# ============================================================================== CH 6
chap(6, "The stopwatch", "webinar 7.1.1, 16:05-17:30 · slide 15",
     "'And best of all,' said Herbert, 'I didn't enable optimizations, I didn't manage memory, I didn't turn on thread "
     "pools. 35 lines of code.'")
panel("His numbers, and the client that measured them",
      "On his laptop: a request without SQLite 53 µs, with SQLite 99 µs, serialising the JSON alone 132 ns, 'mind-"
      "bogglingly fast'. The timing client is also how one service calls another: " + k("reqwest") + ", the de facto "
      "standard, pure Rust. Create the client once and reuse it; " + k(".get().send().await") + ", then "
      + k(".json().await") + " straight into a " + k("Vec<HelloJson>") + ". 'I cheated': the first result is thrown "
      "away, because the first call does the setup and is much slower.",
      src("ws/timed_client/src/main.rs", 10, 33, "WRITTEN (hellodb_timed_client/src/main.rs, lines 10-33, the course's code)"))
today("The constant reads " + k("10_1000") + ": that is 101,000 requests, not the 10,000 he said. Release builds, "
      "this PC, server on 127.0.0.1:</p>"
      + box_of(lines_of("timed_release", r"timed_client\s+\(the course"))
      + more(f"Same average with " + k("localhost") + " and with " + k("127.0.0.1") + f", but the whole run takes "
             f"{W_LOCAL - W_IP:.1f} s longer: Windows tries " + k("::1") + " first, nobody answers there, then it "
             "falls back. That cost sits inside the first request, the one the client throws away. Without the "
             f"database (a copy of the client for hello_world) {T_PLAIN} µs, near his 53. The debug build, which "
             f"is what " + k("cargo run") + f" gives you, needs {T_DEBUG} µs. Serialising alone: {J_DEBUG:,} ns in "
             f"debug, {J_REL} ns in release (his 132)."))
b.mentor("Measure the build you will ship. 'No optimisations' in a talk can mean no tuning, not a debug build: the "
         f"same code here is {T_DEBUG // T_DB_IP} times slower unoptimised.")
plc("The stopwatch on a cycle: the first scan after a download is always slow (tables built, connections opened), so "
    "you measure the steady cycles, not the first. And you measure the PLC in RUN with the final program, not in a "
    "debug session with breakpoints armed.")

# ============================================================================== CH 7
chap(7, "The direct pipe", "webinar 7.1.1, 17:30-23:00 · slides 16-18",
     "'HTTP isn't always the most efficient way for services to talk,' said Herbert. 'Set up the connection, send a "
     "header, get the result, close; for a small query you spend almost as long on the connection as on the data. If "
     "you control both ends, consider plain sockets.'")
panel("The pneumatic tube between two offices",
      "One connection, kept open. Each message is a size label and then the contents, so the other end knows exactly "
      "how much to read: 'you don't have to read to the end and hope the socket dies at some point'. The contents are "
      "a serde struct packed by " + k("bincode") + " (Mozilla's binary format: convenient, fast; protobuf is common "
      "too). The server listens on 127.0.0.1:3000, and for every caller spawns a Tokio task: read the size "
      "(" + k("read_u64") + ", network order), " + k("read_exact") + " that many bytes, decode the " + k("Command")
      + ", answer " + k("Hello") + " with its size first. Hundreds of callers at once.",
      src("tcp_server/src/main.rs", 24, 47, "WRITTEN (tcp_server/src/main.rs, lines 24-47, the course's code)"))
panel("The client",
      "The same structs again ('in real code put them in a shared library, so client and server compile from the same "
      "base'), " + k("connect") + ", then the same four steps the other way round, timed. His result, VM to VM on "
      "Hyper-V: 29 µs. 'Printing Hello World can take that long.'")
today(f"The client sends 100,000 requests (the slide says 10,000). Release, this PC: {T_TCP[0]} µs and {T_TCP[1]} µs, "
      f"{W_TCP:.1f} s for 100,000. The server's window shows something the webinar did not:</p>"
      + box_of(lines_of("tcp_run", r"the server prints")[1:4])
      + more("When a client leaves, " + k("read_u64") + " finds the end of the stream and " + k(".expect()") + " "
             "panics that caller's task, every time. The server goes on serving. The compiler warns about the other "
             "corner:</p>") + box_of(lines_of("warnings", r"irrefutable", r"unused variable")))
panel("A question from the chat: environment variables",
      "'What's a graceful way to read them?' Read them like a map: ask by name, take a default if it isn't set (the "
      "env crate or " + k("std::env") + "); there are faster platform-specific ways, but 'reading environment "
      "variables has never once been the bottleneck'. Herbert's tally (slide 18): 16 lines web server, +10 JSON, "
      "+9 SQL with migrations, a TCP server in 49 lines; no tuning, and 'safety came free'.")
plc("The pipe is a cyclic fieldbus frame: fixed header with the length, then the data, on a connection that stays up. "
    "And a fieldbus master that faults every time a slave is unplugged is exactly the panic above: the frame handler "
    "must treat 'partner gone' as a normal event, not a crash.")

# ============================================================================== CH 8
chap(8, "The notice board", "webinar 7.1.1, 23:00-23:50 · slides 19-20",
     "'If you're in a message-oriented architecture,' said Herbert, 'Rust plugs into Kafka, ZeroMQ, RabbitMQ; most of "
     "the others are on crates.io too.'")
panel("Same shape, different post office",
      "The code is the same as a network service: an async task waits until a message arrives, then hands it to a "
      "worker. His ZeroMQ example (on the slide, not in the repository) waits, prints the message and sends a reply. "
      "ZeroMQ is fast, and on Unix it uses local sockets: a good way for several programs on one box to talk. RabbitMQ "
      "examples are bigger, and well supported.")
today("Not run: the ZeroMQ example exists only as a picture on slide 20, and its crate needs the ZeroMQ C library.")
plc("The notice board is a mailbox between tasks or controllers: the sender posts and goes on, the receiver picks up "
    "when it is ready. The same job a message queue does between programs.")

# ============================================================================== CH 9
chap(9, "The adapter plate for the Python shop", "webinar 7.1.1, 23:50-25:57 · slide 22",
     "'Systems administrators,' said Herbert, 'you probably have more Python scripts than you know.'")
panel("PyO3",
      "Write some Rust, add a few markers, and Python imports it like any module. In Cargo.toml the crate becomes a "
      + k("cdylib") + " (a C-style dynamic library). One function marked " + k("#[pymodule]") + " names the module and "
      "lists the functions Python may see; each of those is marked " + k("#[pyfunction]") + ", receives a "
      + k("Python") + " token (to reach the Python runtime, its variables, even call Python back) and returns PyO3's "
      "own result type, which converts the answer into Python's format.",
      src("mypylib/src/lib.rs", 1, 13, "WRITTEN (mypylib/src/lib.rs, the course's code, PyO3 0.18)"),
      after="Build it, put the library next to the script as " + k("mypylib.so") + ", " + k("import mypylib")
      + ", call " + k("say_hello()") + ".")
panel("Why bother",
      "Python is slow at heavy number crunching. In LibreQoS a Python front end had to create about 20,000 traffic-"
      "shaping rules: calling the tools from Python took about 2.5 seconds. Bundling them into one call to Rust "
      "through PyO3, with Rust talking to the kernel: 0.02 seconds. Keep the Python, fix the pain point; NumPy does "
      "the same with C.")
today("The course's crate unchanged (pyo3 0.18.3, May 2023) still builds against today's Python 3.13 and "
      "works. On Windows the built file is " + k("mypylib.dll") + " and Python wants it named " + k("mypylib.pyd")
      + " (the course's " + k("run.sh") + " is for Linux):", outbox("py_course"),
      after="The same " + k("lib.rs") + " on today's PyO3 0.30.1 does not build. The module function now receives a "
      + k("&Bound<'_, PyModule>") + " (a module bound to the running Python), and " + k("add_wrapped") + " is gone "
      "(a second error, E0277, says the same about the argument):")
b.raw(compiler("py_course_on_030", 1, 6))
panel("Today's version",
      "The module function takes the bound module and adds each function with " + k("add_function") + "; "
      + k("wrap_pyfunction!") + " now wants the module too. A function no longer needs the " + k("Python")
      + " token unless it uses it. The three extra functions are for the speed test below.",
      src("py/py30/mypylib_now/src/lib.rs", 3, 10, "WRITTEN (py/py30/mypylib_now/src/lib.rs, lines 3-10, PyO3 0.30.1)"))
today(f"Herbert's point in numbers (" + k("py/speed.py") + ", release build). Heavy work in one call: Rust "
      f"{PY_SPEED[0]:.0f}x faster. But a million tiny calls into Rust are slower than plain Python, and one call with "
      "the whole list wins back only a little, because converting the list costs too: one big trailer, and a job "
      "big enough to pay for the crossing.", outbox("py_speed", first=2),
      after="The usual build tool is " + k("maturin") + ": one command builds a wheel that " + k("pip")
      + " installs into a virtual environment, and " + k("import mypylib") + " works from anywhere:")
b.raw(box_of([r for r in b.out_text("py_maturin").splitlines() if not r.lstrip().startswith(("🐍", "🔗"))]))
plc("PyO3 is a gateway card: the old controller keeps its bus and its program, and one fast module sits behind a "
    "plate that speaks the old bus's language. Move the slow block, not the whole program.")

# ============================================================================== CH 10
chap(10, "The standard coupling for the Go shop", "webinar 7.1.1, 25:57-29:35 · slides 23-27",
     "'I know Ardan has a lot of gophers,' said Herbert, 'and Go is a fine language.'")
panel("C is the coupling every truck has",
      "The Rust side is built as a " + k("staticlib") + " (Go links it in; a dynamic library works too, as for Python) "
      "and depends on " + k("libc") + ", because C is the lingua franca between languages. The function takes a C "
      "string: a pointer to bytes. Turning it into a Rust string is " + k("unsafe") + ": Rust cannot check what a "
      "foreign program hands it. " + k("#[no_mangle]") + " keeps the name plain so Go can find it; " + k('extern "C"')
      + " makes it callable from outside.",
      src("ws/say_hello/src/lib.rs", 1, 10, "WRITTEN (rustgo/lib/say_hello/src/lib.rs, the course's code)"),
      after="The build gives a " + k(".a") + " file. A header says what is inside (" + k("void hello(char *name);")
      + ", by hand, or generated by " + k("cbindgen") + "); Go's cgo links it, prints 'Hello from GoLang!', times it, "
      "calls " + k("C.hello") + ", times it. On his VM: 23.838 µs for Go's print, 27.563 µs through Rust: 3.7 µs to "
      "cross the border. 'Faster than a network boundary, slower than a native call.'")
panel("Coupling takes time",
      "Every crossing costs: Go switches stacks to look like C, Python objects must be built. So make sure the job "
      "needs Rust, and tow one big trailer, not many small ones: one call that does a lot of work. At the border both "
      "sides speak only C's simple types; build a nice interface, it will never be as pretty as either language. A Go "
      "project for a smoother border existed, not ready to demo.")
today("Go 1.27.5 on this PC. The course's program uses cgo, and cgo on Windows needs a gcc (MinGW), which this "
      "PC does not have: by default Go switches cgo off and skips the file; switched on, it looks for gcc.",
      outbox("go_cgo", first=3),
      after="Without cgo, Go can load the Rust library at run time (" + k("syscall.NewLazyDLL") + ") and call "
      + k("hello") + " through the same C door. The same crate, built as a " + k("cdylib") + ":")
b.raw(src("go/rustgo_dll/main.go", 13, 16, "WRITTEN (go/rustgo_dll/main.go, lines 13-16: not in the course)")
      + outbox("go_dll", first=2, last=11))
today(f"Go's clock on Windows is coarse: a single print or call reads 0s, and the first call ({GO_FIRST}) includes "
      f"loading the DLL. Averaged over 10,000 calls, output to NUL: Go print {GO_AVG[0][0]}, Rust call "
      f"{GO_AVG[0][1]}; to a file: {GO_AVG[2][0]} and {GO_AVG[2][1]}. Crossing the border and Rust's own locked print "
      "cost about 0.7 µs here (Herbert, through cgo on his VM: 3.7 µs).")
today("The same library from Python, through the same C door (" + k("ctypes") + ", no PyO3). The static library is "
      + LIB_BYTES + " bytes (a copy of the standard library inside), the dynamic one " + DLL_BYTES + ":</p>"
      + box_of(lines_of("ffi_python", r"Hello from Python!"))
      + more(f"The first round pays the warm-up ({ROUNDS[0][2]} µs for the first call into Rust); after that both "
             "sides take a few microseconds. With today's edition the attribute itself must be marked:</p>")
      + compiler("road_say_hello24", 2, 5))
plc("The C ABI is the 24 V signal and the 4-20 mA loop: every device on the line speaks it, so a new device plugs "
    "into any old one. And every signal conversion costs a little time, so you send one block of data per cycle, not "
    "one bit per telegram.")

# ============================================================================== CH 11
chap(11, "The old relay cabinet", "webinar 7.1.1, 29:35-32:06 · slides 28-32",
     "'Once your company has been around a while,' said Herbert, 'there's a library somebody wrote, maybe not even "
     "with you any more, that everything relies on. One company had a radio propagation calculator in Fortran, thirty "
     "years old. Its results were perfect, and everybody was terrified of touching that file.'")
panel("Wrap it, test it, replace one relay at a time",
      "The process is always the same. Wrap the old library in Rust. Write unit tests that show the original does what "
      "you expect. Port one function at a time to Rust, with tests that prove the new one gives the same answer (or "
      "the answer you want, if you are fixing it). What you can't port stays wrapped, safely. When all is ported, stop "
      "importing the C and promote the Rust functions. The same works for web services: tests first, then replace one "
      "remote call at a time.")
panel("crust",
      "The " + k("cc") + " crate compiles C as part of the build: one line in " + k("build.rs") + ". The C doubles "
      "a number; the Rust side declares it in an " + k('extern "C"') + " block (" + k("bindgen") + " can write those "
      "declarations, and binding tests, from a C library: Rust in the Linux kernel uses it heavily), keeps the Rust "
      "version in its own " + k("mod rust") + " so the names don't clash, and tests that both agree.",
      src("crust/src/lib.rs", 1, 24, "WRITTEN (crust/src/lib.rs, the course's code)"),
      outbox("crust_test", first=1, last=5))
panel("The bug in the old cabinet",
      "The C has a small bug: double a number bigger than half of what an i32 holds and it wraps round to a wrong "
      "result. In Rust, a debug test with a big enough number fails and tells you; then choose wrapping, saturating or "
      "checked arithmetic, or return an error. 'You saved yourself from a potentially embarrassing bug.'")
today("One more test, not in the course: 1,500,000,000 through both sides:</p>"
      + box_of([r for r in lines_of("crust_big", r"crust_big") if "test_c_rust" not in r and "test_double_it" not in r])
      + more("The debug test catches it. The release test passes: both sides wrap to the same wrong number, so a "
             "'same as the old one' test agrees. Comparison tests prove the port, not the answer; run them in debug, "
             "or test the edges on their own. With today's edition the extern block must also say "
             + k("unsafe extern \"C\"") + ":</p>") + compiler("road_crust24", 2, 6))
plc("Moving old relay logic into the PLC: wire the PLC beside the cabinet, compare outputs for every input you can "
    "think of, move one rung at a time. And if the relay logic was wrong, a comparison test copies the mistake: the "
    "edges (zero, maximum, overflow) need their own test.")

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the webinar</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">'Find the itch,' said the Old Mechanic, 'and leave the rest of the line running.' "
      "The real machine Arun works on is built the same way: a LinuxCNC controller with its C components, its "
      "Python screens and its network. Every path in this hour is a door into it.</p></div>")
b.table(["rcnc and the real controller", "From this hour"], [
    ["start where it hurts: one slow or fragile part of the controller, side by side with the old one", "2"],
    ["the HMI service: axum on 127.0.0.1, JSON with derived structs, start-up tested", "3, 4"],
    ["the job database: migrations at start-up, an absolute or configured path, never 'the current folder'", "5"],
    ["timing in release builds, first cycle thrown away, the same on the target machine", "6"],
    ["controller and twin on one TCP pipe: size first, and a client leaving is not a panic", "7"],
    ["a Rust HAL component: the C door (" + k('extern "C"') + ", " + k("#[unsafe(no_mangle)]") + "), one call per "
     "cycle, not many (BOSS M9)", "10"],
    ["a Python screen calling Rust for the heavy part, one batch per call", "9"],
    ["an old C routine: wrapped, tested, ported one function at a time, edges tested in debug", "11"],
])
b.wisdom("Find the itch, scratch it with Rust, prove it with a test, and never forklift the whole line in one night.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the hour</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["data race", "two threads using one value without care; Rust refuses it", "1"],
    ["garbage collector", "a runtime that frees memory on its own schedule; Rust has none", "1"],
    ["CPU-bound / I/O-bound", "limited by computing / by waiting on others", "2"],
    ["forklifting", "replacing a whole system at once", "2"],
    ["service-oriented architecture", "programs that talk over the network, any size", "3"],
    [k("axum::serve") + ", " + k("TcpListener"), "today's way to start an Axum server", "3"],
    [k("#[derive(Serialize)]") + ", " + k("Json<T>"), "struct to JSON, and back with Deserialize", "4"],
    ["migration", "a numbered SQL change, applied once", "5"],
    [k("DATABASE_URL") + ", " + k(".env"), "where the database is; a file of settings", "5"],
    ["connection pool, " + k("Extension"), "shared connections, injected into handlers", "5"],
    [k("query_as!"), "SQL checked against the database at compile time", "5"],
    [k("reqwest"), "the HTTP client; one client, reused", "6"],
    ["warm-up", "the slow first call, kept out of the average", "6"],
    [k("bincode"), "serde to compact bytes", "7"],
    [k("read_u64") + ", " + k("read_exact"), "read the size, then exactly that many bytes", "7"],
    ["message queue", "Kafka, ZeroMQ, RabbitMQ: post and go on", "8"],
    ["PyO3, " + k("#[pymodule]") + ", " + k("#[pyfunction]"), "Rust as a Python module", "9"],
    [k("&Bound<'_, PyModule>") + ", " + k("add_function"), "today's PyO3: a value tied to the running Python", "9"],
    [k("maturin") + ", wheel", "builds the module into a package " + k("pip") + " installs", "9"],
    [k("cdylib") + ", " + k("staticlib"), "a C-style dynamic / static library", "9, 10"],
    ["FFI", "foreign function interface: calls between languages", "10"],
    [k('extern "C"') + ", " + k("#[no_mangle]"), "callable from C, under its plain name", "10"],
    [k("CStr") + ", " + k("c_char"), "a C string borrowed from a pointer", "10"],
    ["cgo, " + k("cbindgen") + ", " + k("bindgen"), "Go's C bridge; header from Rust; Rust from a header", "10, 11"],
    [k("syscall.NewLazyDLL"), "Go loading a DLL at run time, without cgo or gcc", "10"],
    ["marshalling", "converting data at the border; costs time", "10"],
    [k("cc") + ", " + k("build.rs"), "compile C as part of the Rust build", "11"],
    ["overflow: wrapping, saturating, checked", "what to do when a number runs past its type", "11"],
])

b.render(HERE / "new_machine_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
