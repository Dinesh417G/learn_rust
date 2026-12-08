"""The Service Yard: Book 7. Foundations Module 3, lessons 3.0-3.5 (async overview, async/await with the futures
crate, getting started with Tokio, join / spawn / yield, blocking tasks, unit testing Tokio).

Source: the captured videos 2.3.1-2.3.6 (every detail in notes.md). Every output box is a real run:
python notes/book/f3a/code/ws_run.py. Build: python notes/book/f3a/book.py
"""
import html
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, bus, car, cross, lines, svg, text, tick, truck  # noqa: E402

b = Book("The Service Yard - Foundations 3.0-3.5", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "7_foundations_3_service_yard.pdf"


def k(s):
    return f"<code>{E(s)}</code>"


def filebox(label, rel, keep=None):
    rows = (HERE / "code" / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if keep:
        rows = rows[keep[0] - 1:keep[1]]
    return f'<div class="lbl">{E(label)}</div><div class="code">{E(chr(10).join(rows))}</div>'


def outbox(name, label="THE MACHINE SAYS (real run)"):
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(b.out_text(name))}</div>'


def panel(title, txt="", *blocks, after=""):
    s = f'<div class="scene"><h3>{E(title)}</h3>'
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Service Yard · Chapter {n}", title, video, story)


def mech(x, y, lab="", busy=False, size=11):  # the same mechanic figure as the Day Shift and the Night Shift
    s = (f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x-11}" y="{y+11}" width="22" height="26" rx="5" fill="{"#000" if busy else "#fff"}" stroke="#000" stroke-width="2"/>')
    return s + (text(x, y + 52, lab, size) if lab else "")


def card(x, y, rows, w=110, h=56, done=False):  # a job card: a folded corner, rows of text
    s = (f'<path d="M{x},{y} L{x+w-14},{y} L{x+w},{y+14} L{x+w},{y+h} L{x},{y+h} Z" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<path d="M{x+w-14},{y} L{x+w-14},{y+14} L{x+w},{y+14}" fill="none" stroke="#000" stroke-width="1.5"/>')
    s += lines(x + w / 2 - 4, y + h / 2 - (len(rows) - 1) * 8 + 5, rows, 12, gap=16)
    if done:
        s += tick(x + w - 16, y + h - 14, 9)
    return s


def bar(x, y, w, label="", fill="#fff", h=18):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#000" stroke-width="1.6"/>'
            + (text(x + w / 2, y + h - 5, label, 11, fill="#fff" if fill == "#000" else "#000") if label else ""))


def timeline(title, rows, total=7.0, w=700):
    """rows: (label, [(start_s, end_s, kind)]), kind 'work' (black) or 'wait' (hatched) or 'idle' (white)."""
    left, right, top = 110, 20, 34
    scale = (w - left - right) / total
    items = [text(w / 2, 18, title, 13, weight="bold")]
    for i in range(int(total) + 1):
        x = left + i * scale
        items.append(f'<line x1="{x}" y1="{top - 6}" x2="{x}" y2="{top + 26 * len(rows)}" stroke="#000" stroke-width="0.6" stroke-dasharray="2,3"/>')
        items.append(text(x, top + 26 * len(rows) + 14, f"{i} s", 11))
    for r, (lab, spans) in enumerate(rows):
        y = top + r * 26
        items.append(text(left - 8, y + 14, lab, 12, anchor="end"))
        for s0, s1, kind in spans:
            fill = {"work": "#000", "wait": "url(#hatch)", "idle": "#fff"}[kind]
            items.append(bar(left + s0 * scale, y, max(2, (s1 - s0) * scale), fill=fill))
    return svg(w, top + 26 * len(rows) + 22, *items)


b.raw("<style>.scene { break-inside: avoid; } h2 { break-after: avoid; font-family: Arial, sans-serif; "
      "font-size: 15pt; margin: 4mm 0 2mm 0; }</style>")

