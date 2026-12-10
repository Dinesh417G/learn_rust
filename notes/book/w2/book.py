"""The Crew on One Job: Book 29. Part 7 webinar 7.2.1 Fearless Concurrency with Rust (Herbert Wolverson, 97 min
in the player, the talk is about 42 min): what a thread is and why threads are hard, std::thread, scoped threads,
Rayon, ownership with threads, Mutex, poisoning, deadlocks, RwLock, interior mutability, Arc, lock-free structures,
channels.

Source: the captured webinar 7.2.1 (no course repo: every program typed from the slides, grabbed from the video;
every detail in notes.md). Every output box is a real run on this PC: python notes/book/w2/code/ws_run.py
(Rust 1.96, rayon 1.12, dashmap 6.2.1, crossbeam 0.8.4, parking_lot 0.12.5; the C++ slide with MSVC 14.44).
Go and the `oneshot` crate are not on this PC.
Build: python notes/book/w2/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, svg, text  # noqa: E402

b = Book("The Crew on One Job - webinar: Fearless Concurrency with Rust", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "29_webinar_fearless_concurrency_crew.pdf"
CODE = HERE / "code"


def k(s):
    return f"<code>{E(s)}</code>"


def _rows(path):
    return (CODE / path).read_text(encoding="utf-8").rstrip("\n").splitlines()


def src(path, first=None, last=None, label=None):
    """Lines first..last of a file under code/; first=None skips the leading // comment lines; last=None: to the end."""
    rows = _rows(path)
    if first is None:
        first = next(i for i, r in enumerate(rows, 1) if not r.startswith("//"))
    last = last or len(rows)
    part = rows[first - 1:last]
    lbl = label or f"TYPED FROM THE SLIDE ({path.split('/')[-1]})"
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
    b.chapter(f"The Crew · Chapter {n}", title, video, story)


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


def us(s):
    """'4.8278ms' / '394.9µs' -> microseconds."""
    v, unit = re.fullmatch(r"([\d.]+)(ms|µs|ns|s)", s).groups()
    return float(v) * {"s": 1e6, "ms": 1e3, "µs": 1, "ns": 1e-3}[unit]


def torn_block():
    rows = b.out_text("cpp_hello8").splitlines()
    i = next(n for n, r in enumerate(rows) if re.match(r"run \d+ \(torn\)", r))
    j = next(n for n, r in enumerate(rows[i + 1:], i + 1) if r.startswith("run") or r == "")
    return rows[i:j]


def fmt_t(x):
    return f"{x / 1000:.1f} ms" if x >= 1000 else f"{x:.0f} µs"


# ---- facts from the real runs ---------------------------------------------------------------------------------
CPP_TORN = int(find("cpp_hello8", r"torn or merged line: (\d+) of 20").group(1))
MSVC = find("cpp_hello8", r"\(MSVC ([\d.]+)\)").group(1)
assert CPP_TORN >= 1, "rerun road: the C++ program happened to print clean 20 times"
assert "runs with a torn line: 0 of 20" in b.out_text("rust_hello8")
RUST_ORDERS = int(find("rust_hello8", r"different orders seen in 20 runs: (\d+)").group(1))
HW_FIRST = int(find("hello_thread", r"Hello World\s+(\d+)").group(1))
HT_FIRST = int(find("hello_thread", r"Hello Thread\s+(\d+)").group(1))
assert HW_FIRST + HT_FIRST == 200
RACE = b.out_text("race_unsafe")
RACE_DEBUG = [int(x) for x in re.findall(r"debug run \d:\n\s+(\d+)", RACE)]
RACE_REL = [int(x) for x in re.findall(r"release run \d:\n\s+(\d+)", RACE)]
assert len(RACE_DEBUG) == 5 and len(RACE_REL) == 3 and max(RACE_DEBUG) < 1_000_000
assert "first call:  8000000" in b.out_text("count_static") and "second call: 16000000" in b.out_text("count_static")
CT = {}
for name, prof, t in re.findall(r"(count_\w+)\s+(debug|release)\s+run \d: 8000000 time: (\S+)", b.out_text("count_timing")):
    CT.setdefault((name, prof), []).append(us(t))
assert len(CT) == 6
ct = {key: min(v) for key, v in CT.items()}
PS = {int(n): (float(a), float(p)) for n, a, p in
      re.findall(r"(\d+) u64, round 2: sort\s+([\d.]+) ms \| par_sort\s+([\d.]+) ms", b.out_text("par_sort"))}
assert set(PS) == {10_000, 1_000_000, 10_000_000} and PS[1_000_000][1] < PS[1_000_000][0]
POOL = int(find("par_sort", r"pool: (\d+)").group(1))
MT = find("many_threads", r"(\d+) threads alive at once, spawned in (\d+) ms \(([\d.]+) us each\)")
MT_JOIN = int(find("many_threads", r"all joined after (\d+) ms").group(1))
TC = [int(x) for x in re.findall(r"threads Windows counts in it: (\d+)", b.out_text("thread_count"))]
CORES = find("thread_count", r"cores: Ok\((\d+)\)").group(1)
SL_EACH = [int(x) for x in re.findall(r"locks every line\):\s+(\d+) ms", b.out_text("stdout_lock"))]
SL_ONCE = [int(x) for x in re.findall(r"once a thread: (\d+) ms", b.out_text("stdout_lock"))]
RW = find("rw_vs_mutex", r"round 2: Mutex lock ([\d.]+) ns \| RwLock read ([\d.]+) ns \| RwLock write ([\d.]+) ns \| "
                         r"parking_lot lock ([\d.]+) ns").groups()
