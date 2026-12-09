"""The Parking Lot: Book 10. Foundations Module 4, lessons 4.0-4.5 (why no memory management yet, unsafe,
low-level memory, Drop and RAII, reference counting, lifetimes).

Source: the captured videos 2.4.1-2.4.6 (every detail in notes.md). Every output box is a real run:
python notes/book/f4a/code/ws_run.py. Build: python notes/book/f4a/book.py
"""
import html
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, bus, car, cross, key, lines, svg, text, tick, truck  # noqa: E402

b = Book("The Parking Lot - Foundations 4.0-4.5", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "10_foundations_4_parking_lot.pdf"


def k(s):
    return f"<code>{E(s)}</code>"


def filebox(label, rel, keep=None):
    rows = (HERE / "code" / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if keep:
        rows = rows[keep[0] - 1:keep[1]]
    return f'<div class="lbl">{E(label)}</div><div class="code">{E(chr(10).join(rows))}</div>'


def src(label, rel, keep=None):
    return filebox(f"WRITTEN ({label})", "ws/" + rel, keep)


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
    b.chapter(f"The Parking Lot · Chapter {n}", title, video, story)


# ---- drawings: the lot, a bay ticket, the workbench ------------------------------------------------------------
def bays(x, y, n, w=60, h=70, filled=(), labels=None):  # a row of parking bays, some taken (hatched)
    s = ""
    for i in range(n):
        xx = x + i * w
        s += f'<rect x="{xx}" y="{y}" width="{w}" height="{h}" fill="{"url(#hatch)" if i in filled else "#fff"}" stroke="#000" stroke-width="2"/>'
        s += text(xx + w / 2, y + h + 15, labels[i] if labels else f"bay {i + 1}", 11)
    return s


def ticket(x, y, lab, w=90):  # a paper ticket with a hole
    return (f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="4" fill="#fff" stroke="#000" stroke-width="2" stroke-dasharray="4,2"/>'
            f'<circle cx="{x + 10}" cy="{y + 17}" r="4" fill="#fff" stroke="#000" stroke-width="1.5"/>'
            + text(x + w / 2 + 6, y + 22, lab, 12, mono=True))


def bench(x, y, w=170, items=()):  # the workbench: a small table, things stacked on it
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="12" fill="#000"/>'
         f'<rect x="{x + 8}" y="{y + 12}" width="8" height="46" fill="#000"/>'
         f'<rect x="{x + w - 16}" y="{y + 12}" width="8" height="46" fill="#000"/>')
    for i, it in enumerate(items):
        s += box(x + 20, y - 26 - 24 * i, w - 40, 22, [it], size=11, r=3)
    return s


def mech(x, y, lab="", size=11):  # the mechanic figure of Books 7-9
    s = (f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x-11}" y="{y+11}" width="22" height="26" rx="5" fill="#fff" stroke="#000" stroke-width="2"/>')
    return s + (text(x, y + 52, lab, size) if lab else "")


def cat(x, y, lab=""):  # a sitting cat, line art
    s = (f'<ellipse cx="{x}" cy="{y + 22}" rx="16" ry="18" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<circle cx="{x}" cy="{y}" r="11" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<path d="M{x-10},{y-5} L{x-8},{y-17} L{x-2},{y-10} M{x+10},{y-5} L{x+8},{y-17} L{x+2},{y-10}" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<path d="M{x+15},{y+32} Q{x+32},{y+30} {x+28},{y+10}" fill="none" stroke="#000" stroke-width="2"/>')
    return s + (text(x, y + 56, lab, 12, weight="bold") if lab else "")


b.raw("<style>.out { overflow-wrap: anywhere; } .scene { break-inside: avoid; }</style>")

# ============================================================================== COVER
b.cover("The Parking Lot",
        "Where the yard keeps its vehicles, who clears the bays, and how long a ticket is good for "
        "(Ultimate Rust Foundations, Module 4, lessons 4.0 to 4.5)",
        svg(700, 290,
            bench(20, 150, 170, ["i32", "bool", "u8"]), text(105, 235, "the workbench (stack)", 13, weight="bold"),
            bays(250, 40, 6, 70, 80, filled=(0, 2, 3)), text(460, 30, "the lot (heap)", 14, weight="bold"),
            truck(255, 55, 0.36, ""), car(395, 62, 0.45, ""), bus(465, 60, 0.36, ""),
            ticket(260, 170, "bay 3"), arrow(330, 168, 395, 125, "", dash=True),
            mech(480, 175, "the lot office"),
            text(350, 275, "the yard has used its land for nine books; today we look at the ground under it", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the gate opens</div><h1>How to read this story</h1>'
      '<p class="story">For nine books the yard parked trucks, cars and buses wherever it needed them and never once '
      "asked who cleared the bays afterwards. 'Today,' said the Old Mechanic, 'we walk the lot. Where things are kept, "
      "who hands out the bays, the key that lets you reach past the guard rail, the checkout that clears a bay by "
      "itself, the sign-out board for the one crane everybody needs, and the date on every parking ticket.' This "
      "story is lessons 4.0 to 4.5, the first half of the memory module.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["the workbench next to the mechanic: small, in order", "the stack", "the local variables of a function block"],
    ["the big parking lot", "the heap", "(a PLC has none: every DB is fixed at download)"],
    ["the lot office that hands out bays", "the allocator: " + k("alloc") + " / " + k("dealloc") + ", libc " + k("malloc") + " / " + k("free"), "the memory manager of the runtime"],
    ["a bay ticket with the bay number", "a pointer " + k("*mut T"), "POINTER TO / an address"],
    ["the override key: 'I know what I am doing'", k("unsafe"), "the key switch that bypasses an interlock"],
    ["check-in and checkout of a vehicle", "constructor " + k("new") + " and the " + k("Drop") + " trait", "the entry and exit actions of a step"],
    ["the valet ticket that returns the car itself", "a smart pointer, " + k("Box"), "(the runtime frees it for you)"],
    ["the sign-out board of the one crane", k("Rc") + " (and " + k("Arc") + " for many bays at once)", "a shared resource with a user counter"],
    ["the crane's key box", k("Mutex") + " inside an " + k("Arc"), "a semaphore / lock bit"],
    ["the sign-out sheet checked on the spot", k("RefCell"), "a runtime plausibility check"],
    ["the date on a parking ticket", "a lifetime " + k("'a"), "a REFERENCE TO that must not outlive its target"],
])

# ============================================================================== CH 1  4.0
chap(1, "Nobody has paid for the land yet", "video 2.4.1 · 4.0 Why Haven't We Manually Managed Any Memory Yet? (3:41)",
     "Ask people about Rust and they say two things: the syntax is scary, and 'a systems language, so you must manage "
     "the memory yourself'. Arun looked back over nine books. Trucks had come and gone, files had been opened and "
     "closed, locks taken and given back. 'I never once cleared a bay,' he said. 'Then who did?'")
b.raw(svg(700, 150,
          box(20, 20, 200, 110, ["What the yard used", "without thinking"], size=14, bold_first=True),
          arrow(222, 75, 300, 75, ""),
          box(305, 10, 380, 130, [], size=12),
          lines(320, 34, ["'static: a lifetime that never ends ('immortal')",
                          "Box<dyn Error>: any error in a box (then anyhow)",
                          "pinning: Box::pin and helper crates",
                          "impl Trait: 'something that can do this'",
                          "unsafe: once, as how NOT to do it",
                          "Drop: closed every lock, file and channel"], size=12, anchor="start", gap=20)))
b.p("And yet there is no garbage collector. The first half of this module looks under the ground: what really happens, "
    "why Rust can let you write friendly code without the allocation details, and that you can still go down to "
    "C level, even to assembly, when you need it.")
b.mentor("Web servers, command-line tools, a GUI app, a game: you never manage memory for those. The defaults are good "
         "and fast. The hard part lives in the low-level libraries; Rust hides it from you, but never locks you out.")
b.mentor("A PLC programmer never thinks about memory either: every data block is sized at download and never moves. "
         "Rust gives you the same calm with a heap that grows and shrinks.", PLC)

# ============================================================================== CH 2  4.1
chap(2, "The override key", "video 2.4.2 · 4.1 The unsafe Keyword (9:05)",
     "Every bay in the lot has a guard rail with a number board. Ask for bay 20 in a row of five and the rail "
     "stops you with a sign: there is no bay 20. Behind the office hangs a key that opens the rail without "
     "checking. 'Using it means: I know what I am doing,' said the Old Mechanic. 'And the next inspector will look "
     "there first.'")
b.raw(svg(700, 170,
          bays(20, 20, 5, 56, 60, labels=["0", "1", "2", "3", "4"]),
          text(160, 125, "my_vec: five bays, numbered 0 to 4", 12, italic=True),
          box(340, 10, 160, 40, ["my_vec[20]"], size=13, mono=True), arrow(500, 30, 560, 30, ""),
          box(565, 10, 125, 40, ["STOP: panic"], size=13, bold_first=True),
          box(340, 62, 160, 40, ["my_vec.get(20)"], size=13, mono=True), arrow(500, 82, 560, 82, ""),
          box(565, 62, 125, 40, ["None"], size=13, mono=True),
          box(340, 114, 160, 40, ["get_unchecked(20)"], size=13, mono=True), arrow(500, 134, 560, 134, ""),
          box(565, 114, 125, 40, ["anything at all"], size=12, dash=True),
          key(280, 120, 0.8, "")))
panel("The rail checks the number", "", src("unsafe_demo/src/main.rs", "unsafe_demo/src/main.rs"), outbox("unsafe_index"),
      after="Rust put a quick check before the read. Out of range is a clean stop with a message, not a read past the end "
            "of the row. In C or C++ the default is a crash in a fireball, undefined behaviour, maybe a security hole; "
            "the safe check exists there too, but you must ask for it. Rust is safe by default.")
panel("Ask first", "", src("unsafe_demo/src/bin/get.rs", "unsafe_demo/src/bin/get.rs", (2, 9)), outbox("unsafe_get"),
      after="The video says get returns an error when the slot is not there; it hands back an Option: " + k("Some")
            + " with a reference, or " + k("None") + ".")
panel("The key: no check at all", "", src("unsafe_demo/src/bin/unchecked.rs", "unsafe_demo/src/bin/unchecked.rs", (2, 10)),
      outbox("unsafe_unchecked"),
      after="Saves the tiny cost of the check. Only for when you really, really need the speed and are sure the slot exists.")
panel("No key, no entry", "", gate_says("unsafe_no_block"),
      after="Unsafe code runs only inside an " + k("unsafe { }") + " block or an " + k("unsafe fn") + ". That is "
            "the point: anyone reading the code sees exactly where the dragons are.")
panel("Even inside an unsafe fn", "Edition 2024, not in the video:", gate_says("unsafe_fn_body"),
      after="An " + k("unsafe fn") + " warns its callers. Its own body is safe by default again: each unsafe call still "
            "gets its own block, so the dangerous line stays visible.")
panel("Write down why", "A public unsafe function in a library:", gate_says("unsafe_safety_doc"),
      src("safety_doc_ok/src/lib.rs", "safety_doc_ok/src/lib.rs", (2, 9)), outbox("unsafe_safety_ok"),
      after="The video says clippy warns about an unsafe fn; the warning it really gives is this one: the doc comment "
            "needs a " + k("# Safety") + " heading. Say why: you talk to C (Rust cannot prove outside code safe), or "
            "you do something clever for speed. Then reviewers can accept it, or ask for the benchmark.")
b.table(["When you meet unsafe", "What to do"], [
    ["in a library you read", "normal: every program calls the operating system, which Rust cannot prove safe"],
    ["in a colleague's code", "no fire alarm: it is a claim to know what they do, and the spot for an expert review"],
    ["when you think you need it", "first look for a well-respected crate that already did it (more eyes on it)"],
    ["when you really need it", "keep it small and local, write # Safety, test hard, wrap it in a safe interface"],
])
b.mentor("Premature optimisation is the root of most security vulnerabilities. Benchmark, test, profile, find the one "
         "hot spot. Use the key there, and nowhere else.")
b.mentor("The key switch that bypasses a door interlock: allowed, logged, and the first place the inspector looks after "
         "an accident. A forced output in the PLC carries the same warning sign.", PLC)

# ============================================================================== CH 3  4.2
chap(3, "The workbench and the lot", "video 2.4.3 · 4.2 Low-Level Memory Management (7:14)",
     "Next to every mechanic stands a small workbench: things go on top and come off the top, in order, and it fills up "
     "fast. Behind the yard lies the big lot. To park there you go to the lot office and ask for a bay; you get a "
     "ticket with the bay number. 'When you leave,' said the Old Mechanic, 'you hand the ticket back. Forget it, and "
     "one day the lot is full of bays that nobody uses.'")
b.raw(svg(700, 200,
          bench(20, 120, 190, ["n: i32 = 5", "flag: bool", "main's frame"]), text(115, 200, "stack: small, in order", 12, weight="bold"),
          mech(330, 110, "lot office"), text(330, 182, "(the allocator)", 11, italic=True),
          arrow(230, 125, 315, 125, "ask: 4 bytes", lx=270, ly=115), arrow(345, 125, 420, 90, "", dash=True),
          bays(420, 50, 4, 64, 70, filled=(1,), labels=["", "0x...eb0", "", ""]),
          text(548, 40, "heap: big, any order", 12, weight="bold"),
          ticket(420, 150, "*mut i32"), arrow(512, 165, 548, 122, "", dash=True),
          text(600, 190, "free / dealloc = hand the ticket back", 12, italic=True)))
panel("Too much for the workbench", "Not in the video. Two programs, the same 2 MB:",
      src("memory/src/bin/stack_full.rs", "memory/src/bin/stack_full.rs", (2, 6)), outbox("mem_stack_full"),
      src("memory/src/bin/heap_fine.rs", "memory/src/bin/heap_fine.rs", (2, 5)), outbox("mem_heap_fine"),
      after="The first program died before its first line printed: main's whole workbench space is taken when main "
            "starts. The video says the stack is 64K on Linux; the real size depends on the system (about 1 MB for "
            "main on Windows, 8 MB on Linux, 2 MB for a thread Rust spawns). Big things belong in the lot: a Vec.")
b.p("When would you ask the lot office yourself? Hardware that writes into memory, an embedded board where you do it "
    "the hard way. 'Not code I expect you to write,' says the video: only to see what happens underneath.")
panel("Renting a bay the C way, then the Rust way", "", src("memory/src/main.rs", "memory/src/main.rs", (2, 32)),
      outbox("mem_alloc"),
      after="libc is the C standard library nearly every platform has; " + k("malloc") + " returns a pointer or null "
            "(the dreaded null pointer: safe Rust has none, code talking to C cannot avoid it). Rust's own " + k("alloc")
            + " needs a " + k("Layout") + ": the size and the alignment, like a bay's size and where its lines are painted "
            "(a 16-bit value often sits on a 32- or 64-bit boundary). It hands back raw bytes, " + k("*mut u8") + ". "
            "Look at the two addresses: the same bay. The ticket " + k("free") + " handed back was given out again.")
b.raw(svg(700, 120,
          box(20, 20, 200, 80, ["forget free / dealloc"], size=14, bold_first=True), arrow(222, 60, 290, 60, ""),
          bays(295, 20, 6, 50, 60, filled=(0, 1, 2, 3, 4, 5), labels=["", "", "", "", "", ""]),
          text(445, 108, "every bay taken, none in use: a memory leak, the program slows to a crawl", 12, italic=True)))
b.mentor("Rust does no magic. A Vec holds a pointer and asks the same office, all the way down to the operating "
         "system. What Rust adds is the next chapter: a checkout you cannot forget.")
b.mentor("A PLC has no lot office: every DB has its size at download. That is why a PLC never leaks, and why it cannot "
         "grow a list at run time.", PLC)

# ============================================================================== CH 4  4.3
chap(4, "Check-in and checkout", "video 2.4.4 · 4.3 The Drop Trait & RAII (17:08)",
     "Every vehicle that enters the yard is checked in at the gate: same form, same steps. And when it leaves, the bay "
     "is cleared by itself, whether the driver remembers or not. 'The check-in is the constructor,' said the Old "
     "Mechanic. 'The checkout is Drop. Together they have a long name from C++: resource acquisition is "
     "initialisation. RAII.'")
panel("Watch the gate log", "", src("drop_demo/src/main.rs", "drop_demo/src/main.rs", (2, 42)), outbox("drop_life"))
b.raw(svg(700, 210,
          text(20, 20, "time ->", 12, anchor="start", italic=True),
          box(20, 30, 660, 30, [], r=3), text(30, 50, "main", 12, anchor="start", weight="bold"),
          box(90, 70, 110, 30, ["{ y = 2 }"], size=11, r=3), text(145, 116, "scope ends: Dropping 2", 11),
          box(230, 70, 110, 30, ["borrow_me(&x)"], size=11, r=3, mono=True), text(285, 116, "nothing dropped", 11),
          box(370, 70, 110, 30, ["move_me(x)"], size=11, r=3, mono=True), text(425, 116, "x ends inside: Dropping 1", 11),
          box(510, 70, 160, 30, ["HasDroppables(4)"], size=11, r=3, mono=True), text(590, 116, "main ends: Dropping 4", 11),
          car(40, 135, 0.4, ""), text(70, 190, "1", 13, weight="bold"),
          truck(370, 135, 0.35, ""), cross(400, 150, 12),
          text(350, 205, "moving hands the vehicle over: it is now move_me's to clear", 12, italic=True)))
b.p("A struct with no Drop of its own (" + k("HasDroppables") + ") still drops what it holds: dropping is transitive. A Vec "
    "drops every item, a Vec of Vecs every one of them. C++ needs four or five constructors (default, copy, "
    "copy-assign, move, move-assign); Rust needs one, and the drop. Only Ctrl+C or kill -9 skip it.")
panel("Close it early, never call drop yourself", "Not in the video:",
      src("drop_demo/src/bin/early_drop.rs", "drop_demo/src/bin/early_drop.rs", (10, 15)), outbox("drop_early"),
      gate_says("drop_call"),
      after=k("drop(a)") + " is " + k("std::mem::drop") + ": it takes the value and ends it. The method itself is "
            "only for Rust to call, once.")
panel("A bad day and a hard stop", "Not in the video:", outbox("drop_panic"), outbox("drop_exit"),
      after="A panic still clears the bays while it unwinds. " + k("std::process::exit") + " walks out of the yard at "
            "once: no checkout runs. That is the same hole as kill -9.")
b.p("Then the video does what nobody needs to do, to see it once: a smart pointer of its own, built on the lot office "
    "of chapter 3.")
panel("A valet ticket that returns the car itself", "", src("drop_demo/src/bin/smart_pointer.rs",
                                                           "drop_demo/src/bin/smart_pointer.rs", (2, 45)),
      outbox("drop_smart"),
      after=k("<T>") + " is a placeholder: any type fits (generics come in Book 11). " + k("new") + " asks for a bay "
            "the size of T, " + k("set") + " writes through the pointer, " + k("get") + " turns it into a normal "
            "reference. The user never wrote a line of cleanup, and the bay was still cleared.")
panel("Rust already wrote it: Box", "", src("drop_demo/src/bin/boxed.rs", "drop_demo/src/bin/boxed.rs", (2, 7)),
      outbox("drop_box"),
      after=k("Box::new(12)") + " is the same valet ticket, written by better experts. Now you also know a Vec: a "
            "pointer to a row of bays up to its capacity, and how many are used. A String is a Vec of bytes. A HashMap and "
            "a VecDeque sit on the same kind of buffer. Boxes all the way down.")
b.table(["Resource", "What its Drop does"], [
    ["a mutex guard", "unlocks the mutex"],
    ["a File", "closes the file handle"],
    ["a network connection", "closes the connection"],
    ["a channel sender", "closes the channel when the last one goes"],
    ["Box, Vec, String", "hands the bays back to the lot office"],
])
panel("Moved means gone", "", gate_says("drop_moved"),
      after="Ownership tells Rust exactly when to clear the bay, so a moved value cannot be touched again. A Box can "
            "never be null either: a pointer that may be missing becomes an " + k("Option") + ".")
b.mentor("Most of the benefit of a garbage collector, without one: track the owner, and the cleanup comes on its own.")
b.mentor("The exit action of a step: when SFC leaves a step, its outputs reset no matter why it left. Drop is that "
         "exit action, written once for the type.", PLC)

# ============================================================================== CH 5  4.4
chap(5, "The crane sign-out board", "video 2.4.5 · 4.4 Reference Counting (18:29)",
     "The yard has one crane and every bay needs it. Nobody owns it alone, and nobody knows who will be the last to "
     "use it. So the crane gets a board: each user adds a mark, each one who is done rubs a mark out. When the last "
     "mark goes, the crane is put away. 'A garbage collector,' said the Old Mechanic, 'but the smallest one there "
     "is: no sweeping, no pauses. Just a number.'")
b.raw(svg(700, 160,
          box(20, 20, 150, 110, ["CRANE", "", "users: 4"], size=14, bold_first=True),
          arrow(172, 60, 260, 30, "clone()", lx=210, ly=34), arrow(172, 75, 260, 75, ""), arrow(172, 90, 260, 120, ""),
          truck(265, 5, 0.3, ""), car(265, 58, 0.35, ""), bus(265, 105, 0.3, ""),
          box(430, 20, 250, 110, [], size=12),
          lines(445, 45, ["clone: users + 1", "a user is dropped: users - 1",
                          "users = 0: the crane is put away", "(one crane, never copied)"], size=12, anchor="start", gap=22)))
panel("Count the marks", "", src("rc_demo/src/main.rs", "rc_demo/src/main.rs", (20, 37)), outbox("rc_count"),
      after="Constructed once, dropped once, at the very end. " + k("Rc::strong_count") + " (added here) shows the board. "
            "The video calls it a tuple of the count and the data; the real Rc also keeps a second count for weak "
            "references, which come later.")
b.p("Two limits, says the video: Rc is not for threads, and it has no lock, so you cannot change the crane through it.")
panel("Rc across threads", "", gate_says("rc_thread"),
      after="For many bays at once: " + k("Arc") + ", the atomic reference count. The number on the board becomes an "
            "atomic (Book 5): changed in one step nobody can interrupt. Very slightly slower; far more common.")
panel("Arc in ten bays", "", src("rc_demo/src/bin/arc_threads.rs", "rc_demo/src/bin/arc_threads.rs", (13, 27)),
      outbox("rc_arc_threads"),
      after="The count is a 64-bit number: you will not run out.")
panel("Changing the crane through Arc alone", "", gate_says("rc_arc_change"),
      after="Arc shares; it does not lock. To change shared data, put a key box inside: a Mutex.")
panel("Arc, then Mutex, then the data", "", src("rc_demo/src/bin/arc_mutex.rs", "rc_demo/src/bin/arc_mutex.rs", (6, 20)),
      outbox("rc_arc_mutex"),
      after="Each run comes in a different order. " + k("Arc<Mutex<SharedData>>") + " is a mouthful, and with many "
            "threads on one big structure they start queueing for the key.")
panel("Put the key box inside the crane", "Interior mutability: the type locks itself; users hold only an Arc.",
      src("rc_demo/src/bin/interior.rs", "rc_demo/src/bin/interior.rs", (4, 31)), outbox("rc_interior"),
      after="Same result, kinder to whoever uses the type: " + k("add") + " takes " + k("&self") + ", the lock is the "
            "type's own business. DashMap (Book 5) works this way.")
b.table(["Marker trait", "Means", "When the compiler says it is missing"], [
    [k("Send"), "may be moved to another thread", "check your logic, or use Arc instead of Rc"],
    [k("Sync"), "may be used from several threads at once", "check your logic, or add a Mutex / RwLock"],
])
panel("Sync, in a real message", "The video says Arc is Send but not Sync. The real rule: an " + k("Arc<T>")
      + " is Send and Sync when T is. Here T is a RefCell, which is not Sync:", gate_says("rc_arc_refcell"),
      after="The compiler works out Send and Sync for every type. You can force them with unsafe; do not.")
b.p("No threads at all, and no wish to pay for a Mutex: " + k("RefCell") + ". Instead of a lock you borrow it, and the "
    "borrow check happens while the program runs.")
panel("RefCell: the sign-out sheet checked on the spot", "", src("rc_demo/src/bin/refcell.rs", "rc_demo/src/bin/refcell.rs", (2, 20)),
      outbox("rc_refcell"))
panel("Two at the sheet at once", "", src("rc_demo/src/bin/refcell_twice.rs", "rc_demo/src/bin/refcell_twice.rs", (4, 12)),
      outbox("rc_refcell_twice"),
      after="It compiled. It stopped at run time: not unsafe (nothing was corrupted), but a crash. Today's message is "
            "'RefCell already borrowed'.")
b.table(["Tool", "Threads", "Change the data", "Speed"], [
    [k("Rc<T>"), "no", "no", "really fast"],
    [k("Arc<T>"), "yes", "no", "really fast, slightly slower"],
    [k("Arc<Mutex<T>>"), "yes", "yes, lock first", "waits for the key"],
    [k("Rc<RefCell<T>>"), "no", "yes, checked at run time", "extremely fast"],
])
b.mentor("Nine times out of ten I want the check when I compile, not when the program crashes. RefCell only when you "
         "are sure.")
b.mentor("A shared resource with a user counter: each request sets a bit, each release clears it, the drive is only "
         "switched off when the count reaches zero.", PLC)

# ============================================================================== CH 6  4.5
chap(6, "The date on the ticket", "video 2.4.6 · 4.5 Lifetimes (17:05)",
     "Two cats live in the yard, Frodo and Bilbo (cats and hobbits are similar creatures, says the video). Each has a "
     "feeder, a little machine that knows which cat it feeds. 'A feeder that points at a cat,' said the Old Mechanic, "
     "'is a ticket with a date on it. It is only good while the cat is there.'")
b.raw(svg(700, 150,
          cat(80, 40, "Frodo"), cat(220, 40, "Bilbo"),
          box(380, 20, 140, 40, ["feeder 1"], size=13), arrow(380, 40, 105, 55, "&'a mut Cat", lx=260, ly=30, dash=True),
          box(380, 85, 140, 40, ["feeder 2"], size=13), arrow(380, 105, 245, 80, "", dash=True),
          box(545, 40, 140, 70, ["'a: as long as", "the cats are", "there"], size=12)))
panel("One borrow: nothing to write", "", src("lifetimes/src/main.rs", "lifetimes/src/main.rs", (3, 15)),
      outbox("life_borrow"),
      after="Years ago every borrow carried a lifetime and the code looked ugly. Today, when it is obvious, the compiler "
            "writes it for you: one borrow in, one out, there is only one place the answer can come from.")
panel("Two borrows in, one out", "Without " + k("'a") + ":", gate_says("life_two_borrows"),
      after="Rust must prove the number you get back still exists. Tie both inputs and the answer to the same " + k("'a")
            + ": the answer lives no longer than the shorter of the two. Inputs that really live differently get "
            + k("'a") + " and " + k("'b") + ". The names are free; longer names are easier to debug.")
panel("A feeder must say how long it is good for", "", gate_says("life_struct"),
      after="A struct that keeps a reference carries a lifetime: " + k("CatFeeder<'a>") + ". No Schrodinger's cat feeder.")
panel("Feeding the cats", "", src("lifetimes/src/bin/cats.rs", "lifetimes/src/bin/cats.rs", (2, 34)), outbox("life_cats"))
panel("On the way there, two stops", "The feeder first held " + k("&'a Cat") + " from " + k("iter()") + ":",
      gate_says("life_cats_iter"), gate_says("life_cats_not_mut"),
      after="To feed it needs " + k("&'a mut Cat") + ", so " + k("iter_mut()") + ", so the list itself must be "
            + k("let mut") + ". The borrow checker ties you in knots, but each knot is real.")
panel("Take a cat away while the feeders point at the cats", "", gate_says("life_cats_remove"),
      after="While a feeder holds a cat, the list cannot change. You would have to drop the feeders before any cat.")
panel("The cat is gone, the feeder is not", "", gate_says("life_cat_dies"),
      after="'Borrowed value does not live long enough': the message everybody dreads when they come from an "
            "object-oriented language. It is the dangling pointer and use-after-free of C and C++, caught before the "
            "program runs. The Mozilla team pulled their hair out over it, then found those exact bugs in their C code.")
panel("His advice: share the cats instead", "Not typed in the video: the Rc way he recommends.",
      src("lifetimes/src/bin/cats_rc.rs", "lifetimes/src/bin/cats_rc.rs", (19, 33)), outbox("life_cats_rc"),
      after="Frodo left the list and was still fed: his feeder holds a share of him. No lifetimes at all. Weak references "
            "(coming later) even let a feeder check whether the cat is still around.")
b.table(["When", "Lifetime to write"], [
    ["one borrow in, maybe one out", "none: the compiler fills it in"],
    ["several borrows in, one out", k("'a") + " (or " + k("'a") + " and " + k("'b") + ") to say which"],
    ["a struct that keeps a reference", k("struct CatFeeder<'a>")],
    ["a value that lives for the whole program", k("'static") + ", and you must prove it"],
])
b.mentor("Avoid structs that keep references, except a parent pointing at its children: you are responsible for them. "
         "Otherwise Rc or Arc. And go top-down: one place creates the cats and knows when they are let go; everything "
         "else borrows.")
b.mentor("A REFERENCE TO in CODESYS can point at a variable that is gone after an online change, and nothing stops "
         "you. Rust's date on the ticket is that check, done before download.", PLC)

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, edition 2024, this PC)", "Ch"], [
    ["get returns an error when the slot is empty", "it returns None (an Option)", "2"],
    ["clippy warns about an unsafe fn that does nothing unsafe", "clippy warns: docs missing a # Safety section", "2"],
    ["(not in the video)", "inside an unsafe fn each unsafe call needs its own unsafe block (warning E0133)", "2"],
    ["the stack is 64K on Linux", "2 MB on the stack: overflow before main's first line; about 1 MB on Windows", "3"],
    ["(not in the video)", "free, then alloc: the same address came back", "3"],
    ["(not in the video)", "a.drop() is refused (E0040); a panic runs Drop, process::exit does not", "4"],
    ["Rc is a tuple: count and data", "plus a weak count", "5"],
    ["Arc is Send but not Sync", "Arc<T> is Send + Sync when T is; RefCell is the part that is not Sync", "5"],
    ["(message not shown)", "two borrow_mut at once: 'RefCell already borrowed', exit code 101", "5"],
    ["(not typed)", "the Rc<RefCell<Cat>> feeders: a cat removed from the list is still fed", "6"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">Closing time</div><h1>What the yard knows now</h1>'
      '<p class="story">That evening Arun walked the lot once more. The workbench was clear, every ticket had come back, '
      "the crane's board read zero and the crane was put away, the cats were fed. 'So that is why I never cleared a "
      "bay,' he said. 'Every vehicle clears its own.' 'Tomorrow,' said the Old Mechanic, 'the shapes of things: "
      "traits and generics, iterators, and why a chain of trucks is so hard to build.'</p></div>")
b.table(["rcnc, stage S7 (bits on the wire)", "From today"], [
    ["unsafe only at the EtherCAT / C boundary, wrapped and documented with # Safety", "ch 2"],
    ["no heap allocation inside the 1 ms cycle: fixed buffers, sized at start-up", "ch 3"],
    ["laser off and drives disabled in Drop when the controller goes away (but not on process::exit)", "ch 4"],
    ["machine status shared with the HMI thread as Arc<Mutex<Status>>, the lock inside the type", "ch 5"],
    ["the controller owns the axes; everything else borrows them (top-down)", "ch 6"],
])
b.wisdom("Know who owns each thing and when it goes. Rust will then clear every bay for you, and refuse every ticket "
         "that has run out.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["garbage collector", "a runtime that finds and frees unused memory (Rust has none)", "1"],
    [k("'static"), "a lifetime that lasts the whole program", "1, 6"],
    [k("unsafe"), "a block or fn where you take responsibility for what Rust cannot check", "2"],
    ["undefined behaviour", "anything may happen: the C/C++ result of a bad read", "2"],
    [k("get_unchecked"), "read a slot with no index check (unsafe)", "2"],
    ["clippy", "Rust's extra lint tool: cargo clippy", "2"],
    [k("# Safety"), "the doc heading that explains why an unsafe fn is safe to call", "2"],
    ["safe interface", "a normal function that hides the unsafe part inside", "2"],
    ["stack", "small, ordered memory for a function's local values", "3"],
    ["heap", "big memory you ask for at run time", "3"],
    ["allocator", "the code that hands out and takes back heap memory", "3"],
    ["libc, " + k("malloc") + ", " + k("free"), "the C library / ask for memory / give it back", "3"],
    ["null pointer", "a pointer to nothing; safe Rust has none", "3"],
    ["pointer " + k("*mut T"), "a raw address in memory", "3"],
    [k("Layout") + ", alignment", "size and boundary of a value in memory", "3"],
    ["memory leak", "memory taken and never given back", "3"],
    ["constructor", "the function that builds a value, by habit " + k("new"), "4"],
    ["destructor, " + k("Drop"), "the code that runs when a value goes away", "4"],
    ["RAII", "resource acquisition is initialisation: the value owns the resource and frees it", "4"],
    ["scope", "the { } block a variable lives in", "4"],
    ["move", "hand ownership to someone else", "4"],
    ["smart pointer", "a pointer that cleans up after itself", "4"],
    [k("Box"), "Rust's smart pointer to one value on the heap", "4"],
    ["capacity", "how many items a Vec has room for", "4"],
    ["unwinding", "a panic walking back up the stack, running Drop", "4"],
    ["reference counting, " + k("Rc"), "shared ownership: free when the count is 0", "5"],
    [k("Arc"), "atomic reference count: Rc across threads", "5"],
    ["interior mutability", "a type that changes itself through &self (Mutex or RefCell inside)", "5"],
    [k("Send") + " / " + k("Sync"), "may move to a thread / may be shared between threads", "5"],
    [k("RefCell") + ", " + k("borrow") + ", " + k("borrow_mut"), "borrow rules checked at run time", "5"],
    ["lifetime, " + k("'a"), "how long a reference is valid", "6"],
    ["dangling pointer", "a pointer to something that is gone", "6"],
    ["use after free", "using memory after it was given back", "6"],
    ["E0106, E0597, E0499", "missing lifetime / does not live long enough / two mutable borrows", "6"],
])

b.render(HERE / "parking_lot_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", OUT)
