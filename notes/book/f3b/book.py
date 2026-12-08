"""Real Work in the Yard: Book 8. Foundations Module 3, lessons 3.6-3.12 (handling errors, file I/O, network I/O,
async channels, shared state, selecting futures, pinning).

Source: the captured videos 2.3.7-2.3.13 (every detail in notes.md). Every output box is a real run:
python notes/book/f3b/code/ws_run.py. Build: python notes/book/f3b/book.py
"""
import html
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, bus, car, cross, key, lines, svg, text, tick, truck  # noqa: E402

b = Book("Real Work in the Yard - Foundations 3.6-3.12", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "8_foundations_3_real_work.pdf"


def k(s):
    return f"<code>{E(s)}</code>"


def filebox(label, rel, keep=None):
    rows = (HERE / "code" / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if keep:
        rows = rows[keep[0] - 1:keep[1]]
    return f'<div class="lbl">{E(label)}</div><div class="code">{E(chr(10).join(rows))}</div>'


def outbox(name, label="THE MACHINE SAYS (real run)"):
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(b.out_text(name))}</div>'


def gate_says(name):
    return outbox(name, "THE GATEKEEPER SAYS (real build)")


def panel(title, txt="", *blocks, after=""):
    s = f'<div class="scene"><h3>{E(title)}</h3>'
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"Real Work in the Yard · Chapter {n}", title, video, story)


def mech(x, y, lab="", busy=False, size=11):  # the same mechanic figure as Book 7
    s = (f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x-11}" y="{y+11}" width="22" height="26" rx="5" fill="{"#000" if busy else "#fff"}" stroke="#000" stroke-width="2"/>')
    return s + (text(x, y + 52, lab, size) if lab else "")


def card(x, y, rows, w=110, h=56, done=False):  # a job card, as in Book 7
    s = (f'<path d="M{x},{y} L{x+w-14},{y} L{x+w},{y+14} L{x+w},{y+h} L{x},{y+h} Z" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<path d="M{x+w-14},{y} L{x+w-14},{y+14} L{x+w},{y+14}" fill="none" stroke="#000" stroke-width="1.5"/>')
    s += lines(x + w / 2 - 4, y + h / 2 - (len(rows) - 1) * 8 + 5, rows, 12, gap=16)
    if done:
        s += tick(x + w - 16, y + h - 14, 9)
    return s


def radio(x, y, lab=""):  # a small hand radio
    s = (f'<rect x="{x-9}" y="{y}" width="18" height="30" rx="3" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<line x1="{x+4}" y1="{y}" x2="{x+4}" y2="{y-12}" stroke="#000" stroke-width="2"/>'
         f'<circle cx="{x}" cy="{y+18}" r="4" fill="none" stroke="#000" stroke-width="1.5"/>')
    return s + (text(x, y + 46, lab, 11) if lab else "")


def chock(x, y):  # a wheel chock: a small black wedge
    return f'<path d="M{x},{y} L{x+16},{y} L{x},{y-12} Z" fill="#000"/>'


b.raw("<style>.out { overflow-wrap: anywhere; } .scene { break-inside: avoid; } h2 { break-after: avoid; font-family: Arial, sans-serif; "
      "font-size: 15pt; margin: 4mm 0 2mm 0; }</style>")

