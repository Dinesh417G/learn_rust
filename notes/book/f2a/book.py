"""The Day Shift: the Rustpur workshop by day. Foundations Module 2, lessons 2.0-2.15 (threads, spawn
and join, closures, results, dividing work, the builder, scoped threads, atomics, Mutex, RwLock, deadlocks
and poisoning, DashMap, parking, channels, sending functions). The prequel of The Night Shift (f2).

Source: the captured videos 2.2.1-2.2.16 (every detail in notes.md). Every output box is a real run:
python notes/book/f2a/code/run.py (single files) and code/ws_run.py (crates). Build:
python notes/book/f2a/book.py
"""
import html
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, cross, key, lines, svg, text, tick  # noqa: E402

b = Book("The Day Shift - Foundations 2.0-2.15", HERE / "code")
E = html.escape
PLC = "On the PLC panel"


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
    b.chapter(f"The Day Shift · Chapter {n}", title, video, story)


def mech(x, y, lab="", busy=False, size=11):  # a mechanic: head + body (same figure as the Night Shift)
    s = (f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x-11}" y="{y+11}" width="22" height="26" rx="5" fill="{"#000" if busy else "#fff"}" stroke="#000" stroke-width="2"/>')
    return s + (text(x, y + 52, lab, size) if lab else "")


def line(x1, y1, x2, y2, w=2, dash=False):
    d = ' stroke-dasharray="6 4"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="{w}"{d}/>'


b.raw("<style>.scene { break-inside: avoid; } h2 { break-after: avoid; font-family: Arial, sans-serif; "
      "font-size: 15pt; margin: 4mm 0 2mm 0; }</style>")