MP_ONE = int(find("multipart", r"all three parts:\s+(\d+) ms").group(1))
MP_MULTI = int(find("multipart", r"\(MultiPart\): (\d+) ms").group(1))
assert MP_ONE > 2.5 * MP_MULTI
ARC_VEC = float(find("arc_clone_cost", r"Vec clone \(100 MB\):\s+([\d.]+) us").group(1))
ARC_NS = find("arc_clone_cost", r"Arc clone \+ drop:\s+([\d.]+) ns").group(1)
AD = b.out_text("arc_drop")
assert AD.count("Dropping: 1") == 1 and AD.strip().endswith("Dropping: 1") and "count after the joins: 1" in AD
SEL = [int(x) for x in re.findall(r"E-STOP read after (\d+) busy", b.out_text("select"))]
assert len(SEL) == 5
assert b.out_text("poison").strip().endswith("Err(PoisonError { .. })")
POISON_ID = find("poison", r"thread '<unnamed>' \((\d+)\) panicked").group(1)
assert b.out_text("poison_pl").strip().endswith("42")
assert "value inside: 43" in b.out_text("poison_recover") and "thread 'recoater'" in b.out_text("poison_recover")
assert "still waiting after 3 s" in b.out_text("deadlock") and "WouldBlock" in b.out_text("deadlock_try")
assert "Atomic<u32>" in b.out_text("corner_c3_atomic_move")
assert "E0499" in b.out_text("corner_c1_counter_mut") and "E0373" in b.out_text("corner_c1_counter_mut")
assert "Doing it: 1\n  Dropping: 1\n  Program Ending" in b.out_text("drop_move")
assert '"!!!!!!!!!!"' in b.out_text("complex_thing")
assert "DashMap entries: 8000" in b.out_text("lockfree") and "SegQueue length: 1000" in b.out_text("lockfree")
assert b.out_text("actor").startswith("  42")

b.raw("<style>.out { overflow-wrap: anywhere; }</style>")

# ============================================================================== COVER
b.cover("The Crew on One Job",
        "One car on the lift and twelve mechanics who all want to work on it at once. Who may touch which tool, who "
        "holds the key, and how do they pass work to each other without shouting across the floor? (webinar: "
        "Fearless Concurrency with Rust)",
        svg(700, 300,
            box(255, 105, 190, 80, ["the job", "one car, shared data"], r=6),
            box(20, 20, 165, 60, ["the tool cabinet", "Mutex: one key"], r=6),
            box(20, 115, 165, 60, ["the notice board", "RwLock"], r=6),
            box(20, 210, 165, 60, ["the shared manual", "Arc: sign-out count"], r=6),
            box(515, 20, 165, 60, ["the shift", "thread::scope"], r=6),
            box(515, 115, 165, 60, ["the agency crew", "Rayon"], r=6),
            box(515, 210, 165, 60, ["the job-slip hatch", "channel"], r=6),
            arrow(185, 50, 255, 125, ""),
            arrow(185, 145, 255, 145, ""),
            arrow(185, 240, 255, 165, ""),
            arrow(515, 50, 445, 125, ""),
            arrow(515, 145, 445, 145, ""),
            arrow(515, 240, 445, 165, ""),
            text(350, 292, "many hands on one job, and the rules decide who touches what", 13, italic=True)),
        "Black and white, for printing. Every box marked real run came from this PC.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The second of the webinar books. Herbert Wolverson, live, August 2024, with questions in "
      "the chat. The recording runs 97 minutes; the first 18 are an empty waiting room, the talk itself about 42. "
      "There is no course code for this one: every program here was typed from his slides, read off the video, and "
      "run on this PC (Rust 1.96, Windows 11, " + CORES + " cores). His C++ slide was built with Microsoft's C++ "
      "compiler; his Go slide could not run (Go is not installed) and is shown in Rust with " + k("unsafe") + ". "
      "A tip for reading his slides: grey words in the code (" + k("data:") + ", " + k(": Sender<i32>") + ") are "
      "RustRover's hints, not typed text. You will see the same grey words in your own RustRover.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["a mechanic on the floor", "a thread", "a PLC task"],
    ["the foreman pulls someone off a job", "a context switch (up to every 16 µs)", "a task switch by the scheduler"],
    ["two mechanics on one tally sheet", "a data race", "two tasks writing one global"],
    ["send someone out, wait for them back", k("thread::spawn") + ", " + k("join"), "start a task, wait for its done bit"],
    ["the shift: nobody leaves early", k("thread::scope"), "a batch that ends when every step is done"],
    ["the agency crew", "Rayon: " + k("par_iter") + ", work stealing", "one worker per core, sharing the pile"],
    ["the click counter at the gate", "an atomic (" + k("AtomicU32") + ")", "a counter written in one instruction"],
    ["the tool cabinet with one key", k("Mutex") + ", the guard, poisoning", "a semaphore around shared data"],
    ["the notice board", k("RwLock") + ": many readers or one writer", "HMI tags: many read, one writes"],
    ["the parts counter with a clerk", "interior mutability, " + k("Sync"), "an FB with methods that hide its handshake"],
    ["the shared manual with a sign-out count", k("Arc"), "one recipe referenced by many"],
    ["bins with a latch each", "DashMap, crossbeam", "a double buffer, no lock"],
    ["the job-slip hatch", "a channel: " + k("mpsc") + ", " + k("select!") + ", bounded", "a message queue between tasks"],
])

# ============================================================================== CH 1
chap(1, "Twelve mechanics, one car", "webinar 7.2.1 Fearless Concurrency with Rust, talk 0:00-7:30 · slides 1-6",
     "'Every core in that laptop,' said Herbert, 'without a thread sitting on it, is doing nothing whatsoever.' "
     "The Old Mechanic pointed at the empty bays. 'Twelve lifts and one mechanic. That is a single-threaded garage.'")