# ============================================================================== COVER
b.cover("Real Work in the Yard",
        "Broken jobs, long manuals, a phone line, radios between the bays and chocks on the wheels "
        "(Ultimate Rust Foundations, Module 3, lessons 3.6 to 3.12)",
        svg(700, 270,
            box(240, 6, 220, 62, ["FOREMAN", "the runtime (Tokio)"], size=14, bold_first=True, sw=3),
            mech(350, 95, "one mechanic", busy=True),
            truck(30, 85, 0.75, ""), bus(540, 85, 0.7, ""),
            radio(250, 110, "radio"), radio(450, 110, "radio"),
            arrow(262, 122, 438, 122, dash=True),
            box(20, 190, 200, 44, ["a job went wrong"], size=13, dash=True),
            box(250, 190, 200, 44, ["first horn wins"], size=13, dash=True),
            box(480, 190, 200, 44, ["chocks on the wheels"], size=13, dash=True),
            chock(560, 168), chock(620, 168),
            text(350, 262, "the yard from Book 7, now doing the real jobs", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the gates open</div><h1>How to read this story</h1>'
      '<p class="story">Yesterday Arun watched one mechanic keep forty vehicles moving because he never stood waiting. '
      "Today the Old Mechanic said: 'Yesterday was the idea. Today is the work. Jobs go wrong, manuals are thick, the "
      "phone rings, the bays talk on the radio, two mechanics reach for one tool, and sometimes the first answer is the "
      "only one you want.' This story is lessons 3.6 to 3.12 of the async module. Book 9 finishes it.</p></div>")
b.table(["In the story", "In Rust", "On the PLC panel"], [
    ["a job card that comes back 'failed'", k("Result") + ": " + k("Ok(value)") + " or " + k("Err(error)"), "a function block's ERROR output with an error code"],
    ["'failed? hand it back to whoever gave it to me'", "the " + k("?") + " operator", "passing the error bit up to the caller"],
    ["one tray that takes any fault slip", k("Box<dyn Error>") + ", " + k("anyhow"), "one general fault bit"],
    ["the yard's own printed fault list", "a " + k("thiserror") + " enum", "your own fault-code table"],
    ["reading a thick manual a page at a time", k("BufReader") + ", lines, a stream", "reading a big recipe in chunks per scan"],
    ["the phone line", "TCP: " + k("TcpListener") + ", " + k("TcpStream"), "an Ethernet socket (TCP)"],
    ["asking the weather office", "a REST call with " + k("reqwest"), "an HTTP request from a gateway"],
    ["a radio between two bays", "a channel (" + k("mpsc") + ")", "a message queue between two tasks"],
    ["the back-shed crew's way back into the yard", k("Handle::current()") + ", " + k("handle.spawn"), "a task writing into another task's buffer"],
    ["the yard loudspeaker", "a " + k("broadcast") + " channel", "one bit every station reads"],
    ["the tool-board key you wait for", k("tokio::sync::Mutex") + ", " + k(".lock().await"), "a semaphore / interlock"],
    ["whichever horn sounds first", k("tokio::select!"), "a race between a done bit and a timer"],
    ["chocks on the wheels", "pinning: " + k("tokio::pin!") + ", " + k("Box::pin"), "a fixed memory address (no relocation)"],
])

# ============================================================================== CH 1  3.6
chap(1, "When a job goes wrong", "video 2.3.7 · 3.6 Handling Errors (41:43)",
     "A truck came back from the paint bay with a slip that said only '-132'. Nobody knew what it meant. 'Every yard "
     "has tried a different way of reporting a broken job,' said the Old Mechanic. 'Rust picked the one that makes "
     "you read the slip.'")
b.table(["Language", "How a failed job is reported", "The trouble"], [
    ["C", "a number, or null", "what does -132 mean? Look it up, if a table exists"],
    ["C++", "an exception: thrown, caught somewhere up, or the program crashes with a trace",
     "slow when thrown often; nobody is forced to catch it"],
    ["Java", "checked exceptions: you must declare and catch them", "people wrote one catch-everything at the top"],
    ["Go, Rust", "the job returns a result: a good path and an error path", "many error types to deal with"],
])
b.raw(svg(700, 120,
          card(20, 20, ["read_to_string", "(a job)"], 150, 60),
          arrow(175, 40, 330, 20, "Ok(contents)", lx=250, ly=18), arrow(175, 60, 330, 90, "Err(e)", lx=250, ly=96),
          box(335, 2, 230, 40, ["the text of the file"], size=12),
          box(335, 70, 230, 40, ["a slip: what went wrong"], size=12, dash=True),
          text(640, 30, "two outcomes,", 12), text(640, 46, "one of them", 12), text(640, 62, "always comes", 12)))
b.p(k("Result") + " is an enum like " + k("Option") + ": " + k("Ok(data)") + " or " + k("Err(error)") + ". It is not an "
    "exception: it does not climb the stack looking for a catch. You cannot reach the data without " + k("unwrap") + ", "
    + k("match") + " or " + k("if let") + ", and an unused Result is at least a warning. The price: every library brings "
    "its own error types, and one function may have eight of them flowing in. 'A blessing and a curse.'")
panel("Read the slip", "", filebox("WRITTEN (errors/src/bin/open.rs)", "ws/errors/src/bin/open.rs", (4, 11)),
      outbox("open"),
      after=k("Path::new") + " is only a path, not the file (it fixes the slashes for your OS). Every error can be printed "
            "with " + k("{e:#?}") + ". The OS sent code 2; Rust decoded the kind, NotFound. His pet hate: 'file not found' "
            "without the file's name. Tell the user which file.")
panel("Handle the one you care about", "", filebox("WRITTEN (errors/src/bin/kind.rs, the match)", "ws/errors/src/bin/kind.rs", (7, 13)),
      outbox("kind"),
      after="The list of kinds is huge, and many are network faults (NetworkDown, HostUnreachable...): the OS error "
            "numbers are one big batch, and new ones may come. Never try to match them all. Keep the " + k("_") + " arm. "
            "Even the Linux kernel never wrote down which codes one call can return, only what each number means.")
panel("Hand the slip back with ?", "", filebox("WRITTEN (errors/src/bin/question.rs)", "ws/errors/src/bin/question.rs"),
      outbox("question"),
      after=k("maybe_read_a_file") + " has the same signature as " + k("read_to_string") + ", so its result passes straight "
            "through. " + k("?") + " means: an Err? return it from this function now. Ok? unwrap it and carry on. "
            + k("let _ =") + " is the honest way to say 'I do not care'. " + k("?") + " in main needs a main that returns a Result.")
b.raw(svg(700, 110,
          card(10, 25, ["file_to_uppercase"], 150, 50),
          arrow(162, 50, 260, 50, "calls", lx=211, ly=40),
          card(265, 25, ["maybe_read_a_file"], 150, 50),
          arrow(417, 50, 520, 50, "Err comes back", lx=468, ly=40),
          box(525, 20, 165, 60, ["? sends it up", "one more level"], size=12),
          arrow(600, 82, 90, 82, "", dash=True), text(345, 104, "the slip travels up the chain until someone matches it", 12, italic=True)))
panel("Two kinds of slip in one job", "load_users reads a file (an io::Error) and then parses JSON (a serde_json::Error). "
      "The video says the second " + k("?") + " will not compile: one error type expected, another found. Today's run:",
      filebox("WRITTEN (errors/src/bin/two_errors.rs, load_users)", "ws/errors/src/bin/two_errors.rs", (12, 17)),
      outbox("two_errors"),
      after="It compiles. serde_json ships its own wiring, 'a serde_json::Error can become an io::Error', and " + k("?")
            + " uses it. The broken JSON comes back as an io::Error of kind UnexpectedEof. The trap is real for an error "
            "that has no such wiring, a number parse:")
panel("The real trap", "", filebox("WRITTEN (corners/src/bin/two_errors_parse.rs)", "ws/corners/src/bin/two_errors_parse.rs", (3, 7)),
      gate_says("two_errors_parse"))
b.p("Three ways out, from the video:")
panel("Way 1: one tray for any slip", "", filebox("WRITTEN (errors/src/bin/generic.rs)", "ws/errors/src/bin/generic.rs", (5, 17)),
      outbox("generic"),
      after=k("type") + " makes an alias, checked by the compiler. " + k("Box") + " points to the heap and its size is worked "
            "out at run time; " + k("dyn") + " says 'work out what it is at run time'; anything with the Error trait fits. "
            "Every " + k("?") + " now lands in one tray. Fine for your own program and early development. He writes the alias "
            "once and reuses it: the syntax is a mouthful.")
panel("Way 2: anyhow, the ready-made tray", "", filebox("WRITTEN (errors/src/bin/with_anyhow.rs)", "ws/errors/src/bin/with_anyhow.rs", (10, 25)),
      outbox("with_anyhow"),
      after=k("anyhow::Result") + " is the same tray with helpers for adding context. " + k("bail!") + " returns an error "
            "with your text from anywhere. main can return " + k("anyhow::Result<()>") + ": its error is printed and the "
            "program stops. The community's standard for client programs: 'an error occurred, anyhow, carry on'.")
panel("Way 3: thiserror, the yard's own fault list", "For a library: tell the user exactly what can go wrong.",
      filebox("WRITTEN (errors/src/bin/with_thiserror.rs)", "ws/errors/src/bin/with_thiserror.rs", (6, 27)),
      outbox("with_thiserror"),
      after="thiserror writes the Display and Error boilerplate for you. An enum suits errors: each variant is one thing "
            "that can go wrong, and a variant can carry data. " + k("map_err(|_| UsersError::NoUsers)?") + ": if this is an "
            "error, hand it to the closure and return mine instead. A missing file and broken JSON both become NoUsers: "
            "the caller matches two variants you promise, not 100 kinds. The closure can be a block that logs or keeps "
            "the original error inside the variant.")
panel("And in async?", "Exactly the same: await first, then " + k("?") + ".",
      filebox("WRITTEN (errors/src/bin/async_errors.rs)", "ws/errors/src/bin/async_errors.rs", (4, 16)),
      outbox("async_errors"))
b.mentor("Never unwrap in public, shared or production code. It is fine in class. At least expect with a "
         "reason. Best: a meaningful error that tells the user what went wrong and how to fix it. Use anyhow in your "
         "own programs, thiserror for the errors your library promises, and do not try to catch every kind a C-level "
         "library could ever send.")
b.mentor("A PLC function block has ERROR and ERRORID outputs. The caller checks them and passes a fault up to the "
         "sequence. The ? operator is that wiring. thiserror is your own alarm table: a short list of numbered faults the "
         "HMI knows, instead of every raw drive code.", PLC)
b.road("Your road", ["In with_thiserror.rs add a third variant, " + k('#[error("Bad file")] BadFile') + ", and map the "
       "JSON error to it instead of NoUsers. Before you run it, write down what bad_users.json will print."])

# ============================================================================== CH 2  3.7
chap(2, "The thick manual", "video 2.3.8 · 3.7 File I/O (17:20)",
     "The yard kept a service manual three megabytes thick. A mechanic who copied the whole thing onto his bench "
     "before every job had no bench left. 'Read it a page at a time,' said the Old Mechanic, 'and while the next page "
     "comes, the other jobs keep moving.'")
b.p(k("read_to_string") + " pulls the whole file into memory. War and Peace from Project Gutenberg is about 3.2 MB: "
    "fine once, but a server reading it for many users keeps many copies, and then you buy more RAM. A <b>buffered "
    "reader</b> reads a chunk at a time; " + k(".lines()") + " hands out whole lines. The video's read_lines comes from "
    "Rust by Example; he gives them the credit. Our book is a made-up text of the same size:")
b.raw(outbox("big_book", "THE TEST BOOK (made by ws_run.py, not kept in git)"))
panel("The normal way", "", filebox("WRITTEN (fileio/src/bin/sync_lines.rs)", "ws/fileio/src/bin/sync_lines.rs"),
      outbox("sync_lines"), outbox("sync_lines_release", "RELEASE MODE (real run)"),
      after="Each line is trimmed (it still holds its line end) and counted if not empty. Under half a second in the "
            "video; here the file sits in the OS cache, so it is much faster. In release you are benchmarking the disk.")
panel("Async on the outside, blocking inside", "The same read_lines inside an async fn, two of them joined:",
      filebox("WRITTEN (fileio/src/bin/fake_async.rs, line_count)", "ws/fileio/src/bin/fake_async.rs", (14, 28)),
      outbox("fake_async"),
      after="It says async, but every line is read with blocking code: the trap from Book 7, chapter 5. The two counts "
            "run one after the other. spawn_blocking would fix it, at the cost of a thread per file read: overkill.")
b.raw(svg(700, 120,
          box(10, 10, 320, 100, [], sw=2), text(170, 30, "ITERATOR (std)", 13, weight="bold"),
          text(170, 54, "next() gives a page at once", 12), text(170, 72, "the bench waits for the disk", 12),
          box(370, 10, 320, 100, [], sw=3), text(530, 30, "STREAM (Tokio)", 13, weight="bold"),
          text(530, 54, "next_line().await: a page, when it comes", 12), text(530, 72, "other jobs run meanwhile", 12),
          text(530, 96, "self-pacing", 12, italic=True)))
panel("Really async", "", filebox("WRITTEN (fileio/src/main.rs)", "ws/fileio/src/main.rs"),
      outbox("fileio"), outbox("fileio_release", "RELEASE MODE (real run)"),
      after="Everything Tokio mirrors becomes an awaited version: " + k("File::open(...).await?") + ". " + k("BufReader::new")
            + " is not awaited: it only connects the two. " + k("lines()") + " now gives a <b>stream</b>: like an iterator, "
            "but each next is awaited, and " + k("while let Some(line) = lines.next_line().await?") + " reads it. "
            "AsyncBufReadExt is hard to remember: let the editor or the compiler find it. Both counts now finish "
            "together, each a little slower than the blocking one.")
panel("Six readers at once", "", filebox("WRITTEN (fileio/src/bin/six.rs, main)", "ws/fileio/src/bin/six.rs", (18, 32)),
      outbox("six"), outbox("six_release", "RELEASE MODE (real run)"),
      after="Each reader is slower, all run concurrently, and the yard stays smooth: every task yields at every line, "
            "even on one thread. They finish in a mixed order.")
b.mentor("Ask what you want. The fastest possible result: spawn_blocking, or plain sync code in a thread. Big files "
         "read smoothly while the server keeps answering everyone else: the async version. Tokio mirrors the "
         "standard I/O library, so the code looks almost the same.")
b.mentor("A big recipe file is not loaded in one scan: the PLC reads a block per cycle and the rest of the program "
         "keeps its scan time. A stream is that.", PLC)

# ============================================================================== CH 3  3.8
chap(3, "The phone line", "video 2.3.9 · 3.8 Basic Network I/O (23:49)",
     "The yard got a phone. Arun called the weather office to ask if it would rain on the paint bay, and the Old "
     "Mechanic set up a second phone that simply repeated every word you said into it. 'Silly,' said Arun. 'It is how "
     "every server starts,' said the Old Mechanic.")
b.p("Tokio's name comes from 'tokenized I/O': networking is where it shines. Two crates make HTTP calls: <b>reqwest</b>, "
    "simple and quick, and <b>hyper</b>, big and powerful, 'a bit like curl': set every option yourself. The video "
    "uses reqwest with its json feature, plus anyhow.")
panel("Calling the weather office", "open-meteo.com, an open-source weather service; his home town, Columbia, Missouri:",
      filebox("WRITTEN (weather/src/bin/weather_text.rs)", "ws/weather/src/bin/weather_text.rs"),
      outbox("weather_text"),
      after=k("reqwest::get(URL).await?") + " connects and fetches in the background; " + k("?") + " bails on a network "
            "failure or an error code. " + k(".text()") + " gives plain text; the bare response is cryptic. In the video "
            "it was 30 °C, 'pretty warm'. Here, a December evening.")
panel("The reply as Rust types", "", filebox("WRITTEN (weather/src/main.rs)", "ws/weather/src/main.rs", (6, 27)),
      outbox("weather"),
      after="serde again: a struct per pair of braces; JSON numbers come in as f64. " + k("response.json().await?") +
            " deserialises for you. reqwest has every verb: get, post, put, delete. 'A 100 % Rust REST client.'")
b.raw(svg(700, 160,
          box(10, 30, 170, 100, ["THE SERVER", "TcpListener", "127.0.0.1:8123"], size=12, bold_first=True, sw=3),
          arrow(182, 70, 300, 70, "someone rings", lx=241, ly=60),
          box(305, 40, 160, 60, ["a task per caller", "tokio::spawn"], size=12),
          arrow(467, 70, 530, 70),
          box(535, 20, 155, 110, ["read 0..1024", "bytes, write", "them back;", "0 bytes =", "hung up"], size=12),
          text(95, 152, "zero CPU while nobody calls", 12, italic=True)))
panel("A phone that repeats you, and a caller", "Server and client in one program, as at the end of the video:",
      filebox("WRITTEN (net/src/main.rs)", "ws/net/src/main.rs"),
      outbox("echo"),
      after="Server: bind to localhost (other computers cannot connect) on a port above 1024; " + k("accept().await") +
            " sleeps until a connection comes and gives the socket and the caller's address. " + k("async move") +
            " moves both into a new task; main goes back to waiting. " + k("read") + " never takes more than the buffer; "
            "0 means the other side hung up: the task returns, the yard goes on. " + k("expect") + " inside a task "
            "crashes only that task. " + k("write_all") + " sends back exactly what came. "
            "Client: " + k("TcpStream::connect") + " (the tokio::net one), " + k('b"Hello World"') + " is the text as bytes, "
            + k("from_utf8_lossy") + " turns bytes back into text, skipping anything that is not valid. "
            "The caller's port is random each time.")
b.p("In the video he also connects with telnet/PuTTY (plain text in, plain text out) and his typing comes back. About "
    "1 KB per caller plus Tokio's few hundred bytes: thousands of callers, 34 lines of code. About 64,000 connections "
    "per port; add a port for more.")
b.mentor("REST with JSON is the enterprise default: reqwest or hyper, and Axum for the server later. If you own both "
         "ends and bandwidth matters, build a binary protocol (bincode, CBOR, protobuf) over TCP instead of spelling "
         "out every field name in JSON.")
b.mentor("The echo server is a Modbus TCP slave in miniature: listen on a port, accept, read a frame, answer. A real "
         "slave reads the request and answers with register values instead of the same bytes.", PLC)

# ============================================================================== CH 4  3.9
chap(4, "Radios between the bays", "video 2.3.10 · 3.9 Async Channels (Tokio) (14:27)",
     "The back shed, with its own crew of real threads, needed to talk to the yard. Shouting across worked one way. "
     "'But if the yard mechanic stands at the fence waiting for the shed to shout back,' said the Old Mechanic, 'the "
     "whole yard waits with him.'")
panel("The radio from the threads book", "A std channel into a real thread; the async side sends:",
      filebox("WRITTEN (channels/src/bin/thread_channel.rs, main)", "ws/channels/src/bin/thread_channel.rs", (9, 28)),
      outbox("thread_channel"),
      after="Threads and rayon still exist inside Tokio. The thread is the OS's, with no Tokio context, sleeping until "
            "a command comes. Sending from async is fine: calling sync code from async is always allowed. "
            + k("tokio::time::sleep") + " sleeps the Tokio way.")
b.p("Receiving is the problem: a std " + k("recv()") + " inside async is a blocking call, the mechanic at the fence. "
    "So the reply radio is a Tokio channel, " + k("tokio::sync::mpsc::channel::<String>(10)") + ". Tokio insists on a "
    "<b>bound</b>: at most 10 messages may wait. But the shed is not in async land and cannot " + k(".await") + ". The "
    "escape hatch is a <b>handle</b>:")
b.raw(svg(700, 165,
          box(10, 10, 250, 145, [], sw=3), text(135, 30, "THE YARD (Tokio)", 13, weight="bold"),
          mech(205, 40), text(170, 62, "sender", 12, anchor="end"),
          mech(205, 100), text(170, 122, "listener", 12, anchor="end"),
          box(440, 10, 250, 145, [], dash=True), text(565, 30, "THE BACK SHED (a thread)", 13, weight="bold"),
          mech(590, 62, "shed crew", busy=True),
          arrow(222, 58, 570, 58, "std mpsc", lx=350, ly=50),
          arrow(570, 130, 222, 130, "handle.spawn", lx=350, ly=148, dash=True)))
panel("Reaching back into the yard", "", filebox("WRITTEN (channels/src/main.rs, main)", "ws/channels/src/main.rs", (9, 41)),
      outbox("channels"),
      after=k("Handle::current()") + " is a handle to the running runtime; take it out to the thread. "
            + k("handle.spawn(async move { ... })") + " is tokio::spawn from the outside: the block is put in the yard's "
            "task queue and runs there, so inside it you may await. The reply sender is cloned (many senders, one "
            "receiver). The listener is a spawned " + k("while let Some(reply) = rx_reply.recv().await") + "; rx_reply "
            "must be mut because receiving changes it. The output looks the same, but the printing now happens in the yard.")
b.mentor("This is the pattern for a server where some real threads do the heavy lifting (resizing images, parsing big "
         "files) and the async part stays responsive to the customers. Even a one-thread runtime can take the "
         "results in.")
panel("The yard loudspeaker", "A broadcast channel: everybody hears every message.",
      filebox("WRITTEN (channels/src/bin/broadcast.rs, main)", "ws/channels/src/bin/broadcast.rs", (4, 22)),
      outbox("broadcast"),
      after="'You probably won't use it.' Chat systems built on it get swamped as listeners grow: do not broadcast to "
            "10,000 tasks. Its best use: telling every child task 'we are closing' when they need clean-up that Drop "
            "cannot do. How long to wait for them before stopping anyway stays a hard question. The video says you "
            "clone the receiver; in today's Tokio new receivers come from " + k("tx.subscribe()") + ", and it is the "
            "sender that can be cloned.")
b.mentor("A channel is a FIFO between two tasks. The handle is like a slow background task writing its result into "
         "the fast task's input buffer, instead of the fast task polling it.", PLC)

# ============================================================================== CH 5  3.10
chap(5, "The tool board", "video 2.3.11 · 3.10 Shared State (Tokio) (3:46)",
     "One torque wrench hung on the tool board, and a hundred jobs needed it. In the workshop a mechanic waiting for "
     "the wrench stood still. In the yard he hangs his card on the hook and does something else until the wrench is "
     "his.")
b.p("Atomics are exactly the same in async: one CPU operation, nothing to await. A " + k("std::sync::Mutex") + " is "
    "different: locking it makes the whole thread wait, because the OS does not know you are in async code. Use "
    + k("tokio::sync::Mutex") + ": you " + k(".await") + " the lock ('Tokio, wake me when it is mine'), and there is no "
    "poisoning, so no unwrap. RwLock the same.")
panel("A hundred jobs, one wrench", "", filebox("WRITTEN (shared/src/main.rs)", "ws/shared/src/main.rs"),
      outbox("shared"))
panel("Unwrap out of habit", "", filebox("WRITTEN (corners/src/bin/unwrap_lock.rs, the lock)", "ws/corners/src/bin/unwrap_lock.rs", (7, 7)),
      gate_says("unwrap_lock"), after="No poisoning, so nothing to unwrap. He likes it that way: he prefers to handle his own errors.")
panel("The std key carried across a wait", "The video says a std mutex in async may make Tokio 'bark'. Held across an "
      ".await inside a spawned task, it does not even compile:",
      filebox("WRITTEN (corners/src/bin/std_across_await.rs, the task)", "ws/corners/src/bin/std_across_await.rs", (9, 13)),
      gate_says("std_across_await"),
      after="A std MutexGuard may not travel to another thread, and a task may move between workers at any await. If you "
            "must use a std mutex (a library hands you one): spawn_blocking, lock inside the closure, put the data in, "
            "let go. A little overhead, no frozen yard.")
b.mentor("The tool board is an interlock: a PLC task never waits in the scan for it, it checks again next scan. "
         ".lock().await does that for you.", PLC)

# ============================================================================== CH 6  3.11
chap(6, "Whichever horn sounds first", "video 2.3.12 · 3.11 Selecting Futures (9:15)",
     "Arun sent a lorry to the depot and told the gatekeeper: 'If it is not back in one hour, call the tow truck.' "
     "Whichever came first, the lorry or the hour, he would act on, and forget the other.")
b.p(k("join!") + " waits for all. " + k("tokio::select!") + " runs several futures, takes the first answer and cancels "
    "the rest. Each arm reads " + k("pattern = future => what to do") + ".")
panel("A job against a clock", "", filebox("WRITTEN (select/src/bin/timeout.rs)", "ws/select/src/bin/timeout.rs", (4, 29)),
      outbox("timeout"),
      after="Timeout 1 s against 2 s of work: the timeout wins. Make it 3 s and do_work wins. " + k("_") + " ignores the "
            "result. Uses: a REST call against a timeout ('one second is a bit optimistic'); the same question to "
            "several servers, DNS from Google, Cloudflare and your own network, take the first reply.")
panel("What 'cancel' means", "The video says select deletes the losing future: no more time slices, its data "
      "dropped. To see it, each job carries a card that announces when it is thrown away:",
      filebox("WRITTEN (select/src/bin/cancel.rs, the jobs and main)", "ws/select/src/bin/cancel.rs", (12, 37)),
      outbox("cancel"), outbox("cancel_order", "WHICH JOB STARTED FIRST (real runs)"),
      after="The slow job started and never finished; its card was dropped the moment the quick job won. No clean-up "
            "code from us. And the order changes from run to run: Tokio's docs say select! picks the first branch to "
            "check at random, unless you write " + k("biased;") + ".")
b.raw(svg(700, 120,
          radio(90, 22), text(70, 42, "mpsc", 12, anchor="end"),
          radio(90, 78), text(70, 98, "broadcast", 12, anchor="end"),
          arrow(105, 37, 300, 55), arrow(105, 93, 300, 65),
          box(305, 30, 200, 60, ["select!", "whichever speaks first"], size=12, bold_first=True, sw=3),
          arrow(507, 60, 570, 60), mech(620, 30, "receiver")))
panel("Two radios, one listener", "", filebox("WRITTEN (select/src/main.rs)", "ws/select/src/main.rs"),
      outbox("select"),
      after="Even numbers go by mpsc, odd ones by broadcast. The left side of each arm is a pattern, like a match arm: "
            "mpsc gives an Option, broadcast a Result ('they should have cleaned that up'). No promise that the "
            "channels are served equally, so not for a huge barrage; good for 'a data radio plus a quit radio'.")
panel("The end of the shift", "That run ended quietly. Eight more, side by side:", outbox("select_runs"),
      after="When main ends, both senders are dropped, both " + k("recv") + " calls report 'closed', no pattern matches, "
            "and select! has nothing left to wait on. Whether the receiver gets to look before the runtime stops is a "
            "race. The video never reaches that moment. The fix is an " + k("else") + " arm:")
panel("A clean ending", "", filebox("WRITTEN (select/src/bin/select_else.rs, the receiver)", "ws/select/src/bin/select_else.rs", (5, 16)),
      outbox("select_else"))
b.mentor("All branches start; on one thread you cannot choose which starts first, so they had better yield. A task can "
         "be cancelled from outside at any point until it gives its value, and Tokio cleans up. A thread is hard to "
         "cancel from outside: it has to stop itself. select is the easiest way to use that power. In production I "
         "mostly use it for timeouts.")
b.mentor("select! with a timeout is the classic step-timeout: wait for the 'in position' bit OR the TON timer, and "
         "whichever comes first decides between the next step and the fault step.", PLC)
b.road("Your road", ["In timeout.rs make the first timeout exactly 2.0, the same as do_work. Run it five times and "
       "write down who wins each time."])

# ============================================================================== CH 7  3.12
chap(7, "Chocks on the wheels", "video 2.3.13 · 3.12 Pinning (16:47)",
     "A car on the lift must not roll while someone works under it. 'Some jobs,' said the Old Mechanic, 'are worked on "
     "by the yard in many small pieces, and in between, the yard must know the car is exactly where it left it. "
     "Those cars get chocks.'")
b.p("<b>Pinning</b> fixes an async value at one place in memory, so it is not moved, changed under you or deleted "
    "while work on it is paused. A Box is a pointer to heap memory; pin the box and its content stays put until the pin "
    "is removed.")
panel("Recursion, the normal way", "", filebox("WRITTEN (pinning/src/bin/fib_sync.rs)", "ws/pinning/src/bin/fib_sync.rs", (2, 12)),
      outbox("fib_sync"), after="A function that calls itself twice: fine, the call stack holds each call (do not overflow it).")
panel("The same, async", "Add async and .await, 'pretty reasonable':",
      filebox("WRITTEN (corners/src/bin/fib_async.rs, the function)", "ws/corners/src/bin/fib_async.rs", (2, 8)),
      gate_says("fib_async"),
      after="A future holds its own state. A future that contains itself would be infinitely big. In the video the "
            "message suggested a boxed dyn Future and the async-recursion crate; today's message suggests Box::pin.")
b.raw(svg(700, 120,
          card(20, 30, ["fib(3)"], 90, 50), card(130, 30, ["fib(2)", "inside"], 90, 50), card(240, 30, ["fib(1)", "inside"], 90, 50),
          text(370, 60, "... forever", 13), cross(450, 55, 14),
          box(500, 15, 190, 90, ["Box::pin: the inner", "card lives on the heap,", "the outer one only", "holds a pointer"], size=12),
          text(175, 110, "a card that contains itself has no size", 12, italic=True)))
panel("The futures crate's BoxFuture", "He tried it and stopped: 'you start to realise you're in deep trouble'. The "
      "finished version wraps the whole body:",
      filebox("WRITTEN (pinning/src/bin/fib_boxfuture.rs)", "ws/pinning/src/bin/fib_boxfuture.rs", (3, 19)),
      outbox("fib_boxfuture"))
panel("The compiler's own advice", "The video adds the async-recursion crate (" + k("#[async_recursion]") + " on the "
      "function, nothing else changed). It is not on this PC, so no run of it. Today the compiler's hint works with "
      "no crate at all:",
      filebox("WRITTEN (pinning/src/bin/fib_boxpin.rs)", "ws/pinning/src/bin/fib_boxpin.rs", (2, 13)),
      outbox("fib_boxpin"))
panel("Holding a future by &mut", "To hand a future to your own manager code, or keep a list of futures, you take a "
      "&mut to it. Awaiting that:",
      filebox("WRITTEN (corners/src/bin/unpinned.rs)", "ws/corners/src/bin/unpinned.rs", (3, 8)),
      gate_says("unpinned"),
      after="The video's message said 'cannot be unpinned, consider using Box::pin'. Today: 'is not a future', with "
            "the reason underneath: Unpin is not implemented. Same meaning: Rust cannot be sure it stays put.")
panel("Chocks: tokio::pin!", "", filebox("WRITTEN (pinning/src/bin/pin_macro.rs)", "ws/pinning/src/bin/pin_macro.rs", (2, 9)),
      outbox("pin_macro"),
      after="Under the hood a pin and a lot of syntax. The future is fixed in memory until the pin leaves scope. Common "
            "with select on dynamic sources and when you write your own streams.")
panel("Chocks by hand: Box::pin", "Choose a job at run time and hand it back:",
      filebox("WRITTEN (pinning/src/main.rs)", "ws/pinning/src/main.rs", (2, 26)),
      outbox("pinning"),
      after=k("Pin<Box<dyn Future<Output = ()>>>") + ": a pin, a box (size known at run time), dyn (depends on what goes "
            "in), a Future whose Output matches the functions. " + k("Box::pin") + " makes the box and the pin in one go. "
            "The pattern for commands, dynamically loaded work and plugins: in async you cannot avoid some pinning.")
b.table(["Help", "When"], [
    [k("tokio::pin!"), "most cases: a future you hold by &mut"],
    ["async-recursion (or " + k("Box::pin") + " today)", "an async fn that calls itself"],
    ["async-trait", "async functions in traits"],
    ["pin-project, pin-project-lite", "Tokio uses them inside; you will meet them when reading its code"],
])
b.mentor("Pinning is ugly; I still look it up. I have taken whole projects from design to production without one pin, "
         "and in stream-heavy code I pin a lot and hide it behind a facade so users of my library never see it. Looking "
         "things up is fine. It is hard for all of us.")
b.mentor("A pinned future is like a data block whose address must not change while an interrupt routine holds a "
         "pointer to it: no online change may move it.", PLC)

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, tokio 1.54, this PC)", "Ch"], [
    ["a serde error with ? in an io::Error function will not compile", "it compiles: serde_json converts its error into "
     "an io::Error (kind UnexpectedEof). A ParseIntError still fails (E0277)", "1"],
    ["War and Peace: under half a second", "a made-up 3.1 MB book in the OS cache: milliseconds", "2"],
    ["async reads: 'a little slower each, no stutter'", "true: two async reads together take longer than two blocking reads in a row", "2"],
    ["reqwest with default features", "reqwest 0.13 without system-proxy (two Windows crates not cached here)", "3"],
    ["30 °C in Columbia, Missouri", "a December evening there", "3"],
    ["broadcast: one sender, clone the receiver", "the sender is Clone; receivers come from subscribe()", "4"],
    ["std mutex in async may make Tokio 'bark'", "held across .await in tokio::spawn: 'future cannot be sent between threads safely'", "5"],
    ["select cancels the loser", "seen: the loser's data is dropped at once; the start order is random", "6"],
    ["the two-channel select loop", "sometimes panics at the end: 'all branches are disabled'; fix with else", "6"],
    ["E0733 suggests BoxFuture and async-recursion", "suggests Box::pin; Box::pin(fibonacci(n - 1)).await works, no crate", "7"],
    ["'cannot be unpinned, consider Box::pin'", "'is not a future', the trait Unpin is not implemented", "7"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">Closing time</div><h1>What the yard can do now</h1>'
      '<p class="story">By evening the yard had read its manual without clearing a bench, answered the phone, talked to '
      "the back shed by radio, shared one wrench among a hundred jobs, raced a lorry against the clock and chocked the "
      "cars on the lift. 'One book left,' said the Old Mechanic. 'Tomorrow the yard keeps a logbook, files its records "
      "and opens a front office for customers.' That is Book 9: tracing, databases, Axum. Arun was already thinking of "
      "his printer's controller.</p></div>")
b.table(["rcnc, stage S6 (the machine on the network)", "From today"], [
    [k("MachineError") + " with thiserror; anyhow in the console", "ch 1"],
    ["reading a job file of thousands of layers without freezing the controller", "ch 2"],
    ["controller ⇄ virtual drives over TCP", "ch 3"],
    ["the motion thread reporting back into the async controller", "ch 4 (Handle::current)"],
    ["one shared machine status for the HMI and the network", "ch 5 (tokio Mutex / RwLock)"],
    [k("select!") + " on command / tick / E-stop, with a timeout per move", "ch 6"],
])
b.wisdom("A good yard does not avoid trouble. It writes every trouble down, passes it to the one who can fix it, and "
         "never lets a car roll while someone is under it.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["exception", "other languages' error that climbs up until something catches it", "1"],
    ["checked exception", "Java's: you must declare and catch it", "1"],
    [k("Result") + ", " + k("Ok") + ", " + k("Err"), "a job's outcome: the value or the error", "1"],
    ["fallible", "may fail", "1"],
    [k("ErrorKind"), "the decoded kind of an io::Error (NotFound, ...)", "1"],
    ["the " + k("?") + " operator", "Err: return it now; Ok: unwrap and go on", "1"],
    ["type alias", k("type GenericResult<T> = ...") + ": a new name for a type", "1"],
    [k("Box<dyn Error>"), "a pointer to any error, its type known only at run time", "1"],
    ["anyhow, " + k("bail!"), "a ready-made any-error result / return an error with a message", "1"],
    ["thiserror", "derive your own error enum with messages", "1"],
    [k("map_err"), "turn one error into another", "1"],
    ["buffered reader", "reads a file a chunk at a time", "2"],
    ["stream", "an async iterator: each next is awaited", "2"],
    [k("AsyncBufReadExt"), "the trait that gives Tokio's BufReader lines()", "2"],
    ["reqwest, hyper", "HTTP client crates: simple / detailed", "3"],
    ["REST, GET", "web calls with HTTP verbs / fetch something", "3"],
    ["TCP, socket, port", "a connection between two endpoints / its handle / its number on a machine", "3"],
    ["localhost, 127.0.0.1", "your own computer", "3"],
    [k("TcpListener") + ", " + k("accept"), "waits for connections / picks one up", "3"],
    [k("write_all") + ", " + k("from_utf8_lossy"), "send a whole slice / bytes to text, skipping bad ones", "3"],
    ["binary protocol", "data sent as bytes, not text like JSON", "3"],
    ["bounded channel", "a channel with a maximum queue length", "4"],
    [k("Handle::current()"), "a handle to the running Tokio runtime", "4"],
    [k("broadcast") + ", " + k("subscribe"), "every receiver hears every message / make a receiver", "4"],
    [k("tokio::sync::Mutex"), "a mutex you await, no poisoning", "5"],
    ["Send", "may move to another thread", "5"],
    [k("tokio::select!"), "first future to finish wins, the others are cancelled", "6"],
    ["cancel", "drop a future before it finishes", "6"],
    [k("biased;"), "check select's branches in the written order", "6"],
    ["pinning, " + k("Pin"), "fixing a value in memory so it cannot move", "7"],
    [k("Box::pin") + ", " + k("tokio::pin!"), "pin on the heap / pin a local future", "7"],
    [k("BoxFuture"), "the futures crate's name for a pinned, boxed future", "7"],
    ["Unpin", "safe to move even while pinned; async blocks are not", "7"],
    ["command pattern", "choose the work at run time and hand it back", "7"],
])

b.render(HERE / "real_work_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", OUT)
