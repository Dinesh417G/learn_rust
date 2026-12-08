"""The Front Office: Book 9. Foundations Module 3, lessons 3.13-3.16 (tracing, databases, Axum, the thumbnail
server), plus the Module 3 review side page.

Source: the captured videos 2.3.14-2.3.17 (every detail in notes.md). Every output box is a real run:
python notes/book/f3c/code/ws_run.py. Build: python notes/book/f3c/book.py
"""
import html
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, bus, car, cross, lines, svg, text, tick, truck  # noqa: E402

b = Book("The Front Office - Foundations 3.13-3.16", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "9_foundations_3_front_office.pdf"
WS = HERE / "code" / "ws"


def k(s):
    return f"<code>{E(s)}</code>"


def filebox(label, rel, keep=None):
    rows = (HERE / "code" / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if keep:
        rows = rows[keep[0] - 1:keep[1]]
    return f'<div class="lbl">{E(label)}</div><div class="code">{E(chr(10).join(rows))}</div>'


def migration(folder, stem, label):
    f = next((WS / folder / "migrations").glob(f"*_{stem}.sql"))
    return filebox(f"{label} (migrations/{f.name})", f.relative_to(HERE / "code").as_posix())


def outbox(name, label="THE MACHINE SAYS (real run)"):
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(b.out_text(name))}</div>'


def gate_says(name):
    return outbox(name, "THE GATEKEEPER SAYS (real build)")


def outpart(name, first, last, label="THE MACHINE SAYS (real run, part)"):  # lines first..last of a real run
    rows = b.out_text(name).splitlines()[first - 1:last]
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


def panel(title, txt="", *blocks, after=""):
    s = f'<div class="scene"><h3>{E(title)}</h3>'
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Front Office · Chapter {n}", title, video, story)


def mech(x, y, lab="", busy=False, size=11):  # the same mechanic figure as Books 7 and 8
    s = (f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x-11}" y="{y+11}" width="22" height="26" rx="5" fill="{"#000" if busy else "#fff"}" stroke="#000" stroke-width="2"/>')
    return s + (text(x, y + 52, lab, size) if lab else "")


def logbook(x, y, rows, w=190):  # an open logbook with ruled lines
    h = 26 + 18 * len(rows)
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<line x1="{x + w / 2}" y1="{y}" x2="{x + w / 2}" y2="{y + h}" stroke="#000" stroke-width="1"/>')
    for i, r in enumerate(rows):
        s += text(x + 8, y + 22 + 18 * i, r, 11, anchor="start", mono=True)
    return s


def cabinet(x, y, label="", drawers=3, w=90):  # a filing cabinet
    h = 30 * drawers + 10
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2.4"/>'
    for i in range(drawers):
        yy = y + 5 + 30 * i
        s += (f'<rect x="{x + 6}" y="{yy}" width="{w - 12}" height="26" fill="#fff" stroke="#000" stroke-width="1.5"/>'
              f'<rect x="{x + w / 2 - 10}" y="{yy + 10}" width="20" height="5" fill="#000"/>')
    return s + (text(x + w / 2, y + h + 16, label, 11) if label else "")


def window(x, y, sign, w=96):  # a counter window with its sign
    return (f'<rect x="{x}" y="{y}" width="{w}" height="22" fill="#000"/>'
            + text(x + w / 2, y + 16, sign, 12, fill="#fff", mono=True)
            + f'<rect x="{x}" y="{y + 22}" width="{w}" height="46" fill="#fff" stroke="#000" stroke-width="2"/>'
            + f'<line x1="{x}" y1="{y + 52}" x2="{x + w}" y2="{y + 52}" stroke="#000" stroke-width="2"/>')


def photo(x, y, w=60, h=44, label=""):  # a photo print: frame, sun and hill
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<circle cx="{x + w * 0.72}" cy="{y + h * 0.3}" r="{min(w, h) * 0.1}" fill="none" stroke="#000" stroke-width="1.5"/>'
         f'<path d="M{x + 3},{y + h - 3} L{x + w * 0.35},{y + h * 0.45} L{x + w * 0.6},{y + h - 3} Z" fill="#000"/>')
    return s + (text(x + w / 2, y + h + 14, label, 11) if label else "")


b.raw("<style>.out { overflow-wrap: anywhere; } .scene { break-inside: avoid; } h2 { break-after: avoid; font-family: Arial, sans-serif; "
      "font-size: 15pt; margin: 4mm 0 2mm 0; }</style>")