panel("The tagline",
      "'Fearless concurrency' has been Rust's advertising line since before 1.0 in 2015. Doing many things at once "
      "is always complicated; Rust makes it more straightforward and much harder to shoot yourself in the foot. The "
      "hour: what a thread is and why it is hard; Hello World; three ways to run threads (std threads, scoped threads, "
      "Rayon); ownership and borrowing with threads; Mutex, poisoning, deadlocks; RwLock; interior mutability, 'the "
      "secret sauce'; lock-free structures; channels.")
panel("What a thread is",
      "An old idea: the first mention he found is 1967, the manual of IBM's room-sized OS/360. Before threads, Unix "
      "ran work in the background with " + k("fork") + ": a full copy of the process, cheaper later with "
      "copy-on-write. A thread lives in the same memory as its program but has its own place in the scheduler, its "
      "own stack and state, and is <b>preempted</b>: the operating system can stop it at any instruction, save its "
      "registers, run another, and come back. That can happen every 16 µs. On x86 a switch is cheap; on old ARM chips "
      "it was so bad that early systems used cooperative multitasking.")
panel("Heavier than async, lighter than you think",
      "Threads cost more than async tasks: tens of thousands of tasks are fine, tens of thousands of threads are not. "
      "Still, modern Linux schedules waiting threads well (Mac and Windows a bit less), and he could start about "
      "30,000 threads on his Linux desktop before errors. Every async runtime runs on threads underneath. Rust's "
      + k("std::thread") + " is a thin wrapper over the operating system's threads: nothing is lost.")
today(f"This PC, Windows, with " + k("Builder::stack_size(64 * 1024)") + f": {int(MT.group(1)):,} threads alive at "
      f"once, started in {MT.group(2)} ms ({MT.group(3)} µs each), all joined after {MT_JOIN} ms. And a Rust program "
      f"that starts no threads at all shows {TC[0]} threads in Windows: Herbert's 'three or four, Windows adds a few "
      "on your behalf'.", src("ws/src/bin/many_threads.rs", 11, 21, "WRITTEN (many_threads.rs, lines 11-21)"),
      outbox("many_threads"), outbox("thread_count"))
plc("A PLC already runs several tasks: a fast cyclic task for motion, a slower one for the sequence, an event task. "
    "The runtime switches between them by priority, and a task can be interrupted between any two instructions. "
    "A thread is the same, without the PLC's fixed cycle: the operating system decides when.")

# ============================================================================== CH 2
chap(2, "Two programs that lie", "webinar 7.2.1, talk 7:30-11:30 · slides 7-10",
     "'A programmer had a problem,' Herbert read from an old joke. 'He thought: I know, I'll solve it with threads. "
     "Has now problems two he.'")
panel("Why threads are hard",
      "A program read from top to bottom becomes many things at once, and any one of them can be pulled away at any "
      "moment, like an unscheduled meeting in the middle of your work. You don't choose the order. Two threads that "
      "change one value without a lock almost never give the answer you expect: the program is corrupted quietly, "
      "'but thanks to threads, really fast'. Globals written from everywhere are impossible to debug; Bill's rule "
      "stands: the best code reads from top to bottom. And threads are not always faster: caches must be kept in "
      "step, and a 16 µs switch can cost more than sorting a million numbers. Ask first whether you need threads.")
panel("The C++ that looks harmless",
      "Eight " + k("std::thread") + "s each print " + k('"Hello World" << i') + ", then all are joined. On his slide "
      "the lines came out merged and torn: a thread was interrupted in the middle of its line.",
      src("cpp/hello8.cpp", 1, 16, "TYPED FROM THE SLIDE (hello8.cpp)"))
today(f"Built here with MSVC {MSVC}, run 20 times: {CPP_TORN} of the 20 runs had torn or merged lines. The first "
      "one:", box_of(torn_block()),
      after=f"The same program in Rust (" + k("thread::spawn") + " and " + k("println!") + f"), 20 runs: 0 torn lines, "
      f"{RUST_ORDERS} different orders. The order is still the scheduler's; each line is whole.")
panel("The price of whole lines",
      "Rust's " + k("println!") + " takes a lock on standard output for the whole line. A blessing: no gibberish. A "
      "curse: every line takes and releases a lock. A program that prints a lot should take the lock once.",
      src("ws/src/bin/stdout_lock.rs", 19, 28, "WRITTEN (stdout_lock.rs, lines 19-28: the lock taken once)"))
today(f"Eight threads, 50,000 lines each, into a file: {SL_EACH[0]} ms with " + k("println!") + f", {SL_ONCE[0]} ms "
      f"with one lock per thread (second run: {SL_EACH[1]} and {SL_ONCE[1]} ms).")
panel("The Go counter",
      "A hundred goroutines each add 1 to one global counter 10,000 times. 'You get a different answer every time': "
      "an increment is load, add, store, and a switch in between loses an update. Go has a race detector; turn it on. "
      "Uber found tens of thousands of these in critical code. Rust can't guard a race between two services over a "
      "network; inside one program it does. Safe Rust will not build this program at all (chapter 4). Forced with "
      + k("unsafe") + ":", src("ws/src/bin/race_unsafe.rs", 4, 12, "WRITTEN (race_unsafe.rs, lines 4-12: what Go "
                                                                    "allows, Rust only with unsafe)"))
today("Go is not on this PC. The same counter in Rust with " + k("static mut") + " and " + k("unsafe") + ": 100 "
      "threads x 10,000 should be 1,000,000. Debug: " + ", ".join(f"{x:,}" for x in RACE_DEBUG) + ". Release: "
      + ", ".join(f"{x:,}" for x in RACE_REL) + ". The optimiser turned each loop into one big add, so the race "
      "almost never shows: the bug is still there, waiting for a bigger loop.")
