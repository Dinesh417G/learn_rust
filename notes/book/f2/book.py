"""The Night Shift: a side road of Rustpur. Foundations Module 2, lessons 2.16-2.20 (thread pool, core
affinity, thread priority, Rayon, Rayon pools). A separate story (student's request 2026-12-07).

Source: the captured videos 2.2.17-2.2.21 (every detail in notes.md). Every output box is a real run of
./code/ws (python notes/book/f2/code/ws_run.py). Build: python notes/book/f2/book.py
"""
import html
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, cross, diamond, key, lines, svg, text, tick  # noqa: E402

b = Book("The Night Shift - Foundations 2.16-2.20", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
NOW = "The road today"
WAIT = "affinity" not in (HERE / "code" / "ws" / "Cargo.toml").read_text(encoding="utf-8")  # crates present?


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
    b.chapter(f"The Night Shift · Chapter {n}", title, video, story)


def mech(x, y, lab="", busy=False):  # a mechanic: head + body
    s = (f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x-11}" y="{y+11}" width="22" height="26" rx="5" fill="{"#000" if busy else "#fff"}" stroke="#000" stroke-width="2"/>')
    return s + (text(x, y + 52, lab, 11) if lab else "")


b.raw("<style>.scene { break-inside: avoid; } h2 { break-after: avoid; font-family: Arial, sans-serif; "
      "font-size: 15pt; margin: 4mm 0 2mm 0; }</style>")

# ============================================================================== COVER
b.cover("The Night Shift",
        "A side road of Rustpur: the job board, the fixed bays, the urgency tags and the staffing agency "
        "(Ultimate Rust Foundations, Module 2, lessons 2.16 to 2.20)",
        svg(700, 230,
            box(250, 10, 200, 110, ["JOB BOARD", "Hello", "Hello", "Hello"], size=14, bold_first=True, sw=3),
            mech(80, 60, "mechanic 0", busy=True), mech(160, 60, "mechanic 1"),
            mech(540, 60, "mechanic 2", busy=True), mech(620, 60, "mechanic 3"),
            arrow(180, 80, 248, 70), arrow(520, 80, 452, 70),
            '<line x1="0" y1="170" x2="700" y2="170" stroke="#000" stroke-width="3"/>',
            text(350, 200, "black body = working · white body = waiting for the bell", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the shift</div><h1>How to read this story</h1>'
      '<p class="story">Night fell over Rustpur, but the workshop did not sleep. Orders kept arriving from '
      "other towns, and one mechanic could not keep up. The foreman hired a crew. 'A crew is not faster by "
      "itself,' warned the Old Mechanic. 'It is faster when every hand knows where the next job is, who may "
      "touch the board, and when to rest.' This story is the last five lessons of the threads module, "
      "told as that night shift.</p></div>")
b.table(["In the story", "In Rust", "On the PLC panel"], [
    ["a mechanic", "a thread", "a task"],
    ["the job board", E("VecDeque<String> (a queue)"), "a FIFO buffer"],
    ["the one pen tied to the board", "Mutex: one writer at a time", "a semaphore / lock around shared data"],
    ["the doorbell at each bench", "an mpsc channel of () : 'wake up'", "an event that starts an event task"],
    ["a fixed service bay", "core affinity: pin a thread to a core", "binding a task to one core (multicore PLC)"],
    ["the urgency tag", "thread priority", "task priority 0..31"],
    ["the yard manager", "the operating system's scheduler", "the PLC's task scheduler"],
    ["the staffing agency", "Rayon", "a library that distributes work for you"],
    ["the agency's crew of four", "a Rayon ThreadPool", "a fixed set of worker tasks"],
])
b.road("What came before tonight (lessons 2.0 to 2.15, from the wrap-up of 2.20)", [
    "a system thread that says hello in the background; join waits for it to finish",
    "parameters into a thread, data out through the join handle",
    "a workload divided into chunks across several threads",
    "sharing data safely: atomics, Mutex, read-write locks; poisoning and deadlocks",
    "channels between threads; sending functions to worker threads",
    "Those lessons are told in The Day Shift (notes/book/f2a); tonight builds on them.",
])

# ============================================================================== CH 1  2.16
chap(1, "The job board", "video 2.2.17 · 2.16 Let's build a work queue with a thread pool (9:27)",
     "The foreman nailed a board to the wall and tied one pen to it. 'Orders go on the board. Whoever is free "
     "takes the top one. Nobody stands staring at the board: you sit at your bench, and when I ring your bell, "
     "you look.'")
b.p("A work queue is a set of threads whose only purpose is to do jobs. Very common: a program sits in the "
    "background waiting for other servers to send work (making thumbnails from images, parsing text files, reading "
    "log files), does it as soon as possible and sends the result on. Jobs come in; whichever thread is free takes one.")
b.raw(svg(700, 230,
          box(10, 20, 150, 70, ["FOREMAN", "main: loop"], size=13, bold_first=True),
          arrow(162, 55, 268, 55, "push_back", lx=215, ly=45),
          box(270, 10, 170, 110, ["JOB BOARD", "VecDeque", "inside a Mutex", "(the tied pen)"], size=13, bold_first=True, sw=3),
          arrow(85, 92, 85, 150, ""), text(95, 125, "ring every bell", 11, anchor="start"),
          box(10, 152, 160, 40, ["bells: channel<()>"], size=12, mono=True),
          arrow(172, 172, 488, 172, ""),
          mech(520, 140, "CPU 0", busy=True), mech(620, 140, "CPU 1"),
          arrow(500, 135, 442, 85, "pop_front", lx=470, ly=100)))
b.table(["Part", "What and why"], [
    [k("num_cpus") + " crate", "'there isn't a built-in way in Rust right now to count how many CPUs you have, and everyone uses num_cpus'."],
    [k("once_cell") + " Lazy", "used again: the queue is created the first time it is touched."],
    [k("Mutex"), "protects the work queue: a synchronization primitive, as before."],
    [k("VecDeque"), "new: a queue from std::collections. First in, first out: items work their way down and come off the end. Built on a vector ('vector always seems to win on performance'), hence the name. Very standard, stable and fast: use it when you need a queue."],
    [k("Duration"), "for the sleeps."],
    [k("Vec::with_capacity(n)"), "a vector with no entries but room for n: avoids reallocating, a tiny speed-up."],
    ["a channel of " + k("()"), "carries no data: it exists only to say 'there is work, wake up'. One sender per worker, kept in the broadcast list: many producers, each worker one consumer."],
    [k("pop_front()"), "takes the item at the front: Some(item) if there is one, else nothing to do."],
    [k("std::mem::drop(lock)"), "let go of the board as fast as possible: done with it."],
])
b.mentor("He shows this example already written: 'otherwise you get to watch me make a whole lot of typos'. "
         "Workers sleep 2 s per job ('sleeping on the job is a time-honoured tradition'); the foreman adds a job "
         "every second, never more than 5 waiting.")
panel("The board, the bells and the crew", "",
      filebox("WRITTEN (ws/workqueue/src/main.rs)", "ws/workqueue/src/main.rs"),
      after="The video's main loops forever. Here it runs 10 ticks, then drops the bells so the workers stop, so the "
            "program can end and be printed. The worker count comes from the command line (default 2).")
panel("Two mechanics on the night shift", "", outbox("ws_workqueue"),
      after="Every bell rings at both benches, so one mechanic gets the job and the other 'found no work'. Who gets "
            "it is never known in advance. In the video the list slowly grows. On this PC, two mechanics × 2 s "
            "per job exactly match one new job per second, so the board stays empty.")
panel("One mechanic: the board fills up", "The same program with one worker:", outbox("ws_workqueue1"),
      after="Now jobs arrive faster than they are finished: 1, 2, 3, 4 waiting. The 'fewer than 5' rule is the "
            "safety bound he asks for: in the real world, when there is too much work, add a server or pause. "
            "Always put those safeties in.")
b.p("Idle workers cost no CPU: they sit waiting on the channel. 'A highly efficient system that can sit idle for hours': a "
    "burst arrives, the bells ring, 'boom, zoom through', back to idle. Continuous work simply queues up. This is a "
    "simplified work queue; for an 'all singing, all dancing' one with <b>work stealing</b>, the <b>crossbeam</b> crate "
    "has a beautiful implementation that major projects later in the class use underneath.")
b.mentor("A FIFO in a global variable with a lock around it, and event tasks that start when a flag is set: the "
         "same work queue every packaging line has, between the infeed and the stations.", PLC)

# ============================================================================== CH 2  2.17
chap(2, "The fixed bay", "video 2.2.18 · 2.17 Thread CPU/Core Affinity (7:46)",
     "One mechanic asked for his own bay. 'Give me bay six and let nobody else in, and my urgent orders will "
     "fly.' Half the workshop said yes, half said no. The Old Mechanic shrugged. 'I will show you how to do it. "
     "Whether to do it, test and see.'")
b.raw(svg(700, 140,
          *[box(10 + i * 85, 20, 75, 90, [f"bay {i}"], size=13) for i in range(8)],
          mech(570, 55, "", busy=True), text(565, 128, "pinned to bay 6", 12, weight="bold"),
          text(52, 128, "office work", 11, italic=True)))
b.p("<b>Affinity</b> binds a thread to one CPU core: locked onto it, or on some systems only preferred. His laptop has 16 "
    "physical and 20 virtual cores. For an extremely low-latency job: bind its thread to, say, core 6 and keep everything "
    "else off core 6; the thread keeps that CPU to itself and runs at great speed.")
b.table(["For it", "Against it"], [
    ["Long a backbone of high-frequency trading and similar systems; some games too.",
     "Operating-system developers now say 'please don't': modern schedulers are complicated and often decide better than you. With modern schedulers a high priority, or excessive affinity, can even slow things down when you wait on anything."],
])
b.p("He takes no side ('slightly controversial'): benchmark it on your workload. Affinity is very platform specific, so a "
    "crate does the hard work: " + k("cargo add core_affinity") + ".")
panel("One thread per core, each asking for its own core", "",
      filebox("WRITTEN (ws/affinity/src/main.rs)", "ws/affinity/src/main.rs"),
      after=k("get_core_ids()") + " lists every core that can be used. " + k("into_iter()") + " consumes that list. "
            + k("map") + " turns each core id into a thread that works with that id: no semicolon after spawn, so the "
            "handle comes out of the map. " + k("collect::<Vec<_>>()") + " puts the handles in a vector; " + k("_") + " means "
            "'figure out the type', a nice feature when you genuinely don't care. " + k("set_for_current(id)") + " returns "
            "true or false.")
if WAIT:
    b.p("<b>Not run on this PC yet:</b> the core_affinity crate has not been downloaded. In the video, on Windows, every "
        "thread was pinned successfully. (It loads the Windows API; Mac, Linux and FreeBSD each have their own code.)")
else:
    panel("On this PC: twelve threads, twelve cores", "", outbox("ws_affinity"),
          after="Windows, 12 logical cores: every thread was pinned, core 0 included, as in the video. The order of the "
                "lines is the scheduler's, as always. (The crate loads the Windows API; Mac, Linux and FreeBSD each have "
                "their own code inside it.)")
b.table(["Platform", "What happens"], [
    ["macOS", "not running as root: pinning to CPU 0 is refused."],
    ["many systems", "protect CPU 0 heavily, because a lot of system work runs there, so pinning to 0 often fails. Other cores should work, but the OS decides."],
    ["Windows", "affinity is 'a guideline more than a guarantee': the thread runs there unless there is a big reason to move it."],
])
b.p("Use: a server where you really want a couple of cores dedicated to one task. 'Some people have strong opinions that "
    "you should, some very strong opinions that you shouldn't. Test it, see what works for your workload.'")
b.mentor("A multicore PLC lets you bind a task to one core; LinuxCNC keeps its servo thread on a core the rest of "
         "Linux is kept away from (isolcpus). That is affinity, used where latency really matters.", PLC)

# ============================================================================== CH 3  2.18
chap(3, "The urgency tags", "video 2.2.19 · 2.18 Thread Priority (12:19)",
     "Next the mechanics asked for red URGENT tags. The yard manager handed them out, then quietly kept "
     "shuffling who got the tools next anyway. 'When everything is urgent,' he said, 'nothing is.'")
b.p("A little less controversial than affinity, but it is never entirely clear what it will do, and operating systems "
    "differ: Windows has real-time, high, low...; on Unix " + k("nice") + " changes the priority of a whole process, and how "
    "that mixes with thread priority is 'a bit of a mystery', less documented than you would think.")
b.raw(svg(700, 150,
          box(10, 20, 210, 110, ["EVERYTHING URGENT", "the fast thread waits", "for a slow one, so", "you raise that one too..."], size=12, bold_first=True),
          box(245, 20, 210, 110, ["PRIORITY INVERSION", "the low job hardly runs,", "but everyone needs", "its result"], size=12, bold_first=True),
          box(480, 20, 210, 110, ["CFS", "Linux's Completely Fair", "Scheduler: low jobs DO", "run, so low is not so low"], size=12, bold_first=True)))
b.p("Setting high priority by hand can make things slower: the high-priority thread runs fast, then waits for something "
    "that at normal priority it would not wait on as much. 'As you probably know from business, when everything is "
    "high priority, nothing is.' Often better: schedule with channels, inter-thread communication, signals, waits, "
    "sleeps. 'Thread priority is a band-aid. It can help. Benchmark to see if it is what you need.' It is not built into "
    "Rust (a crate) and not cross-platform.")
b.p("His project folder is called tprio: naming a project like a crate it depends on (thread_priority) makes a mess "
    "(fixable, but messy). " + k("cargo add thread-priority") + ", then " + k("use thread_priority::*;") + " (the wildcard: "
    "it is front and centre here).")
panel("Three counters, three tags, five seconds", "",
      filebox("WRITTEN (ws/tprio/src/main.rs)", "ws/tprio/src/main.rs"),
      after=k("fetch_add(1, Ordering::Relaxed)") + ": fetch the value, add one; the order does not matter here. "
            + k("yield_now()") + " = 'I'm done for now, you may schedule another thread': a hint to the OS, no guarantee, "
            "but a nice thing to do. " + k("spawn(low_prio)") + " passes the function itself, so no parentheses. "
            "(In the video: low and regular first, then high against max. Here all three race at once.)")
if WAIT:
    b.p("<b>Not run on this PC yet:</b> the thread-priority crate has not been downloaded.")
b.p("<b>What the video showed</b> on Windows: after 5 s the low and regular counters differed by a minuscule amount ('honestly shocking how little "
        "difference it made'), because the scheduler keeps adjusting priorities anyway. Then the max-priority thread did "
        "WORSE: interactive systems penalise a thread that grabs maximum priority (it is scheduled often, but interrupted "
        "more often, so the rest of the system keeps working). Windows has a special Realtime class ('jump through a few "
        "hoops') that really gives massive priority; max priority is said to be far more effective on Linux.")
if not WAIT:
    panel("On this PC: the tags change nothing", "The same race, a debug build and a release build:",
          outbox("ws_tprio"), outbox("ws_tprio_release", "THE MACHINE SAYS (real run, release)"),
          after="Low, regular and high finish within a third of a percent of each other, and high is not even always "
                "first. Three busy threads on twelve cores: each can have a core of its own, so nobody waits for anyone, "
                "and an urgency tag only matters when threads queue for a core. The next table says the same: a tag is "
                "worth something only when there are many threads and few cores.")
b.table(["Do not defeat yourself", ""], [
    ["a whole core for a low-priority thread", "pointless: on its own core it only competes with itself."],
    ["affinity", "useful when you dedicate whole chunks of hardware."],
    ["priority", "useful when you have many threads and want some to stay responsive."],
    ["real-time needs", "use a real-time operating system instead of faking it with thread priority: 'you'll get much better results'."],
])
b.mentor("Task priorities 0 to 31 in the CODESYS task configuration work because the PLC runtime IS a real-time "
         "system. On a desktop OS the same number is only a wish. LinuxCNC runs on a PREEMPT_RT kernel for the "
         "same reason.", PLC)

# ============================================================================== CH 4  2.19
chap(4, "The staffing agency", "video 2.2.20 · 2.19 Making it Easy with Rayon (16:33)",
     "By midnight the foreman was tired of drawing up crews by hand. A man from the staffing agency knocked. "
     "'Hand me the whole list,' he said. 'I bring one mechanic per bay, split the list, and give you the "
     "answer.'")
b.p("Most of the module did things the hard way (system threads, scoped threads, built-in and long-winded) so you "
    "understand how they work: 'much better than blindly copying'. In a few hours you built systems that parallelise "
    "big blocks of work, protect data from races, chunk work, run work queues and send functions to other threads. "
    "<b>Rayon</b> (R-A-Y-O-N), a very popular crate, automates much of it and adds iterator syntax: 'you've learned the "
    "hard way, now the easy way'. Use the hard way a couple of times first.")
b.raw(svg(700, 150,
          box(10, 20, 200, 110, ["THE HARD WAY", "split into chunks", "a thread per chunk", "sum the chunk sums"], size=12, bold_first=True),
          arrow(212, 75, 268, 75),
          box(270, 40, 160, 70, ["numbers", ".par_iter().sum()"], size=13, mono=True, sw=3),
          arrow(432, 75, 488, 75),
          box(490, 20, 200, 110, ["RAYON'S POOL", "one thread per core", "work stealing", "(crossbeam inside)"], size=12, bold_first=True)))
b.table(["Step", "What and why"], [
    [k("cargo add rayon"), "he forgot to add the project to the workspace first: 'a common issue'. Rayon is a relatively small dependency, self-contained by default, heavily updated (1.7 in the video; still 0.x when he first used it)."],
    [k("use rayon::prelude::*;"), "the common convention: a prelude module holds the things you most likely want."],
    [k("(0..1_000_000).collect()"), "one million numbers; _ is a digit separator for readability."],
    [k("par_iter()"), "parallel iterator instead of iter: most iterator functions work in parallel (not all). It uses Rayon's pool, created at startup with one thread per core. It replaced the whole chunking code: 'easy mode'."],
])
b.p("Heavy CPU work through it can 'bring your computer to its knees': every core. That can be tamed (next chapter).")
panel("A sum and the world's least efficient prime detector", "",
      filebox("WRITTEN (ws/rayon_iter/src/main.rs)", "ws/rayon_iter/src/main.rs"),
      after=k("is_prime") + " tries every divisor from 2 to half of n (an inclusive range) and uses " + k("into_par_iter")
            + " even inside. " + k("all") + " is true only if every check holds. Outside, " + k("par_iter().filter(..)")
            + " keeps the primes as references (no clones). The work does not explode into threads: it goes into queues "
              "shared by work stealing. " + k("par_sort_unstable") + " is Rayon's parallel sort; unstable may reorder equal "
              "items, which allows a faster sort. The program checks 100,000 numbers as well, to give the pool real work.")
panel("Debug build", "", outbox("ws_rayon_debug"))
panel("Release build", "", outbox("ws_rayon_release"),
      after="170 'primes' below 1000, as in the video, which found them in about 0.003 s debug. Notice the first five: 0 "
            "and 1 slip through, because for them the range is empty and 'all' of nothing is true. The world's least "
            "efficient detector is also a little wrong. Below 100,000 the release build is about 14 times faster here. "
            "By hand (chunks plus a parallel sort) this would be 50 to 100 lines; with Rayon his main grew from 9 to 15 "
            "lines, two of them the benchmark.")
panel("The friendly inspector has a word", "Today's clippy knows a newer way to say 'n is not divisible by i':",
      outbox("ws_clippy", "CLIPPY SAYS (real run)"))
b.p("How to think: start naive (for each number, is_prime, count it), then chunks with atomics or per-chunk sums. Once "
    "you think in iterators (iterate, filter, map, reduce: chains), Rayon helps almost for free: " + k("iter") + " becomes "
    + k("par_iter") + ", " + k("into_iter") + " becomes " + k("into_par_iter") + ".")
b.mentor("Calling the agency is not free. Its mechanics are already waiting, so it is faster than hiring new ones, "
         "but for a list of three jobs it may be slower than doing them yourself. Use it when there is real work.")
b.p("Next module, async/await: Rayon still works there, but be careful with blocking, because Tokio keeps its own "
    "threads: two sets, one per CPU each.")
b.mentor("par_iter is what a motion controller does with its axis loop when it has cores to spare: the same "
         "calculation for every axis, split across the hardware, results gathered at the end of the cycle.", PLC)

# ============================================================================== CH 5  2.20
chap(5, "The agency's own crew", "video 2.2.21 · 2.20 Scopes and Pooled Threads with Rayon (17:17)",
     "'Your agency takes every bay in the workshop,' complained the foreman, 'and I still have a gate to run.' "
     "'Then hire exactly four,' said the agency man. 'They arrive tonight, they stay, and they take any job you "
     "give them, in any order, until the work is done.'")
b.p("Rayon has its own scoped thread system. Rust's built-in scoped threads came later and were partly inspired by it; "
    "Rayon's is still slightly more capable. By default Rayon's pool uses every CPU, assuming they are all its own: often "
    "not true on a server that does more than one thing ('and honestly, most servers do').")
b.raw(svg(700, 170,
          box(10, 10, 680, 150, [], sw=3), text(350, 32, "pool: ThreadPoolBuilder::new().num_threads(4)", 14, weight="bold", mono=True),
          mech(110, 60, "0", busy=True), mech(270, 60, "1", busy=True), mech(430, 60, "2"), mech(590, 60, "3", busy=True),
          arrow(445, 80, 560, 80, "steals a job", lx=500, ly=72),
          text(350, 150, "built once, up front; work stealing keeps every one of the four busy", 12, italic=True)))
panel("Four threads, one task, a scope of twenty", "",
      filebox("WRITTEN (ws/rayon_pool/src/main.rs)", "ws/rayon_pool/src/main.rs"),
      after=k("rayon::ThreadPoolBuilder") + " is written out in full to show it is Rayon's builder, not std's. Builder "
            "pattern, many options; build can fail, so unwrap. " + k("pool.spawn") + " puts a task into the pool: the "
            "four threads are made up front, and they are yours. Spawn into them as much as you like: a queue of "
            "functions, as in chapter 1. <b>Work stealing</b>: an idle thread peeks at the others' queues and steals a "
            "job not yet started, which keeps the CPUs busy and hides a lot of complexity.")
panel("The scope's twenty jobs, in whatever order they finish", "", outbox("ws_pool"),
      after=k("pool.scope") + " works like std scoped threads: it does not return until its tasks are done, but the "
            "threads are not destroyed. You pay for creating threads once, up front, not at run time, and the scope is "
            "still well defined (less trouble passing data in). Each spawned closure receives the scope, so it can add "
            "jobs without confusion over who owns it; unused here: " + k("move |_|") + " ('looks like a smiley face'). No "
            "join needed: Rayon is task oriented; once no tasks are left, the program may finish.")
b.p("Several pools are allowed: parts of a program whose tasks compete with each other but should be scheduled "
    "separately. Pools can even nest (a new ThreadPoolBuilder deep inside). Generally: one pool, the right size.")
panel("The same order to every crew member", k("spawn_broadcast") + " makes one copy of the job for every thread in the "
      "pool. The closure gets the scope and a BroadcastContext; its " + k("index()") + " tells each copy which one it is.",
      filebox("WRITTEN (ws/rayon_pool/src/bin/broadcast.rs)", "ws/rayon_pool/src/bin/broadcast.rs"),
      outbox("ws_broadcast"),
      after="Four tasks from one call, each knowing whether it is 0, 1, 2 or 3: useful to label which chunk of data is "
            "whose. 'A little esoteric. You don't need it very often, but it's there.'")
panel("Two jobs side by side", "Rayon's spawn gives no join handle. " + k("join") + " takes exactly two functions, runs "
      "them at the same time, and returns when both are done.",
      filebox("WRITTEN (ws/rayon_pool/src/bin/join.rs)", "ws/rayon_pool/src/bin/join.rs"), outbox("ws_join"),
      after="Less flexible than thread handles. Rayon's examples show dependencies between jobs ('it starts getting very "
            "complicated'). spawn returns nothing: Rayon assumes the task runs in the background; to get a result its "
            "example uses a static and atomics. For results, Rayon leans on its iterators.")
b.road("The wrap-up of Module 2, as he gives it", [
    "a system thread that says hello; join to wait for it",
    "parameters in, data out through the join handle",
    "many threads dividing the workload; sharing data without data races",
    "read-write locks; poisoning and other trouble with synchronization primitives",
    "work queues that keep every core busy; functions sent to waiting threads",
    "then Rayon, which makes most of it easy",
    "Next: async/await, for input/output and servers rather than number crunching, then both together.",
])
b.mentor("A fixed pool of four is a PLC with four worker tasks configured at download time: no task is "
         "created while the machine runs, and the configuration says exactly how much of the CPU they get.", PLC)

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, this PC)", "Ch"], [
    ["num_cpus: 'no built-in way to count CPUs'", k("std::thread::available_parallelism()") + " is built in (since Rust 1.59). Rayon reports 12 threads here.", "1"],
    ["once_cell's Lazy", k("std::sync::LazyLock") + " is in the standard library (since 1.80). This book keeps once_cell, as in the video.", "1"],
    ["the list slowly grows with 2 workers", "with 2 workers it stays empty here; with 1 it grows to 4 (both runs shown)", "1"],
    [k("n % i != 0"), "clippy suggests " + k("!n.is_multiple_of(i)"), "4"],
    ["Rayon 1.7", "Rayon 1.12", "4"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">Dawn</div><h1>Your own machine</h1>'
      '<p class="story">At dawn the board was empty and the crew asleep at their benches, waiting for the bell. '
      "Arun looked at the printer in the corner. 'The servo loop of my machine,' he said, 'is the mechanic in "
      "the fixed bay with the red tag.'</p></div>")
b.table(["rcnc, stage S5 (the servo thread)", "From tonight"], [
    ["a command queue into the motion thread", "the job board: VecDeque + Mutex + bells (ch 1)"],
    ["what LinuxCNC does to its servo thread", "affinity (isolcpus) and real-time priority (ch 2, 3)"],
    ["'use a real-time OS, don't fake it'", "the reason LinuxCNC runs on a PREEMPT_RT kernel (ch 3)"],
    ["hatch every layer in parallel", "par_iter over the layers (ch 4)"],
    ["leave cores for the console and the network", "a Rayon pool of fixed size (ch 5)"],
])
b.wisdom("A crew is not faster by itself. It is faster when every hand knows where the next job is.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the night</h1></div>')
b.table(["Word", "In one line", "Ch"], [
    ["work queue", "jobs in one queue; whichever thread is free takes the next", "1"],
    ["VecDeque / push_back / pop_front", "a first-in-first-out queue built on a vector / add at the back / take from the front", "1"],
    ["Vec::with_capacity", "an empty vector with room reserved", "1"],
    ["channel of ()", "a wake-up signal that carries no data", "1"],
    ["std::mem::drop", "release a value (here: the lock) right now", "1"],
    ["crossbeam", "the crate with a full work queue and work stealing", "1"],
    ["core affinity", "pin a thread to one CPU core", "2"],
    ["core_affinity crate", "get_core_ids, set_for_current", "2"],
    [E("collect::<Vec<_>>"), "collect into a Vec; _ = let the compiler find the type", "2"],
    ["thread priority", "how much the scheduler favours a thread", "3"],
    ["nice", "Unix process priority", "3"],
    ["priority inversion", "important work stuck behind a low priority", "3"],
    ["CFS", "Linux's Completely Fair Scheduler", "3"],
    ["fetch_add / Ordering::Relaxed", "atomic add that returns the old value / no ordering promise needed", "3"],
    ["yield_now", "a hint: schedule someone else now", "3"],
    ["real-time OS", "an OS that guarantees timing; better than faking it with priority", "3"],
    ["Rayon / prelude", "the parallelism crate / its 'use everything common' module", "4"],
    ["par_iter / into_par_iter", "parallel versions of iter / into_iter", "4"],
    ["all", "true if every item passes the test", "4"],
    ["par_sort_unstable", "parallel sort; equal items may change order", "4"],
    ["release build", "optimised: cargo run --release", "4"],
    ["ThreadPoolBuilder / num_threads", "Rayon's builder for a pool of chosen size", "5"],
    ["work stealing", "an idle thread takes unstarted work from a busy one", "5"],
    ["pool.scope / scope.spawn", "a block that waits for its tasks; the threads stay", "5"],
    ["spawn_broadcast / BroadcastContext::index", "one copy per thread / which copy am I", "5"],
    ["pool.join", "run exactly two jobs side by side, wait for both", "5"],
])

b.render(HERE / "night_shift_story.html", (HERE.parents[2] / "books" / "6_foundations_2_night_shift.pdf"), pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", (HERE.parents[2] / "books" / "6_foundations_2_night_shift.pdf"))
