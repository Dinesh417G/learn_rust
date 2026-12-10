"""The Dispatcher's Desk: Book 30. Part 7 webinar 7.3.1 1 Hour Dive into Asynchronous Rust (Herbert Wolverson,
2023-08-02, 74 min): threads vs async, runtimes, block_on, await / join / spawn / yield / select, blocking and
spawn_blocking, channels (also between threads and tasks), streams, tracing, pinning, async traits.

Source: the captured webinar 7.3.1 and the course repo ardan/Ardan-1HourAsync (every detail in notes.md). Every
output box is a real run on this PC: python notes/book/w3/code/ws_run.py (Rust 1.96, tokio 1.54.1, futures 0.3.34,
tracing-subscriber 0.3.23). tokio-console is not in the cargo cache and was not run.
Build: python notes/book/w3/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, svg, text  # noqa: E402

b = Book("The Dispatcher's Desk - webinar: 1 Hour Dive into Asynchronous Rust", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "30_webinar_async_dispatcher_desk.pdf"
CODE = HERE / "code"


def k(s):
    return f"<code>{E(s)}</code>"


def src(path, first=1, last=None, label=None):
    rows = (CODE / path).read_text(encoding="utf-8").rstrip("\n").splitlines()
    part = rows[first - 1:last or len(rows)]
    lbl = label or f"THE COURSE CODE ({path.split('/')[-3] if path.endswith('main.rs') else path.split('/')[-1]})"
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
    b.chapter(f"The Desk · Chapter {n}", title, video, story)


def plc(s):
    b.raw(f'<div class="scene"><h3>{PLC}</h3><p>{s}</p></div>')


def today(s, *blocks, after=""):
    b.raw('<div class="road"><b>Today\'s road</b><p class="small" style="margin:0.5mm 0 0 0;">' + s + "</p>"
          + "".join(blocks) + (f'<p class="small" style="margin:0.5mm 0 0 0;">{after}</p>' if after else "")
          + "</div>")


def find(name, pat):
    m = re.search(pat, b.out_text(name))
    if not m:
        raise SystemExit(f"{name}: no match for {pat!r}")
    return m


def secs(name):
    return float(find(name, r"whole run ([\d.]+) s").group(1))


# ---- facts from the real runs ---------------------------------------------------------------------------------
VERS = find("road_build", r"crates picked today: (.*)").group(1)
assert "exit code 0, warnings: 0" in b.out_text("road_build")
assert "E0425" in b.out_text("road_rand010") and "thread_rng" in b.out_text("road_rand010")
NAMES = b.out_text("block_on_names")
assert "hello() runs on thread: main" in NAMES and "runs on:  my-pool-" in NAMES
POOL_THREAD = find("block_on_names", r"runs on:  (my-pool-\d)").group(1)
CORES = find("block_on_names", r"cores: (\d+)").group(1)
assert f"workers when you set nothing: {CORES}" in NAMES and "workers in this runtime: 4" in NAMES
JOIN = b.out_text("tokio_join")
assert "(8, 12)" in JOIN and "[8, 12]" in JOIN
CUR = JOIN.split('flavor = "current_thread")], run 1:')[1].split("\n\n")[0]
assert "tick 0\n  Ok(0)" in CUR and "Ok(36)\n  tick 1" in CUR
SPAWN = b.out_text("tokio_spawn").splitlines()
SELECT_S = secs("tokio_select")
BLOCK = b.out_text("tokio_blocking")
B_SLOW, B_FAST = [float(x) for x in re.findall(r"whole run ([\d.]+) s", BLOCK)]
assert B_SLOW > 4.9 and B_FAST < 2.5
B_SPAWNED = secs("blocking_spawned")
assert B_SPAWNED < 2.5 and len(re.findall(r"^\s+0 ms  Task \d has started", b.out_text("blocking_spawned"), re.M)) == 5
SB = b.out_text("tokio_spawn_blocking")
assert "9592" in SB
SB_ALIVE = SB.count("Still alive!")
PI = b.out_text("primes_inline")
assert "9592" in PI and "Still alive!" not in PI
STR = find("tokio_streams", r"\((\d+) characters: (\d+) dots from the stream, (\d+) T").groups()
GEN = b.out_text("tokio_stream_generator").split()
assert GEN[0] == "2" and GEN[-1] == "1073741824" and len(GEN) == 30
SF = b.out_text("tokio_stream_file")
SF_LINES = find("tokio_stream_file", r"\.\.\. ([\d,]+) lines in all, ([\d.]+) s").groups()
SF_EACH = find("tokio_stream_file", r"reader 1: ([\d,]+)").group(1)
SF_SWITCH = find("tokio_stream_file", r"reader changes in the output: ([\d,]+)").group(1)
SF_BLOCKS = find("tokio_stream_file", r"the first blocks: (.*)").group(1)
SPAN = find("tracing_spans", r"time\.busy=(\S+) time\.idle=(\S+)").groups()
assert b.out_text("tracing_spans").count(": enter") == 3
assert "future1 answered first" in b.out_text("pin_select")
assert "cannot be unpinned" in b.out_text("corner_select_nopin")
assert "E0733" in b.out_text("corner_c2_fib") and "Box::pin" in b.out_text("corner_c2_fib")
assert "async_recursion" not in b.out_text("corner_c2_fib")
FIB = find("fib_boxed", r"fib\(20\) = (\d+)  \(([\d.]+) ms\)").groups()
assert FIB[0] == "10946"
assert "(it builds)" in b.out_text("corner_c1_mytrait")
assert "E0038" in b.out_text("corner_c3_dyn_ads")
assert b.out_text("async_trait_now").count("join the mailing list!") == 4
assert "E0658" in b.out_text("corner_c4_gen")
RUSTC = find("corner_c1_mytrait", r"\((rustc [\d.]+)").group(1)

b.raw("<style>.out { overflow-wrap: anywhere; }</style>")

# ============================================================================== COVER
b.cover("The Dispatcher's Desk",
        "One dispatcher, forty open jobs, and most of them waiting: for a part, for a phone call, for a customer. "
        "How does one person keep forty jobs moving without ever standing still? (webinar: 1 Hour Dive into "
        "Asynchronous Rust)",
        svg(700, 300,
            box(255, 105, 190, 80, ["the dispatcher", "the runtime"], r=6),
            box(20, 20, 165, 60, ["the job card", "a future, a task"], r=6),
            box(20, 115, 165, 60, ["the waiting tray", "await"], r=6),
            box(20, 210, 165, 60, ["three phones at once", "join!, select!"], r=6),
            box(515, 20, 165, 60, ["the long call", "spawn_blocking"], r=6),
            box(515, 115, 165, 60, ["the tube", "mpsc channel"], r=6),
            box(515, 210, 165, 60, ["the conveyor", "a stream"], r=6),
            arrow(185, 50, 255, 125, ""),
            arrow(185, 145, 255, 145, ""),
            arrow(185, 240, 255, 165, ""),
            arrow(515, 50, 445, 125, ""),
            arrow(515, 145, 445, 145, ""),
            arrow(515, 240, 445, 165, ""),
            text(350, 292, "one desk, many waiting jobs, and nobody stands still", 13, italic=True)),
        "Black and white, for printing. Every box marked real run came from this PC.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The third of the webinar books. Herbert Wolverson, August 2023, in the Ardan studio in "
      "Miami, 74 minutes, fast ('you may want to watch it in slow motion'). His course code is in the bundle: 19 "
      "small programs, here built unchanged on today's crates (" + E(VERS) + ") and run on this PC (" + E(RUSTC)
      + ", Windows 11, " + CORES + " cores). The three slides whose code is not in the repo (pinning, recursion, "
      "async traits) were typed from his slide file. Where today's Rust answers differently from the 2023 slide, the "
      "box says so. Arun is back at the Old Mechanic's workshop, this time at the dispatch desk by the door.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["a mechanic per job, the foreman switching them", "OS threads, preemptive", "PLC tasks switched by priority"],
    ["one dispatcher and a tray of job cards", "an async runtime and its tasks", "one task with a state machine per job"],
    ["a job card", "a " + k("Future") + ": work that has not run yet", "a step chain waiting for its start bit"],
    ["handing the desk to the dispatcher", k("block_on") + ", " + k("#[tokio::main]"), "the cyclic task taking over"],
    ["'tray it, call me when the part comes'", k(".await"), "a step that waits for a done bit"],
    ["order every part at once", k("join!") + ", " + k("join_all") + ", " + k("JoinSet"), "start three FBs, AND their done bits"],
    ["a card for another desk", k("tokio::spawn"), "an event task"],
    ["ring three suppliers, take the first answer", k("select!"), "the first of several done bits wins"],
    ["the dispatcher stuck on a long call", "blocking: " + k("std::thread::sleep") + ", heavy loops", "a WHILE loop in the cycle: watchdog"],
    ["send the long job to the workshop", k("spawn_blocking"), "move it to a slow background task"],
    ["the tube between desks", k("tokio::sync::mpsc"), "a mailbox between tasks"],
    ["the conveyor, one part at a time", "a stream", "a FIFO read one entry per cycle"],
    ["the logbook and the stopwatch", k("tracing") + ", spans", "the event log, cycle-time monitor"],
    ["bolting a job to the bench", "pinning: " + k("pin!") + ", " + k("Box::pin"), "a fixed address the FB must keep"],
])

# ============================================================================== CH 1
chap(1, "Forty jobs, forty mechanics?", "webinar 7.3.1, video 3:30-16:00 · slides 1-9",
     "'Forty open jobs,' said Arun, 'so hire forty mechanics.' The Old Mechanic laughed. 'And watch thirty-eight of "
     "them lean on the counter waiting for parts.'")
panel("Not two worlds",
      "People talk as if async Rust and threaded Rust were separate. They are not: they talk to each other, and "
      "together they make the fastest servers there are. Threads give low latency for heavy processing; async makes "
      "use of the waiting (customers connecting, databases, disks, other services) so the CPU is never idle. The "
      "agenda promised Axum too; he skipped it ('I've built a web server in eight minutes in other streams'), so "
      "there is no Axum here either.")
panel("A thread per customer",
      "A " + k("std::thread") + " is an operating-system thread: a new stack, linked into the program's memory, "
      "scheduled by the OS as a full entity. About 60,000 on his Linux machine. Each switch stores the stack, the "
      "registers and the instruction pointer and restores the next. Easy to write (plain top-to-bottom code), great "
      "for CPU work. But 60,000 customers would mean 60,000 stacks and a scheduler asking each one 'are you ready? "
      "No? Next', 'unless you find a computer with 60,000 cores'. Most server threads spend their life idle: the "
      "network, the disk, the database.")
panel("One dispatcher, a tray of cards",
      "An async task is tiny, cooperatively scheduled by your runtime, easy to cancel. A queue runs one task at a "
      "time; a task runs until it awaits something, then goes to the back of the queue. A web request: fire off the "
      "database queries, go idle, wake when the answers are in, build the page, send it, go idle again waiting for "
      "TCP. One thread can run all of it. The danger: a task that never waits starves the rest.")
panel("A desk per core, and stealing",
      "Tokio runs one queue per core. An idle core reaches into a busy core's queue and steals a job: 'truly superb "
      "performance', and why so many of the fastest web servers are Rust. (Crossbeam has a readable work-stealing "
      "implementation.) His slide 9: give x cores to async, y cores to number crunching, and connect them with fast "
      "channels.")
plc("A PLC with one cyclic task already works like a dispatcher: every function block is a little state machine, "
    "it checks its done bit, does one step and returns, and the scan moves on. Nobody waits inside a block. Async "
    "Rust is that habit, written as plain-looking code.")

# ============================================================================== CH 2
chap(2, "Choosing a dispatcher", "webinar 7.3.1, video 16:00-24:30 · slides 10-16",
     "'Rust ships the desk,' said the Old Mechanic, 'but not the dispatcher. You hire your own.'")
panel("Plumbing in the language, the runtime in a crate",
      "Many languages bake one async design in: fine while you write what they imagined, awkward for industrial "
      "control on a tiny microcontroller. Rust (like C++) put only the plumbing in the language, built so the core "
      "never needs to allocate, and leaves the runtime (an executor that runs tasks, a reactor that says 'this socket "
      "is ready') to crates. Tokio: do everything, high performance, an async copy of much of std. async-std: the "
      "same idea, aiming at a future standard. futures: utilities plus a tiny executor. smol: small. pasts: no std, "
      "embedded and WebAssembly. 5 of TechEmpower's 10 fastest web servers are Rust.")
panel("block_on: handing over the desk",
      "Every program starts synchronous, and calling an async function alone does nothing: " + k("async") + " makes "
      "it return a " + k("Future") + ", a job card nobody has picked up. " + k("block_on") + " is the inversion of "
      "control: 'here is the first card; you run the desk; give it back when it is done'.",
      src("ws/futures_block_on/src/main.rs"), outbox("futures_block_on"))
panel("Tokio's settings",
      "Tokio also starts with " + k("block_on") + ". His Builder lists every knob, with the comment 'you don't have "
      "to specify any of these': worker threads, thread names, stack size, how often to poll I/O and the global "
      "queue, the blocking pool size. Most programs just write " + k("#[tokio::main]") + " on an async " + k("main")
      + "; " + k('flavor = "current_thread"') + " for one thread; the default is one worker per core.",
      src("ws/tokio_block_on/src/main.rs", 14, 34))
today("Where does each part run? The same Builder with a question added (" + k("block_on_names") + "):",
      src("ws/today/block_on_names/src/main.rs", 9, 13, "WRITTEN (block_on_names, lines 9-13)"),
      outbox("block_on_names"),
      after="The card given to " + k("block_on") + " is run by the thread that called it, " + k("main") + ", not by "
      f"a pool thread; only the spawned task went to {POOL_THREAD}. With nothing set, Tokio made {CORES} workers, "
      "one per core.")
plc("The runtime is the PLC's task scheduler, and " + k("block_on") + " is the moment the startup code hands the CPU "
    "to the cyclic task. On a PLC you buy the scheduler with the hardware; in Rust you pick it from a crate.")

# ============================================================================== CH 3
chap(3, "Job cards", "webinar 7.3.1, video 24:30-33:00 · slides 17-22",
     "'You don't stand at the counter waiting for a gasket,' said the Old Mechanic. 'You put the card in the tray "
     "and pick up the next one.'")
panel("await, join",
      k(".await") + " means: park my card, run that one; it usually starts at once, and the switch is almost "
      "instant because the runtime, not the OS, decides. " + k("tokio::join!") + " launches several and resumes when "
      "all are done, results in a tuple: send every database query for a page at once. " + k("join_all") + " (from "
      "futures) does it for a Vec of any length; Tokio's " + k("JoinSet") + " the same, better at showing what went "
      "wrong. He says the helper 'just returns two times the value'. The course code says otherwise:",
      src("ws/tokio_join/src/main.rs", 3, 12))
today("The first lines of the run: " + k("(8, 12)") + " and " + k("[8, 12]") + ": four times, not two. Then the "
      "runtime choice. Multi-thread (the default), the JoinSet results come in any order, mixed with the ticker; "
      "current_thread, they come in order and the ticker waits:",
      outbox("tokio_join", first=1, last=14),
      box_of(CUR.splitlines()[:16], 'THE MACHINE SAYS (real run, flavor = "current_thread", first 16 lines)'))
panel("spawn and yield",
      k("tokio::spawn") + " sends a card off on its own: the task joins the queue and need never come back. "
      "Background jobs, a channel listener, several servers side by side (binary TCP, web, hardware); on the "
      "multi-thread runtime likely on different cores, not guaranteed. A task that loops without awaiting holds the "
      "desk: " + k("tokio::task::yield_now().await") + " puts it at the back of the queue ('if you are the queue, "
      "you just keep going'). A band-aid: real heavy work belongs in chapter 4.")
today("Two spawned printers, " + k("tick") + " and " + k("tock") + ", 10 lines each. Without yield, three runs:",
      box_of(SPAWN), after="Once interleaved (two worker threads), twice one after the other. With "
      + k("yield_now") + " after each line they alternate almost perfectly; which starts first changes run to run.")
panel("select: three phones",
      k("select!") + " starts every future listed, takes the first to finish and cancels the rest ('unlike threads, "
      "very easy to cancel'). Timeouts, several channels, asking several servers and using the fastest: 'what DNS "
      "and NTP do'.", src("ws/tokio_select/src/main.rs", 3, 18))
today(f"Ten rounds of three random 0-4 s sleeps took {SELECT_S} s. And " + k("cargo add rand") + " today gives rand "
      "0.10, where this code no longer builds (the repo pins 0.8, so it still works here):",
      compiler("road_rand010", 1, 6))
plc("join is three function blocks started together and their done bits ANDed. select is the first done bit wins "
    "and the others are reset. spawn is an event task you start and never wait for.")

# ============================================================================== CH 4
chap(4, "The long phone call", "webinar 7.3.1, video 33:00-37:00 · slides 23-24",
     "'A dispatcher on a twenty-minute call,' said the Old Mechanic, 'and forty cards sitting in the tray. That's "
     "blocking.'")
panel("The surprise",
      "Blocking is anything that ties up your task: heavy CPU, a device with no async interface. His example: five "
      "tasks that each " + k("std::thread::sleep") + " for 0 to 2 s, joined. 'Even though we are in a multithreaded "
      "runtime, your whole program runs in serial.' His explanation: the task runs on the thread that drives Tokio, "
      "and pausing it pauses the runtime. The cure: Tokio's own " + k("tokio::time::sleep(..).await") + ".",
      src("ws/tokio_blocking/src/main.rs", 3, 17))
today(f"Course version: {B_SLOW} s, start-done-start-done. With the commented-out " + k("tokio::time::sleep")
      + f": {B_FAST} s. One more try: keep " + k("std::thread::sleep") + " but give each task its own "
      + k("tokio::spawn") + ":", outbox("blocking_spawned"),
      after=f"All five start at 0 ms; {B_SPAWNED} s in all. The serial run came from " + k("join_all") + ", which "
      "polls all five inside one task: a blocking call stops its own worker thread and every task on it. On the "
      "multi-thread runtime the other workers carry on; on a current_thread runtime it is the whole desk.")
panel("spawn_blocking: send it to the workshop",
      k("spawn_blocking") + " has the shape of spawning a thread and runs on one; you await it and your task sleeps "
      "until the answer comes. The pool size is set at start (Tokio uses some of it for its own file work, so not "
      "too small). The job must be big enough to deserve a thread. His prime counter is 'the slowest way I could "
      "come up with':", src("ws/tokio_spawn_blocking/src/main.rs", 3, 11), outbox("tokio_spawn_blocking"))
today(f"Counted in 1.4 s, so 'Still alive!' only {SB_ALIVE} times. Without " + k("spawn_blocking") + ", the count "
      "straight in the async function, on a current_thread runtime:", outbox("primes_inline"),
      after="The ticker never printed once: it was spawned, but the only thread was busy counting until the end.")
plc("The PLC equivalent is a WHILE loop in the cyclic task: the scan stops, the watchdog fires. The PLC answer is the "
    "same as Tokio's: move the long job to a background task and read its done bit.")

# ============================================================================== CH 5
chap(5, "The tube between desks", "webinar 7.3.1, video 37:00-44:30 · slides 25-28",
     "Along the ceiling ran the pneumatic tube. A capsule dropped into the tray at the desk with a thump. 'Nobody "
     "walks across the shop,' said the Old Mechanic. 'They send it down the tube.'")
panel("mpsc, bounded",
      k("tokio::sync::mpsc") + " mirrors the standard library's channel: many senders, one receiver, send an enum "
      "with as much data as you like. (" + k("broadcast") + " has many receivers: 'not amazing results of late'.) "
      "The difference: you must give a maximum length. 'Nothing in Tokio by default is unbounded'; bound your thread "
      "channels too. " + k("rx.recv().await") + " sleeps until a message comes: practically no CPU, less than an idle "
      "thread. Like Go's channels, except you never close them: drop does it. Two channels, one " + k("select!")
      + ": an event funnel.", src("ws/tokio_multi_channels/src/main.rs", 12, 33), outbox("tokio_multi_channels"))
panel("From a thread into the runtime",
      "A system thread can't " + k(".await") + ". Give it " + k("Handle::current()") + " and a cloned sender; it "
      "calls " + k("handle.spawn") + " to put a small task into the running runtime, no new " + k("block_on") + ". "
      "The pattern: threads crunch numbers, a runtime (maybe one core) keeps the network fast, results come back down "
      "the tube. 'Not peanut butter or chocolate: you can have both.'",
      src("ws/thread_to_tokio/src/main.rs", 3, 23), outbox("thread_to_tokio"))
plc("The tube is a mailbox between tasks with a fixed size, the way a PLC FIFO has a fixed number of entries. A full "
    "mailbox makes the sender wait instead of losing an order.")

# ============================================================================== CH 6
chap(6, "The conveyor", "webinar 7.3.1, video 44:30-48:30 · slides 29-32",
     "'A box of a thousand bolts tipped on the desk,' said the Old Mechanic, 'or a conveyor that brings one when you "
     "reach for it?'")
panel("Streams: iterators that wait",
      "An iterator runs to the end without yielding; someone else's long iterator blocks your desk. A stream is an "
      "iterator whose " + k("next()") + " is awaited: you give way at every item, and a pipeline runs at the speed of "
      "its slowest stage, idle while paused. You write " + k("poll_next") + " instead of " + k("next") + ".",
      src("ws/tokio_streams/src/main.rs", 7, 24))
today(f"With a yielding ticker beside it: {STR[1]} dots from the stream, {STR[2]} T from the ticker, mixed.",
      outbox("tokio_streams", first=1, last=1))
panel("A stream as a generator",
      "A stream needn't read anything: each " + k("poll_next") + " can make the next value. His roguelike pre-made "
      "random numbers in a stream and a thread topped the list up: CPU use went way down. 'The generator syntax has "
      "been in nightly for quite a while.' His " + k("Doubler") + " is such a stream: it starts at 1, doubles on "
      "every " + k("poll_next") + " and returns " + k("None") + " past " + k("u32::MAX / 2") + ".")
today(f"The doubler prints {len(GEN)} numbers, 2 to 1,073,741,824. And Rust's own generators, on stable {RUSTC}:",
      compiler("corner_c4_gen", 1, 7), after="Still nightly-only, two and a half years later.")
panel("A file as a stream",
      "Tokio's helpers turn any reader into a stream: " + k("File::open") + ", " + k("BufReader") + ", "
      + k(".lines()") + ". Three readers of War and Peace on one thread: 'chunks of War and Peace coming by on each "
      "of the tasks; they never block each other'.", src("ws/tokio_stream_file/src/main.rs", 1, 24))
today(f"{SF_LINES[0]} lines in {SF_LINES[1]} s ({SF_EACH} per reader), the readers took turns {SF_SWITCH} times. "
      f"First blocks: {SF_BLOCKS}.",
      after="Not a line each: a reader gives way only when it must wait for the next chunk of the file (about 8 KB). "
      "Which reader started first changed between runs.")
plc("A conveyor is a FIFO read one entry per scan: the line never waits for the whole batch, and the slowest station "
    "sets the pace.")

# ============================================================================== CH 7
chap(7, "The logbook and the stopwatch", "webinar 7.3.1, video 48:30-58:00 · slides 33-38",
     "Every card got a line in the logbook, some a stopwatch. 'The book tells you where a job waited.'")
panel("tracing",
      k("tracing") + " is now the standard way to log: libraries emit, the program installs one subscriber (console, "
      "files, databases). The defaults are good ('pick sane defaults: the Rust way'). The " + k("json") + " feature "
      "turns every line into one JSON object for a log reader.", outbox("tracing_log"))
panel("Spans: a stopwatch on a function",
      k("#[tracing::instrument]") + " on a function, span events switched on: a line when it is entered, and at "
      "close its busy and idle time (" + k(".with_span_events(FmtSpan::ENTER | FmtSpan::CLOSE)") + " on the "
      "subscriber). 'A miniature benchmark built right in', async-aware. (Prove improvements with "
      "Criterion.)",
      src("ws/tracing_spans/src/main.rs", 3, 7), outbox("tracing_spans"))
today(f"Three 'enter' lines for one call: a span is entered every time the task is polled (start, the timer, the "
      f"finish). At close: busy {SPAN[0]}, idle {SPAN[1]}: the second of sleep is idle, not work.")
panel("tokio-console and OpenTelemetry",
      "tokio-console: an htop for tasks with a latency histogram; not quite baked (not run: console-subscriber is "
      "not on this PC). tracing-opentelemetry: the whole cluster's spans in one dashboard (Book 25: Jaeger).")
plc("The logbook is the PLC event log; the span is the cycle-time monitor on one function block, which shows the "
    "time the block worked and the time it waited.")

# ============================================================================== CH 8
chap(8, "Bolted to the bench", "webinar 7.3.1, video 58:00-65:00 · slides 39-44",
     "'A job that another job holds on to,' said the Old Mechanic, tightening the vice, 'must not wander off down "
     "the shop while it's held.'")
panel("Why pin",
      "'The topic people like least.' Rust forbids using memory after it moved or was freed; async can feel loose: a "
      "stream reading another stream must be sure the first is still where it was. Pinning says: this stays at this "
      "address until unpinned, mostly through " + k("Box::pin") + ". You meet it in three places: a stream on a "
      "stream, " + k("select!") + " on futures kept in variables, and recursion.")
panel("Pinning and select (slide 41, from the Tokio examples)", "",
      src("ws/today/pin_select/src/main.rs", 2, 19, "TYPED FROM THE SLIDE (a print added in each arm)"),
      outbox("pin_select"))
today("The same code with the " + k("pin!") + " block taken away:", compiler("corner_select_nopin", 1, 18),
      after="'The error messages are much better now: a lot of the time it tells you that you need to pin.' Today's "
      "does, in its note.")
panel("Recursion (slide 42)",
      "An async function that awaits itself 'won't compile'; in 2023 the error pointed you to the "
      + k("async_recursion") + " crate, and its macro fixed it.",
      src("corners/c2_fib.rs", 2, 7, "TYPED FROM THE SLIDE (c2_fib.rs)"))
today("Today's compiler:", compiler("corner_c2_fib"),
      after="No crate named: since Rust 1.77 boxing the inner calls is enough, " + k("Box::pin(fib(n-1)).await + "
      "Box::pin(fib(n-2)).await") + f": fib(20) = {FIB[0]} in {FIB[1]} ms.")
panel("A stream adapter",
      "A stream that reads a stream and changes each item in flight, still self-paced. His " + k("ToUpper") + " wraps "
      "a stream of file lines; " + k("pin_project_lite") + " and " + k("#[pin]") + " replace 'gnarly code you'll never "
      "remember' with 'simpler code you'll still look up every time'.", src("ws/stream_adapt/src/main.rs", 6, 30),
      outbox("stream_adapt", first=1, last=4))
panel("Async traits (slide 44)",
      "'Traits can't yet contain async functions': " + k("trait MyTrait { async fn f() {} }") + " won't compile; "
      "the " + k("async_trait") + " crate on trait and impl does the work; the working group 'should have it in "
      "stable relatively soon'.")
today("It came: async fn in traits is stable since Rust 1.75 (December 2023). The slide's trait builds as it stands:",
      compiler("corner_c1_mytrait", 1, 2),
      src("ws/today/async_trait_now/src/main.rs", 2, 4, "WRITTEN (the slide's Advertisement, no crate)"),
      outbox("async_trait_now"),
      after="What is still missing: a box of mixed advertisements.")
b.raw(compiler("corner_c3_dyn_ads", 1, 14))
b.raw('<p class="small">For ' + k("dyn") + " the " + k("async_trait") + " crate (or a hand-written boxed future) is "
      "still the way.</p>")
plc("A function block instance has a fixed address: other blocks hold a reference to it, so the runtime never moves "
    "it. A pinned future is the same promise, made for one value.")

# ============================================================================== CH 9
chap(9, "Questions from the chat", "webinar 7.3.1, video 65:00-74:00",
     "The dispatcher pushed back the chair. 'Questions?'")
panel("Tokio or async-std?",
      "Friendly competition, each pushing the other. async-std hoped to become the standard library's async; both are "
      "fast. Tokio went further for enterprise work (obsessive bug hunting, hyper, tower), Axum and Actix sit on it, "
      "and its documentation makes it the easier start.")
panel("Android, and closing a channel",
      "He has not targeted Android; Rust works well there, like C++ as a library inside the APK. Go closes a channel "
      "so receivers know it is over; in Rust, when every sender is dropped, " + k("recv()") + " returns "
      + k("None") + " and the " + k("while let Some(..)") + " loop ends. Sometimes a 'going away' message is cleaner.")
panel("The class",
      "This hour was 'a teaser for module three' of Ultimate Rust Foundations: from Hello World to a multi-threaded "
      "async server in five days (Books 3-14 of this shelf).")

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the webinar</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">'One dispatcher keeps forty jobs moving,' said the Old Mechanic, 'because she never waits "
      "for any of them.' The controller's network side is that desk: the HMI, the drives and the E-stop all talk at "
      "once, and the servo thread does the heavy, steady work behind the tube.</p></div>")
b.table(["rcnc stage S6 (the machine on the network)", "From this hour"], [
    ["virtual drives as their own async process; the controller talks to them over TCP", "1, 2"],
    [k("#[tokio::main]") + " for the network side; the servo thread stays a plain thread", "2, 5"],
    [k("select!") + " on command, tick and E-stop: the first one wins, the others wait their turn", "3, 5"],
    ["nothing in the network task that blocks: file and CPU work through " + k("spawn_blocking"), "4"],
    ["the servo thread reports to the runtime through a bounded channel and " + k("Handle::spawn"), "5"],
    ["layer files read as streams, one line at a time", "6"],
    ["a " + k("tracing") + " span per layer: busy and idle time of each layer in the log", "7"],
    ["a " + k("trait Drive") + " with async fns: simulator and real drive behind one interface", "8"],
])
b.wisdom("Never wait at the desk: tray the card, send the long call to the workshop, and let the tube carry the news.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the hour</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["preemptive / cooperative", "the OS interrupts you / you give way at an await", "1"],
    ["task", "a job card the runtime runs until it awaits", "1"],
    ["work stealing", "an idle core takes jobs from a busy core's queue", "1"],
    ["runtime: executor, reactor", "runs the tasks / reports which I/O is ready", "2"],
    [k("Future"), "what an async fn returns: work not done yet", "2"],
    [k("block_on"), "hand the first future to a runtime and wait", "2"],
    [k("#[tokio::main]") + ", " + k("current_thread"), "an async main; one thread instead of one per core", "2, 3"],
    [k(".await"), "park this task until that future is done", "3"],
    [k("join!") + ", " + k("join_all") + ", " + k("JoinSet"), "run several, wait for all", "3"],
    [k("tokio::spawn"), "a detached task", "3"],
    [k("yield_now"), "go to the back of the queue", "3"],
    [k("select!"), "first to finish wins, the rest are cancelled", "3, 5, 8"],
    ["blocking", "work that holds the thread: sleep, heavy loops", "4"],
    [k("spawn_blocking"), "run it on Tokio's blocking thread pool", "4"],
    [k("mpsc") + ", bounded, " + k("broadcast"), "Tokio's channels; every queue has a limit", "5"],
    [k("Handle::current") + ", " + k("handle.spawn"), "reach a runtime from a plain thread", "5"],
    ["stream, " + k("poll_next"), "an iterator whose next() is awaited", "6"],
    ["generator, " + k("gen"), "a block that yields values; still nightly", "6"],
    [k("tracing") + ", subscriber", "emit events; one subscriber prints or stores them", "7"],
    ["span, " + k("#[instrument]"), "a timed section: busy and idle", "7"],
    ["tokio-console, OpenTelemetry", "a live task view; cluster-wide traces", "7"],
    ["pinning, " + k("pin!") + ", " + k("Box::pin"), "this value will not move", "8"],
    [k("Unpin"), "safe to move even after polling; async fn bodies are not", "8"],
    [k("pin_project_lite"), "pin a field of your own stream", "8"],
    ["async fn in traits, dyn compatible", "stable since 1.75; not usable as " + k("dyn"), "8"],
])

b.render(HERE / "dispatcher_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