plc("Two tasks on a multi-core PLC each doing " + k("nCount := nCount + 1") + " on one global lose counts the same "
    "way. A single-core PLC hid it; a multi-core one shows it. The cure is the same as here: one writer, or a lock.")

# ============================================================================== CH 3
chap(3, "Hello, thread", "webinar 7.2.1, talk 11:30-13:20 · slide 11",
     "'Send one mechanic out,' said the Old Mechanic, 'and before you lock the gate, make sure they are back.'")
panel("spawn and join",
      k("thread::spawn") + " starts an operating-system thread and gives it a closure (or a function name with no "
      "parameters). The main thread goes on. " + k("join") + " waits until the thread has returned: without it, "
      "'Hello Thread' may or may not print before the program ends. " + k("join") + " gives a " + k("Result") + "; it "
      "rarely fails, so you see " + k("unwrap") + " or " + k("expect") + ". The slide's note: order isn't "
      "deterministic.", src("ws/src/bin/hello_thread.rs"), outbox("hello_thread", first=1, last=3))
today(f"Run 200 times on this PC: 'Hello World' came first {HW_FIRST} times, 'Hello Thread' {HT_FIRST}. Starting a "
      "thread takes longer than the main thread's next line, so here the order looks fixed. It is not promised: on "
      "another machine, or under load, it can turn.")
b.raw('<p class="small">In the chat someone asked for the Rust version of the Go program. Herbert had shown it in '
      "the previous webinar and did not repeat it.</p>")
plc("Starting a task and reading its result in the same cycle is the classic mistake: the done bit is the join. "
    "Two tasks started together run in whatever order the scheduler picks.")

# ============================================================================== CH 4
chap(4, "std::thread and the borrowed counter", "webinar 7.2.1, talk 13:20-17:40 · slides 12-17",
     "'A mechanic sent out on the road,' said the Old Mechanic, 'can't keep borrowing the shop's tally sheet. Nobody "
     "knows when they'll be back.'")
panel("The plain thread",
      "Simple and hard to get wrong: perfect for a job that runs on its own. " + k("thread::Builder") + " sets the "
      "stack size (and a name). Priority and CPU affinity are not in the standard library: they differ too much "
      "between platforms, so they live in crates. The hard part is capture. Eight threads, one " + k("mut") + " "
      "counter, a million adds each. " + k("mut") + " means mutable, and also 'a compile-time mutex': many readers "
      "or exactly one writer.", src("corners/c1_counter_mut.rs"), compiler("corner_c1_counter_mut", 1, 23))
b.raw('<p class="small">The second error (E0499) is the data-race guard Herbert meant: eight mutable borrows of one '
      "counter.</p>")
panel("An atomic, and the strange advice",
      "Swap the counter for an " + k("AtomicU32") + " (no " + k("mut") + ": it changes from the inside) and "
      + k("fetch_add") + ". Now the compiler says the closure must outlive " + k("'static") + " and suggests "
      + k("move") + ", which would give the atomic to the first thread and leave none for the next. The reason: "
      + k("std::thread") + " can't know the thread ends before " + k("main") + "; join can fail, and proving it "
      "would be the halting problem. 'Technically correct; trying a little too hard to help.'",
      compiler("corner_c2_atomic_borrow", 1, 9))
today("Taking the advice, " + k("move ||") + ":", compiler("corner_c3_atomic_move"),
      after="The compiler now calls the type " + k("Atomic<u32>") + ": today's standard library makes "
      + k("AtomicU32") + " a name for the generic " + k("Atomic<u32>") + ". Same thing, new spelling.")
panel("Static: right answer, wrong design",
      "Early Rust put the counter in a " + k("static") + ": it lives before " + k("main") + " and to the end, so the "
      "compiler is happy and the answer is right. But a static inside a function keeps its value between calls.",
      src("ws/src/bin/count_static.rs", 4, 21, "WRITTEN (count_static.rs: the slide's static, called twice)"),
      outbox("count_static"))
panel("Return the value instead",
      "Each thread counts in its own local and returns it; the " + k("JoinHandle") + " carries it back and main sums "
      "them. Eight extra additions, no shared state, readable.", src("ws/src/bin/count_return.rs", 7, 19,
                                                                      "TYPED FROM THE SLIDE (count_return.rs, lines 7-19)"))
b.raw('<p class="small">Where plain threads shine: jobs that run on their own. Timers on a cadence, network I/O, '
      "hardware interrupts, actors.</p>")
plc("A static is a global variable: every caller shares it, forever. A function block instance that returns its "
    "result in an output, read by the caller, is the 'return the value' way.")

# ============================================================================== CH 5
chap(5, "The shift and the agency crew", "webinar 7.2.1, talk 17:40-21:50 · slides 18-24",
     "'On a shift,' said the Old Mechanic, 'nobody goes home before everyone has clocked out. So they may all use "
     "the shop's tools.'")
panel("Scoped threads",
      "Added after 1.0, after enough complaints. " + k("thread::scope") + " hands you a scope; " + k("scope.spawn")
      + " starts threads that are certain to end when the scope ends. So they can borrow local data. Joining is "
      "automatic unless you want values back. Ideal for batch and number work: split the data (even with "
      + k("chunks") + "), use every core, no crash at the end. More verbose; use the scope you created.",
      src("ws/src/bin/count_scope.rs", 7, 17, "TYPED FROM THE SLIDE (count_scope.rs, lines 7-17)"))
b.raw('<p class="small">From the chat: inside a scope you only need join handles to get data back; the scope joins '
      "every thread that is still running.</p>")
