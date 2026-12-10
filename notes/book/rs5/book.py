"""The Live Line and the Shipping Container: Book 27. Rust as a Service (Part 6), lessons 7.0-10.0: WebSockets with
axum (echo server, a native client, JSON), service deployment (native, Docker), service design (company architecture,
individual services, the modular monolith, exposure, scaling out) and the wrap-up (items 6.7.1-6.7.4, 6.8.1-6.8.3,
6.9.1-6.9.6, 6.10.1).

Source: the captured videos 6.7.2-6.10.1 and text page 6.7.1 (every detail in notes.md). Every output box is a real
run on this PC: python notes/book/rs5/code/ws_run.py (axum 0.8.9 with ws, tokio-tungstenite 0.29, the bookstore on
today's crates natively, the course's bookstore unchanged in Docker with Rust 1.75), plus
python notes/book/rs5/code/browser_catch.py for the JSON page in Chrome.
Build: python notes/book/rs5/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, svg, text  # noqa: E402

b = Book("The Live Line and the Shipping Container - Rust as a Service, lessons 7.0-10.0", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "27_rust_as_a_service_live_line_container.pdf"
CODE = HERE / "code"


def k(s):
    return f"<code>{E(s)}</code>"


def _rows(path):
    return (CODE / path).read_text(encoding="utf-8").rstrip("\n").splitlines()


def src(path, first=1, last=None, label=None):
    """Lines first..last of a file under code/; last=None means up to the first line that is exactly '}'."""
    rows = _rows(path)
    if last is None:
        last = next(i for i in range(first, len(rows) + 1) if rows[i - 1] == "}")
    part = rows[first - 1:last]
    lbl = label or f"WRITTEN ({path.split('/')[-1]}, lines {first}-{last})"
    return f'<div class="lbl">{E(lbl)}</div><div class="code">{E(chr(10).join(part))}</div>'


def line_of(path, pat):
    return next(i for i, r in enumerate(_rows(path), 1) if re.search(pat, r))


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


def lines_between(name, start, end=None):
    rows = b.out_text(name).splitlines()
    i = next(n for n, r in enumerate(rows) if re.search(start, r))
    j = next((n for n, r in enumerate(rows[i + 1:], i + 1) if end and re.search(end, r)), len(rows))
    return [r for r in rows[i:j] if r.strip()]


def cut(rows, width=112):
    return [r if len(r) <= width else r[:width - 3] + "..." for r in rows]


def panel(title, txt="", *blocks, after=""):
    s = '<div class="scene">' + (f"<h3>{E(title)}</h3>" if title else "")
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Live Line · Chapter {n}", title, video, story)


def plc(s):
    b.raw(f'<div class="scene"><h3>{PLC}</h3><p>{s}</p></div>')


def today(s):
    b.raw(f'<div class="road"><b>Today\'s road</b><p class="small" style="margin:0.5mm 0 0 0;">{s}</p></div>')


def more(s):
    return f'<p class="small" style="margin:0.5mm 0 0 0;">{s}'


def find(name, pat):
    m = re.search(pat, b.out_text(name))
    if not m:
        raise SystemExit(f"{name}: no match for {pat!r}")
    return m


def picture(name, width, caption):
    b.raw(f'<figure style="margin:1.5mm 0; text-align:center;"><img src="code/{name}" style="width:{width}; '
          f'border:1.5px solid #000; filter: grayscale(1);"><figcaption class="small">{E(caption)}</figcaption>'
          "</figure>")


# ---- facts from the real runs ---------------------------------------------------------------------------------
assert "expected `Utf8Bytes`, found `String`" in b.out_text("ws_course_client")
assert "could not find `ws` in `extract`" in b.out_text("ws_nofeature")
assert "redundant closure" in b.out_text("ws_clippy")
ECHO = b.out_text("ws_echo_run")
for s in ("400 Bad Request", "Connection header did not include 'upgrade'", "101 Switching Protocols",
          "sec-websocket-accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=", "SendAfterClosing",
          "Connection reset without closing handshake"):
    assert s in ECHO, s
T_LOCAL = float(find("ws_echo_run", r"\[\s*([\d.]+) s\] Received: Hello\n\s*\(stopped").group(1))
T_LOOP = float(find("ws_echo_run", r"bin polite.*\n\s*\[\s*([\d.]+) s\] Received: Hello").group(1))
assert T_LOCAL > 1.5 > 0.5 > T_LOOP, (T_LOCAL, T_LOOP)
JSONR = b.out_text("ws_json_run")
PTS = re.findall(r"200000 points in (\d+) ms = ([\d.]+) points/ms", JSONR)
assert len(PTS) == 2
(DBG_MS, DBG_PPM), (REL_MS, REL_PPM) = [(int(a), float(c)) for a, c in PTS]
BYTES = find("ws_json_run", r"sent (\d+) bytes of questions, received (\d+) bytes")
assert JSONR.count("ResetWithoutClosingHandshake") == 2 and "expected value" in JSONR
BRW = find("browser_json", r"Iterations: (\d+) Time: (\d+) Speed: ([\d.]+) points/ms")
assert BRW.group(1) == "200000"
ROAD = b.out_text("road_run")
for s in ("Path segments must not start with `:`", "Use merge instead", "Use fallback_service instead"):
    assert s in ROAD, s
NAT = b.out_text("native_run")
EXE_BYTES = find("native_run", r"deploy_bookstore\.exe\s+([\d,]+) bytes").group(1)
assert 'missing configuration field "listen_address"' in NAT
assert '"password":"admin"' in NAT and "Token: nonsense" in NAT
LOADS_N = re.findall(r"([\d]+) answers, (\d+) errors, (\d+) requests/s", NAT)
LAT_N = re.findall(r"median ([\d.]+) ms", NAT)
HOP_N = [float(x) for x in re.findall(r"([\d.]+) ms a call", NAT)]
MEM_N = [int(x.replace(",", "")) for x in re.findall(r"memory in use (?:after the load: )?([\d,]+) KB", NAT)]
assert len(LOADS_N) == 2 and len(HOP_N) == 2 and len(MEM_N) == 2 and HOP_N[1] > 50 * HOP_N[0]
PAR = b.out_text("native_parent_env")
assert "Listening on 0.0.0.0:3001" in PAR
CRLF = b.out_text("docker_crlf")
assert "illegal option -" in CRLF
DB = b.out_text("docker_build")
BUILD_S = int(find("docker_build", r"docker compose build\s+\((\d+) s").group(1))
COMPILE = find("docker_build", r"Finished release \[optimized\] target\(s\) in ([\dms ]+)").group(1).strip()
IMAGE = find("docker_build", r"bookstore-server:latest\s+([\d.]+MB)").group(1)
DOCK = b.out_text("docker_run")
SERVER_BYTES = int(find("docker_run", r"(\d+) \w+ \d+ [\d:]+ /bin/server").group(1))
LOADS_D = re.findall(r"([\d]+) answers, (\d+) errors, (\d+) requests/s", DOCK)
LAT_D = re.findall(r"median ([\d.]+) ms", DOCK)
HOP_D = [float(x) for x in re.findall(r"([\d.]+) ms a call", DOCK)]
MEM_D = re.findall(r"memory ([\d.]+MiB)", DOCK)
assert len(LOADS_D) == 2 and len(HOP_D) == 2 and len(MEM_D) == 2
UP_S = find("docker_run", r"answering ([\d.]+) s after `up`").group(1)
KEPT = find("docker_run", r"\((\d+) books; the last one: .*\n\$ docker compose down\Z")
DOCS = b.out_text("design_docs")
assert DOCS.split("cargo check --lib")[0].count("missing documentation") == 1
assert DOCS.split("cargo check --lib")[1].count("missing documentation") == 6
assert DOCS.split("cargo check --lib")[2].count("missing documentation") == 2
assert "struct `ListenPort` is never constructed" in DOCS


def n(x):
    return f"{int(x):,}"


b.raw("<style>.out { overflow-wrap: anywhere; }</style>")

# ============================================================================== COVER
b.cover("The Live Line and the Shipping Container",
        "Arun's last week of the service class: a phone line that stays open, a building packed up and shipped two "
        "ways, and the plans for how departments share one building (Rust as a Service: WebSockets, native and "
        "Docker deployment, service design, wrap-up)",
        svg(700, 300,
            box(20, 40, 170, 80, ["the browser", "json.html"], r=6),
            arrow(190, 70, 300, 70, "ask: NextPoint"),
            arrow(300, 95, 190, 95, "a point"),
            box(300, 40, 170, 80, ["the live line", "ws://.../ws", "one connection"], r=6),
            box(520, 20, 160, 120, ["the building", "auth desk", "book desk", "front window"], r=6),
            arrow(470, 80, 520, 80, ""),
            box(40, 175, 260, 90, ["moved in natively", f"one exe, {EXE_BYTES} bytes", "+ static_html"], r=6),
            box(380, 175, 280, 90, ["the shipping container", f"image {IMAGE}", "Rust 1.75 on Alpine"], r=6, dash=True),
            text(350, 292, "keep the line open, then ship the whole building", 13, italic=True)),
        "Black and white, for printing. Every box marked real run came from this PC.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The last of five books for Herbert Wolverson's Rust as a Service. The building has its "
      "counters, its back office, its logbook, its settings and its radio. This week it gets a live line to the "
      "browser, it is shipped to a new home twice (as it is, and in a container), and Herbert shows how its "
      "departments are laid out so a team can grow it. The videos used axum 0.7, tokio-tungstenite 0.21, config 0.13 and "
      "sqlx 0.7; this PC runs axum 0.8.9, tokio-tungstenite 0.29, config 0.15 and sqlx 0.8.6 natively, and the "
      "course's own Docker file with Rust 1.75, exactly as in the video. Every 'Today's road' box is something the runs "
      "showed that the video did not.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["the live line", "a WebSocket: " + k("WebSocketUpgrade") + ", " + k("on_upgrade"), "a fixed connection to the panel"],
    ["asking for a direct line", "the HTTP upgrade: 101 Switching Protocols", "the bus master's connect request"],
    ["the caller from another building", k("tokio_tungstenite::connect_async"), "a second PLC on the network"],
    ["the order form on the line", "JSON " + k("enum Request") + " over the socket", "a telegram with a command byte"],
    ["moving in natively", k("cargo build --release") + " + copy exe and files", "downloading to the real controller"],
    ["the shipping container", "a Docker image: two-stage Dockerfile", "a pre-wired cabinet on a pallet"],
    ["the bill of lading", k("compose.yaml") + ": ports, environment, volumes", "the cabinet's wiring list"],
    ["the locker that stays", "a Docker volume " + k("db:/db"), "retain memory that survives a restart"],
    ["a department of the building", "a service module with " + k("setup_service()"), "a function block per station"],
    ["the reception desk", k("main.rs") + ": config, routers, one listener", "the main task calling every FB"],
    ["the door between departments", k("pub") + ", " + k("pub(crate)") + ", private", "VAR_INPUT vs VAR inside an FB"],
])

# ============================================================================== CH 1  6.7.1 + 6.7.2
chap(1, "The direct line", "text 6.7.1 Web Sockets · video 6.7.2 Minimal Echo Server (8:52)",
     "'REST is the counter: you ask, you get an answer, you leave,' said Herbert. 'gRPC is the radio. A raw TCP socket "
     "is the copper wire you wired yourself in Foundations. Today: the line in between.'")
panel("A line that stays open",
      "A WebSocket is like a TCP connection: you connect, and both ends send whenever they like. Unlike TCP, the browser's "
      "JavaScript can open one, and it carries whole messages, not bytes: no size field to write, no half message to "
      "glue together. 'A message arrives whole, or not at all.' For streaming lots of data to a browser it is often far "
      "more efficient than REST; between services gRPC is often easier. Axum has it built in, behind a feature flag: "
      + k("cargo add axum -F ws") + ".")
panel("The echo server",
      "Two routes: " + k("/") + " hands out a small page (" + k("include_str!") + " bakes echo.html into the program), "
      + k("/ws") + " is the line. " + k("ws_handler") + " gets a new kind of extractor, " + k("WebSocketUpgrade") + ": "
      "the request asking for the line. " + k("on_upgrade") + " says yes and names the function that will talk on it. "
      "That function runs as its own task, one per caller, mostly waiting: 100 callers, 100 tasks, and Tokio handles "
      "thousands.",
      src("ws/ws_echo/src/main.rs", 8, 34, "WRITTEN (ws_echo/src/main.rs, the course's code, unchanged)"))
b.mentor("socket.recv() is a stream: Some(Ok(msg)) means 'still connected, and no error'. Print it, send it straight "
         "back. That's the whole echo.")
today("The 'small dance' of the upgrade, seen with curl. A plain request for " + k("/ws") + " is refused; with the four "
      "upgrade headers the server switches protocols:</p>"
      + box_of(cut(lines_between("ws_echo_run", r"curl -i http://127.0.0.1:3001/ws$", r"cargo run -p ws_client")), )
      + more("The accept value is the client's key hashed with a fixed string from the WebSocket standard: proof that "
             "this server really speaks WebSocket. Leave the feature flag out and nothing of this exists:</p>")
      + compiler("ws_nofeature", 1, 8))
panel("The page, and the error at the reload",
      "echo.html opens " + k('new WebSocket("ws://localhost:3001/ws")') + ", prints open, message, close and error to "
      "the console, and sends the text box on Send. Herbert typed hello world and got it straight back. Then he reloaded "
      "the page, and the server printed 'Got message:' with nothing after it, and an error: the browser had said "
      "goodbye, and the echo tried to send that goodbye back on a line that was already closed.")
today("The robot did the same without a browser: a client that sends Hello and then says goodbye properly:</p>"
      + box_of(lines_between("ws_echo_run", r"bin polite")[1:])
      + more("The goodbye is a Close message; " + k("to_text()") + " of it is empty, so 'Got message:' prints nothing; "
             "sending it back fails with " + k("SendAfterClosing") + ", and " + k("unwrap()") + " panics that task. "
             "Herbert: 'Tokio cleans it up, nothing leaked, just a pointless error message.' The server kept serving. "
             "Clippy adds one more remark: " + k("move |sock| handle_socket(sock)") + " is a closure that only "
             "calls a function; pass " + k("handle_socket") + " itself."))
plc("REST is the operator walking to the panel for every reading. The WebSocket is the HMI's fixed connection: set up "
    "once, then values flow both ways for as long as it stands. And when the HMI unplugs, the PLC must not try to answer "
    "into the empty socket.")

# ============================================================================== CH 2  6.7.3
chap(2, "A caller from another building", "video 6.7.3 A native WS client (3:11)",
     "'Not every caller is a browser,' said Herbert. 'Sometimes one service talks to another over a WebSocket. Leave "
     "the echo server running.'")
panel("Tungstenite on the client side",
      "Axum uses a library called tungstenite for its sockets; " + k("tokio-tungstenite") + " also has a client. "
      + k("futures-util") + " brings the stream helpers (" + k("SinkExt") + " to send, " + k("StreamExt") + " to read). "
      + k("connect_async") + " takes a " + k("ws://") + " address (" + k("wss://") + " for the encrypted kind) and returns "
      "the stream plus the upgrade's response, which nobody needs here.",
      src("ws/ws_client/src/main.rs", 2, 17, "WRITTEN (ws_client/src/main.rs: the course's code plus one .into())"))
today("On today's tokio-tungstenite the course line does not compile:</p>" + compiler("ws_course_client", 1, 7)
      + more("A text message now holds " + k("Utf8Bytes") + ", text that is already checked to be UTF-8 and cheap to "
             "share; " + k(".into()") + " turns the String into it. Then the run. The course client asks for "
             + k("localhost") + "; the robot timed it against the same client asking for 127.0.0.1:</p>")
      + box_of(lines_between("ws_echo_run", r"cargo run -p ws_client ", r"meanwhile")[1:]
               + ["", "(the polite client, 127.0.0.1:)"] + lines_between("ws_echo_run", r"bin polite")[1:2])
      + more(f"{T_LOCAL:.2f} s against {T_LOOP:.2f} s. On Windows " + k("localhost") + " is tried as ::1 first; the "
             "server listens on 127.0.0.1 only, and Windows takes about two seconds to give up on ::1. And the course "
             "client never ends on its own (Herbert: Ctrl-C): the robot stopped it after four seconds."))
plc("Two PLCs talking over a fixed connection: the second one dials the first by its address. Dial a name that resolves "
    "to the wrong address first, and every reconnect after a power cycle waits for the timeout.")

# ============================================================================== CH 3  6.7.4
chap(3, "The order form on the line", "video 6.7.4 JSON (7:12)",
     "'Plain text is often enough,' said Herbert. 'But usually you want structured data, and the browser speaks JSON. "
     "And I love sending enums on a protocol.'")
panel("A request enum and a point",
      "The server knows two orders, " + k("NextPoint") + " and " + k("Quit") + ", and answers with a " + k("Point")
      + ". Each order arrives as text, " + k("serde_json::from_str") + " turns it into the enum, " + k("match") + " does "
      "the work: a spiral, cos and sin of " + k("tick") + " growing outwards.",
      src("ws/ws_json/src/main.rs", 21, 31, "WRITTEN (ws_json/src/main.rs, lines 21-31)"),
      src("ws/ws_json/src/main.rs", 42, 66))
b.mentor("handle_socket runs once per caller, for as long as the line stands. So a plain local variable is that caller's "
         "own state: tick here, or 'who is this, and did they log in'. Check the badge once at the start and keep it; "
         "no layers on every message.")
panel("The page draws one pixel per question",
      "json.html sends " + k("{ NextPoint: null }") + " when the line opens, draws each point it gets (shifted to the "
      "middle of a 600 x 600 canvas, the red cycling), and asks again, 200,000 times; then it shows the time and sends "
      "Quit. Herbert ran it in release mode: 'every one of these pixels is a network request', and not one new "
      "connection.")
picture("browser_json.png", "40%", f"The canvas after {n(BRW.group(1))} points in Chrome: {BRW.group(2)} ms, "
                                   f"{BRW.group(3)} points/ms (real run, printed in grey).")
today("The same page in Chrome on this PC, against the release server:</p>"
      + outbox("browser_json")
      + more("And a Rust client doing the page's job (no drawing), debug and release builds:</p>")
      + box_of(cut([r for r in JSONR.splitlines() if re.search(r"reply\s+2:|200000 points|after Quit", r)]))
      + more(f"{n(BYTES.group(1))} bytes of questions and {n(BYTES.group(2))} bytes of points went over one connection. "
             "After Quit the client gets " + k("ResetWithoutClosingHandshake") + ": the " + k("break") + " drops the "
             "socket without a goodbye, Herbert's 'on close' at the client. serde also takes the bare string "
             + k('"NextPoint"') + "; a non-JSON " + k("NextPoint") + " panics that caller's task (" + k("expected value")
             + ") and the line drops, while the server keeps serving everyone else."))
plc("The enum is the command byte of a telegram: 1 = next value, 2 = stop. Every PLC programmer has written that CASE. "
    "And the per-connection variable is the instance data of a function block: one instance per caller, its own memory.")

# ============================================================================== CH 4  6.8.1
chap(4, "Where should the building stand?", "video 6.8.1 Service Deployment (5:52)",
     "'No two companies deploy the same way,' said Herbert. 'I've yet to see two Kubernetes setups that are exactly "
     "the same. And if you picked Rust for speed, one size fits all isn't even good.'")
b.raw(svg(700, 210,
          box(10, 30, 150, 150, ["bare metal", "your program", "on the OS", "fastest"], r=6),
          box(180, 30, 150, 150, ["a VM", "rented space", "CPU, RAM quotas", "small overhead"], r=6),
          box(350, 30, 150, 150, ["Docker", "a container", "on Linux", "low overhead"], r=6),
          box(520, 30, 170, 150, ["Docker in a VM", "two layers", "every system call", "passed through twice"], r=6,
              dash=True),
          text(350, 205, "each step to the right: easier to manage, a little further from the hardware", 13,
               italic=True)))
panel("Four places to stand",
      "Straight on the operating system: without question the fastest (short of writing your own OS: \"possible, not "
      "recommended\"). Herbert's packet-inspecting services handled 40 Gbit/s on bare metal and struggled to get much "
      "above 12 on a virtual system. But you buy or rent the hardware. A VM (DigitalOcean, Amazon): a contained virtual "
      "space with guaranteed CPU and RAM, probably shared with others; modern VM overhead is small. Docker straight on a "
      "Linux machine: low overhead. Docker inside a VM, what he sees most: two layers of indirection, and with millions "
      "of calls 'what you're hosting on can make a huge performance difference'.")
b.mentor("Rust often comes in to fix one performance problem. Then ask how much hardware that speed is worth. For two "
         "customers, start a VM and scale later; no giant Kubernetes cluster. As everything in IT: a trade-off, no silver "
         "bullet.")
plc("The same choice as a soft PLC: a dedicated IPC with a real-time kernel, or a virtual machine on the plant's server. "
    "The VM is easier to back up and move; the IPC is the one that holds a 1 ms cycle.")

# ============================================================================== CH 5  6.8.2 (the test service)
chap(5, "The bookstore", "video 6.8.2 Build a Test Service & Native Host Deployment (9:17), first half",
     "'To talk about deployment you need something to deploy,' said Herbert. 'So I built a bookstore. Use it as a "
     "template.'")
panel("A building with departments",
      "One program, two departments: " + k("auth") + " (users, logins, tokens) and " + k("bookstore") + " (the books), "
      "each a folder module with its own configuration and its own SQLite database (a new type tells the two pools "
      "apart), each with a secure part behind a token layer, and a folder " + k("static_html") + " of HTML and "
      "JavaScript as the shop window. A " + k(".env") + " mocks the variables for testing; the admin login is 'the "
      "wonderful admin admin'. main stays tiny:",
      src("bookstore_today/src/main.rs", 9, 41, "WRITTEN (main.rs, as it runs today: one line changed, see below)"))
today("Moved onto today's crates the course code compiles without a single change. Then it stops at start-up, three "
      "times, one panic each; the robot put the course's lines back one at a time:</p>"
      + box_of(cut([r for r in ROAD.splitlines() if re.search(r"^\$|panicked|Path segments|Nesting", r)], 118))
      + more("axum 0.8 writes path captures as " + k("{id}") + " instead of " + k(":id") + ", and nothing may be nested "
             "at the root any more: a router joins with " + k(".merge") + ", the shop window becomes "
             + k(".fallback_service") + ". None of it shows at compile time; the third one even waits until after "
             "'Listening on'."))
plc("A program that compiles clean and faults at the first scan: a renamed system variable, an address that moved. The "
    "only test is to start it.")

# ============================================================================== CH 6  6.8.2 (native)
chap(6, "Moving in, as it is", "video 6.8.2 Build a Test Service & Native Host Deployment (9:17), second half",
     "'Deploying natively is very easy,' said Herbert. 'Build in release, copy one file and one folder, done.'")
panel("Three steps",
      k("cargo build --release") + ": every optimization, no debug information, 'let it optimize, let it trim' "
      "(his build: 1 min 10 s; LTO can squeeze more). The executable is statically linked: no runtime, no libraries "
      "to install. Copy it and " + k("static_html") + " to the server, tell it where the static content is "
      "(" + k("APP_STATIC_CONTENT") + "), run. On Linux, a systemd file makes it a service in a couple of minutes.")
today("Following the three steps to the letter on this PC:</p>"
      + box_of(lines_between("native_run", r"the deploy folder: the program", r"^\$ APP_LISTEN"))
      + more("The .env stayed behind, and with it every setting: " + k("missing configuration field") + ". With the "
             "five variables set it runs, and the robot walked the API:</p>")
      + box_of(cut(lines_between("native_run", r"> POST /api/v1/auth/login   body \{\"username\": \"admin\", \"password\": "
                                               r"\"admin\"", r"the address the book desk asks"), 116)))
panel("Two faults the robot found",
      "The admin's user list hands out every password in plain text. And the book desk's lock lets anyone in: with "
      + k("Token: nonsense") + " the book was stored. Its layer phones the auth desk, and here is why that never works:",
      src("bookstore_today/src/auth/auth_layers.rs", 60, 69,
          "WRITTEN (auth_layers.rs, lines 60-69, the course's code)"),
      box_of(lines_between("native_run", r"the address the book desk asks", r"answering")[1:]),
      after="The auth desk lives under " + k("/api/v1/auth") + "; the call goes to " + k("/api/auth") + " and gets 404 "
            "for every token. And the answer goes into " + k("_body") + " and is never read: only a token header "
            "that is missing, or that cannot be sent at all, is refused. A template, not a production lock.")
today("The robot's first try was worse. Its deploy folder sat inside the project, and dotenvy, which looks in every "
      "folder above too, found the project's .env two floors up:</p>"
      + box_of(lines_between("native_parent_env", r"nothing set", r"^$")[1:])
      + more("0.0.0.0 means every network card, and Windows raised its firewall dialog; it was closed with Cancel, so "
             "the door stayed shut. The run now deploys into a folder with no .env above it."))
plc("Downloading to the real controller: the program alone is not the machine. The parameter file stays on the laptop "
    "unless you copy it, and a stray parameter file from the last project can quietly win.")

# ============================================================================== CH 7  6.8.3
chap(7, "The shipping container", "video 6.8.3 Docker Deployment (7:54)",
     "'Docker has first-class Rust support,' said Herbert. 'Type docker init, answer three questions, and you get a "
     "Dockerfile and a compose file. Then we change a few lines.'")
panel("Two stages: build, then ship",
      "The first stage downloads a whole Rust environment and builds the program; the second copies only the result "
      "into a small Alpine image. Herbert's additions to the second stage: a " + k("/db") + " folder for the databases, "
      "and the shop window copied next to the server:",
      src("bookstore/Dockerfile", 65, 89, "WRITTEN (Dockerfile, the final stage, lines 65-89)"))
panel("The bill of lading",
      "compose.yaml adds what the program reads from its environment, and a volume so the databases survive a new "
      "container. Listen on 0.0.0.0: 'if you listen on localhost, you're listening on localhost inside the container "
      "and nothing from the outside is going to get to it'.",
      src("bookstore/compose.yaml", 10, 26, "WRITTEN (compose.yaml, lines 10-26)"))
today("On this Windows PC the course's Dockerfile did not build at first:</p>" + box_of(cut(CRLF.splitlines(), 116))
      + more("Git (with " + k("core.autocrlf=true") + ") had checked the file out with Windows line ends, and the "
             "build step's " + k("set -e") + " reached Alpine's shell as " + k("set -e\\r") + ". With LF line ends it "
             "builds, exactly as in the video, Rust 1.75 and all:</p>") + box_of(cut(DB.splitlines()[1:], 116)))
b.mentor("SSL? If axum does HTTPS itself you ship OpenSSL or use rustls. Most setups I see let a load balancer, nginx or "
         "similar, hold the certificates.")
panel("Up, and the volume",
      f"" + k("docker compose up") + f": the container answered {UP_S} s later, the same API, the same two faults. "
      "Herbert's Docker Desktop showed close to zero CPU and very little memory, and his oha run with a thousand "
      "connections on his MacBook stayed near 30% CPU with negligible RAM.")
today("The robot's own load generator (1000 connections, 5 seconds, oha is not installed here), in Docker and "
      "natively:</p>" + box_of(cut(lines_between("docker_run", r"^\$ docker stats --no-stream$", r"one call at a time")
                   + lines_between("docker_run", r"compose up -d   \(again", r"^\$ docker compose down$"), 116))
      + more(f"Docker: {n(LOADS_D[0][2])} and {n(LOADS_D[1][2])} requests a second (the page, the book list from "
             f"SQLite), no errors, memory {MEM_D[0]} before and {MEM_D[1]} after. Natively on Windows: "
             f"{n(LOADS_N[0][2])} and {n(LOADS_N[1][2])} requests a second, {LOADS_N[1][1]} errors on the second run, "
             f"about {MEM_N[0] // 1000} MB before and {MEM_N[1] // 1000} MB after. Docker Desktop's port forwarding costs "
             f"here. The image is {IMAGE}; the server inside it {n(SERVER_BYTES)} bytes (Linux, musl, not stripped); "
             f"the Windows exe {EXE_BYTES} bytes. And after " + k("down") + " and " + k("up") + " a brand-new container "
             f"still had all {KEPT.group(1)} books: the volume is the locker that stays."))
plc("The container is the pre-wired cabinet: built and tested in the workshop, shipped on a pallet, connected on site "
    "by its wiring list (compose). The retain memory (the volume) is not in the cabinet; it is the card you move over.")

# ============================================================================== CH 8  6.9.1 + 6.9.2
chap(8, "The company draws the plan", "video 6.9.1 Service Design (5:08) · video 6.9.2 Understanding Your Company "
                                       "Architecture (9:54)",
     "'So far the nuts and bolts,' said Herbert. 'Now design. Less code, more philosophy. And it starts with the "
     "company, not with the program.'")
panel("Why Rust at all?",
      "A service that mostly reads a database and formats some text isn't your bottleneck: use whatever language you "
      "like. Rust earns its place when you hit a pain point: too many resources, can't keep up, bad latency. Then small, "
      "fast services handling lots of transactions 'save the day', and Rust's safety keeps massively concurrent data in "
      "shape. A few hundred transactions a day: any language works, go with what you know.")
panel("Company architecture",
      "Program and company architecture are intertwined, and should be. Trouble starts with an architecture picked "
      "because 'you heard it's fantastic' on a company not set up for it. Microservices are often a political decision: "
      "teams own their part and work apart. The swing went to microservices, even nanoservices, and lately back to the "
      "modular monolith, which solves the same political problem: each team a chunk of one program; instrument it, and "
      "you see which chunk to break out when it is too slow. Asked when you need microservices, one of their inventors "
      "said: 'oh, you'll know'.")
b.table(["Company", "Needs", "Goal"], [
    ["sole developer", "keep it simple, avoid spaghetti; scale not the priority", "modular monolith"],
    ["small startup", "low costs, move fast, telemetry to show growth", "modular monolith"],
    ["rapidly expanding", "telemetry to find pain points, room for new developers", "a modular monolith that can be divided"],
    ["web scale", "manageability, many teams working independently", "readily divided services"],
])
b.mentor("Be realistic. LibreQoS started on a $25 a month droplet; today about $31, data of some 10,000 customers, and "
         "the whole burn under $50 a month. Don't front-load infrastructure debt and pray the revenue comes.")
plc("Lay out the program the way the plant is run: one programmer per station means one function block per station. "
    "A line run by one person doesn't need a distributed system.")

# ============================================================================== CH 9  6.9.3
chap(9, "One department, one folder", "video 6.9.3 Designing Individual Services (14:11)",
     "'A layout that has worked for me over and over again,' said Herbert. 'Pick it up front and you save hours of "
     "refactoring. Though Rust makes refactoring easy anyway.'")
b.raw(svg(700, 190,
          box(10, 10, 300, 170, [], r=6),
          text(160, 34, "src/auth/   (one department)", 14, weight="bold"),
          text(30, 62, "migrations/   the database's history", 13, anchor="start", mono=True),
          text(30, 86, "configuration.rs   AuthConfiguration", 13, anchor="start", mono=True),
          text(30, 110, "db.rs   AuthDb(SqlitePool) + API", 13, anchor="start", mono=True),
          text(30, 134, "web_service.rs   the handlers", 13, anchor="start", mono=True),
          text(30, 158, "mod.rs   pub fn setup_service()", 13, anchor="start", mono=True),
          arrow(310, 95, 400, 95, "a Router"),
          box(400, 40, 290, 110, ["main.rs: the reception desk", "listens, nests every Router,", "serves the shop window"],
              r=6)))
panel("The pattern",
      "Each department is a module that could become its own crate tomorrow (" + k("cargo new --lib") + ", fetched from "
      "git or a file server). Inside: the sqlx migrations (careful when they run by themselves: 'everybody's broken "
      "production at least once'), its own configuration, its database API, its web handlers, and a " + k("mod.rs")
      + " that exposes " + k("setup_service") + ". That file is the department's front door: document it well, and "
      "whatever is " + k("pub") + " there, somebody will use.",
      src("bookstore_today/src/auth/mod.rs", 9, 35, "WRITTEN (auth/mod.rs, today's version)"))
b.mentor("What isn't here? No axum start, no listening. That belongs to whoever deploys the whole building, maybe on two "
         "ports. A strongly typed AuthConfiguration documents itself; a new-typed AuthDb means 'please inject the auth "
         "database', never a perfect query run on the wrong one.")
today("Herbert's warning about calling your own department over the web, measured. The book desk's lock phones the auth "
      "desk on " + k("localhost") + " for every token; the auth desk checks its own tokens in its own database:</p>"
      + box_of(lines_between("native_run", r"one call at a time", r"the server prints")
               + ["", "(the same, in Docker)"] + lines_between("docker_run", r"one call at a time", r"^\$")[1:])
      + more(f"Not 'a few microseconds': {HOP_N[1]:.0f} ms a call on Windows, because reqwest tries ::1 first, nobody "
             f"listens there, and it waits its 300 ms before trying 127.0.0.1. In the Linux container the refusal is "
             f"instant: {HOP_D[1]:.1f} ms against {HOP_D[0]:.1f} ms. Inside one program, call the function."))
plc("Each station's function block has its own parameters and its own data block, and the main task only calls the "
    "blocks. A block that asks another station over the network for something in the same CPU is the slowest call in "
    "the plant.")

# ============================================================================== CH 10  6.9.4
chap(10, "The reception desk", "video 6.9.4 Combining Services into a Modular Monolith (3:42)",
     "'Each department stands alone,' said Herbert. 'Now the top level: as simple as you can keep it.'")
panel("One call site",
      "The top level has its own small configuration (address, port, the shop window's folder), loaded the same way. "
      "main starts tracing, loads it, asks each department to set itself up (with no dependencies between them, a "
      + k("join!") + " starts them together), builds the listener and the shop window (CORS, ServeDir; 'maybe I should have "
      "set up compression'), nests every router and launches axum. A gRPC part would be served from here too.")
b.mentor("Departments are separated, the one coupling (the shared auth layer) is clearly labelled, the shop window is "
         "apart from the back office, and nobody depends on anybody's innards. Nobody can come to rely on a bug of yours "
         "by calling straight into your code.")
plc("The main program of a well-built PLC project: a list of FB calls, one per station, and nothing else. Anyone can "
    "find the station they are looking for.")

# ============================================================================== CH 11  6.9.5
chap(11, "The doors between departments", "video 6.9.5 Service Exposure (3:42)",
     "'Exposure on two levels,' said Herbert. 'What your code lets others call, and what your network lets the world "
     "call. Once the toothpaste has escaped the tube, it's never going back in.'")
panel("Three doors",
      k("pub") + ": anyone who can reach the module. " + k("pub(crate)") + ": anyone inside this crate, nobody outside. "
      "Private (no keyword): this module only. One lazy " + k("pub use my_module::*") + " and everything that was pub "
      "for internal use is the public API; twenty versions later you have CreateWindow, CreateWindowEx, "
      "CreateWindowEx2. And keep " + k("#![warn(missing_docs)]") + " at the top of your lib.rs: every undocumented public "
      "item warns, so the ones you never meant to publish tell you.")
today("On the bookstore program: one warning, a program exports nothing. The auth desk as a library: six doors. With "
      + k("pub(crate)") + " on its layers, four close, and the compiler names what nobody inside uses:</p>"
      + box_of(cut([re.sub(r"(pub (?:async )?fn \w+)\(.*", r"\1(..)", re.sub(r"  +", "  ", r))
                     .replace("missing documentation for", "no docs for").replace("src\\", "")
                     for r in DOCS.splitlines()], 100),
               "THE MACHINE SAYS (real run; 'missing documentation for' shortened to 'no docs for')")
      + more(k("ListenPort") + " and " + k("require_remote_token") + " live in the auth department only for the "
             "bookstore: exactly the coupling Herbert said to label, now visible."))
plc("VAR_INPUT and VAR_OUTPUT are the doors of a function block; VAR is the inside. If another station writes into "
    "your block's internal variable, you can never change that variable again.")

# ============================================================================== CH 12  6.9.6 + 6.10.1
chap(12, "When the building grows", "video 6.9.6 Scaling Out (7:32) · video 6.10.1 Wrap Up (0:54)",
     "'Rust services are fast and small,' said Herbert. 'In most cases you've got time. But when you scale out, three "
     "things bite: state, latency, accidental coupling. And the question that rages on Reddit every day.'")
panel("State",
      "The auth desk wouldn't scale as it is: all its data in one private SQLite file. Use a real database (or cluster) "
      "that every copy shares. A cache? Redis maybe, or just a little HashMap of valid tokens with expiry times: far "
      "faster than a network call. But if the load balancer sends the user to another copy next time, your cache "
      "misses. State is the biggest thing that decides how well a service scales; that is why people like stateless "
      "designs that pass a little state with each request.")
panel("Latency and coupling",
      "Split a busy service into three copies and its callers now go over the network: find a copy (a load balancer, "
      "DNS), ask, wait. Fine for async, but it adds up. Herbert met someone whose one call triggered 34 others before "
      "the answer could go back: Rust makes the processing fast, but the processing wasn't the problem. Telemetry shows "
      "the big picture; sometimes the fix is to un-modularize a little. Accidental coupling shows up when you scale: "
      "a utility everybody started using goes into shared code or a library; two services too tightly tied are merged, "
      "or rewritten.")
b.mentor("Microservices, nanoservices, monoliths, modular monoliths? Read the near-infinite debates. It depends on what "
         "you have, what you need, your company and your network. I can't answer it for everybody.")
panel("Wrap up",
      "The end of the class: the tools to slot Rust into a service architecture, whether through REST, gRPC or "
      "WebSockets, to a browser or business to business. 'Thank you for considering Rust.'")
plc("A machine that grows to a line: retain data that lived in one PLC must move to a place every PLC can reach, and "
    "every extra hop between stations adds to the cycle. Draw the call chain on a napkin before you buy faster CPUs.")

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the fifth week</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">The building has a live line to the browser, it moved into a new home twice, and its "
      "departments are laid out so a team can grow it. 'That's the class,' said Herbert. 'Now ship something.'</p>"
      "</div>")
b.table(["rcnc, stage S8: the machine as a service", "From this week"], [
    ["axis positions to the HMI over a WebSocket, one task per HMI, 127.0.0.1 or the HMI network only", "1, 3"],
    ["an " + k("enum HmiRequest") + " (Jog, Home, StartBuild, Quit) as JSON on the line", "3"],
    ["the HMI's connection state (who, logged in) as a local variable of its task", "3"],
    ["routes as " + k("{axis}") + "; start-up tested, not only compiled", "5"],
    ["a release build + its settings file, copied together; no .env in folders above", "6"],
    ["a Docker image next to the LinuxCNC sim: LF line ends, the job database on a volume", "7"],
    ["departments: motion, laser, job queue, each with setup_service and its own config", "9, 10"],
    [k("#![warn(missing_docs)]") + " on the machine library; pub(crate) for everything internal", "11"],
])
b.wisdom("Keep the line open while there is something to say, pack the building with its settings, and give every "
         "department a front door you are willing to keep for years.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the week</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["WebSocket", "a message-oriented, two-way connection a browser can open", "1"],
    [k("axum") + " feature " + k("ws"), "turns on axum's WebSocket support", "1"],
    [k("WebSocketUpgrade") + ", " + k("on_upgrade"), "the request for a line; say yes, name the handler", "1"],
    ["101 Switching Protocols", "the server's yes to the upgrade", "1"],
    [k("Message::Text") + ", Close", "a whole text message; the goodbye", "1, 2"],
    [k("tokio-tungstenite") + ", " + k("connect_async"), "the client side; " + k("ws://") + " / " + k("wss://"), "2"],
    [k("Utf8Bytes"), "checked UTF-8 text inside a message", "2"],
    [k("SinkExt") + ", " + k("StreamExt"), "send to and read from the line", "2"],
    ["per-connection state", "local variables of the handler task", "3"],
    ["bare metal, VM, container", "three places a service can stand", "4"],
    [k("fallback_service") + ", " + k("merge") + ", " + k("{id}"), "axum 0.8: the root, joining routers, captures", "5"],
    ["statically linked", "no libraries to install beside the exe", "6"],
    [k("docker init") + ", two-stage Dockerfile", "build in a Rust image, ship in a small one", "7"],
    [k("compose.yaml") + ", " + k("docker compose up"), "ports, environment and volumes, started together", "7"],
    ["volume", "storage that outlives the container", "7"],
    ["CRLF / LF", "Windows / Linux line ends; scripts in Linux need LF", "7"],
    ["modular monolith", "one program, departments that could split", "8, 10"],
    [k("setup_service()"), "a department sets itself up and returns its Router", "9"],
    ["new-typed pool", k("AuthDb(SqlitePool)") + ": inject databases by name", "9"],
    [k("pub(crate)"), "public inside the crate only", "11"],
    [k("#![warn(missing_docs)]"), "every undocumented public item warns", "11"],
    ["state, latency, accidental coupling", "what bites when a service scales out", "12"],
])

b.render(HERE / "live_line_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