# ============================================================================== COVER
b.cover("The Front Office",
        "A logbook, a records room, a counter for customers and a photo desk "
        "(Ultimate Rust Foundations, Module 3, lessons 3.13 to 3.16)",
        svg(700, 280,
            f'<rect x="150" y="20" width="400" height="190" fill="#fff" stroke="#000" stroke-width="3"/>',
            f'<path d="M140,20 L350,-0 L560,20 Z" fill="#000"/>',
            text(350, 44, "FRONT OFFICE", 16, weight="bold"),
            window(170, 62, "/", 80), window(262, 62, "/json", 80), window(354, 62, "/upload", 80), window(446, 62, "/images", 90),
            logbook(170, 146, ["INFO", "WARN"], 130), cabinet(330, 140, "", 2, 70), photo(440, 150, 54, 40),
            car(20, 160, 0.7, ""), mech(610, 150, "customer"),
            text(350, 262, "the yard from Books 7 and 8 opens its door to customers", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the doors open</div><h1>How to read this story</h1>'
      '<p class="story">The yard of Books 7 and 8 could do real work by now: it read thick manuals, answered the '
      "phone and raced jobs against the clock. But nobody outside knew it. 'Today we open a front office,' said the Old "
      "Mechanic. 'First a logbook, so we know what happened and how long it took. Then a records room that remembers "
      "everything after closing time. Then a counter where customers walk up and ask. And last a photo desk, where all "
      "three work together.' This story is lessons 3.13 to 3.16, the end of the async module.</p></div>")
b.table(["In the story", "In Rust", "On the PLC panel"], [
    ["the logbook every bay writes into", k("tracing") + ": " + k("info!") + ", " + k("warn!") + ", " + k("error!"), "the event and alarm log"],
    ["the clerk who decides where the lines go", "a subscriber (" + k("tracing-subscriber") + ")", "the logger task: screen, file or server"],
    ["the dial on how much gets written", k("RUST_LOG") + " (feature env-filter)", "the alarm class filter"],
    ["the stopwatch card on a job", "a span, " + k("#[tracing::instrument]"), "cycle-time measurement of one block"],
    ["the records room", "a database (SQLite) through " + k("sqlx"), "the batch / recipe records in SQL"],
    ["the label on the door: where the cabinet is", k(".env") + " with " + k("DATABASE_URL"), "the connection settings of the historian"],
    ["numbered renovation orders", "migrations", "a versioned schema with every HMI update"],
    ["the counter and its windows", "Axum: a " + k("Router") + " and routes", "the web server in the controller"],
    ["the clerk behind a window", "a handler: an async fn", "the code behind one web page"],
    ["the photo desk and its back shed", "the thumbnail server with " + k("spawn_blocking"), "a slow job handed to a background task"],
])

# ============================================================================== CH 1  3.13
chap(1, "The logbook", "video 2.3.14 · 3.13 Tokio Tracing (22:55)",
     "Every big yard keeps a logbook. 'Start of day,' 'are you sure about that lift?', 'the crane failed.' On a quiet "
     "day you write only the trouble; when something strange is going on, you write everything. 'Two people make a "
     "logbook work,' said the Old Mechanic. 'The bays that write, and the clerk who decides where it goes.'")
b.raw(svg(700, 170,
          truck(10, 10, 0.55, ""), bus(10, 90, 0.5, ""),
          arrow(120, 40, 250, 70, "info!", lx=170, ly=40), arrow(110, 120, 250, 95, "warn!  error!", lx=170, ly=128),
          box(255, 55, 150, 56, ["THE CLERK", "the subscriber"], size=13, bold_first=True),
          arrow(407, 70, 505, 30, "", ), arrow(407, 83, 505, 85, ""), arrow(407, 96, 505, 140, ""),
          box(510, 10, 180, 36, ["the screen (fmt)"], size=12),
          box(510, 66, 180, 36, ["a JSON file (json)"], size=12),
          box(510, 122, 180, 36, ["OpenTelemetry server"], size=12, dash=True),
          text(180, 165, "the bays: libraries emit", 12, italic=True)))
b.p("The " + k("tracing") + " crate is the pen: libraries use it to write events. It does not care about the format. "
    "A running program also needs a subscriber, the clerk that receives the events and sends them somewhere. You can "
    "swap the clerk without touching the bays. Two or three years ago everybody used the " + k("log") + " crate; now the "
    "ecosystem is moving to tracing: similar, more options, better architected. It works in sync and async code.")
panel("Two lines to open the logbook", "", filebox("WRITTEN (tracing_demo/src/main.rs)", "ws/tracing_demo/src/main.rs", (2, 13)),
      outbox("trace_basic"),
      after="A time stamp in UTC (the Z), the level, the program's name, the message. " + k("FmtSubscriber::new()") + " makes "
            "a clerk with the defaults; it does nothing until " + k("set_global_default") + " puts it at the desk for the "
            "whole program. That can fail, so " + k("?") + " and anyhow. On a terminal the level is coloured. The build pulls "
            "in many crates: colour support, channels and slab storage so logging does not allocate, cheap enough for "
            "everything to log.")
panel("Tell the clerk how to write", "", filebox("WRITTEN (tracing_demo/src/bin/configured.rs)", "ws/tracing_demo/src/bin/configured.rs", (4, 15)),
      outbox("trace_configured"),
      after="The thread id, and the file and line in a form VS Code opens with Ctrl+click. Handy while developing; maybe "
            "switch file and line off when you ship, or you describe your source code to the customer. Colour off when the "
            "log goes to a file: not every log system strips the colour codes.")
panel("A logbook a machine can read", "Add the feature " + k("json") + " to tracing-subscriber and put " + k(".json()")
      + " right after " + k("fmt()") + ".", filebox("WRITTEN (tracing_demo/src/bin/json.rs, line 4)", "ws/tracing_demo/src/bin/json.rs", (4, 4)),
      outbox("trace_json"),
      after="Structured logging: one object per event, ready for a log server. crates.io has many more: log rotation, other "
            "formats, logging straight into a database.")
panel("The dial: RUST_LOG", "Feature " + k("env-filter") + ": the level comes from an environment variable, so the "
      "service start-up decides how chatty the program is.",
      filebox("WRITTEN (tracing_demo/src/bin/env_level.rs)", "ws/tracing_demo/src/bin/env_level.rs", (4, 11)),
      outbox("trace_env"),
      after="Not set means errors only, not everything. " + k("RUST_LOG=warn") + " adds the warning; " + k("RUST_LOG=debug")
            + " opens the flood. Production: warnings and errors. Developing: debug. Info: things like 'starting up'.")
b.raw(svg(700, 150,
          f'<rect x="20" y="20" width="200" height="100" rx="6" fill="#fff" stroke="#000" stroke-width="2"/>',
          text(120, 44, "STOPWATCH CARD", 13, weight="bold"), text(120, 66, "job: sleepy_hello", 12, mono=True),
          text(120, 86, "busy  90 µs", 12, mono=True), text(120, 106, "idle  1.00 s", 12, mono=True),
          arrow(225, 70, 300, 70),
          box(305, 20, 170, 44, ["busy = working"], size=13), box(305, 76, 170, 44, ["idle = waiting"], size=13, dash=True),
          mech(530, 30, "works", busy=True), mech(620, 30, "waits"),
          text(350, 145, "a span stamps enter, exit and close on each job", 12, italic=True)))
panel("The stopwatch card: spans", "", filebox("WRITTEN (tracing_demo/src/bin/spans.rs)", "ws/tracing_demo/src/bin/spans.rs", (4, 31)),
      outbox("trace_spans"),
      after=k("#[tracing::instrument]") + " wraps each call in a span. Spans are not printed unless you ask with "
            + k("with_span_events") + " (the type " + k("FmtSpan") + " lives in " + k("tracing_subscriber::fmt::format")
            + "). ENTER and EXIT mark the moments; CLOSE comes when the span ends and carries the times. The one-second "
            "nap lands in idle, the work stays tiny in busy. An async span is entered and left once per poll: sleepy_hello "
            "shows three. " + k("fields(number = %n)") + " adds your own data to every line.")
b.p("His run showed " + k("busy=517µs idle=274µs") + " in debug mode, where switching tasks costs more. Instrument a "
    "parent and its children: the parent shows how long it sat idle while the children ran. Idle too high? Instrument "
    "the functions it calls. Timing without a profiler or a separate benchmark (still write one when you improve an "
    "algorithm).")
b.table(["Third option", "What it gives"], [
    ["OpenTelemetry subscriber + a URL", "every event goes into the company's telemetry system, next to the non-Rust apps"],
    ["tokio-console", "a live htop-like board of every async task: busy, scheduled, idle, poll counts, percentiles"],
])
b.p("tokio-console needs " + k("--cfg tokio_unstable") + " in the cargo config (global, everything recompiles), the "
    + k("console-subscriber") + " crate in place of the normal clerk, and " + k("cargo install tokio-console") + ". The "
    "program then listens on port 6669. His screenshot came from production traffic-shaping code at an internet "
    "provider: one task was busy 34 µs and scheduled 19 µs over weeks, half its polls finished in 94 µs, but P99 was "
    "839 µs. The cause of the slow writes: a bad network cable. (No run here: console-subscriber is not in this PC's "
    "offline crate cache.)")
b.mentor("Log normal activity at info, doubts at warn, failures at error, and set the level from the environment. Put "
         "spans on the parts you want timed. It is one of the best implemented parts of the Tokio stack: make it part "
         "of your workflow.")
b.mentor("The same as a PLC event log with severity classes and a filter, plus cycle-time measurement of one function "
         "block: time spent working against time spent waiting for a done bit.", PLC)

# ============================================================================== CH 2  3.14
chap(2, "The records room", "video 2.3.15 · 3.14 Working with Databases (34:12)",
     "The logbook says what happened today. But when the yard closes, who remembers which car came in, and what was "
     "done to it? 'A records room,' said the Old Mechanic, and unlocked a door at the back. 'A cabinet, a label on the "
     "door that says where it is, and a rule: every change to the cabinet comes on a numbered order.'")
b.raw(svg(700, 180,
          box(10, 20, 150, 50, [".env", "DATABASE_URL"], size=12, mono=True),
          text(85, 88, "the label on the door", 11, italic=True),
          arrow(162, 45, 250, 70, "where?", lx=205, ly=48),
          cabinet(255, 20, "hello_db.db", 3, 100),
          box(420, 10, 130, 32, ["order 1: initial"], size=11), box(420, 50, 130, 32, ["order 2: more"], size=11),
          box(420, 90, 130, 32, ["order 3: ..."], size=11, dash=True),
          arrow(418, 26, 358, 45, ""), arrow(418, 66, 358, 60, ""),
          box(570, 20, 120, 70, ["stamp list:", "1 done", "2 done"], size=11),
          text(630, 110, "(the migrations table)", 10, italic=True),
          text(350, 170, "migrations: numbered orders, each carried out once", 12, italic=True)))
b.p(k("sqlx") + " is 'very much the gold standard' for talking to a database directly. It is picky about features: a "
    "runtime (Tokio), and the database you use. SQLite here, so nobody installs a heavy database server. Fewer features, "
    "smaller program. " + k("cargo install sqlx-cli") + " brings a command-line tool for creating databases and running "
    "migrations.")
panel("Label the door and build the cabinet", "", filebox("WRITTEN (database/.env)", "ws/database/.env"),
      outbox("db_setup"),
      after=k("sqlx database create") + " says nothing, but " + k("hello_db.db") + " is there. " + k("sqlx migrate add initial")
            + " makes a migrations folder with a time-stamped file (UTC). Writing the SQL is up to you:")
panel("Order 1", "", migration("database", "initial", "WRITTEN"),
      outbox("db_migrate_run"),
      after="He likes ids that mean nothing (synthetic keys), so joins never depend on meaning. 'No database ever survives "
            "first contact with reality': more orders will come, and sqlx runs only the new ones. His run took 7 ms and "
            "left the SQLite shared-memory and write-ahead-log files beside the database; today's run leaves none, and "
            "the cabinet works anyway. With no URL at all, SQLite lives in memory for as long as the program runs.")
panel("Read the cards the hard way", "", filebox("WRITTEN (database/src/bin/by_hand.rs)", "ws/database/src/bin/by_hand.rs", (5, 25)),
      outbox("db_by_hand"),
      after=k("dotenv()") + " turns the label into environment variables; a value set by the service start-up wins. "
            "The pool is like an Arc: clone it and hand it to whoever needs the cabinet. " + k("query") + " does nothing "
            "yet; " + k("map") + " turns each row into a tuple with " + k("row.get(0)") + " (a SQLite integer is "
            "i64); " + k("fetch_all") + " goes to the cabinet and fills a Vec. Naming the columns instead of * fixes their "
            "order. The first build compiles SQLite itself, 'a giant C program'.")
panel("A form whose boxes match the card: FromRow", "", filebox("WRITTEN (database/src/bin/from_row.rs)", "ws/database/src/bin/from_row.rs", (4, 20)),
      outbox("db_from_row"),
      after="The field names must match the column names (rename with AS in a join). " + k("query_as::<_, Message>")
            + ": the first type is almost always " + k("_") + ". No map, no get: one line, strong types, fast. sqlx is not "
            "an ORM; for that use Diesel (with diesel-async) or SeaORM.")
panel("Card by card: a stream", "", filebox("WRITTEN (database/src/bin/stream.rs)", "ws/database/src/bin/stream.rs", (18, 22)),
      outbox("db_stream"),
      after=k("fetch_all") + " carries the whole drawer to your desk: the database works, then every row is turned into a "
            "Message in a Vec, memory paid twice. " + k("fetch") + " hands over one card at a time (its type is a pinned, "
            "boxed stream; sqlx does the pinning). " + k("try_next") + " from the futures crate says what went wrong. "
            + k("fetch_one") + " when you expect exactly one.")
panel("The program carries out its own orders", "A second order, " + k("sqlx migrate add more_messages") + ":",
      migration("database", "more_messages", "WRITTEN"),
      filebox("WRITTEN (database/src/main.rs)", "ws/database/src/main.rs", (12, 36)),
      outbox("db_main"), outbox("db_migrate_info"),
      after=k("sqlx::migrate!") + " runs every order the cabinet has not seen, after the pool exists. Ship the program "
            "with its migrations folder and the database updates itself. " + k("execute") + " sends any statement (INSERT, "
            "UPDATE, DELETE, a stored procedure) and answers only worked or failed.")
b.p("The " + k("?") + " marks are blanks filled by " + k(".bind") + ", in order. A customer's words never become part of "
    "the order itself, so 'Bobby Drop Tables' (the xkcd kid) cannot rewrite it. The Old Mechanic's own blank order:")
panel("Blanks filled in the wrong order", "", filebox("WRITTEN (database/src/bin/bind_wrong.rs)", "ws/database/src/bin/bind_wrong.rs", (2, 9)),
      outbox("db_bind_wrong"),
      after="His first run did exactly this: the id went into the message blank, the text into the id blank. No error at "
            "all: zero rows matched. Swapped back, row 4 says Updated Message.")
b.mentor("Write WHERE id = ? first, then the middle. I once ran an UPDATE without a WHERE and spent twenty minutes "
         "restoring a backup after every article on a major news site turned into the word quilting. Don't be me.")
panel("The records room in the logbook", "", outbox("db_traced"),
      after="At debug level sqlx logs every query with its time. He prefers instrumenting your own query functions: "
            "you choose what is logged, not the library.")
b.mentor("Develop on the same kind of database you run in production. If you build for Postgres, test with Postgres. "
         "SQL that runs on one can fail badly on another, and you only find out when it bites.")
b.mentor("Like a batch historian: the HMI writes each batch record into SQL through a configured connection, and a "
         "schema version number decides which upgrade scripts still have to run.", PLC)

# ============================================================================== CH 3  3.15
chap(3, "The counter", "video 2.3.16 · 3.15 Axum (18:55)",
     "Now the yard had a logbook and a records room. 'All we need is a counter,' said the Old Mechanic. He hung signs "
     "over the windows: one for a plain answer, one for a printed page, one for a form a computer can read. 'A customer "
     "walks up to a sign, and the clerk behind it answers.'")
b.raw(svg(700, 190,
          mech(40, 60, "customer"),
          arrow(60, 80, 140, 80, "GET /json", lx=100, ly=70),
          box(145, 40, 120, 80, ["ROUTER", "reads the sign"], size=12, bold_first=True),
          arrow(267, 60, 340, 30, ""), arrow(267, 80, 340, 90, ""), arrow(267, 100, 340, 150, ""),
          window(345, 6, "/text", 100), window(345, 72, "/json", 100), box(345, 140, 100, 40, ["no sign: 404"], size=11, dash=True),
          arrow(447, 40, 520, 40, ""), arrow(447, 106, 520, 106, ""),
          box(525, 20, 165, 40, ["Hello, world!"], size=12, mono=True),
          box(525, 86, 165, 40, ['{"message": ...}'], size=12, mono=True),
          text(608, 150, "the handler's answer,", 11, italic=True), text(608, 165, "in the right envelope", 11, italic=True)))
b.p("Axum (A-X-U-M) comes from the Tokio team: near the top of the TechEmpower web benchmarks, built on tower and hyper "
    "(so it has dependency injection), small enough for a traffic-shaping box, big enough for tens of thousands of "
    "requests. " + k("cargo add axum") + ": forms, JSON, Tokio and tower's logging are in by default; multipart forms, "
    "WebSockets and more are features.")
panel("The whole counter", "", filebox("WRITTEN (hello_web/src/main.rs)", "ws/hello_web/src/main.rs", (11, 59)),
      after="A router, built route by route; " + k("get(...)") + " and " + k("post(...)") + " name the verb. Each handler is an "
            "async fn; its return type decides the envelope: " + k("&'static str") + " is plain text, " + k("Html(...)")
            + " tells the browser 'this is HTML', " + k("axum::Json(...)") + " serialises anything with Serialize. "
            + k("include_str!") + " bakes the file into the program at compile time; " + k("tokio::fs::read_to_string")
            + " reads it from disk on every request (written as " + k("std::path::Path") + " because Axum has its own, "
            "different Path). Templating engines and caches (Redis) exist; no clear winner yet.")
panel("Customers at the windows", "", outbox("web_hello"),
      after="Look at content-type: text/plain, text/html, application/json, chosen by the return type. A sign that does "
            "not exist gets 404. The POST came from a small page that uses fetch() to post and writes the answer into a "
            "paragraph: you do not post by hand.")
panel("The video's way to open the counter", "The video was made with axum 0.6:",
      gate_says("web_old_server"),
      after=k("axum::Server") + " is gone. Today you open a " + k("tokio::net::TcpListener") + " yourself and hand it to "
            + k("axum::serve(listener, app)") + ", as in the counter above.")
b.mentor("Sixteen lines for a top-performing web server. Node.js and Go are about the same: a router, routes, start "
         "the server. Add parameters and a database and you have most of a CRUD service.")
b.mentor("The same as the web server inside a controller or gateway: each URL is mapped to a function that answers "
         "with a page or with JSON for the SCADA.", PLC)

# ============================================================================== CH 4  3.16 part 1
chap(4, "The photo desk", "video 2.3.17 · 3.16 Let's Build a Thumbnail Server (1:12:25), part 1",
     "On the first morning a customer came in with a photo of her truck. 'Can you keep this, and find it again when I "
     "say red truck?' The Old Mechanic smiled. 'That job uses everything: the logbook, the records room and the "
     "counter. We build it together, window by window.'")
b.table(["Window", "What the customer gets"], [
    [k("GET /"), "the front page: every thumbnail, a search form, an upload form"],
    [k("GET /images"), "the register as JSON; the page's script draws from it"],
    [k("POST /upload"), "a photo and its tags come in, are stored, a thumbnail is made"],
    [k("GET /image/{id}") + ", " + k("GET /thumb/{id}"), "the photo / its small copy"],
    [k("POST /search"), "only the photos whose tags contain the words"],
])
b.p("One new crate: " + k("image") + ", for loading, shrinking and saving pictures. The rest are old friends: tokio, "
    "serde, axum (with the feature " + k("multipart") + " for browser uploads), anyhow, dotenv, futures, tokio-util, sqlx. "
    "The cabinet is made as in chapter 2: " + k(".env") + " with " + k('DATABASE_URL="sqlite:images.db"') + ", "
    + k("sqlx database create") + ", " + k("sqlx migrate add initial") + ".")
panel("The register's only table", "", migration("thumbs", "initial", "WRITTEN"),
      after="Only the id and the tags. The photos themselves go into a folder: 'usually faster to use the file system "
            "for files'.")
panel("Forget to build the cabinet", "This book's first start, before " + k("sqlx database create") + ":",
      outbox("thumbs_nodb"), outbox("thumbs_dbcreate"),
      after="SQLite refuses to open a file that is not there. After " + k("sqlx database create") + " the file exists and "
            "the server's own " + k("migrate!") + " builds the table.")
b.raw(svg(700, 170,
          cabinet(20, 30, "the pool", 2, 80),
          arrow(102, 60, 192, 60, "", ), text(152, 126, ".layer(", 11, mono=True), text(152, 140, "Extension(pool))", 11, mono=True),
          '<rect x="195" y="20" width="490" height="22" fill="#000"/>',
          text(440, 36, "THE KEY BOARD: every window may take the records-room key", 12, fill="#fff"),
          window(205, 60, "/", 80), window(300, 60, "/upload", 90), window(405, 60, "/images", 90), window(510, 60, "/search", 90),
          text(440, 160, "a handler asks for the key in its parameters: Extension(pool): Extension<SqlitePool>", 12, italic=True)))
panel("Hang the key: dependency injection", "", filebox("WRITTEN (thumbs/src/bin/count_server.rs)", "ws/thumbs/src/bin/count_server.rs", (6, 26)),
      outbox("thumbs_count"),
      after=k(".layer(Extension(pool))") + " puts the pool on the board; " + k("Extension(pool): Extension<SqlitePool>") + " in "
            "a handler's parameters takes it, filled in by Axum on every call: 'almost magical'. How Axum accepts so many "
            "different signatures: 'really complicated generics' (Tim McNamara has a video on it). "
            + k("get::<i64, _>(0)") + " names the type with a turbofish. 0 in the empty table, 4 after this book's uploads.")
panel("The first upload window: what arrives?", "", filebox("WRITTEN (thumbs/src/bin/upload_echo.rs, the handler)", "ws/thumbs/src/bin/upload_echo.rs", (11, 18)),
      outpart("thumbs_echo", 1, 7),
      after=k("Multipart") + " is an extractor, like Path (an id from the URL) and Form (a posted form). A multipart body is a "
            "stream of fields, each its own chunk, so the photo bytes are clearly separated from the tags. His logo: "
            "tags 0 bytes, image about 158 K.")
b.raw(svg(700, 165,
          mech(30, 40, "customer"),
          photo(60, 20, 50, 36),
          arrow(115, 50, 200, 50, "POST /upload", lx=158, ly=40),
          box(205, 20, 130, 60, ["THE DESK", "uploader"], size=12, bold_first=True),
          arrow(337, 35, 420, 20, "1", lx=375, ly=16), arrow(337, 50, 420, 70, "2", lx=372, ly=52), arrow(337, 70, 420, 125, "3", lx=372, ly=104),
          box(425, 2, 265, 38, ["register: INSERT ... RETURNING id = 1"], size=11, mono=True),
          box(425, 52, 265, 38, ["drawer: images/1.jpg"], size=11, mono=True),
          box(425, 106, 265, 38, ["answer: Image Uploaded!"], size=11, mono=True),
          text(270, 158, "the tags go to the register, the photo to the drawer", 12, italic=True)))
panel("The real desk", "", filebox("WRITTEN (thumbs/src/main.rs, the uploader and its helpers)", "ws/thumbs/src/main.rs", (56, 116)),
      after="Every field is matched by name; an unknown one panics. 'While developing, panicking is a great strategy: it "
            "means we missed something.' In production make it an error line in the log, not a program that "
            "self-destructs when someone uploads something odd. " + k("if let (Some(tags), Some(image)) = (tags, image)")
            + " unpacks both at once. " + k("RETURNING id") + " hands back the number SQLite chose. " + k("join")
            + " knows the OS's slash. The name says .jpg whatever the photo is: the image crate reads the header, not the "
            "extension. Exists already? " + k("bail!") + ": never lose data.")
panel("Put the key first", "He placed the pool after the form on purpose:",
      filebox("WRITTEN (corners/src/bin/extractor_order.rs)", "ws/corners/src/bin/extractor_order.rs", (4, 7)),
      gate_says("thumbs_extractor_order"),
      after="'Axum greatly prefers your extensions first.' The multipart form reads the whole request body, so it must be "
            "the last parameter; otherwise the function is no handler at all. The note's " + k("#[axum::debug_handler]")
            + " (feature macros) would explain it in plainer words.")
panel("Hand the photo back", "", filebox("WRITTEN (thumbs/src/main.rs, get_image)", "ws/thumbs/src/main.rs", (118, 127)),
      outpart("thumbs_run", 61, 66),
      after="Axum's " + k("Path") + " extractor (this is why the file paths were written " + k("std::path::Path") + ") hands "
            "the number from " + k("/image/{id}") + " to the function; a word instead of a number gets an error. "
            + k("ReaderStream") + " (tokio-util) turns the open file into a stream and Axum sends it chunk by chunk: a 90s "
            "modem gets 56 K at a time, fibre gets it at once, 'self-pacing'. The video's " + k("StreamBody")
            + " is gone in axum 0.8: " + k("Body::from_stream") + ".")
panel("The video's route spelling today", k('"/image/:id"') + " in axum 0.8:", outbox("thumbs_old_route"),
      after="It builds, then stops at start-up. Captures are written " + k("{id}") + " now.")
b.mentor("You've got the beginnings of your very own Google Photos: the desk writes the register, files the photo and "
         "streams it back.")
b.mentor("Like a recipe upload to a controller: the header goes into the recipe table, the data block into a file, and "
         "the HMI reads it back by number.", PLC)

# ============================================================================== CH 5  3.16 part 2
chap(5, "Passport photos in the back shed", "video 2.3.17 · 3.16 Let's Build a Thumbnail Server (1:12:25), part 2",
     "The front page should show small copies, passport photos, not the big prints. Shrinking a photo is heavy, slow "
     "work. 'Not at the desk,' said the Old Mechanic. 'The desk must keep serving. Send it to the back shed, the one "
     "from Book 7, where the slow crew works with their own hands.'")
panel("The shrinking job: plain, synchronous code", "", filebox("WRITTEN (thumbs/src/main.rs, make_thumbnail)", "ws/thumbs/src/main.rs", (140, 152)),
      after="Deliberately not async: it stands for legacy code. Read the whole file (you need most of a picture before you "
            "can work on it), " + k("guess_format") + " reads the header, " + k("thumbnail(100, 100)") + ", " + k("save")
            + " picks JPEG from the name.")
panel("How big did they come out?", "This book's test photos are colour bands, painted by its own " + k("make_jpegs") + ":",
      outbox("thumbs_samples"), outbox("thumbs_files"),
      after="The video: 'in the real world you'd look at the aspect ratio; we just make it 100 by 100'. Today's run: "
            + k("thumbnail") + " already keeps the shape and fits the picture inside 100 x 100: 100 x 75, 75 x 100, "
            "100 x 56.")
b.raw(svg(700, 150,
          box(20, 30, 150, 60, ["THE DESK", "async, keeps serving"], size=12, bold_first=True),
          arrow(172, 60, 300, 60, "spawn_blocking", lx=236, ly=50),
          f'<rect x="305" y="20" width="180" height="90" fill="#fff" stroke="#000" stroke-width="2.4"/>',
          f'<path d="M300,20 L395,0 L490,20 Z" fill="#000"/>',
          text(395, 45, "BACK SHED", 13, weight="bold"), text(395, 65, "a real thread", 12), text(395, 85, "shrinks the photo", 12),
          arrow(487, 60, 560, 60), photo(565, 38, 50, 40, "1_thumb.jpg"),
          text(240, 140, "no .await in the uploader: the desk answers before the shed is done", 12, italic=True)))
panel("Shrink new photos at once, and catch up at opening time", "",
      filebox("WRITTEN (thumbs/src/main.rs, in the uploader)", "ws/thumbs/src/main.rs", (73, 81)),
      filebox("WRITTEN (thumbs/src/main.rs, fill_missing_thumbnails)", "ws/thumbs/src/main.rs", (154, 166)),
      after="In the uploader " + k("spawn_blocking") + " is not awaited: 'not an error', the task runs in the background "
            "and the customer gets the answer at once. At start-up, before Axum opens, " + k("fill_missing_thumbnails")
            + " streams every id and makes any thumbnail that is missing: 'never a bad idea to have a safety net'. Two "
            + k("?") + ": one for 'the blocking task could not run', one for make_thumbnail's own error. Many uploads? A "
            "couple of dedicated threads fed by a channel would be cheaper.")
panel("The safety net works", "", outbox("thumbs_refill"))
panel("Too quick for the shed", "This book asked for the thumbnail the moment the upload answered:",
      outbox("thumbs_race"),
      after="The desk had answered, the shed had not finished. " + k("File::open") + " failed and " + k("unwrap")
            + " panicked inside that one request: the customer got no answer at all. The page in the video avoids this "
            "by accident: the redirect waits a second before it reloads the thumbnails.")
panel("The register as JSON, the small copy, and search", "",
      filebox("WRITTEN (thumbs/src/main.rs, list_images and search_images)", "ws/thumbs/src/main.rs", (168, 214)),
      after=k("query_as") + " into a struct that is FromRow and Serialize, then " + k(".into()") + " a Json: 'let Axum figure "
            "out the rest'. Search takes the pool and a plain posted " + k("Form") + " (not multipart); " + k("%truck%")
            + " is the SQL wildcard, bound as a value; the links are pasted into search.html in place of "
            + k("{results}") + ": 'our own mini templating engine'. The front page draws itself in the browser from "
            "/images; the search page is built on the server: both kinds seen. " + k("/thumb/{id}") + " is a copy of "
            "get_image with the thumbnail's file name.")
panel("A whole day at the desk", "", outbox("thumbs_run"),
      after="Three uploads, each answered with the redirect page (\"Image Uploaded!\", back to / after a second). Then the "
            "register, a search for truck that finds only photo 1, the thumbnail and the photo with their headers.")
b.raw(svg(700, 120,
          photo(20, 20, 70, 52, "1.jpg"), arrow(95, 46, 150, 46), photo(155, 32, 36, 27, "1_thumb"),
          photo(260, 14, 48, 64, "2.jpg"), arrow(312, 46, 360, 46), photo(365, 32, 27, 36, "2_thumb"),
          photo(470, 28, 76, 42, "3.jpg"), arrow(550, 46, 600, 46), photo(605, 36, 50, 28, "3_thumb"),
          text(350, 112, "the shape stays: 100 x 75, 75 x 100, 100 x 56", 12, italic=True)))
b.mentor("233 lines: a database with migrations, a thumbnail for every upload, a catch-up in the background, uploads, "
         "a system thread for the slow work so the async flow stays fast, forms, JSON and search. Rust is really "
         "productive once you get going. Homework: make the repeated parts generic.")
b.mentor("The same split as a PLC cycle: the fast task answers the HMI every scan; the slow job (writing a report, "
         "converting a file) runs in a background task and sets a done bit later.", PLC)

# ============================================================================== CH 6  bad days
chap(6, "Bad days at the desk", "video 2.3.17 · 3.16, and what today's crates add",
     "Not every customer is easy. One asks for photo 99, which does not exist. One brings a poster-sized print. 'The "
     "desk must survive all of them,' said the Old Mechanic. 'Today it survives some, and we see exactly where it "
     "does not.'")
panel("Photo 99", "", outbox("thumbs_missing"),
      after="The video met the same panic: his thumbnail function opened the wrong file name, the browser showed 'cannot "
            "find the file specified' and the line number pointed at the unwrap. A panic in a handler ends only that "
            "request's task: the next customer is served normally. Still, the customer got no answer, not even a 404.")
panel("The poster-sized print", "A 6.8 MB photo to the real desk:", outbox("thumbs_heavy"),
      after="Not in the video. Axum limits a request body to 2 MB by default; the multipart stream stops, " + k("unwrap")
            + " panics and the connection is cut. One line raises the limit:")
panel("Raise the limit", "", filebox("WRITTEN (thumbs/src/bin/upload_limit.rs, main)", "ws/thumbs/src/bin/upload_limit.rs", (4, 10)),
      outpart("thumbs_echo", 8, 30, "THE MACHINE SAYS (real run: without the line, then with it)"))
b.table(["unwrap in the desk", "What a finished desk does instead"], [
    ["file not there (photo 99, thumbnail not ready)", "answer 404 Not Found"],
    ["unknown form field, missing field", "answer 400 Bad Request and log a warning"],
    ["body too large", "a clear 413 Payload Too Large, or a raised limit"],
    ["database error", "answer 500 and log the error"],
])
b.p("The video names the way: a handler can return a Result, and an error can become an HTTP status. That is the next "
    "step after this module, and Book 8's first chapter already gave the tools (thiserror, anyhow).")
b.mentor("Panic while you develop so you see what you missed. Before customers come, every unwrap at the desk becomes "
         "an answer.")

# ============================================================================== SIDE PAGE  review + quiz
b.raw('<div class="chap"><div class="num">Side page · items 2.3.18 and 2.3.19</div><h1>The whole module on one page</h1>'
      '<p class="story">The Module 3 Review PDF gives every lesson one page: a summary, key takeaways, key concepts. '
      "Here it is in one table, with the book and chapter where the yard met it. Open the PDF, mark it complete; no "
      "reading needed.</p></div>")
b.table(["Lesson", "The review's point, in short", "Book · ch"], [
    ["3.0 Overview", "OS threads are preempted; async tasks need an executor (async-std is another one)", "7 · 1"],
    ["3.1 Hello async", "async fns pause and resume; await; join_all over a Vec of futures", "7 · 2"],
    ["3.2 Tokio", "current-thread or multi-thread runtime, many knobs; #[tokio::main]", "7 · 3"],
    ["3.3 Futures", "join! returns a tuple; spawn runs in the background; yield_now lets others run", "7 · 4"],
    ["3.4 Blocking", "slow sync work goes to spawn_blocking", "7 · 5"],
    ["3.5 Testing", "#[tokio::test]; fast, focused, deterministic tests", "7 · 6"],
    ["3.6 Errors", "Result, ?, anyhow with bail!, thiserror", "8 · 1"],
    ["3.7 File I/O", "tokio::fs::File, BufReader, line by line", "8 · 2"],
    ["3.8 Network I/O", "reqwest (HTTP, JSON); Tokio TCP client and server", "8 · 3"],
    ["3.9 Channels", "mpsc and broadcast between tasks and threads", "8 · 4"],
    ["3.10 Shared state", "atomics unchanged; Tokio mutexes are awaited", "8 · 5"],
    ["3.11 select!", "first future wins, the rest are cancelled; timeouts", "8 · 6"],
    ["3.12 Pinning", "Box::pin, async_recursion; avoid manual pins", "8 · 7"],
    ["3.13 Tracing", "levels, structured logs, spans with busy and idle time", "9 · 1"],
    ["3.14 Databases", "sqlx: queries, structs, streams, migrations", "9 · 2"],
    ["3.15 Axum", "routes, HTML and JSON answers, POST", "9 · 3"],
    ["3.16 Thumbnails", "everything together, dependency injection, image processing", "9 · 4-6"],
])
b.p("Two small differences with the yard's real runs: the review says migrations 'can be rolled back if necessary'; the "
    "video only adds and runs them (rolling back needs reversible migrations, " + k("sqlx migrate add -r") + "). And "
    "for 3.12 the review sends you to the async_recursion crate; Book 8 found that today's compiler suggests "
    + k("Box::pin") + " and it works without a crate.")
b.p("The quiz has 5 questions; nothing was answered here, it is yours. Its first question asks which of these is NOT a "
    "characteristic of system threads: managed by the operating system, preemptively multitasked, cooperatively "
    "multitasked, can be used to schedule work. Book 7, chapter 1 is the place to look.")

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, axum 0.8.9, sqlx 0.8.6, this PC)", "Ch"], [
    ["close time.busy=517µs time.idle=274µs", "busy=91.7µs idle=28.2µs (debug build)", "1"],
    ["(RUST_LOG level not shown)", "EnvFilter with RUST_LOG unset prints errors only", "1"],
    ["one enter and one exit per call", "an async span is entered and left once per poll: two pairs, three after a sleep", "1"],
    ["tokio-console demo (screenshot)", "not run: console-subscriber is not in this PC's offline cache", "1"],
    ["sqlx features runtime-tokio-native-tls, sqlite", "sqlx 0.8: runtime-tokio + sqlite (TLS is separate)", "2"],
    ["dotenv", "dotenvy, the maintained fork, same call", "2, 4"],
    ["migrate run: 7 ms, -shm and -wal files appear", "454.8 µs, no -shm or -wal files, database works", "2"],
    ["axum::Server::bind(...).serve(...)", "E0433, cannot find Server in axum: TcpListener + axum::serve", "3"],
    ["route \"/image/:id\"", "builds, then panics at start-up: captures are written {id}", "4"],
    ["StreamBody::new(ReaderStream::new(file))", "Body::from_stream(ReaderStream::new(file))", "4"],
    ["image crate with default features", "default-features = false, jpeg only (other codecs not cached)", "4"],
    ["thumbnail is 100 x 100, aspect ratio ignored", "thumbnail() keeps the shape: 100 x 75, 75 x 100, 100 x 56", "5"],
    ["(not in the video)", "server started before sqlx database create: code 14, unable to open database file", "4"],
    ["(not in the video)", "thumbnail asked at once after upload: not written yet, the request panics", "5"],
    ["(not in the video)", "a 6.8 MB upload: MultipartError, 2 MB default body limit; DefaultBodyLimit::max raises it", "6"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">Closing time</div><h1>What the yard can do now</h1>'
      '<p class="story">That evening the front office closed its door for the first time. The logbook held every '
      "event with its time; the records room remembered four photos and their tags; the desk had served the page, the "
      "register, a search and the pictures, and had sent the slow shrinking to the back shed. 'That is the whole async "
      "module,' said the Old Mechanic. 'Next comes the theory: how Rust keeps its memory in order.' Arun was already "
      "thinking of his printer's controller, and of a page that shows every printed layer.</p></div>")
b.table(["rcnc, stage S6 (the machine on the network)", "From today"], [
    ["an event log with levels and timed spans for each layer", "ch 1"],
    ["the alarm and event log in SQLite, created by migrations", "ch 2"],
    ["a small web page on the controller: status as JSON", "ch 3"],
    ["the layer-preview server: each layer as a PNG, made in the back shed", "ch 4-5"],
    ["every unwrap at the network edge replaced by a status code", "ch 6"],
])
b.wisdom("A front office is only as good as its back rooms: write everything down, keep the records in order, and "
         "never let the slow work stop the counter.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["tracing, " + k("info!") + " / " + k("warn!") + " / " + k("error!"), "emit log events with a level", "1"],
    ["subscriber", "receives the events and sends them somewhere (screen, JSON, a server)", "1"],
    [k("set_global_default"), "make one subscriber receive everything", "1"],
    ["structured logging", "log lines as data (JSON) instead of free text", "1"],
    [k("RUST_LOG") + ", env-filter", "choose the level with an environment variable", "1"],
    ["span, " + k("#[tracing::instrument]"), "a timed piece of work: enter, exit, close", "1"],
    ["busy / idle", "time working / time waiting inside a span", "1"],
    ["OpenTelemetry", "a common standard for sending telemetry to one system", "1"],
    ["tokio-console", "a live view of every async task (needs tokio_unstable)", "1"],
    ["sqlx, sqlx-cli", "the async SQL crate / its command-line tool", "2"],
    [k(".env") + ", " + k("DATABASE_URL"), "a file of environment variables / where the database is", "2"],
    ["migration", "a numbered change to the database, run once", "2"],
    ["connection pool", "ready database connections, cheap to clone", "2"],
    [k("query") + ", " + k("query_as") + ", " + k("FromRow"), "a SQL statement / straight into a struct / the derive that allows it", "2"],
    [k("fetch_all") + ", " + k("fetch") + ", " + k("fetch_one"), "all rows in a Vec / a stream / exactly one row", "2"],
    [k("bind") + ", " + k("execute"), "fill a ? placeholder / run a statement with no rows back", "2"],
    ["SQL injection", "a value that rewrites your query; bind prevents it", "2"],
    ["ORM", "maps tables to objects (Diesel, SeaORM); sqlx is not one", "2"],
    ["Axum, " + k("Router") + ", route", "the web framework / the list of paths / one path with a verb", "3"],
    ["handler", "the async fn that answers a route", "3"],
    [k("Html") + ", " + k("Json"), "answer types that set the content-type", "3"],
    [k("include_str!"), "bake a file into the program at compile time", "3"],
    ["dependency injection, " + k("Extension"), "hand shared things (a pool) to every handler", "4"],
    ["layer", "something wrapped around the whole router (tower)", "4"],
    ["extractor: " + k("Path") + ", " + k("Form") + ", " + k("Multipart"), "pull data out of the request", "4"],
    ["multipart form", "a browser upload: fields sent as separate chunks", "4"],
    [k("RETURNING id"), "SQL: hand back the new row's id", "4"],
    [k("IntoResponse") + ", " + k("Content-Disposition"), "anything that can be an answer / the file-name header", "4"],
    [k("ReaderStream") + ", " + k("Body::from_stream"), "a file as a stream / an answer sent chunk by chunk", "4"],
    ["thumbnail", "a small copy of a picture", "5"],
    [k("guess_format"), "the image crate reads the header to know the format", "5"],
    ["client-side / server-side rendering", "the browser builds the page / the server does", "5"],
    [k("LIKE '%text%'"), "SQL: contains text", "5"],
    [k("DefaultBodyLimit"), "Axum's request-size limit, 2 MB unless raised", "6"],
    ["HTTP status 404, 400, 413, 500", "not found, bad request, too large, server error", "6"],
])

b.render(HERE / "front_office_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", OUT)