panel("Rayon, 'easy mode'",
      "Almost as old as Rust, inspired by Intel's Threading Building Blocks. On first use it starts one thread per "
      "core; they wait for work. It thinks in tasks, not threads (halfway to async), with <b>work stealing</b>: an "
      "idle thread takes jobs from a busy one's pile. Change " + k("iter()") + " to " + k("par_iter()") + " and add "
      "a " + k("use") + ": done. Works with map, fold, for_each, sum; Rust's safety stays (a Mutex works inside). "
      "Less control: not for timing-sensitive code with many moving parts.",
      src("ws/src/bin/count_rayon.rs", 5, 18, "TYPED FROM THE SLIDE (count_rayon.rs, lines 5-18)"))
today("All three counters print 8000000. Their times, best of two runs:")
b.table(["Program", "debug", "release", "what costs the time"], [
    ["return a value (ch. 4)", fmt_t(ct[("count_return", "debug")]), fmt_t(ct[("count_return", "release")]),
     "starting 8 threads; in release the loop folds to one add"],
    ["scoped, one atomic", fmt_t(ct[("count_scope", "debug")]), fmt_t(ct[("count_scope", "release")]),
     "8 threads queue on one atomic, 8 million times"],
    ["Rayon", fmt_t(ct[("count_rayon", "debug")]), fmt_t(ct[("count_rayon", "release")]),
     f"the pool ({POOL} threads) is started once"],
])
b.raw('<p class="small">The scoped version is the slowest by far: one shared atomic is a queue at one door. The '
      "fast ones share nothing until the end.</p>")
panel("A warning about par_sort",
      "Someone used Rayon's " + k("par_sort") + " and his program got slower: Rust's single-threaded sort is so fast "
      "that splitting a million u64 across threads and joining them cost more. 'Make sure there is enough work to "
      "justify the threads.' His advice: async for I/O-heavy work, threads for computation, and mixing is fine. "
      "Rayon can make a job '30 or 40 times faster with two lines'.")
today("Measured here (second round, release):",
      box_of([f"{n:>12,} u64: sort {a:>7.2} ms   par_sort {p:>7.2} ms" for n, (a, p) in sorted(PS.items())]),
      after=f"On this {POOL}-thread PC, a million u64 sort {PS[1_000_000][0] / PS[1_000_000][1]:.1}x faster with "
      "par_sort. At ten thousand there is no gain. The warning still holds, at a smaller size: measure on your machine.")
plc("Scoped threads are a batch step that waits until every sub-step reports done; Rayon is a pool of identical "
    "workers taking parts from one pile, like several robots fed from one conveyor.")

# ============================================================================== CH 6
chap(6, "Hand it over, or lend it", "webinar 7.2.1, talk 21:50-25:40 · slides 25-31",
     "'If the part is going with the mechanic,' said the Old Mechanic, 'give it to them. Don't keep a photo and "
     "pretend you still have it.'")
panel("Ownership doesn't get easier with threads",
      "Rust's ownership rules partly exist because of threads. Even a single-threaded program on Windows shows "
      "three or four threads. There is no garbage collector, unlike Go, Java and C#. Keep ownership simple and "
      "natural: LibreQoS runs one thread per core plus two, and had one crash in two years across hundreds of ISPs.")
panel("Move by default",
      "Calling " + k("do_it(s)") + " hands the String over; it is gone from main. Moving into a thread is the same "
      "with " + k("move ||") + ": the original no longer exists. Give data the thread will own to the thread; it "
      "cleans up.", compiler("corner_c5_move_thread", 1, 12))
panel("Drop: the cleanup you can see",
      "When a value leaves scope it is dropped, like a C++ destructor, all the way down. " + k("impl Drop") + " lets "
      "you write your own. C++'s " + k("std::move") + " is not destructive and leaves the old variable in an unknown "
      "state: one of its worst footguns. In Rust you know exactly where the cleanup happened.",
      src("ws/src/bin/drop_move.rs"), outbox("drop_move"))
today("The slide writes " + k("let d = MyDrop;") + " and then " + k("d(1)") + ". It looks like a typo and it "
      "builds: the name of a tuple struct is also its constructor function, so " + k("d") + " is a function. "
      "RustRover's grey hint on the slide says so: " + k('extern "rust-call" MyDrop(i32) -> MyDrop') + ".")
panel("Borrowing in a scope, and the mutable wall",
      "Scoped threads may borrow from outside; plain threads only borrow " + k("'static") + " things, so with them "
      "you move. Ten scoped threads printing one borrowed String: ten lines. Ten threads appending to it: refused. "
      "Cloning would not change the original, and atomics exist only for numbers and bools.",
      compiler("corner_c6_mut_borrow", 1, 16))
plc("Ownership of an axis: exactly one task commands it. Hand the axis to the motion task and the sequence task "
    "only asks. Drop is the FB's exit: outputs off, whatever path the code took.")

# ============================================================================== CH 7
chap(7, "The tool cabinet with one key", "webinar 7.2.1, talk 25:40-29:30 · slides 32-34",
     "'One key,' said the Old Mechanic. 'You take it, you use the tools, you hang it back. Nobody opens the cabinet "
     "without the key, because the tools are inside it.'")
panel("Mutex",
      "Mutual exclusion. Locking serialises: ten threads queue for one lock, no speed gained. Unlike other "
      "languages the Mutex <b>holds</b> the data: you can't reach it without the lock. The Mutex itself is not "
      + k("mut") + "; the guard is. And no " + k("unlock") + ": the guard's Drop releases it, so you can't forget.",
      src("ws/src/bin/mutex.rs"), outbox("mutex"))
panel("Poisoning",
      "Why " + k("unwrap") + " on " + k("lock()") + "? If a thread panics while holding the lock, the Mutex is "
      "<b>poisoned</b>: every later " + k("lock()") + " returns an error, because the data may be half-changed. Safe, "
      "but verbose once your threads stop crashing. Many people use the " + k("parking_lot") + " crate: slightly "
      "faster, no poisoning.", src("ws/src/bin/poison.rs"), outbox("poison"))