# ============================================================================== COVER
b.cover("The Service Yard",
        "One mechanic, many vehicles: how Rustpur's yard keeps busy while the parts are on their way "
        "(Ultimate Rust Foundations, Module 3, lessons 3.0 to 3.5)",
        svg(700, 270,
            box(240, 6, 220, 62, ["FOREMAN", "the runtime (Tokio)"], size=14, bold_first=True, sw=3),
            mech(350, 95, "one mechanic", busy=True),
            car(40, 85, 0.75, ""), bus(540, 85, 0.7, ""),
            arrow(330, 118, 160, 118), arrow(370, 118, 532, 118),
            box(20, 180, 250, 44, ["waiting rack: parts ordered"], size=13, dash=True),
            box(430, 180, 250, 44, ["the bell: parts arrived"], size=13, dash=True),
            arrow(95, 140, 95, 176, dash=True), arrow(600, 176, 600, 140, dash=True),
            text(350, 258, "a job that waits goes on the rack; the bell calls it back", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the yard opens</div><h1>How to read this story</h1>'
      '<p class="story">Two shifts in the workshop had taught Arun to hire mechanics and share the tools. This '
      "morning the Old Mechanic took him across the road to the service yard. Forty vehicles stood in rows and only "
      "one mechanic moved between them. 'He is not lazy,' said the Old Mechanic. 'Most of these vehicles are waiting "
      "for parts. Watch what he does while they wait.' This story is the first six lessons of the async module. "
      "Books 8 and 9 carry on through the rest of it.</p></div>")
b.table(["In the story", "In Rust", "On the PLC panel"], [
    ["the service yard", "an async program", "a PLC program"],
    ["the job card", "a future: work written down, not done yet", "a sequence step not yet started"],
    ["writing a card", "calling an " + k("async fn"), "preparing a command block"],
    ["'run this card, call me when it is done'", k(".await"), "wait for the 'done' bit, next scan"],
    ["the waiting rack", "futures that are waiting", "steps waiting on a transition"],
    ["the foreman who hands out the cards", "the executor", "the task scheduler"],
    ["the bell that rings when parts arrive", "the reactor (events: network, disk, timers)", "an input interrupt or event"],
    ["handing the yard keys to the foreman", k("block_on"), "putting the PLC in RUN"],
    ["two cards at once, wait for both", k("join!") + ", " + k("join_all"), "two sub-sequences, AND their done bits"],
    ["sending a card off to another bay", k("tokio::spawn"), "starting a second task"],
    ["'your turn, I will wait'", k("yield_now().await"), "ending the scan early"],
    ["the mechanic who fell asleep at a car", k("std::thread::sleep") + " in async code", "a WHILE loop waiting inside the scan"],
    ["the back shed with its own crew", k("spawn_blocking") + ": a pool of real threads", "a slow background task"],
    ["the yard inspector", k("#[tokio::test]"), "a simulation test"],
])

# ============================================================================== CH 1  3.0
chap(1, "Two ways to run a yard", "video 2.3.1 · 3.0 Introduction / Async Overview (7:29)",
     "'In the workshop,' said the Old Mechanic, 'every vehicle had its own mechanic. Fast, if every vehicle needs "
     "real work. Here most vehicles are waiting. A mechanic per vehicle would spend the day standing next to a "
     "car with no parts.'")
b.raw(svg(700, 200,
          text(170, 18, "THE WORKSHOP: threads", 14, weight="bold"),
          mech(50, 40, "", busy=True), mech(120, 40, "", busy=True), mech(190, 40, "", busy=True), mech(260, 40, "", busy=True),
          text(155, 110, "one mechanic per vehicle", 12), text(155, 126, "all at the same time (parallel)", 12),
          text(155, 142, "the OS takes turns away from them", 12), text(155, 158, "(preemptive)", 12),
          '<line x1="350" y1="10" x2="350" y2="190" stroke="#000" stroke-width="2"/>',
          text(530, 18, "THE YARD: async", 14, weight="bold"),
          mech(420, 40, "", busy=True),
          card(470, 30, ["job 1"], 60, 30), card(540, 30, ["job 2"], 60, 30), card(610, 30, ["job 3"], 60, 30),
          box(470, 72, 200, 30, ["rack: waiting for parts"], size=12, dash=True),
          text(530, 126, "one mechanic, a pile of jobs", 12), text(530, 142, "a job runs until it waits", 12),
          text(530, 158, "(cooperative)", 12)))
b.p("The video's own picture: a big pile of work on your desk. Each time a job needs an answer from someone else, a "
    "colleague or a vendor, it goes on the 'waiting for reply' stack and you take the next job. When the reply comes, "
    "you go back to it. A server works the same: receive network data, ask the database, wait, reply. A huge soup of "
    "tasks, most of them waiting at any moment. Async uses that waiting time: the CPU stays busy, and you do not need "
    "a system thread per task.")
b.table(["Async is for", "Threads are for"], [
    ["I/O-bound work: waiting for the disk, the network, a database, anything in or out with long delays",
     "CPU-bound work: churning through a hard calculation, truly in parallel on several cores"],
    ["thousands of connections: a thread each would make the OS check them one by one, 'not ready yet, not ready yet'",
     "a few heavy jobs that keep a core busy"],
    ["looking very busy and getting through a lot of work", "running genuinely in parallel"],
])
b.mentor("Combining the two is an art. Threads do the hard computing, async keeps the throughput up. How you balance "
         "them depends on your program. Together they unlock the fearless concurrency.")
panel("The foreman is not built in", "",
      svg(700, 190,
          box(10, 10, 200, 80, ["OTHER LANGUAGES", "Node.js, Go, C#, Python"], size=13, bold_first=True),
          text(110, 112, "one foreman comes with the", 12), text(110, 128, "language: 'batteries included'", 12),
          box(250, 10, 440, 170, [], sw=3), text(470, 32, "RUST (and C++): you pick a runtime", 14, weight="bold"),
          box(270, 50, 190, 70, ["EXECUTOR", "hands out the cards", "and runs them"], size=12, bold_first=True),
          box(480, 50, 190, 70, ["REACTOR", "the bell: 'the data", "has arrived'"], size=12, bold_first=True),
          arrow(480, 100, 462, 100),
          text(470, 148, "the language never has to allocate memory to build an async request,", 12),
          text(470, 166, "so a runtime fits a tiny chip or a data-centre server", 12)),
      after="")
b.table(["Runtime", "What the video says"], [
    ["futures", "only half a runtime: an executor, no reactor for I/O. A proof of concept with many useful tools"],
    ["a tiny executor", "a whole executor in about 100 lines; embedded, without the standard library, in WebAssembly"],
    ["async-std", "an async copy of the standard library, aiming for maximum compatibility"],
    ["Tokio", "the biggest; performance first, a very active team, works with Axum (web), Tungstenite (WebSockets) "
              "and tracing. A great choice for enterprise. The course uses it."],
])
b.mentor("A PLC scan never waits. A sequence step that needs a valve to open does not stop the scan: it checks the "
         "'open' bit every cycle and moves on when it comes. That is exactly the yard: the mechanic never stands "
         "next to a car waiting for parts.", PLC)

# ============================================================================== CH 2  3.1
chap(2, "The job card", "video 2.3.2 · 3.1 Hello Async/Await (15:27)",
     "Arun wrote 'say hello' on a card and put it on the counter. Nothing happened. 'A card is not a job done,' said "
     "the Old Mechanic. 'It is a job written down. Somebody has to run it.'")
b.raw(svg(700, 140,
          box(10, 20, 190, 90, ["async fn say_hello()", "called"], size=13, mono=True),
          arrow(202, 65, 270, 65),
          card(275, 30, ["say_hello", "(a future)"], 130, 70),
          arrow(410, 50, 490, 30, "nobody runs it", lx=450, ly=24), cross(520, 30, 12), text(545, 35, "nothing printed", 12, anchor="start"),
          arrow(410, 85, 490, 100, ".await / block_on", lx=455, ly=118), tick(520, 100), text(545, 105, "Hello", 12, anchor="start", mono=True)))
b.p("Put " + k("async") + " in front of a function and calling it no longer runs it. " + k("async") + " is wrapper syntax: "
    "the function now returns a <b>future</b>, a unit of work that has not been executed yet. When it is run, it "
    "gives you the result. Until then it can be cancelled, scheduled or executed. " + k("let future = say_hello();") +
    " has the type 'something that implements the Future trait, with Output = ()': the unit type, because the "
    "function returns nothing.")
panel("A card nobody runs", "", filebox("WRITTEN (corners/src/bin/no_run.rs)", "ws/corners/src/bin/no_run.rs"),
      outbox("no_run_build", "THE COMPILER SAYS (real build)"), outbox("no_run"),
      after="A warning, not an error: the program runs and the card is thrown away. The note says it plainly: futures "
            "do nothing unless you " + k(".await") + " or poll them.")
panel("'Run it and wait' in a normal function", "",
      filebox("WRITTEN (corners/src/bin/await_in_main.rs)", "ws/corners/src/bin/await_in_main.rs", (6, 8)),
      outbox("await_in_main", "THE GATEKEEPER SAYS (real build)"),
      after="Await needs a runtime: an executor to schedule the cards, a reactor for the events. The video adds the "
            "futures crate (" + k("cargo add futures") + "), only the executor half, enough to see how it works.")
b.raw(svg(700, 120,
          mech(60, 20, "main thread", busy=True),
          arrow(100, 45, 260, 45, "block_on(say_hello())", lx=180, ly=35),
          box(270, 10, 230, 90, ["THE YARD IS OPEN", "control handed to the runtime", "until say_hello is done"], size=12, bold_first=True, sw=3),
          arrow(502, 55, 560, 55), text(630, 60, "main carries on", 12)))
b.p(k("block_on") + " is how almost every runtime starts: create the runtime, then block on your async entry point, "
    "an 'async main'. It inverts control: the thread is handed to the runtime, and for as long as the async program "
    "runs, it runs inside that context. Inside async land it is easy: " + k("second_function().await") + " pauses the "
    "current function, the awaited card is queued as a task, the executor runs it (or others), and when it is done the "
    "first task wakes up and carries on. Every await gives other tasks a chance. futures runs on one thread by default, "
    "yet switching fast between tasks fakes multitasking: a web server queues each request as a task and gets very high "
    "throughput for a little more complexity.")
panel("The whole hello yard", "", filebox("WRITTEN (hello_async/src/main.rs)", "ws/hello_async/src/main.rs"),
      outbox("hello_async"),
      after=k("join!") + " starts both cards and waits until both are done; no promised order, but on one thread they "
            "usually run in the order given. " + k("double(4).await") + " brings back a value: the future is "
            "specialised to the return type, u32. " + k("join_all") + " runs a Vec of cards and gives a Vec of answers. "
            "Normally that list is built by code from incoming data. A good pattern: work out everything to do, join on "
            "all of it, and your function only wakes when all are ready.")
panel("Cards, not functions", "In the video he forgot the brackets inside join, and the error was 'a little opaque':",
      filebox("WRITTEN (corners/src/bin/join_no_call.rs, the end)", "ws/corners/src/bin/join_no_call.rs", (10, 14)),
      outbox("join_no_call", "THE GATEKEEPER SAYS (real build, the first of 6 errors)"),
      after="A function is not a card. Calling it, " + k("second_function()") + ", writes the card. Further down, one of "
            "today's six errors does say 'use parentheses to call this function'.")
b.mentor("Async code may call normal functions as much as it likes (do_something_sync). Normal code "
         "cannot go into async code without a runtime. People say Rust has two halves that meet only in a few "
         "well-defined places.")
b.road("Your road", ["Write " + k("async fn triple(n: u32) -> u32") + " and run " + k("join_all") + " over triple(1) to "
       "triple(5). Before you run it, write down the Vec you expect."])

# ============================================================================== CH 3  3.2
chap(3, "Hiring the foreman", "video 2.3.3 · 3.2 Getting Started with Tokio (9:06)",
     "The little foreman from the futures crate could run cards, but he had no bell. 'For a real yard,' said the "
     "Old Mechanic, 'we hire Tokio. He has the bell, the clocks, the radios, and a crew of helpers if you want them.'")
b.p("Tokio: high performance, one thread or many, and async copies of much of the standard library laid out almost the "
    "same way. Many top web servers stand on it. In " + k("Cargo.toml") + ": " + k('tokio = { version = "1", features = ["full"] }')
    + " (" + k("cargo add tokio -F full") + "). 'full' switches everything on; later, on a small system, list only the "
    "features you use. Learning with everything on means nothing fails for a reason you cannot see.")
panel("The long way: build the foreman by hand", "",
      filebox("WRITTEN (hello_tokio/src/bin/builder.rs)", "ws/hello_tokio/src/bin/builder.rs"), outbox("builder"),
      after="The builder pattern again. " + k("new_current_thread") + " or " + k("new_multi_thread") + "; "
            + k("enable_all()") + " while learning; " + k("build()") + " returns a Result (unwrap: crash if Tokio cannot start).")
panel("The knobs", "", filebox("WRITTEN (hello_tokio/src/bin/multi.rs, main)", "ws/hello_tokio/src/bin/multi.rs", (12, 21)),
      outbox("multi"),
      after=k("worker_threads") + " (default: one per core), " + k("thread_name") + " (names show up in debug traces), "
            + k("thread_stack_size") + ". Tasks themselves start with a tiny stack, a few hundred bytes, so they are cheap "
            "to make. There is also how often Tokio polls for events, and many more in the docs. Start with the defaults.")
b.raw(svg(700, 130,
          box(10, 10, 300, 110, ["#[tokio::main]", "async fn main() {", "    hello().await;", "}"], size=13, mono=True, anchor="start"),
          arrow(312, 65, 380, 65, "expands to", size=11, lx=346, ly=55),
          box(385, 10, 305, 110, ["Builder::new_multi_thread()", "    .enable_all()", "    .build().unwrap()", "    .block_on(...)"],
              size=13, mono=True, anchor="start", dash=True)))
panel("The easy way people use", "", filebox("WRITTEN (hello_tokio/src/main.rs)", "ws/hello_tokio/src/main.rs"),
      outbox("hello_tokio"),
      after="A three-line main plus the macro, no runtime import. The defaults are the highest-performance ones: many "
            "threads, all features, the whole computer.")
panel("One thread only", "", filebox("WRITTEN (hello_tokio/src/bin/flavor.rs, the macro)", "ws/hello_tokio/src/bin/flavor.rs", (10, 13)),
      outbox("flavor"),
      after="The macro takes the builder's settings: flavor, worker_threads, stack size. Look at where the body runs: "
            "on the thread called main, in every run. block_on runs the entry card right there. Only a spawned job goes "
            "to a worker, and with one thread there is no worker, so it runs on main too.")
b.mentor("I showed you the hard way first, then the easy way. A big program with one small async part may build a small "
         "runtime, block on that part and leave. Test kits do the same. Knowing what the macro writes is worth it.")

# ============================================================================== CH 4  3.3
chap(4, "Join, send off, step aside", "video 2.3.4 · 3.3 Working with Tokio Futures: Awaiting, Yielding and Spawning (14:01)",
     "'Everything the little foreman knew, Tokio knows too,' said the Old Mechanic. 'Run a card and wait, run two and "
     "wait for both. And one thing more: send a card to another bay and do not wait at all.'")
panel("Two cards, two answers", "", filebox("WRITTEN (tokio_futures/src/main.rs, main)", "ws/tokio_futures/src/main.rs", (12, 22)),
      outbox("tokio_futures"),
      after=k("tokio::join!") + " works like the futures join: concurrent, not necessarily parallel; it waits for both, "
            "however deep they go. The answers come back as a tuple, so they may be different types (a Vec needs one "
            "type): one database query and one cache read, joined. " + k("let (one, two) = result;") + " is easier to "
            "read than result.0 and result.1. futures' " + k("join_all") + " still works in Tokio; Tokio also has a JoinSet.")
b.raw(svg(700, 120,
          mech(50, 20, "main", busy=True), card(110, 25, ["ticker"], 80, 40),
          arrow(195, 45, 330, 45, "tokio::spawn", lx=262, ly=35),
          box(335, 10, 170, 80, ["ANOTHER BAY", "a worker runs it", "now, maybe on another core"], size=12, bold_first=True),
          arrow(507, 50, 560, 50), text(625, 40, "keep the handle", 12), text(625, 56, "and await it,", 12),
          text(625, 72, "or let it run", 12)))
b.p(k("tokio::spawn") + " is a bit like spawning a thread, but no new system thread: the job goes into Tokio's task pool, "
    "on a multi-thread runtime very likely onto another core at once. It returns a handle: await it for the result, or "
    "do not, and it runs anyway.")
panel("Sent off and forgotten", "", filebox("WRITTEN (tokio_futures/src/bin/spawn_free.rs, main)", "ws/tokio_futures/src/bin/spawn_free.rs", (12, 16)),
      outbox("spawn_free"),
      after="In the video: Hello, then tick 0 to 9 in one block. A task is cooperative: the ticker never awaits, so it "
            "runs as one block, never split up for you. Here, on 12 cores, the ticker finished every time, once even "
            "before Hello. But nothing waits for it, so nothing promises it a finish:")
panel("The yard closes", "Each tick now takes 100 ms, and main stays only a quarter of a second:",
      filebox("WRITTEN (tokio_futures/src/bin/spawn_slow.rs, main)", "ws/tokio_futures/src/bin/spawn_slow.rs", (15, 21)),
      outbox("spawn_slow"),
      after="When main ends, the runtime shuts down and every job still out in a bay is dropped. Ticks 3 to 9 never "
            "happen. Same rule as the threads in the Day Shift: wait for the slip if you need the job finished.")
panel("Three cards sent off, then joined", "", filebox("WRITTEN (tokio_futures/src/bin/join_noyield.rs, main)", "ws/tokio_futures/src/bin/join_noyield.rs", (12, 20)),
      outbox("join_noyield"), outbox("join_noyield_one", "THE SAME, ONE THREAD (real run)"),
      after=k("let _ =") + " ignores the results and silences the warning. In the video each ticker printed all its "
            "lines together. On one thread that is what happens: ticker 1 all ten, then ticker 2. On today's 12 cores "
            "with many threads, the two tickers ran on two workers at the same time and the lines came in chunks.")
b.raw(svg(700, 100,
          mech(60, 10, "ticker 1", busy=True), arrow(100, 35, 200, 35, "tick, then yield_now", lx=150, ly=25),
          box(215, 10, 190, 50, ["'your turn'"], size=13, dash=True),
          arrow(407, 35, 500, 35), mech(540, 10, "ticker 2", busy=True),
          text(350, 92, "the mechanic steps aside after every tick; switching inside Tokio is almost instant", 12, italic=True)))
panel("Step aside after every tick", "", filebox("WRITTEN (tokio_futures/src/bin/join_yield.rs, ticker)", "ws/tokio_futures/src/bin/join_yield.rs", (6, 11)),
      outbox("join_yield", "MANY THREADS (real run)"), outbox("join_yield_one", "ONE THREAD: flavor = \"current_thread\" (real run)"),
      after=k("yield_now().await") + " says 'I have done enough, let another task go'. On one thread the two tickers "
            "take turns, 1 2 2 1 1 2: it looks multithreaded, but there is only one thread. 'Pretending to be parallel, "
            "really concurrent.' With many threads the order is looser, because two workers really run at once.")
b.mentor("Spawn without await launches a background job: one task can run for weeks watching something. But a task "
         "that keeps the CPU busy blocks its worker: ten CPUs and ten long tasks, and nothing else runs. If the work "
         "splits into steps, yield between them. If it does not, read the next chapter.")
b.mentor("yield_now is like ending a long FOR loop after 100 items and carrying on next scan, so the rest of the "
         "program still gets its scan time.", PLC)

# ============================================================================== CH 5  3.4
chap(5, "The mechanic who fell asleep", "video 2.3.5 · 3.4 Blocking Tasks (10:04)",
     "A car needed its paint to dry for a second and a half. The mechanic sat down next to it and closed his eyes. "
     "The whole yard stopped. 'He did not park the car,' said the Old Mechanic. 'He parked himself.'")
panel("The trap that trips everyone", "", filebox("WRITTEN (blocking/src/bin/thread_sleep.rs)", "ws/blocking/src/bin/thread_sleep.rs"),
      outbox("thread_sleep"),
      after="The [s] column is the runner's clock. You would expect all three to start, then 1, 2, 3 to finish. Instead each "
            "task finishes before the next starts: " + k("std::thread::sleep") + " puts the whole thread to sleep, Tokio "
            "with it. Tokio is cooperative, not OS-multitasked: it cannot stop you. On a one-thread runtime you just "
            "paused the only thread you have. Your whole server is asleep.")
b.raw(timeline("std::thread::sleep: 7 seconds", [
    ("task 1", [(0, 1.5, "work")]), ("task 2", [(1.5, 3.5, "work")]), ("task 3", [(3.5, 7.0, "work")])]))
panel("Park the car, not yourself", "", filebox("WRITTEN (blocking/src/bin/tokio_sleep.rs, hello_delay)", "ws/blocking/src/bin/tokio_sleep.rs", (4, 8)),
      outbox("tokio_sleep"),
      after="Tokio mirrors the standard library: " + k("tokio::time::sleep") + " takes the same Duration and is awaited. "
            "Now all three start together and finish at 1.5, 2.0 and 3.5 s. It works on one thread too: the runtime "
            "does not wake the task until its time is up.")
b.raw(timeline("tokio::time::sleep: 3.5 seconds", [
    ("task 1", [(0, 1.5, "wait")]), ("task 2", [(0, 2.0, "wait")]), ("task 3", [(0, 3.5, "wait")])]))
b.raw(svg(700, 140,
          box(10, 10, 300, 120, [], sw=3), text(160, 30, "THE YARD (async tasks)", 13, weight="bold"),
          mech(70, 50, "", busy=True), card(120, 60, ["task 2"], 70, 36), card(205, 60, ["task 3"], 70, 36),
          arrow(312, 70, 400, 70, "spawn_blocking", lx=356, ly=60),
          box(405, 10, 285, 120, [], dash=True), text(548, 30, "THE BACK SHED (blocking pool)", 13, weight="bold"),
          mech(470, 50, "", busy=True), mech(540, 50, ""), mech(610, 50, ""),
          text(548, 122, "real threads, kept warm", 12, italic=True)))
panel("Send it to the back shed", "When code really must block (a big normal function you cannot change, someone "
      "else's library):", filebox("WRITTEN (blocking/src/main.rs, hello_delay)", "ws/blocking/src/main.rs", (5, 12)),
      outbox("spawn_blocking"),
      after=k("spawn_blocking") + " looks like giving a closure to a thread because that is what it is: a front for "
            "Tokio's pool of blocking threads. Await it; whatever the closure returns is in the result. To Tokio the "
            "task looks like any other waiting task. The pool keeps hot threads ready, so there is no full thread start.")
b.mentor("Do not flood the CPU. The runtime builder has a setting for how many blocking threads may exist. Do not set "
         "it too low: some of Tokio's own file I/O uses spawn_blocking inside. And sometimes the better answer is "
         "Module 2: your own threads, and a way to talk to them. That comes later.")
b.mentor("std::thread::sleep in async code is a WHILE loop waiting for an input inside the scan. The scan stops, every "
         "output freezes, and on a PLC the watchdog trips. spawn_blocking is moving that slow job into its own task.", PLC)
b.road("Your road", ["Change task 3 in thread_sleep.rs to 500 ms. Before you run it, draw the three bars on the 0-7 s "
       "line. Then do the same for tokio_sleep.rs."])

# ============================================================================== CH 6  3.5
chap(6, "The yard inspector", "video 2.3.6 · 3.5 Unit Testing Tokio (10:20)",
     "The inspector came with his checklist. He could check a normal job at once. But an async job card did nothing "
     "on his desk. 'Bring me a yard,' he said, 'or I cannot see it work.'")
b.p("Libraries and big programs need tests. Policies on coverage differ; write tests as you go, keep functions small, "
    "test expected and unexpected input, make it crash when you mean it to. A plain test (" + k("assert_eq!(2 + 2, 4)") +
    ") needs nothing. " + k("use super::*;") + " brings in everything from the parent module, so the tests sit next to "
    "the logic. Tokio can be a <b>dev-dependency</b>: built only for tests and benchmarks.")
panel("An async card on a normal desk", "", filebox("WRITTEN (corners/src/bin/test_await.rs, the test)", "ws/corners/src/bin/test_await.rs", (8, 11)),
      outbox("test_await", "THE GATEKEEPER SAYS (real build)"))
panel("The hard way and the easy way", "", filebox("WRITTEN (async_tests/src/lib.rs)", "ws/async_tests/src/lib.rs"),
      outbox("async_tests"),
      after="The hard way builds a runtime inside the test and blocks on the card. Many threads work too, but tests "
            "already run in parallel on every CPU, and many multi-thread runtimes at once ask a lot. " + k("#[tokio::test]")
            + " writes that boilerplate for you. Tests default to one thread (tokio::main defaults to many) so they stay "
            "quick; the same settings as main are there when you need them.")
panel("A typo in the settings", "In the video he typed an extra s:",
      filebox("WRITTEN (corners/src/bin/test_typo.rs, the test)", "ws/corners/src/bin/test_typo.rs", (8, 11)),
      outbox("test_typo", "THE GATEKEEPER SAYS (real build)"))
b.mentor("Big applications, channels feeding channels? Keep functions small: one or two things each. More than half a "
         "screen, make it two. Rust inlines well, so small functions cost nothing. Many small fast tests, and maybe "
         "integration tests higher up. Above all, tests must run fast: slow tests are not run, and then they are useless.")
b.mentor("Testing an async function with #[tokio::test] is like running one function block in simulation mode: the "
         "block gets the runtime it needs, and you check its output, without the whole machine.", PLC)

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, tokio 1.54, this PC)", "Ch"], [
    ["join without brackets: 'a little opaque'", "E0277 'is not a future', 6 errors; one of them says 'use parentheses'", "2"],
    [k("#[tokio::main]") + " defaults to many threads", "true, but the async main body itself runs on the thread called main (block_on); only spawned jobs go to workers", "3"],
    ["default worker name not shown", k("tokio-rt-worker"), "3"],
    ["spawned ticker: Hello, then tick 0-9", "8 of 8 finished, once before Hello; a slower ticker is cut off when main ends", "4"],
    ["two tickers, no yield: each in one block", "true on one thread; with many threads on 12 cores they come in chunks of 2-3", "4"],
    ["yield_now: 'effectively in lockstep'", "one thread: 1 2 2 1 1 2 ...; many threads: looser", "4"],
    [k("workers_threads") + " typo", "error lists the valid names: flavor, worker_threads, start_paused, crate, unhandled_panic, name", "6"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">Closing time</div><h1>What the yard is for</h1>'
      '<p class="story">At closing time the rack was empty. One mechanic had served forty vehicles because he never '
      "stood waiting. 'Tomorrow,' said the Old Mechanic, 'the yard gets real work: reading files, talking over the "
      "network, radios between the bays, and what to do when a job goes wrong.' That is Book 8. Arun thought of his "
      "printer. 'The drives, the oxygen sensor, the HMI,' he said. 'All of them make me wait. That is a yard.'</p></div>")
b.table(["rcnc, stage S6 (the machine on the network)", "From today"], [
    ["virtual drives as their own process, talked to over TCP", "async tasks: wait without blocking (ch 1, 2)"],
    ["the controller's async main", k("#[tokio::main]") + " (ch 3)"],
    ["a drive watcher running for the whole build", k("tokio::spawn") + " without await (ch 4)"],
    ["slow work that must not freeze the controller", k("spawn_blocking") + ", never thread::sleep (ch 5)"],
    ["a test per command", k("#[tokio::test]") + " (ch 6)"],
])
b.wisdom("A busy yard is not one where everybody works. It is one where nobody stands next to a car waiting for parts.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.table(["Word", "In one line", "Ch"], [
    ["async / await", "a way to write code that waits without holding a thread", "1"],
    ["concurrent / parallel", "taking turns fast / really at the same time on several cores", "1"],
    ["cooperative / preemptive", "a task gives up its turn itself / the OS takes it away", "1"],
    ["I/O-bound / CPU-bound", "mostly waiting for data / mostly computing", "1"],
    ["latency", "the waiting time before an answer comes", "1"],
    ["runtime", "the foreman: executor plus reactor", "1"],
    ["executor / reactor", "queues and runs tasks / handles events (data arrived, timer done)", "1"],
    ["coroutine, promise", "other languages' words for an async function and a future", "1"],
    ["future", "a unit of work written down, not done yet", "2"],
    ["Future trait / Output", "what every future implements / the type it gives back", "2"],
    [k("block_on"), "hand the thread to the runtime until a future is done", "2"],
    [k("join!") + " / " + k("join_all"), "run several futures, wait for all / the same for a Vec", "2"],
    ["unit type ()", "'nothing': what a function returns when it returns nothing", "2"],
    ["Tokio", "the runtime the course uses", "3"],
    ["feature flag " + k('"full"'), "switch on every part of a crate", "3"],
    [k("new_current_thread") + " / " + k("new_multi_thread"), "a one-thread runtime / one with worker threads", "3"],
    ["worker thread", "a thread of the runtime's pool that runs tasks", "3"],
    [k("#[tokio::main]") + ", flavor", "the macro that builds the runtime / one thread or many", "3"],
    ["task / " + k("tokio::spawn"), "a future the runtime runs on its own / send one off", "4"],
    ["JoinHandle", "the handle spawn gives back; await it for the result", "4"],
    ["tuple, destructuring", "(3, 4) / " + k("let (one, two) = result;"), "4"],
    [k("yield_now"), "give the other tasks a turn", "4"],
    ["blocking", "holding the thread: sleeping or computing without await", "5"],
    [k("Duration"), "a span of time with its units", "5"],
    [k("tokio::time::sleep"), "pause this task, not the thread", "5"],
    [k("spawn_blocking"), "run blocking code on Tokio's pool of real threads", "5"],
    ["dev-dependency", "a crate built only for tests and benchmarks", "6"],
    [k("use super::*"), "bring in everything from the parent module", "6"],
    [k("#[tokio::test]"), "a test that gets its own runtime", "6"],
])

b.render(HERE / "service_yard_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", OUT)