# ============================================================================== COVER
b.cover("The Day Shift",
        "The Rustpur workshop by day: hiring mechanics, sharing the tools, and passing the work along "
        "(Ultimate Rust Foundations, Module 2, lessons 2.0 to 2.15)",
        svg(700, 240,
            box(250, 8, 200, 70, ["FOREMAN", "the main thread"], size=14, bold_first=True, sw=3),
            mech(90, 120, "mechanic 0", busy=True), mech(200, 120, "mechanic 1", busy=True),
            mech(500, 120, "mechanic 2"), mech(610, 120, "mechanic 3", busy=True),
            arrow(300, 80, 110, 112), arrow(330, 80, 210, 112), arrow(400, 80, 492, 112), arrow(430, 80, 600, 112),
            box(300, 110, 100, 60, ["PARTS", "CAGE"], size=12, bold_first=True, sw=3), key(350, 190, 0.8),
            line(0, 205, 700, 205, 3),
            text(350, 232, "black body = working · white body = waiting", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the shift</div><h1>How to read this story</h1>'
      '<p class="story">Morning in Rustpur. Arun had learnt the gate register on his first day. Today the Old '
      "Mechanic took him into the big workshop, where many hands work at once. 'One mechanic is easy,' he said. "
      "'Ten mechanics are fast, if nobody grabs the same spanner, nobody waits for ever at the parts cage, and "
      "everybody knows when the job is finished.' This story is the first sixteen lessons of the threads module, "
      "told as that day shift. The Night Shift, the next book, continues after it.</p></div>")
b.table(["In the story", "In Rust", "On the PLC panel"], [
    ["the workshop", "the process (the running program)", "the PLC runtime"],
    ["a mechanic", "a system thread", "a task"],
    ["the foreman", "the main thread", "the main task"],
    ["the yard manager who says who works now", "the operating system's scheduler", "the task scheduler"],
    ["the work-order slip", k("JoinHandle"), "a task handle / status"],
    ["waiting at the door for the slip", k("join()"), "waiting for a 'done' bit"],
    ["the job card given away", k("move ||") + " closure", "parameters copied into the task"],
    ["the tally board", "a shared counter", "a global variable written by two tasks"],
    ["the mechanical clicker", "an atomic (" + k("AtomicI32") + ")", "an atomic operation"],
    ["the parts cage with one key", k("Mutex"), "a semaphore around shared data"],
    ["the notice board", k("RwLock") + ": many readers or one writer", "read-mostly data with a write lock"],
    ["the sealed cage after an accident", "a poisoned mutex", "data marked invalid after a fault"],
    ["the sorting rack with many doors", k("DashMap") + " (shards)", "data split into separate locked blocks"],
    ["the rest room", "a parked thread", "a task waiting on an event"],
    ["the pneumatic tube", "an mpsc channel", "a message queue between tasks"],
    ["the sealed instruction box", k("Box<dyn FnOnce() + Send>"), "a job sent to a worker task"],
])

# ============================================================================== CH 1  2.0
chap(1, "The day's plan", "video 2.2.1 · 2.0 Introduction (4:26)",
     "The Old Mechanic pinned a list to the wall. 'Yesterday you learnt to work alone. Today you work with a crew. "
     "The town inspector has a rule: no two hands on the same part at the same time. He checks the plans before a "
     "single bolt turns.'")
b.p("Yesterday's module: hello world, data structures, enums, iterators, HashMaps, serde, and a command-line app "
    "with clap. Enough to be productive. Today: system threads. Rust's promise is <b>fearless concurrency</b>: a "
    "whole family of bugs that plague other languages (data races) becomes a compiler error, found before the "
    "program runs. The price: you must prove to Rust that shared data is protected. Once it compiles, you know "
    "it will not race. You still have to think about the logic.")
b.raw(svg(700, 150,
          box(10, 20, 200, 110, ["THE PLANS", "two hands on", "one part?"], size=14, bold_first=True),
          arrow(212, 75, 290, 75),
          box(295, 20, 170, 110, ["THE INSPECTOR", "(the compiler)", "checks first"], size=14, bold_first=True, sw=3),
          arrow(467, 50, 540, 40, "safe"), arrow(467, 100, 540, 110, "race"),
          tick(560, 40), text(585, 45, "builds", 14, anchor="start"),
          cross(560, 110), text(585, 115, "compile error", 14, anchor="start")))
b.table(["Today's list (the module)", "Chapter"], [
    ["what a system thread is, and when to use one", "2"],
    ["make a thread; give it parameters; get data back", "3, 4, 5"],
    ["divide a big job across threads", "6"],
    ["tune a thread: name, stack size", "7"],
    ["scoped threads: share local data, simpler ownership", "8"],
    ["share data: atomics, Mutex, read-write locks", "9, 10, 11"],
    ["the warnings: deadlocks, panics, poisoning", "12"],
    ["structures that lock for you", "13"],
    ["parking a thread until it is needed", "14"],
    ["channels: data (and ownership) travel together", "15"],
    ["sending functions to worker threads", "16"],
    ["then work queues, CPU affinity, priority, Rayon", "The Night Shift"],
])
b.p("Multitasking in Rust is split in two: system threads (this module) and async/await (the next module). "
    "Priority, he warns, matters less than it used to: modern schedulers give every thread a turn.")

# ============================================================================== CH 2  2.1
chap(2, "The workshop and its mechanics", "video 2.2.2 · 2.1 System Threads: Overview (6:01)",
     "'A mechanic,' said the Old Mechanic, 'has his own toolbox. The parts shelf belongs to the whole workshop. And "
     "the yard manager decides who works now. You don't tell a mechanic to step aside. The manager does it for you.'")
b.raw(svg(700, 250,
          box(5, 5, 690, 240, [], sw=3), text(350, 30, "THE WORKSHOP = the process", 15, weight="bold"),
          mech(90, 60, "", busy=True), box(55, 120, 70, 40, ["toolbox"], size=12), text(90, 180, "own stack", 12, italic=True),
          mech(230, 60, "", busy=True), box(195, 120, 70, 40, ["toolbox"], size=12), text(230, 180, "own stack", 12, italic=True),
          mech(370, 60, ""), box(335, 120, 70, 40, ["toolbox"], size=12), text(370, 180, "own stack", 12, italic=True),
          box(460, 50, 220, 110, ["PARTS SHELF", "the heap", "shared by all"], size=14, bold_first=True, sw=3),
          box(40, 195, 420, 40, ["YARD MANAGER = the OS scheduler: who works now"], size=13, dash=True)))
b.table(["Fact", "What it means"], [
    ["a full operating-system object", "it runs at the same time as the others; with one CPU it just fakes it well"],
    ["lives inside its process", "shares the process memory: own stack each, the heap shared (the place to share data)"],
    ["preemptive scheduling", "the OS decides when it runs; your code never says 'I can yield here'"],
    ["a switch is heavy", "every register, the instruction pointer and the stack pointer are saved and reloaded"],
    ["creating one costs", "about 9,000 ns on Intel/AMD (Skylake), about 20,000 ns on ARM, plus waiting to be scheduled"],
    ["order is not yours", "on Linux the Completely Fair Scheduler decides when it is your turn"],
    ["a limit", E("/proc/sys/kernel/threads-max: 63,700 on his Linux; about 8,000 on his Windows")],
])
panel("When a crew helps, and when it does not", "",
      svg(700, 150,
          text(170, 20, "100 cars to wash: split them", 14, weight="bold"),
          *[f'<rect x="{30 + i * 28}" y="35" width="22" height="14" fill="#fff" stroke="#000" stroke-width="2"/>' for i in range(10)],
          mech(60, 70, "", busy=True), mech(140, 70, "", busy=True), mech(220, 70, "", busy=True), mech(300, 70, "", busy=True),
          tick(170, 140),
          text(530, 20, "a relay: each leg needs the last", 14, weight="bold"),
          box(400, 35, 70, 30, ["leg 1"], size=12), arrow(470, 50, 492, 50), box(495, 35, 70, 30, ["leg 2"], size=12),
          arrow(565, 50, 587, 50), box(590, 35, 70, 30, ["leg 3"], size=12),
          mech(435, 80, "", busy=True), mech(530, 80, ""), mech(625, 80, ""), cross(530, 140)),
      after="Threads shine on <b>embarrassingly parallel</b> work: the same operation on many independent items. If each "
            "item needs the one before, the threads wait for each other and you run in a straight line anyway.")
b.table(["Threads are good for", "Threads are poor for"], [
    ["heavy number crunching: with fewer busy threads than cores you nearly own the CPU",
     "thousands of network clients, one thread each: the OS wastes its time switching (that is async's job)"],
    ["background work while the program stays responsive", "a tiny job: creating the thread costs more than the work"],
])
b.mentor("Creating threads is slow but not terribly slow. Often it is worth making them up front and reusing them: "
         "a thread pool. Only spawn a thread when the work pays for it.")
b.mentor("A CODESYS task is planned at download time and runs on a fixed cycle. A thread is hired while the "
         "program runs, and the operating system, not a fixed cycle, decides when it works.", PLC)

# ============================================================================== CH 3  2.2
chap(3, "Hiring the first mechanic", "video 2.2.3 · 2.2 Create Your First Thread (5:12)",
     "The foreman called a new mechanic in, handed him a task and got a slip back. 'Keep that slip,' said the Old "
     "Mechanic. 'When you leave for the day, the workshop closes. Anyone still working is sent home, finished or not. "
     "Unless you wait at the door for his slip.'")
b.raw(svg(700, 150,
          mech(60, 30, "foreman", busy=True), arrow(90, 55, 230, 55, "spawn(hello_thread)", lx=160, ly=45),
          mech(270, 30, "new mechanic", busy=True),
          arrow(240, 100, 110, 100, "JoinHandle (the slip)", lx=175, ly=120),
          box(400, 25, 280, 90, ["join(): wait at the door", "until he is done,", "then carry on"], size=13, bold_first=True, sw=3)))
b.p("Every program already has one thread, the <b>main thread</b>: it starts and ends the program, and when it "
    "ends, everything ends. " + k("std::thread::spawn") + " makes a new thread and runs the function you give it. "
    "No brackets after the name: you hand over the function itself, not its result. spawn returns a "
    + k("JoinHandle") + ", your grip on the thread. " + k("join()") + " waits for the thread to finish and returns a "
    "Result (joining can fail, for example when the thread panicked), unwrapped here.")
panel("The first hire", "", filebox("WRITTEN (th_first.rs)", "th_first.rs"), outbox("th_first"))
panel("The forgotten slip: six runs of the same program", "The join is commented out:",
      filebox("WRITTEN (th_nojoin.rs)", "th_nojoin.rs", (5, 10)), outbox("th_nojoin"),
      after="Sometimes the mechanic got his turn before the foreman left, sometimes not. You never control how "
            "threads are timed against each other, the main thread included. Think of a thread as an independent "
            "program: data goes in, it works, data comes out. Always join, or use a scope that waits (chapter 8).")

# ============================================================================== CH 4  2.3
chap(4, "Job cards", "video 2.2.4 · 2.3 Spawning Threads with Parameters and Closures (6:05)",
     "Five mechanics, five job cards, each with a number. 'Give the card away,' said the Old Mechanic. 'Do not lend "
     "it. A lent card can vanish while he is still working on it.'")
b.p("spawn wants a function with no parameters, so the call is wrapped in a <b>closure</b>, an inline function: "
    + k("move || hello_thread(i)") + ". The closure runs in the new thread and calls the function with the number. "
    "The handles go into a Vec; the compiler finds its type from the first push. " + k("0..5") + " is 0 to 4 (the "
    "end is left out); " + k("0..=5") + " would include 5.")
b.raw(svg(700, 130,
          box(10, 20, 170, 90, ["for i in 0..5", "job card i"], size=14, bold_first=True),
          arrow(182, 65, 300, 65, "move: given away", lx=240, ly=55),
          *[mech(330 + j * 75, 35, f"thread {j}", busy=True) for j in range(5)]))
panel("Five mechanics, three runs", "", filebox("WRITTEN (th_params.rs)", "th_params.rs"), outbox("th_params"),
      after="Same program, three different orders: the operating system decides. " + k("into_iter()") + " walks the Vec "
            "and uses each handle up (plain " + k("iter()") + " would only borrow); " + k("for_each") + " runs the join on every one.")
panel("A lent card: the inspector says no", "Without " + k("move") + ", lending the number by reference:",
      filebox("WRITTEN (th_nomove.rs)", "th_nomove.rs", (7, 10)), outbox("th_nomove"),
      after="The loop's " + k("i") + " is gone when the loop moves on, but the thread may still be running. "
            + k("move") + " hands the value over. A " + k("u32") + " is a Copy type, so the move is really a copy: no clone, "
            "no ownership worries.")
b.mentor("Like starting a task with its parameters copied into its own instance: the task never reads the "
         "caller's variables while they change.", PLC)

# ============================================================================== CH 5  2.4
chap(5, "The slip comes back with a number", "video 2.2.5 · 2.4 Returning Data from Threads (5:16)",
     "This time each mechanic measured something and wrote the answer on his slip. The foreman read the slips as they "
     "came back.")
b.p("A thread function returns like any function: the last expression is the answer. The closure needs no return "
    "type: it takes it from " + k("do_math") + ". The handles Vec is inferred as " + k("Vec<JoinHandle<u32>>") + ", and "
    + k("join()") + " hands back what the thread returned (inside a Result). You almost never write these types yourself.")
panel("Ten mechanics, ten answers", "", filebox("WRITTEN (th_return.rs)", "th_return.rs"), outbox("th_return"),
      after="They came back in order this time. Don't count on it. " + k("for _ in 0..10") + ": the underscore ignores the "
            "counter and silences the warning. Make a thread, wait for it, send data in, pull results out: the "
            "fundamentals are done.")

# ============================================================================== CH 6  2.5
chap(6, "Counting five thousand bolts", "video 2.2.6 · 2.5 Dividing Workloads (9:35)",
     "A crate of five thousand numbered bolts arrived. 'Split it into piles,' said the foreman, 'one pile per "
     "mechanic, everyone adds up his own pile, and I add the totals.' Arun counted the piles afterwards and laughed.")
b.p("The most useful pattern: a big set of data, the same operation on every item. Split it into <b>chunks</b>, one "
    "thread per chunk, combine at the end. " + k("(0..5000).collect()") + " makes the numbers 0 to 4,999. A "
    + k("const N_THREADS: usize = 8;") + " is a tuning value you change at compile time (constants always need a type). "
    "Chunks are slices, views into the one Vec; " + k("to_owned()") + " gives each thread its own copy to take along.")
b.raw(svg(700, 150,
          box(10, 30, 160, 80, ["5,000 bolts", "Vec<u32>"], size=14, bold_first=True),
          arrow(172, 70, 240, 70, "chunks"),
          *[box(245 + j * 45, 20 + (j % 2) * 30, 38, 50, ["sum"], size=11) for j in range(8)],
          arrow(610, 70, 640, 70), box(645, 45, 50, 50, ["+"], size=20)))
panel("The video's program", "", filebox("WRITTEN (th_divide.rs)", "th_divide.rs"), outbox("th_divide"),
      after="The join handles are how the partial sums leave the threads. " + k("sum::<u32>()") + " says which number "
            "type the thread returns.")
panel("Arun counts the piles", "He says 'divide the vector into eight chunks'. Counting them on a real run:",
      filebox("WRITTEN (th_chunks.rs)", "th_chunks.rs", (5, 12)), outbox("th_chunks"),
      after=k("chunks(n)") + " makes chunks of n <b>items</b>, not n chunks. The video's program hires 625 mechanics with "
            "8 bolts each. The total is the same, so the mistake hides. For 8 piles: " + k("chunks(len.div_ceil(8))") + ". "
            + k("chunks_exact") + " exists when every chunk must be the same size.")
b.mentor("Dividing a job, a thread in the background, a pool that runs any task: 'the big three' uses of threads. "
         "Remember this one.")

# ============================================================================== CH 7  2.6
chap(7, "Name badges and toolbox size", "video 2.2.7 · 2.6 The ThreadBuilder Pattern (8:08)",
     "The foreman pinned a badge on the new mechanic: 'Named Thread'. 'When something breaks,' said the Old Mechanic, "
     "'the report says whose bench it was.' Then he looked at the toolbox. 'And he only needs a small one.'")
b.p(k("thread::Builder::new()") + " is the builder pattern: start with new, chain settings until the thread is "
    "described, then spawn. The options are few: " + k("name") + ", " + k("stack_size") + ", " + k("spawn") + ", "
    + k("spawn_scoped") + ". Inside a thread, " + k("thread::current()") + " tells you about yourself: an id, a name "
    "(an Option: a thread may have none), and unpark (chapter 14).")
panel("The badge", "", filebox("WRITTEN (th_builder.rs)", "th_builder.rs"), outbox("th_builder"),
      after=k("size_of::<usize>()") + " gives a type's size in bytes; " + k("::<T>") + " is the <b>turbofish</b> (turbo.fish "
            "exists to help you remember it). Builder's spawn returns a Result; plain spawn panics instead.")
b.table(["Setting", "Why"], [
    ["name", "shows in the debugger and in logs: the error happened in 'performance collector', not in thread 7. Users never see it."],
    ["stack_size", "the default is 2 MB per thread (Linux). Smaller stacks spawn a little faster and use less memory when you run many: embedded boards, small cloud machines ('reduce your Amazon bill'). Too small and the program crashes: raise it again."],
])
b.p("He asks for four usize, 32 bytes. The program above still runs: the operating system rounds a tiny request up "
    "to its own minimum stack.")
b.mentor("Like a task's name and its stack size in the task configuration: the name for the diagnosis, the stack "
         "sized to what the task really needs.", PLC)

# ============================================================================== CH 8  2.7
chap(8, "The fenced yard", "video 2.2.8 · 2.7 Scoped Threads for Easy Local Data Sharing (10:07)",
     "Behind the workshop was a fenced yard with one gate. 'Inside the fence,' said the Old Mechanic, 'nobody leaves "
     "until every job is done. So they may borrow from the shelf: the shelf is still here when they finish.'")
b.raw(svg(700, 170,
          box(10, 10, 520, 150, [], dash=True, sw=3), text(270, 32, "thread::scope(|s| { ... })", 14, mono=True),
          box(30, 50, 150, 90, ["SHELF", "to_add", "(borrowed)"], size=13, bold_first=True),
          mech(240, 60, "", busy=True), mech(320, 60, "", busy=True), mech(400, 60, "", busy=True),
          arrow(220, 95, 182, 95), text(320, 145, "s.spawn: chunk = &[u32], no copy", 12, italic=True),
          arrow(532, 85, 600, 85), text(566, 70, "all done", 12), box(605, 60, 85, 50, ["sum"], size=14, bold_first=True)))
b.p("Scoped threads came into the standard library in Rust 1.63 (2022), inspired by Rayon. A scope makes a group of "
    "threads and guarantees they have all finished when it ends: no join needed to make sure, and the threads may "
    "borrow local data, because Rust can prove the data outlives them. No " + k("to_owned") + ", no clone. The flip "
    "side: a thread in a scope cannot run forever.")
panel("Chapter 6 again, inside the fence", "", filebox("WRITTEN (th_scoped.rs)", "th_scoped.rs"), outbox("th_scoped"),
      after=k("s.spawn") + " spawns into the scope; plain " + k("thread::spawn") + " would be a normal thread again. The "
            "handles Vec lives inside the scope, because the threads do not exist outside it. The last expression has no "
            "semicolon, so its value falls out of the scope into " + k("let sum") + ". Same answer, no copies, easy to move "
            "into a function. (It still makes 625 chunks: the same " + k("chunks(8)") + ".)")

# ============================================================================== CH 9  2.8
chap(9, "The tally board", "video 2.2.9 · 2.8 Sharing Data with Atomics (18:12)",
     "On the wall hung a tally board. A thousand mechanics each had to add one, eleven hundred times. Two of them "
     "read 41 at the same moment, both wrote 42, and one tick was lost. 'That,' said the Old Mechanic, 'is a data "
     "race. Rustpur's inspector will not even let you build it.'")
b.raw(svg(700, 160,
          box(260, 10, 180, 50, ["TALLY: 41"], size=16, bold_first=True, sw=3),
          mech(120, 20, "A"), mech(580, 20, "B"),
          arrow(150, 35, 255, 35, "1. read 41", lx=200, ly=25), arrow(550, 35, 445, 35, "1. read 41", lx=500, ly=25),
          text(120, 100, "2. 41 + 1 = 42", 13), text(580, 100, "2. 41 + 1 = 42", 13),
          arrow(150, 120, 300, 70, "3. write 42", lx=215, ly=125), arrow(550, 120, 400, 70, "3. write 42", lx=485, ly=125),
          text(350, 150, "two additions, one result: 42, not 43", 14, weight="bold")))
b.p("Adding one is three steps: read, add, write. Without synchronization the steps of different threads "
    "interleave and additions are lost. C and C++ give no protection; Go finds some races with a flag (Uber found "
    "thousands in its code, and more that Go could not detect); Rust finds them at compile time. The video's project "
    "is called <b>footgun</b>: a " + k("static mut") + " counter changed inside " + k("unsafe") + " blocks. 'When it says "
    "use unsafe, it really means: rethink what you are doing.'")
panel("The footgun on today's Rust", "", filebox("WRITTEN (sh_footgun.rs)", "sh_footgun.rs"), outbox("sh_footgun"),
      after="Rust 2024, the default edition today, refuses even the print: reading a " + k("static mut") + " takes a "
            "reference to it, now a hard error. The video was made on the 2021 edition.")
panel("The same program on the 2021 edition", "Built as the video built it, three debug runs and two release runs:",
      outbox("sh_footgun2021"),
      after="It should be 1,000 × 1,100 = 1,100,000. Debug loses about a thousand ticks, a different number every run. "
            "Release prints the right number here, and that is the trap: <b>release mode can hide the bug</b>, because "
            "the loop is over before the threads collide.")
b.p("The fix: an <b>atomic</b>, from " + k("std::sync::atomic") + ". Atomic as in indivisible: no other thread can "
    "change the number in the middle of the operation. The CPU does it in one uninterruptible instruction.")
b.raw(svg(700, 120,
          box(250, 15, 200, 90, ["CLICKER", "fetch_add(1)", "one click, never split"], size=14, bold_first=True, sw=3),
          mech(120, 30, "A", busy=True), mech(580, 30, "B", busy=True),
          arrow(150, 55, 245, 55), arrow(550, 55, 455, 55)))
panel("The clicker", "", filebox("WRITTEN (sh_atomic.rs)", "sh_atomic.rs"), outbox("sh_atomic"),
      after="No " + k("mut") + " on the static: <b>interior mutability</b> (the type changes itself inside; the outside "
            "stays the same), versus exterior mutability (" + k("mut") + "). " + k("+=") + " no longer compiles; you call "
            + k("fetch_add") + " (it also returns the old value) and read with " + k("load") + ". No unsafe left.")
b.table(["Ordering", "Meaning"], [
    [k("Relaxed"), "a hint to the CPU: no need to keep the additions in arrival order. Thread order is not yours anyway: fine here, 'nine times out of ten good enough'."],
    [k("SeqCst"), "sequentially consistent: every thread sees the operations in one order."],
    ["the rest", "'one of the few places where the documentation is your friend'; book: Mara Bos, Rust Atomics and Locks."],
])
b.p("Atomics exist for every primitive integer (8, 16, 32, 64 bits, usize) and for pointers. Only for numbers: "
    "anything bigger needs the next chapter.")

# ============================================================================== CH 10  2.9
chap(10, "The parts cage", "video 2.2.10 · 2.9 Sharing Data with Mutexes (9:48)",
     "The expensive parts lived in a cage with one key. 'Take the key, take your part, give the key back,' said the "
     "Old Mechanic. 'And be quick. Ten men waiting at a cage is a traffic jam.'")
b.raw(svg(700, 150,
          box(250, 20, 200, 110, ["PARTS CAGE", "Mutex<Vec<u32>>", "one key"], size=14, bold_first=True, sw=3),
          key(350, 135, 0.8), mech(130, 40, "inside", busy=True),
          mech(560, 30, ""), mech(610, 30, ""), mech(660, 30, ""), text(610, 120, "waiting at the light", 12, italic=True),
          arrow(160, 70, 245, 70)))
b.p("A mutex is like a traffic light: green, you take the data and do what you want; red, you wait your turn. "
    + k("Mutex<Vec<u32>>") + " wraps the type it protects, the way a Vec wraps its items. " + k("lock()") + " waits for "
    "green and gives a guard that acts like the Vec itself. When the guard goes out of scope, the light turns green "
    "for the next one: you never have to remember to unlock (that is the Drop trait, Module 4).")
panel("Ten mechanics, one cage", "", filebox("WRITTEN (sh_mutex.rs)", "sh_mutex.rs"), outbox("sh_mutex"),
      after="The main thread must lock too: every access to a mutex goes through the lock. " + k("{:#?}") + " is the "
            "pretty debug print.")
b.mentor("Two tasks writing one global on a multicore controller have exactly this problem. The cure is the same "
         "too: a semaphore around the data, held for as few lines as possible.", PLC)
panel("Clicker against cage", "The same 1,000 threads × 1,100 additions, once with an atomic and once with a mutex, "
      "on this PC:", outbox("sh_bench"),
      after="In debug mode the mutex is about four times slower here: every addition makes the others wait, and the "
            "program becomes more serial (in the video it took almost a second). In release the gap almost "
            "disappears on this PC. His rule stands: if an atomic will do, use it; lock as briefly as you can; "
            "sometimes a plain loop without threads is faster. 'Use a mutex when you need it.'")

# ============================================================================== CH 11  2.10
chap(11, "The notice board", "video 2.2.11 · 2.10 Read/Write Locks (14:39)",
     "In the office hung the list of who may drive the crane. Everybody read it all day; the clerk changed it twice a "
     "week. 'Readers never disturb each other,' said the Old Mechanic. 'Only the clerk with his pen must wait until "
     "nobody is reading.'")
b.raw(svg(700, 150,
          box(250, 20, 200, 110, ["NOTICE BOARD", "RwLock<Vec<String>>"], size=14, bold_first=True, sw=3),
          mech(70, 30, "read"), mech(130, 30, "read"), mech(190, 30, "read"),
          arrow(210, 70, 245, 70, ""), text(130, 125, "many readers at once", 12, italic=True),
          mech(600, 30, "write", busy=True), arrow(580, 70, 455, 70, "waits for no readers", lx=517, ly=60),
          text(600, 125, "one writer, alone", 12, italic=True)))
b.p("A read-write lock is a traffic light where you ask for a <b>read</b> lock or a <b>write</b> lock. Any number of "
    "readers at once, no waiting: very fast. A write lock waits until all readers are gone and is then exclusive, "
    "like a mutex. For 'build the data, read it a lot, change it sometimes', the RwLock is your saviour.")
b.p("The second idea: <b>lazy initialization</b>. A global must exist before it is used. Constant things (an empty "
    "Vec) are prepared by the compiler. Anything else is built at first use. The video uses the crate "
    + k("once_cell") + " and its " + k("Lazy") + " ('on its way into the standard library'; the old " + k("lazy_static!")
    + " macro is deprecated).")
panel("The list of users", "", filebox("WRITTEN (ws/users/src/main.rs)", "ws/users/src/main.rs"),
      after=k("Lazy::new") + " takes a function, like spawn: it runs on the first access, inside the RwLock's new, so there "
            "is no early race. The background thread is never joined: it loops for ever and dies when main ends.")
panel("Typing names, with a stopwatch", "The runner typed Herbert, Fred and q with pauses and wrote down the second each "
      "line arrived:", outbox("ws_users"),
      after="Herbert was typed at 1.0 s, but the prompt came back only at 3.0 s. The reader keeps " + k("users")
            + ", its read guard, to the end of the loop body, so it holds the lock through its 3-second nap. The clerk "
            "waits at the board while the reader sleeps in front of it.")
panel("The reader steps away before his nap", "The print in its own block, so the guard ends before the sleep:",
      filebox("WRITTEN (ws/users/src/bin/fixed.rs, the thread)", "ws/users/src/bin/fixed.rs", (20, 29)),
      outbox("ws_users_fixed"),
      after="Now the prompt is back at once (1.0 s, 4.5 s). Chapter 12's rule, used here: hold a lock as briefly as "
            "you can.")
panel("The road today: no crate needed", "Rust 1.80 (2024) put " + k("LazyLock") + " into the standard library:",
      filebox("WRITTEN (sh_users_lazylock.rs)", "sh_users_lazylock.rs"), outbox("sh_users_lazylock"))

# ============================================================================== CH 12  2.11
chap(12, "Locked out, sealed in", "video 2.2.12 · 2.11 Deadlocks, Panics and Poisoning (18:28)",
     "Arun locked the parts cage, put the key in his pocket, and then stood at the cage door waiting for the key. "
     "He was still standing there at lunch. 'Rustpur's inspector stops races,' said the Old Mechanic. 'He does not stop "
     "a man from waiting for himself.'")
b.raw(svg(700, 130,
          box(260, 15, 180, 100, ["CAGE", "locked by", "Arun"], size=14, bold_first=True, sw=3),
          mech(120, 30, "Arun, again", busy=True), arrow(150, 65, 255, 65, "lock() ... waits"),
          key(560, 65, 1.0, "the key: in Arun's pocket")))
panel("A deadlock", "Lock the same mutex twice in one thread:", filebox("WRITTEN (sh_deadlock.rs)", "sh_deadlock.rs"),
      outbox("sh_deadlock"),
      after="'If I came back in a week it would still be running.' The compiler warns about the unused name, never "
            "about the deadlock. Rust protects you from data races, not from freezing your own program.")
b.table(["Way out", "How", "In the story"], [
    ["a scope", k("{ let lock = ...; }") + ": the lock opens when the block ends", "leave the cage, then come back"],
    ["try_lock", "ask 'can it be my turn now?': Ok(guard) or Err, never waits", "look through the window first"],
    [k("std::mem::drop(lock)"), "open it now, as if it left scope; the name is gone", "hand the key back at once"],
])
panel("Looking through the window", "The video tried " + k("try_lock") + " on a local mutex:",
      filebox("WRITTEN (sh_trylock_local.rs)", "sh_trylock_local.rs"), outbox("sh_trylock_local"),
      after="On Rust 2024 it builds and says No lock: the cage is still held by " + k("_lock") + ". The video hit an error "
            "here, and the 2021 edition still does:")
panel("The same file on the 2021 edition", "", outbox("sh_trylock_local2021"),
      after="He made the mutex a " + k("static") + " to get past it. The 2024 edition shortened how long the temporaries of "
            "an " + k("if let") + " and of a block's last expression live, so the local version works today.")
panel("Hand the key back first", "", filebox("WRITTEN (sh_drop.rs)", "sh_drop.rs", (5, 14)), outbox("sh_drop"),
      after="Without the drop (the same file with " + k("let _lock") + ", sh_trylock.rs) it prints: " + E(b.out_text("sh_trylock"))
            + ". A common case: you hold a read lock and need a write lock; drop the read lock first.")
b.p("Now the accident. A thread that holds a lock <b>panics</b>. Usually only that thread ends, not the program (good "
    "for servers: fail the task, not the server). But the data in the cage may be half-changed, so Rust <b>poisons</b> "
    "the mutex: every later lock returns an error. 'Bad data is always worse than no data.'")
b.raw(svg(700, 120,
          box(250, 10, 200, 100, ["CAGE", "SEALED", "poisoned"], size=15, bold_first=True, sw=3),
          cross(425, 25, 12), mech(120, 30, "fainted inside"), arrow(460, 60, 560, 60, "lock() = Err"),
          text(620, 64, "PoisonError", 13, mono=True)))
b.mentor("A poisoned mutex is a data block whose 'valid' bit was cleared because the task writing it faulted half "
         "way. The values are still there; whether to trust them is the engineer's decision.", PLC)
panel("The poisoner", "", filebox("WRITTEN (sh_poison.rs)", "sh_poison.rs"), outbox("sh_poison"),
      after="The join says the thread crashed (" + k("Err(Any { .. })") + "); the lock says the cage is poisoned. Annoying "
            "when the thread only read, but Rust cannot know that. The " + k("parking_lot") + " crate has locks without "
            "poisoning.")
panel("Getting the parts out anyway", "", filebox("WRITTEN (sh_recover.rs, main)", "sh_recover.rs", (11, 20)),
      outbox("sh_recover"),
      after=k("unwrap_or_else") + " runs the closure when the lock fails; " + k("into_inner()") + " hands over the data you "
            "can no longer fully trust: 3 + 1 = 4, the poisoner's change is there. Save what matters, then fix the program.")
b.mentor("Lock, do the work (or copy the data out), unlock, as fast as you can. Never lock twice in the same scope. "
         "The compiler will not warn you.")

# ============================================================================== CH 13  2.12
chap(13, "The sorting rack", "video 2.2.13 · 2.12 Sharing Data with Lock-Free Structures (7:23)",
     "Instead of one cage, the stores had a rack with many small doors, one per bin. 'Two mechanics only meet if they "
     "want the same bin,' said the Old Mechanic. 'And nobody has to think about keys: the rack does it.'")
b.p(k("Lazy<RwLock<Vec<...>>>") + ": long type names. Interior mutability turns it round: a structure with the lock "
    "inside and plain methods outside. " + k("DashMap") + " (and DashSet) from crates.io: a map you use like a HashMap "
    "from many threads, no visible locking, 'mature and very fast'. Also: the " + k("crossbeam") + " crate.")
b.raw(svg(700, 140,
          box(170, 10, 360, 120, [], sw=3), text(350, 32, "DashMap: shards, each with its own lock", 13, weight="bold"),
          *[box(185 + j * 85, 45, 75, 70, [f"shard {j}"], size=12) for j in range(4)],
          mech(80, 40, "thread 7", busy=True), arrow(105, 70, 182, 80),
          mech(620, 40, "thread 42", busy=True), arrow(595, 70, 518, 80)))
panel("A hundred mechanics counting their own visits", "", filebox("WRITTEN (ws/dash/src/main.rs)", "ws/dash/src/main.rs"),
      outbox("ws_dash"),
      after=k("get_mut") + " gives mutable access to one entry with no lock in sight; if the key is not there yet, "
            + k("insert") + ". Printed after 2 s, while the threads keep adding (the printout is cut here). Printing the "
            "static shows its wrapper: " + k("Lazy { cell: OnceCell(...) }") + ". DashMap is version 6 today; the video used 5.")
panel("Arun asks the rack how many bins are in use", "A teacher's check: the same 100 threads, and the main thread asks "
      + k("len()") + " four times:", outbox("ws_count"),
      after="Each answer took 7 to 13 seconds. DashMap is not lock-free inside: every shard has its own read-write lock, "
            "and 100 threads that never rest keep the doors busy. On this PC's 12 cores that is chapter 2's warning: far "
            "more busy threads than cores. The right tool for many threads touching different keys; not a free lunch.")

# ============================================================================== CH 14  2.13
chap(14, "The rest room", "video 2.2.14 · 2.13 Parking Threads (7:13)",
     "Ten mechanics sat in the rest room, asleep on the bench. The yard manager did not even look at them. When there "
     "was work, the foreman tapped one on the shoulder; he got up, did one round, and lay down again.")
b.raw(svg(700, 140,
          box(10, 10, 470, 120, [], dash=True, sw=2), text(245, 124, "REST ROOM: parked threads", 13, weight="bold"),
          *[mech(45 + j * 47, 52, str(j), busy=(j == 3), size=11) for j in range(10)],
          mech(600, 52, "foreman", busy=True), arrow(585, 36, 192, 30, "unpark(3)", lx=400, ly=24)))
b.p("A thread can only park <b>itself</b> (" + k("thread::park()") + "); anyone holding its handle can wake it ("
    + k("handle.thread().unpark()") + "). Inside it is a condition variable: the OS ignores the thread until the signal. "
    + k("park_timeout") + " wakes by itself after a time, but unlike sleep it can be woken early. A thread parked and "
    "forgotten is gone: joining it may hang for ever.")
panel("Wake the one you name", "", filebox("WRITTEN (pk_park.rs)", "pk_park.rs", (7, 40)), outbox("pk_park"),
      after="First use of " + k("parse::<usize>()") + " in the course: it returns a Result, a number or not. usize "
            "because a Vec is indexed by usize. 3 and 7 woke; blah is not a number and 42 is out of range, so nothing "
            "happened. Threads made up front, asleep until there is work: the beginning of a thread pool.")
b.mentor("An event task: configured, idle, and started only when its trigger arrives. Parking is that, built by "
         "hand.", PLC)

# ============================================================================== CH 15  2.14
chap(15, "The pneumatic tube", "video 2.2.15 · 2.14 Sending Data Between Threads with Channels (8:34)",
     "From the office a pneumatic tube ran to one mechanic's bench. Anyone in the office could post a slip into it; only "
     "the bench at the end could take slips out. 'When the slip goes into the tube,' said the Old Mechanic, 'it is not "
     "yours any more. It belongs to the man at the end.'")
b.raw(svg(700, 140,
          mech(50, 20, "tx"), mech(50, 85, "tx.clone()", size=10),
          line(80, 50, 150, 70), line(80, 105, 150, 75), box(150, 55, 420, 30, [], r=15, sw=3),
          text(360, 75, "mpsc channel: SayHello, SayHello, ..., Quit", 12, mono=True),
          arrow(572, 70, 600, 70), mech(640, 40, "rx: one bench", busy=True)))
b.p("Rust's standard channel is <b>mpsc</b>: multi-producer, single-consumer. Many senders, one receiver (more: the "
    + k("crossbeam") + " crate). Unlike Go, a channel is strongly typed: one type per channel; an enum carries several "
    "kinds of message. No explicit close: when nothing refers to the channel any more, it is gone (drop, like a mutex guard).")
panel("Ten hellos and a quit", "", filebox("WRITTEN (ch_channel.rs)", "ch_channel.rs"), outbox("ch_channel"),
      after=k("mpsc::channel::<Command>()") + " gives the pair (tx, rx) as a tuple ('I always have to look up which "
            "comes first'). " + k("recv()") + " gives Ok(message), or Err when the channel is gone; " + k("while let") + " keeps "
            "going while the pattern matches. A waiting recv parks the thread: almost no CPU. The main thread's 'Sending "
            "quit' came first: it was faster than the worker.")
panel("A second bench at the end of the tube?", "", filebox("WRITTEN (ch_rxclone.rs)", "ch_rxclone.rs", (3, 9)),
      outbox("ch_rxclone"),
      after="Senders clone; the receiver does not: one end, one bench.")
b.p("Moving data into a channel moves ownership along. A pipeline passes ownership from stage to stage and the memory "
    "model never gets in the way. References are possible, but 'a good way to tie yourself in knots'. The same data "
    "down several channels: " + k("Arc") + " (Module 4).")
b.mentor("A message queue between two tasks: the producer posts, the consumer takes in order, and nobody shares "
         "a variable.", PLC)

# ============================================================================== CH 16  2.15
chap(16, "The sealed instruction box", "video 2.2.16 · 2.15 Sending Functions to Worker Threads (13:57)",
     "The office stopped sending slips that said what to do. It sent sealed boxes instead, each with the instructions "
     "inside. The mechanic did not need to know any job in advance: open the box, do what it says, wait for the next.")
b.raw(svg(700, 130,
          box(10, 30, 150, 70, ["job: closure,", "fn, or loop"], size=13),
          arrow(162, 65, 230, 65, "Box::new"), box(235, 30, 150, 70, ["sealed box", "Job"], size=13, bold_first=True, sw=3),
          arrow(387, 65, 470, 65, "tube"), mech(520, 35, "worker: job()", busy=True)))
b.p("The building block of thread pools (Rayon, crossbeam, and next module's async). A <b>type alias</b> names the "
    "long type once: " + k("type Job = Box<dyn FnOnce() + Send + 'static>;"))
b.table(["Piece", "Meaning"], [
    [k("Box"), "a smart pointer: never null, points at the heap, frees what it holds when it goes out of scope"],
    [k("FnOnce()"), "a function you run once and do not keep"],
    [k("Send"), "safe to hand to another thread (most types are)"],
    [k("'static"), "holds nothing that can go away: 'static should really be named immortal'"],
])
panel("Four ways to make a job", "", filebox("WRITTEN (ch_jobs.rs)", "ch_jobs.rs"), outbox("ch_jobs"),
      after="A closure in a variable, a closure with a loop, a plain function, a closure written straight into the box "
            "('a song from the 80s'). All four ran. Then the worker waited for more jobs: " + k("tx") + " still exists, so the "
            "tube is open and " + k("join") + " waits for ever ('which it will never be'). The fix from chapter 15:")
panel("Close the tube", "", filebox("WRITTEN (ch_jobs_drop.rs, the end)", "ch_jobs_drop.rs", (27, 31)),
      outbox("ch_jobs_drop"))
panel("Back to orders: Run or Quit", "", filebox("WRITTEN (ch_commands.rs)", "ch_commands.rs"), outbox("ch_commands"),
      after="An enum variant can carry the box: " + k("Command::Run(Job)") + ". Now the worker can run jobs and also be "
            "told to stop. About thirty lines: a primitive job queue. A real one queues jobs for the next free thread, "
            "keeps the backlog from growing for ever, and decides what happens to the results. Send and Sync are still "
            "checked: 'no high-wire act without the safety net'.")

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, this PC)", "Ch"], [
    [k("chunks(N_THREADS)") + ": 'eight chunks'", "625 chunks of 8, so 625 threads; " + k("chunks(len.div_ceil(8))") + " gives 8", "6, 8"],
    ["the footgun compiles with warnings", "edition 2024: reading a " + k("static mut") + " is a compile error", "9"],
    ["release mode can hide bugs", "seen here: release printed 1,100,000 twice, debug never did", "9"],
    ["once_cell's Lazy", k("std::sync::LazyLock") + " in the standard library since 1.80", "11"],
    ["the users list is 'very efficient'", "the reader holds its read lock through its 3 s nap: each write waits up to 3 s", "11"],
    ["try_lock on a local: 'does not live long enough'", "edition 2024 compiles it; edition 2021 still gives E0597", "12"],
    ["DashMap 5, 'lock-free'", "DashMap 6; inside, sharded read-write locks: len() waited 7-13 s under 100 busy threads", "13"],
    ["the job worker 'will never' finish", "true: it hangs until " + k("tx") + " is dropped", "16"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">Dusk</div><h1>Handing over to the night</h1>'
      '<p class="story">At dusk the foreman gathered the crew. They had hired, waited, shared the cage and the board, '
      "slept in the rest room and passed boxes down the tube. 'Tonight,' he said, 'we put it together: a job board, a "
      "crew that wakes when the bell rings, fixed bays and urgency tags, and an agency that does all of it for us.' That "
      "is The Night Shift. Arun looked at the printer in the corner. 'My machine's servo loop,' he said, 'is a mechanic "
      "who must never wait at a cage.'</p></div>")
b.table(["rcnc, stage S5 (the servo thread)", "From today"], [
    ["a 1 ms cycle thread moves the axes", "spawn, join, the builder's name (ch 3, 7)"],
    ["pins as atomics (how HAL pins behave)", "the clicker: AtomicI32, load, fetch_add (ch 9)"],
    ["shared status; 'no locks in the realtime loop'", "the cage and the notice board, and what waiting costs (ch 10-12)"],
    ["a command queue into the motion thread", "the tube and the sealed box (ch 15, 16)"],
])
b.wisdom("Many hands are fast only when no two hands hold the same part, and nobody waits for himself.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.table(["Word", "In one line", "Ch"], [
    ["fearless concurrency", "data races become compile errors", "1"],
    ["system thread", "an operating-system thread inside your process", "2"],
    ["stack / heap", "each thread's own memory / memory shared by all threads", "2"],
    ["preemptive scheduling", "the OS decides when each thread runs", "2"],
    ["embarrassingly parallel", "the same work on many independent items", "2"],
    ["main thread", "the thread that starts and ends the program", "3"],
    ["spawn / JoinHandle / join", "start a thread / your grip on it / wait for it and get its result", "3"],
    ["closure / move", "an inline function / hand the captured values over to it", "4"],
    ["chunks / chunks_exact", "slices of n items / all exactly n", "6"],
    ["to_owned", "make an owned copy from a borrowed slice", "6"],
    ["const", "a fixed value; always needs a type", "6"],
    ["thread::Builder", "name, stack size, then spawn", "7"],
    ["thread::current", "who am I: id, name", "7"],
    [E("turbofish ::<T>"), "tell a function which type to use", "7"],
    ["thread::scope / s.spawn", "threads that all finish before the scope ends, and may borrow", "8"],
    ["static / static mut", "one global value / a global you may change (needs unsafe)", "9"],
    ["data race", "unsynchronized threads losing each other's writes", "9"],
    ["unsafe", "'rethink what you are doing'", "9"],
    ["atomic / fetch_add / load", "an indivisible number / add and return the old value / read", "9"],
    ["Ordering::Relaxed / SeqCst", "no ordering promise / one order for all threads", "9"],
])
b.table(["Word", "In one line", "Ch"], [
    ["interior mutability", "changing what is inside without mut on the outside", "9"],
    ["Mutex / lock / guard", "one at a time / wait for your turn / the unlocked access that relocks on drop", "10"],
    ["contention", "threads waiting for the same lock", "10"],
    ["RwLock / read / write", "many readers or one writer", "11"],
    ["lazy initialization", "build a global on first use (Lazy, LazyLock)", "11"],
    ["Duration / sleep", "a span of time / pause this thread", "11"],
    ["deadlock", "waiting for a lock that will never open", "12"],
    ["try_lock", "take the lock only if it is free now", "12"],
    ["std::mem::drop", "end a value now; a guard unlocks", "12"],
    ["panic / poisoning", "a thread crashes / its mutex is marked untrustworthy", "12"],
    ["unwrap_or_else / into_inner", "handle the error with a closure / take the poisoned data", "12"],
    ["DashMap / shard", "a concurrent map / one separately locked part of it", "13"],
    ["park / unpark / park_timeout", "sleep until woken / wake it / with a time limit", "14"],
    [E("parse::<usize>"), "text to a number, as a Result", "14"],
    ["mpsc / channel / tx / rx", "many senders one receiver / the pipe / the send end / the receive end", "15"],
    ["while let", "loop while the pattern matches", "15"],
    ["type alias", E("type Job = Box<dyn FnOnce() + Send + 'static>"), "16"],
    ["Box / dyn FnOnce / Send / 'static", "heap pointer / any run-once function / may cross threads / lives for ever", "16"],
])

b.render(HERE / "day_shift_story.html", (HERE.parents[2] / "books" / "5_foundations_2_day_shift.pdf"), pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", (HERE.parents[2] / "books" / "5_foundations_2_day_shift.pdf"))