today("Three things the slide didn't show. The panic message now names the thread's id "
      "(" + k(f"thread '<unnamed>' ({POISON_ID}) panicked") + "). The slide's " + k("let lock") + " draws a warning (unused "
      "variable). And the data is still there:", src("ws/src/bin/poison_recover.rs", 6, 17,
                                                     "WRITTEN (poison_recover.rs, lines 6-17)"),
      outbox("poison_recover"),
      after="A named thread (" + k("Builder::name") + ") puts its name in the panic. The parking_lot version of the "
      "slide prints " + k("42") + ": no poison.")
panel("Deadlock: waiting for the key in your own pocket",
      "Lock a Mutex, then lock it again on the same thread: it waits for itself forever, using no CPU. It compiles; "
      "the compiler says nothing. Deadlock-detecting mutexes exist, 'not ready for prime time'.",
      src("ws/src/bin/deadlock.rs"), outbox("deadlock"))
today(k("try_lock") + " asks instead of waiting:", outbox("deadlock_try"))
plc("A semaphore around shared data: take it, work, give it back. Poisoning is a fault latch that stays set after a "
    "task crashed inside the protected section: acknowledge it before trusting the data. Waiting on a semaphore you "
    "already hold is the deadlock.")

# ============================================================================== CH 8
chap(8, "The notice board", "webinar 7.2.1, talk 29:30-30:20 · slide 35",
     "'Anyone can read the board,' said the Old Mechanic. 'To pin a new notice, everyone steps back first.'")
panel("RwLock",
      "In the standard library. " + k(".read()") + " gives a read lock, " + k(".write()") + " a write lock: as many "
      "readers as you like, or one writer, just like " + k("&") + " and " + k("&mut") + ". His warnings: a read lock is "
      "slower than an uncontested Mutex; and it is easier to deadlock, because the writer waits for every reader, so "
      "never hold a read lock 'just to peek' forever. Use it for many readers and an occasional writer, and only "
      "once you are at home with Mutex. 'The best code is code you can still understand after a vacation.'",
      src("ws/src/bin/rwlock.rs", 9, 25, "WRITTEN (rwlock.rs, lines 9-25)"), outbox("rwlock"))
today(f"His speed warning, measured: ten million uncontested locks each, release. Mutex {RW[0]} ns, RwLock read "
      f"{RW[1]} ns, RwLock write {RW[2]} ns, parking_lot {RW[3]} ns. On this PC there is no read penalty: today's "
      "std locks on Windows are built the same way. The deadlock warning stands.")
plc("The HMI reads hundreds of tags while one task writes a recipe: many readers, one writer. A recipe download "
    "that waits until no screen is reading is the writer waiting for every reader.")

# ============================================================================== CH 9
chap(9, "The parts counter with a clerk", "webinar 7.2.1, talk 30:20-32:40 · slides 36-38",
     "'You don't walk into the store,' said the Old Mechanic. 'You ask the clerk. How the clerk keeps the shelves is "
     "the clerk's business.'")
panel("Interior mutability and Sync",
      "Why is a Mutex never declared " + k("mut") + "? <b>Interior mutability</b>: it changes its inside through "
      + k("&self") + ", and it is " + k("Sync") + ", safe to share between threads. Sync is an auto trait: a struct "
      "whose fields are all Sync is Sync. Mutex, RwLock and atomics are; you can also claim it with one line of "
      + k("unsafe impl") + ", which he won't show: 'think very carefully'.")
panel("Hide the lock from your users",
      "Put the Mutex inside your type and give it methods that take " + k("&self") + ". Users call "
      + k("do_something()") + " from any thread, never see a lock, and you can swap it later without breaking them.",
      src("ws/src/bin/complex_thing.rs", 3, 30, "TYPED FROM THE SLIDE, plus show() and main (complex_thing.rs)"),
      outbox("complex_thing"))
panel("One lock per part",
      "One Mutex around everything makes every worker wait for every other. " + k("MultiPartThing") + " gives each "
      "part its own lock ('please use real names, not data2'), so workers on different parts don't wait.",
      src("ws/src/bin/multipart.rs", 11, 15, "TYPED FROM THE SLIDE (multipart.rs, lines 11-15)"))
today("Three workers, 200 ms of work each on their own part:", outbox("multipart"),
      after="And the single-thread version of interior mutability, " + k("RefCell") + ", is stopped at the door:")
b.raw(compiler("corner_c9_refcell_scope", 1, 12))
plc("A well-made function block hides its handshake: you call " + k("Execute") + " and read " + k("Done") + "; the "
    "internal state machine is its own business. Separate blocks for separate axes means one axis never waits for "
    "another.")

# ============================================================================== CH 10
chap(10, "The shared manual", "webinar 7.2.1, talk 32:40-35:30 · slides 39-42",
     "'One manual,' said the Old Mechanic. 'Everyone who takes it signs the sheet. The last one to sign it back puts "
     "it on the shelf.'")
panel("Arc: a garbage collector when you want one",
      "Atomic Reference Count: an atomic counter stored next to your value on the heap. " + k("clone") + " adds one, "
      "each drop takes one away, zero destroys the value. It is C++'s " + k("shared_ptr") + "; early garbage "
      "collectors worked exactly this way. Clone costs nanoseconds and you still have one value. Circular references "
      "can leak; they are 'mercifully rare'.",
      src("ws/src/bin/arc_drop.rs", 13, 27, "TYPED FROM THE SLIDE, plus two counts (arc_drop.rs, lines 13-27)"),
      outbox("arc_drop"))
today("Typed exactly as the slide shows it, " + k("Arc::new(data: MyDrop(1))") + " does not build: " + k("data:")
      + " is RustRover's grey parameter hint.", compiler("corner_c7_hints_typed", 1, 4),
      after="And " + k("Rc") + ", the single-thread count, is refused at the thread's door: " + k("Rc<i32>")
      + " cannot be sent between threads safely (E0277).")
panel("When to use Arc",
      "'Just like in async: all the time.' A global configuration read once into an Arc and cloned to every place "
      "that needs it, better than a global. Database pools. A gatekeeper in front of a piece of hardware. When "
      "ownership isn't clear (twenty tasks, nobody knows which ends last: put a Drop on the inside and the last one "
      "cleans up). When a clone would be expensive: gigabytes copied twenty times. Add interior mutability for the "
      "part that changes. LibreQoS is over 100,000 lines.")
today(f"Cloning a 100 MB buffer took {ARC_VEC / 1000:.1f} ms; cloning the Arc around it {ARC_NS} ns. The Arc itself "
      "is 8 bytes.", outbox("arc_clone_cost"))
plc("One recipe in memory, many readers holding a reference to it, instead of each task copying the whole table "
    "into its own variables.")

# ============================================================================== CH 11
chap(11, "Bins with a latch each", "webinar 7.2.1, talk 35:30-36:50 · slides 43-44",
     "'Some shelves,' said the Old Mechanic, 'have a latch on every bin. Nobody needs the store's key at all.'")
panel("Lock-free structures",
      "They give up a little speed so you never think about locks; you can fake one with interior mutability. He "
      "loves " + k("DashMap") + " and " + k("DashSet") + ": a hash map that locks inside and swaps tree parts cleverly, "
      "very hard to deadlock. The " + k("crossbeam") + " crate has the rest: " + k("AtomicCell") + ", a work queue "
      "(what Rayon steals from), a skip list, Go-style " + k("WaitGroup") + "s, and " + k("epoch") + ": a garbage "
      "collector for part of a program.", src("ws/src/bin/lockfree.rs", 9, 21, "WRITTEN (lockfree.rs, lines 9-21)"),
      outbox("lockfree"))
b.raw('<p class="small">The skip list is a separate crate (' + k("crossbeam-skiplist") + ") that is not on this PC; "
      "the other parts above are from " + k("crossbeam") + " 0.8.4 and " + k("dashmap") + " 6.2.1.</p>")
panel("The memory chapter in one breath",
      "Rust keeps race safety however big the program. Move hands over ownership; borrowing is harder with threads "
      "for a good reason (a pointer to something gone has caused decades of bugs); Arc opts out when ownership is "
      "unclear; interior mutability hides the locks and lets you split them; Drop cleans up, like C++'s RAII.")
plc("A double buffer with an index switch, or values a task writes in one instruction: shared data without a "
    "semaphore.")

# ============================================================================== CH 12
chap(12, "The job-slip hatch", "webinar 7.2.1, talk 36:50-40:30 · slides 45-48",
     "'Don't shout across the floor,' said the Old Mechanic. 'Write a slip and put it through the hatch.'")
panel("Channels",
      "An old idea (he credits Jacobson, 1989): the Linux kernel has five or six kinds, Go uses them everywhere, C++ "
      "Boost and JavaScript have them. A sender and a receiver. Before them: global flags like 'I'm quitting' and "
      "'do this', spaghetti that doesn't scale. " + k("mpsc") + " = multi-producer, single consumer: clone the "
      "sender as often as you like.", src("ws/src/bin/channel_demo.rs"), outbox("channel_demo"))
b.raw('<p class="small">The slide says the receiver gets the messages "in order": the order they arrived, not '
      "0 to 9.</p>")
panel("The hatch closes itself",
      "No transmitters left, or the receiver gone: the channel closes, and " + k("send") + "/" + k("recv") + " return "
      "an error instead of crashing. That is Drop again.", outbox("channel_close"))
panel("A slip with a return envelope",
      "A channel can carry almost anything Send, often an enum of commands. Put a reply channel inside the command "
      "and you get the answer back: 'congratulations, you invented the actor model', in 20 lines. Send function "
      "pointers and it is the start of a thread pool; that is how Rayon works. His slide uses the "
      + k("oneshot") + " crate for the reply.", src("ws/src/bin/actor.rs", 5, 25, "WRITTEN (actor.rs, lines 5-25)"),
      outbox("actor"))
today("The " + k("oneshot") + " crate is not on this PC, so a plain std channel carries the one reply. Dropping the "
      "last sender ends the worker's " + k("while let") + " loop: the actor stops on its own.")
panel("Not waiting, many hatches, full trays",
      k("try_recv") + " returns at once (good for a quit channel: killing a thread from outside is painful); there "
      "are timeouts. " + k("crossbeam") + "'s " + k("select!") + " waits on many channels and takes the first one "
      "ready; fairness is not guaranteed. Unbounded channels grow until the memory runs out; a bounded channel "
      "blocks the sender when full: <b>back pressure</b>.", outbox("select"))
today("1000 messages waiting in one channel and one E-STOP in the other: the E-STOP was read after "
      + ", ".join(str(x) for x in SEL) + " busy messages in five rounds. crossbeam picks at random among ready "
      "channels, so here the rare one is not starved; with both channels busy, no order is promised.",
      src("ws/src/bin/bounded.rs", 9, 19, "WRITTEN (bounded.rs, lines 9-19: a tray for two slips)"),
      outbox("bounded"), after="Layers 1 and 2 go in at 0 ms; layer 3 waits until the first slip is taken.")
plc("A message queue between tasks, or a FIFO with a read and a write index. A request that carries its reply "
    "address is an SDO-style request and response. A full FIFO that makes the writer wait is back pressure; one "
    "that overwrites is the unbounded channel's opposite failure.")

# ============================================================================== CH 13
chap(13, "Questions from the floor", "webinar 7.2.1, talk 40:30-42:00 · slide 49 and the Q&A",
     "'Use the plain thread for a separate job,' Herbert summed up, 'the scope for local data, Rayon for easy mode. "
     "And talk through channels, not spaghetti.'")
panel("The summary slide",
      "std::thread for detached threads, " + k("thread::scope") + " for local processing, Rayon for easy mode. Move "
      "to hand over, borrow inside a scope, Arc to share ownership, crossbeam's epoch if you really miss a garbage "
      "collector. Interior mutability hides complexity and splits locking. Drop cleans up and tells you when every "
      "task is done with the data. Channels make threads talk; a context switch is at most a 16 µs wait.")
panel("Threads or async?",
      "Threads for CPU-bound and sometimes disk-bound work; async for heavy network work (web, gRPC). For number "
      "crunching start with threads; run a current-thread Tokio runtime for the I/O part, or use a blocking client "
      "like " + k("ureq") + " for REST calls without async. 'Rust async is quite a lot harder than threaded Rust.'")
panel("Mutex, RwLock or channel?",
      "A Mutex guards one value and is best with little contention. An RwLock lets readers in quickly when changes "
      "are occasional. A channel sends data from one thread to another: an order, or a finished result to the "
      "thread that records it.")
panel("Seeing inside an Arc, and Rust or Go",
      "Derive " + k("Debug") + ". RustRover's debugger sees inside an Arc; VS Code may need Debug; don't debug a "
      "release build. Rust or Go? Both great: Go for web-style enterprise I/O, Rust where performance is king. 'When "
      "I type cargo run, if it compiled, it's going to do something close to what I thought.'")
plc("Cyclic tasks for computing, events for I/O; a semaphore for a shared value, a mailbox for orders and results. "
    "The same choices, older names.")

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the webinar</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">'A crew is only fearless,' said the Old Mechanic, 'when everyone knows which tool is "
      "theirs.' The servo thread of a real controller is that crew: one thread on a fixed cycle that must never "
      "wait, and everyone else talking to it through the hatch.</p></div>")
b.table(["rcnc stage S5 (the servo thread)", "From this hour"], [
    ["a 1 ms cycle thread that moves the axes: a plain " + k("std::thread") + ", started once, joined at shutdown", "3, 4"],
    ["HAL-like pins as atomics: one writer each, read anywhere, no lock", "4, 11"],
    ["commands into the motion thread through a channel; " + k("try_recv") + " in the cycle, never " + k("recv"), "12"],
    ["no Mutex in the realtime loop: a lock can wait, and a poisoned one stops the machine", "7, 8"],
    ["a bounded job queue: the console waits instead of piling up layers", "12"],
    ["machine settings read once into an " + k("Arc") + ", cloned to every thread", "10"],
    ["status shared with the console: one lock per part (axes, laser, layer), hidden behind methods", "9"],
    ["hatching all layers with Rayon, measured against the plain loop first", "5"],
])
b.wisdom("Give each value one owner or one lock, pass work through the hatch, and measure before you add threads.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the hour</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["thread", "an OS-scheduled line of work sharing the program's memory", "1"],
    ["preemption, context switch", "the OS stops a thread anywhere and runs another", "1"],
    [k("thread::Builder"), "set a thread's name and stack size", "1, 7"],
    ["data race", "unsynchronised writes to one value; updates lost", "2"],
    ["stdout lock", k("println!") + " holds it per line; " + k("stdout().lock()") + " holds it longer", "2"],
    [k("spawn") + ", " + k("JoinHandle") + ", " + k("join"), "start a thread, wait for it, get its value", "3, 4"],
    [k("'static"), "lives as long as the program; what plain threads need", "4"],
    ["atomic, " + k("fetch_add") + ", " + k("Ordering::Relaxed"), "a number changed in one indivisible step", "4"],
    [k("thread::scope"), "threads that end with the scope and may borrow", "5"],
    ["Rayon, " + k("par_iter") + ", " + k("par_sort"), "parallel iterators on a pool", "5"],
    ["work stealing", "an idle worker takes jobs from a busy one", "5"],
    [k("move") + " closure", "the thread takes ownership of what it uses", "6"],
    [k("Drop"), "cleanup that runs when a value leaves scope", "6"],
    [k("Mutex") + ", guard, " + k("parking_lot"), "one at a time; the guard unlocks on drop", "7"],
    ["poisoning, " + k("PoisonError") + ", " + k("into_inner"), "a lock marked after a panic; the data recovered", "7"],
    ["deadlock, " + k("try_lock"), "waiting forever; asking without waiting", "7"],
    [k("RwLock") + ", " + k("read") + ", " + k("write"), "many readers or one writer", "8"],
    ["interior mutability, " + k("Sync") + ", " + k("Send"), "change through " + k("&self") + "; share / move between threads", "9, 10"],
    [k("RefCell") + ", " + k("Rc"), "single-thread versions; refused by threads", "9, 10"],
    [k("Arc") + ", " + k("strong_count"), "shared ownership with an atomic count", "10"],
    ["inlay hint", "grey text the editor shows, not part of the code", "6, 10"],
    [k("DashMap") + ", " + k("AtomicCell") + ", " + k("SegQueue") + ", " + k("WaitGroup"), "lock-free helpers", "11"],
    ["channel, " + k("mpsc") + ", " + k("Sender") + ", " + k("Receiver"), "a hatch between threads", "12"],
    ["actor model", "a worker that owns its state and answers messages", "12"],
    [k("try_recv") + ", " + k("recv_timeout") + ", " + k("select!"), "don't wait, wait a while, wait on many", "12"],
    ["bounded channel, back pressure", k("sync_channel(n)") + ": a full hatch makes the sender wait", "12"],
])

b.render(HERE / "crew_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
