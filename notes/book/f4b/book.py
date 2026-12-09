"""The Road Train: Book 11. Foundations Module 4, lessons 4.6-4.9 (traits, generics, iterators, cycles and the
difficulty of linked lists).

Source: the captured videos 2.4.7-2.4.10 (every detail in notes.md). Every output box is a real run:
python notes/book/f4b/code/ws_run.py. Build: python notes/book/f4b/book.py
"""
import html
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, bus, car, cross, lines, svg, text, tick, truck  # noqa: E402

b = Book("The Road Train - Foundations 4.6-4.9", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "11_foundations_4_road_train.pdf"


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
    b.chapter(f"The Road Train · Chapter {n}", title, video, story)


# ---- drawings: the button panel, the jig, the inspection line, the coupling --------------------------------------
def buttons(x, y, labels, w=200):  # a button panel: a frame with round buttons and their names
    h = 30 + 30 * len(labels)
    s = box(x, y, w, h, [], r=6)
    for i, lab in enumerate(labels):
        cy = y + 28 + 30 * i
        s += f'<circle cx="{x + 22}" cy="{cy}" r="9" fill="#fff" stroke="#000" stroke-width="2"/>'
        s += text(x + 40, cy + 5, lab, 12, anchor="start", mono=True)
    return s


def coupling(x, y, weak=False):  # the bar between two trucks of a road train; a weak one is a thin dashed line
    if weak:
        return f'<line x1="{x}" y1="{y}" x2="{x + 30}" y2="{y}" stroke="#000" stroke-width="1.2" stroke-dasharray="3,3"/>'
    return f'<rect x="{x}" y="{y - 3}" width="30" height="6" fill="#000"/>'


def mech(x, y, lab="", size=11):  # the mechanic figure of Books 7-10
    s = (f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<rect x="{x-11}" y="{y+11}" width="22" height="26" rx="5" fill="#fff" stroke="#000" stroke-width="2"/>')
    return s + (text(x, y + 52, lab, size) if lab else "")


b.raw("<style>.out { overflow-wrap: anywhere; } .scene { break-inside: avoid; }</style>")

# ============================================================================== COVER
b.cover("The Road Train",
        "Button panels, one jig for every vehicle, the inspection line, and the trucks that were coupled nose to tail "
        "(Ultimate Rust Foundations, Module 4, lessons 4.6 to 4.9)",
        svg(700, 290,
            truck(20, 60, 0.55, ""), coupling(115, 85), truck(145, 60, 0.55, ""), coupling(240, 85),
            truck(270, 60, 0.55, ""), text(200, 40, "the road train: each truck holds the next", 13, weight="bold"),
            buttons(430, 20, ["speak()", "fmt()", "add()", "next()"], 200),
            text(530, 180, "the button panel (a trait)", 13, weight="bold"),
            car(40, 190, 0.45, ""), arrow(110, 205, 170, 205, ""), car(175, 190, 0.45, ""), arrow(245, 205, 305, 205, ""),
            text(200, 255, "the inspection line: one at a time (next)", 12, italic=True),
            text(350, 282, "the yard learns the shape of things, and why a chain of trucks is so hard to build", 13,
                 italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the gate opens</div><h1>How to read this story</h1>'
      '<p class="story">The lot was walked; every bay cleared itself. \'Today,\' said the Old Mechanic, \'not where '
      "things are kept, but what shape they have. The button panel every vehicle of a kind must carry, the one jig "
      "that fits every vehicle, the inspection line they roll down one at a time, and the road train: trucks coupled "
      "together, and what happens when you couple the last one to the first.' This story is lessons 4.6 to 4.9 of the "
      "memory module.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["the button panel a vehicle of a kind must carry", "a trait", "the 4-20 mA rule every transmitter keeps"],
    ["the wiring behind the buttons (your own words)", k("impl Trait for Type"), "the wiring of one transmitter"],
    ["a factory default wiring", "a default method in the trait", "a default parameter value"],
    ["the inspection bay that takes any vehicle with the panel", k("&impl Animal") + " / " + k("<T: Animal>"), "a function block with an interface input"],
    ["a trailer where any vehicle may ride, each in its own crate", k("Vec<Box<dyn Animal>>"), "(no PLC match: fixed types only)"],
    ["the wiring chart looked up at run time", "the vtable", "an indirect call through a pointer table"],
    ["one jig, a copy cut for each vehicle type", "generics, monomorphization", "a template copied for each data type"],
    ["the unit converter on the bench", k("From") + " / " + k("Into"), "SCALE / a unit conversion FB"],
    ["parts bins that keep every part", "a generic struct " + k("HashMapBucket<K, V>"), "an array of arrays"],
    ["the inspection line: next, next, next", "an iterator, " + k("next()"), "a FOR loop with an index"],
    ["the road train: each truck holds the next", "a linked list with " + k("Rc"), "a chain of POINTER TOs"],
    ["a thin tow line that holds nothing", k("Weak"), "(none: a PLC never frees)"],
])

# ============================================================================== CH 1  4.6 (first half)
chap(1, "The button panel", "video 2.4.7 · 4.6 Traits (25:07), first half",
     "Arun had used traits for ten books and never been told what one was. 'Coming from another language, you would "
     "call it an interface,' said the Old Mechanic. 'A promise. Every vehicle with this panel has these buttons. The "
     "yard cannot check that the horn really honks. It can check that the button is there.'")
b.raw(svg(700, 170,
          buttons(20, 50, ["speak()"], 160), text(100, 135, "the panel: trait Animal", 12, weight="bold"),
          arrow(182, 70, 290, 45, ""), text(236, 30, "impl Animal for Cat", 11, mono=True),
          box(295, 20, 150, 50, ["wiring: Meow"], size=12, mono=True),
          arrow(182, 90, 290, 120, ""), text(236, 150, "impl Animal for Dog", 11, mono=True),
          box(295, 95, 150, 50, ["wiring: Woof"], size=12, mono=True),
          box(480, 50, 200, 70, ["the inspection bay", "&impl Animal"], size=12, bold_first=True),
          arrow(442, 45, 478, 75, ""), arrow(442, 120, 478, 95, "")))
b.p("Even the debug print is a panel. " + k("#[derive(Debug)]") + " is a machine that writes the wiring for you. The "
    "video writes it out by hand once, to see what the machine saves:")
panel("Debug, wired by hand", "", src("traits_demo/src/main.rs", "traits_demo/src/main.rs", (4, 19)),
      outbox("tr_debug"),
      after=k("debug_struct") + " handles the layout, even the pretty " + k("{:#?}") + " form. " + k("f") + " is a "
            "formatter you keep writing into: usually the screen, maybe somewhere else.")
panel("Your own panel", "Cat and Dog are empty structs: no data, they just exist. Each wires the one button.",
      src("traits_demo/src/bin/animals.rs", "traits_demo/src/bin/animals.rs", (4, 36)), outbox("tr_animals"))
b.p(k("cat.speak()") + " works although Cat has no method of its own: it keeps the Animal promise. 'So far,' said the "
    "Old Mechanic, 'you probably think you are reading the Java tutorial.'")
panel("A panel with a button missing", "Not in the video: Cat promises Animal and wires nothing.",
      gate_says("tr_missing"),
      after="No default, no build. Every button on the panel is wired, or the vehicle does not leave the shop.")
b.p("The inspection bay " + k("speak_twice(animal: &impl Animal)") + " does not know whether a cat or a dog came in. "
    "It sees the panel and nothing else:")
panel("Only the panel is visible in the bay", "Not in the video: the bay presses a Cat-only button.",
      gate_says("tr_cat_only"))
b.p("A panel may demand another panel. " + k("trait Animal: Debug") + " says: to be an Animal you must also be "
    "debug-printable. That is why " + k("speak_twice") + " may print " + k("{animal:?}") + ": every Animal is Debug. "
    "Leave the derive off a Cat and the gate refuses it:")
panel("The demanded panel is missing", "", gate_says("tr_no_debug"))
b.p("A panel can also be what you hand back. " + k("fn make_animal() -> impl Animal") + " returns some Animal; the "
    "caller can press its buttons, has no easy way to learn it is a Cat, and mostly does not need to. Axum did that "
    "in Book 9.")
b.mentor("Small panels, combined. One for speaking, one for printing, one for adding. Not one giant panel.")
b.mentor("A trait is the 4-20 mA rule: every transmitter keeps it, and the card reads any of them. The impl is the "
         "wiring inside one transmitter.", PLC)

# ============================================================================== CH 2  4.6 (second half)
chap(2, "Many vehicles, one trailer", "video 2.4.7 · 4.6 Traits (25:07), second half",
     "A trailer was to carry cats and dogs together. Arun wrote what he wanted, and the gate said no twice.")
panel("A panel is not a vehicle", "", gate_says("tr_impl_let"), gate_says("tr_dyn_no_box"),
      after="'Not a particularly helpful message,' says the video. The reason: a Vec parks its items side by side and "
            "must know how big each one is. A panel has no size: a cat, a dog or an elephant may come in.")
b.raw(svg(700, 190,
          box(20, 20, 300, 150, [], r=4), text(170, 15, "the trailer (Vec): equal slots, side by side", 12, weight="bold"),
          box(35, 40, 80, 40, ["Box"], size=12, mono=True), box(125, 40, 80, 40, ["Box"], size=12, mono=True),
          box(215, 40, 80, 40, ["Box"], size=12, mono=True),
          text(170, 110, "each slot: one pointer, same size", 12, italic=True),
          arrow(75, 82, 420, 60, "", dash=True), arrow(165, 82, 420, 130, "", dash=True),
          car(430, 30, 0.5, ""), text(560, 55, "a cat-sized crate", 12, anchor="start"),
          truck(430, 100, 0.55, ""), text(560, 125, "an elephant-sized crate", 12, anchor="start"),
          text(350, 182, "the lot (heap) holds the vehicles; the trailer holds the tickets", 12, italic=True)))
b.p("So each animal rides in its own crate on the lot, and the trailer holds the tickets: " + k("Vec<Box<dyn Animal>>") +
    ". " + k("dyn") + " means: look it up while driving. Same trick as " + k("Box<dyn Error>") + " in Book 8, where "
    "errors came in every size. The left side is fixed; the right side still needs every vehicle crated:")
panel("Every vehicle in its own crate", "", gate_says("tr_box_no_wrap"),
      after="With " + k("vec![Box::new(Cat), Box::new(Dog)]") + " it runs: the last two lines of the run above, Meow "
            "and Woof. 'The syntax starts to get a little messy.'")
b.p("At run time each call goes through the vtable: a chart of where " + k("speak") + " is wired for each type. Wired "
    "like C++, tuned for years, and still slower than knowing every type when you compile. A crate can go down a "
    "channel if it may be sent: " + k("Box<dyn Animal + Send>") + ".")
b.table(["Other languages", "Rust"], [
    ["a class tree: person, person with address, person with a house", "no inheritance, now or ever (so the Rust developers told him)"],
    ["a child class adds fields", "compose: a person with a house field (an Option if maybe none)"],
    ["override a method in a subclass", "a trait on the part whose behaviour you want to swap"],
])
b.p("Which animal is it? The easy way: an enum of the kinds and a button that returns it. Then ask: why two types at "
    "all? If you must (other people add types to your panel), there is " + k("Any") + ", a type that stands for "
    "anything, and a guessing game:")
panel("Are you a tortoise?", "The Tortoise keeps the factory default: nobody knows its noise.",
      src("traits_demo/src/bin/downcast.rs", "traits_demo/src/bin/downcast.rs", (4, 39)), outbox("tr_downcast"),
      after=k("as_any") + " is wired the same way for every type: return " + k("self") + ". " +
            k("downcast_ref::<Tortoise>()") + " (the turbofish) answers Some or None; " + k("downcast_mut") +
            " for read-write. Not scalable; generics do it better, when you compile.")
panel("Even + is a panel", "", src("traits_demo/src/bin/add_points.rs", "traits_demo/src/bin/add_points.rs", (10, 23)),
      outbox("tr_add"),
      after=k("type Output") + " may be another type; " + k("self") + " comes by value; the right-hand side defaults to "
            "the same type. Subtract, multiply, divide, " + k("+=") + ": all panels.")
b.mentor("Do not go trait-crazy: thirty panels on one type is a tangle. And make + add. Nothing stops you wiring + to "
         "multiply, but the next mechanic will press it.")
b.mentor("CODESYS has an INTERFACE too, and a POINTER TO an FB that implements it is the same run-time lookup. Most "
         "PLC code never needs it: the types are fixed at download.", PLC)

# ============================================================================== CH 3  4.7
chap(3, "One jig for every vehicle", "video 2.4.8 · 4.7 Generics (19:29)",
     "The workshop had a jig for cars, one for trucks, one for buses, all the same shape. 'Make one jig,' said the "
     "Old Mechanic, 'with a rule for what may be clamped in it. The shop will cut a copy for each vehicle that comes. "
     "That is a generic: a template the compiler cooks into real code.'")
panel("A jig for anything that can become a String", "", src("generics_demo/src/main.rs", "generics_demo/src/main.rs"),
      outbox("gen_print"),
      after=k("<T: ToString>") + ": angle brackets = a type to be filled in, after the colon = the panel it must carry. "
            "Inside, all you know is that it can become a String. " + k("where") + " writes the same rule after the "
            "signature, easier to read when rules pile up; " + k("+") + " adds rules.")
b.raw(svg(700, 150,
          box(250, 10, 200, 50, ["fn which_copy<T>"], size=13, mono=True), text(460, 40, "one jig in the source", 12, anchor="start", italic=True),
          arrow(300, 62, 110, 100, ""), arrow(350, 62, 350, 100, ""), arrow(400, 62, 590, 100, ""),
          box(30, 100, 160, 40, ["copy for &str"], size=12, mono=True), box(270, 100, 160, 40, ["copy for i32"], size=12, mono=True),
          box(510, 100, 160, 40, ["copy for f64"], size=12, mono=True)))
b.p("The last three lines of the run are that cut: one compiled copy per type. Five types, five copies. Generics can "
    "slow the build and grow the program a little; usually not worth a worry.")
panel("Once T is chosen, T stays", "Not in the video: the same letter for two different vehicles.",
      gate_says("gen_one_t"), after="Give the second one its own letter and its own rule, as " + k("print_two") + " does.")
panel("Clamping a vehicle without the panel", "Not in the video: a Rhino that cannot be printed.",
      gate_says("gen_no_tostring"))
b.p("The video's favourite: units. He mixes up degrees and radians, so he makes each its own type, a new type, and "
    "teaches them to convert. " + k("From") + " is one of the few panels that gives more than you wire: wire " +
    k("From") + " and " + k("into()") + " comes free.")
panel("The unit converter", "", src("generics_demo/src/bin/angles.rs", "generics_demo/src/bin/angles.rs", (2, 34)),
      outbox("gen_angles"),
      after=k("sin(angle: impl Into<Radians>)") + " takes degrees or radians and converts first. The same for time, "
            "distance, weight; millimetres for one customer, inches for another. Or keep one base unit inside (whole "
            "nanometres) and convert out: fewer float errors.")
b.p("Then something bigger: a HashMap that keeps every part for a key instead of replacing it. Bins of parts.")
panel("Parts bins that keep every part", "", src("generics_demo/src/bin/bucket.rs", "generics_demo/src/bin/bucket.rs", (4, 29)),
      outbox("gen_bucket"),
      after="Generics passed on to generics: fill in the bucket's K and V and the HashMap inside is filled in too. " +
            k("entry(key).or_insert(Vec::new())") + " gives the bin, or a new empty one. " + k("#[derive(Debug)]") +
            " works because HashMap is Debug.")
panel("Without the key rule", "Not in the video: the where clause taken away.", gate_says("gen_no_bound"),
      after="A key must be comparable (" + k("Eq") + ") and hashable (" + k("Hash") + "). With the rule, the bucket "
            "only exists for key types that can be keys.")
b.p("Generics go much further: defaults, constants inside generics, whole state machines checked when you compile. "
    "Axum's handlers, which take a pool or a path in any order, are generics with an impl for every extractor. The "
    "compiler does the work up front; you get something easy to use and hard to misuse.")
b.mentor("Start simple. Whole books are written on generics, and you can read them later.")
b.mentor("One function block, many instances. But a CODESYS FB has fixed input types; a generic is the FB written "
         "once and cut again for every data type you feed it.", PLC)

# ============================================================================== CH 4  4.8
chap(4, "The inspection line", "video 2.4.9 · 4.8 Iterators (15:04)",
     "The vehicles roll down the inspection line one at a time. The inspector says 'next' and the next one comes, "
     "until there is none. That is all an iterator is: a thing you can ask for next.")
panel("Four ways down the line", "", src("iter_demo/src/main.rs", "iter_demo/src/main.rs", (2, 23)), outbox("it_four"))
b.table(["Call", "What you get", "The fleet afterwards", "In the yard"], [
    [k("iter()"), "a reference to each", "still there", "look at each vehicle"],
    [k("iter_mut()"), "a mutable reference to each", "still there, changed", "service each one in its bay"],
    [k("into_iter()"), "each item itself, moved to you", "gone", "hand the whole fleet over"],
    [k("drain(..)"), "each item itself, moved to you", "empty and still usable", "unload the truck, keep the truck"],
])
panel("Using the fleet after handing it over", "Not in the video:", gate_says("it_into_used"))
b.p("Iterating costs little: it works on references, and a list of pointers is one pointer (64 bits) per item, "
    "usually smaller than the items. Iterators are often a bit faster than the same for loop (not promised), and they "
    "open the door to Rayon's parallel iterators from Book 6.")
panel("Your own line", "Iterator is a panel with one button you wire, " + k("next") + ", and a type for what comes out.",
      src("iter_demo/src/bin/counter.rs", "iter_demo/src/bin/counter.rs", (13, 39)), outbox("it_counter"),
      after="He expected 0 to 9; counting first hands out 1 to 10. " + k("ExactSizeIterator") + " says how many will "
            "come: a hint, so the compiler may unroll the loop. The last line is not in the video: wire " + k("next") +
            " and " + k("filter") + ", " + k("sum") + " and every other button come free.")
panel("Asking for the count without the promise", "Not in the video: the ExactSizeIterator impl taken out.",
      gate_says("it_len"))
b.p("Last, an inspection line for the parts bins of chapter 3. First decide what to walk: here every key with every "
    "value. The walker keeps three things: a walker over the keys, the bin it is at, and the slot in that bin.")
b.raw(svg(700, 160,
          box(20, 20, 160, 100, ["bin 'hello'", "", "[1, 2]"], size=13, mono=True),
          box(200, 20, 160, 100, ["bin 'goodbye'", "", "[3]"], size=13, mono=True),
          mech(430, 40, "the walker"),
          lines(470, 40, ["key_iter", "current_map_entry", "current_vec_index"], size=11, anchor="start", mono=True),
          arrow(412, 60, 365, 70, "", dash=True),
          text(190, 145, "slot 0, slot 1, then the next bin, until no key is left", 12, italic=True)))
panel("Walking every bin", "", src("iter_demo/src/bin/bucket_iter.rs", "iter_demo/src/bin/bucket_iter.rs", (22, 64)),
      outbox("it_bucket"),
      after="The walker borrows the bins, so it carries a lifetime " + k("'a") + ": the bins must outlive the walk "
            "(Book 10). " + k("self.current_map_entry?") + " ends the walk when no key is left. 'Mildly terrifying "
            "code,' he says: see the process now, write it reliably later. A HashMap keeps no order: his run also came "
            "out goodbye first.")
b.mentor("A complicated inside, an easy front. Eighty lines in the library; main just says for each.")
b.mentor("FOR i := 1 TO n DO ... with an index is the loop you know. An iterator is the same walk without the index "
         "to get wrong.", PLC)

# ============================================================================== CH 5  4.9
chap(5, "The road train that never leaves", "video 2.4.10 · 4.9 Cycles and the Difficulty of Linked Lists (6:52)",
     "A road train: each truck is coupled to the next by a bar, and each bar holds its truck. A linked list. 'Read "
     "Learning Rust With Entirely Too Many Linked Lists one day,' said the Old Mechanic. 'At the end it tells you the "
     "standard library already has one, and that a Vec is usually faster. Mostly you do not want a road train.'")
panel("Two trucks, coupled", "RefCell so a coupling can be changed; Drop prints so we see the trucks leave.",
      src("lists_demo/src/main.rs", "lists_demo/src/main.rs", (5, 21)), outbox("ls_list"),
      after="A little messy, but every truck left the yard.")
b.raw(svg(700, 180,
          truck(60, 20, 0.5, ""), text(102, 15, "head (2)", 12, weight="bold"), coupling(150, 45),
          truck(185, 20, 0.5, ""), text(227, 15, "tail (1)", 12, weight="bold"),

          f'<path d="M270,45 Q330,45 330,95 Q330,140 120,140 Q40,140 45,60" fill="none" stroke="#000" stroke-width="5"/>',
          text(190, 168, "the tail coupled back to the head", 12, italic=True),
          truck(430, 20, 0.5, ""), coupling(520, 45), truck(555, 20, 0.5, ""),
          f'<path d="M640,45 Q690,45 690,95 Q690,140 500,140 Q420,140 425,60" fill="none" stroke="#000" stroke-width="1.2" stroke-dasharray="4,4"/>',
          text(560, 168, "the same, with a thin tow line (Weak)", 12, italic=True)))
b.p("The classic way to annoy a Rustacean: couple the tail back to the head. Now try to print the train:")
panel("Printing a circle", "", outbox("ls_cycle_print"),
      after="Debug walks the couplings: head, tail, head, tail, until the stack runs out. 0xC00000FD is Windows for "
            "stack overflow.")
panel("Not printing it is worse", "", src("lists_demo/src/bin/cycle.rs", "lists_demo/src/bin/cycle.rs", (17, 23)),
      outbox("ls_cycle"),
      after="Not one 'Dropping'. The head holds the tail, the tail holds the head; both counts stay at 1 after main's "
            "own handles go, and the train never leaves the yard. A leak, in safe Rust.")
b.p("Advice one: do not make circles. 'It hurts when I do this.' 'Then don't do that.' If one appears, it was probably "
    "a mistake. Advice two, when you really need the link back: a thin tow line that does not hold the truck.")
panel("The thin tow line", "", src("lists_demo/src/bin/weak.rs", "lists_demo/src/bin/weak.rs", (5, 38)),
      outbox("ls_weak"),
      after=k("Rc::downgrade") + " gives a " + k("Weak") + ": it does not count as an owner (head 1, plus 1 weak), so "
            "every truck leaves. The last lines are not in the video: before you use a weak line, " + k("upgrade()") +
            " checks the truck is still there: Some while it lives, None after.")
b.p("The price: a tow line keeps nothing alive. Something else must hold the trucks, often a Vec of them, and then "
    "you store indices ('why use pointers at all?', which is what many solutions do). Or strong couplings forward, "
    "thin lines back: a doubly linked list with no circle in it.")
b.mentor("Rare, and other languages have it too. Mostly: avoid it. If you need weak pointers, they are there.")
b.mentor("A PLC never frees memory, so it never leaks it. The day you build a chain at run time, you inherit both "
         "problems: who holds it, and who lets it go.", PLC)

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, edition 2024, this PC)", "Ch"], [
    ["impl Trait in a let: 'only allowed in function and inherent method return types'", "E0562: 'not allowed in the type of variable bindings', note: only arguments and return types", "2"],
    ["(error not read out)", "Vec<dyn Animal>: E0277, 'the size ... cannot be known at compilation time'", "2"],
    ["(not typed)", "a missing method: E0046; a missing Debug: E0277 with the derive suggested", "1"],
    ["(not typed)", "one T, two types: E0308 'expected all arguments to be this &str type'", "3"],
    ["(not typed)", "bucket without the key rule: E0599, the trait bounds K: Eq and K: Hash were not satisfied", "3"],
    ["(not typed)", "w used after into_iter: E0382, note: into_iter takes ownership of the receiver", "4"],
    ["(not typed)", ".len() without ExactSizeIterator: E0599, the help names ExactSizeIterator", "4"],
    ["his bucket iterator: a long if / else ladder", "the same steps as a loop with ? (shorter)", "4"],
    ["printing the circle crashes", "33,772 characters, then 'has overflowed its stack', 0xC00000FD", "5"],
    ["(not typed)", "Weak::upgrade: Some(2) while the head lives, None after drop(head)", "5"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">Closing time</div><h1>What the yard knows now</h1>'
      '<p class="story">At closing time Arun counted the trucks out. The road train left, bar by bar; the circle he had '
      "built that afternoon was taken apart by hand before anyone printed it. 'Panels for what a vehicle can do, one "
      "jig for every vehicle, a line they roll down one at a time,' he said. 'And no circles.' 'Tomorrow,' said the "
      "Old Mechanic, 'the last of the lot: arenas, packing bytes, and talking to other languages.'</p></div>")
b.table(["rcnc, stage S7 (bits on the wire)", "From today"], [
    ["trait Drive: the simulated drive and the EtherCAT drive carry the same panel", "ch 1"],
    ["Axis<D: Drive>: one axis jig, a copy cut for each drive type, no vtable in the 1 ms cycle", "ch 3"],
    ["Millimetres and Micrometres as new types with From, so 0.04 mm never meets 40 µm by accident", "ch 3"],
    ["the layer loop walks the hatch lines with an iterator, no index to get wrong", "ch 4"],
    ["no Rc circles between controller and axes: the controller owns, the axes do not point back", "ch 5"],
])
b.wisdom("Say what a thing can do, not what it is. The compiler will cut the rest to fit.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["trait", "a promise: types that implement it offer these functions", "1"],
    ["interface", "the other languages' word for a trait", "1"],
    [k("impl Trait for Type"), "the wiring of one type for one trait", "1"],
    [k("derive"), "a macro that writes a trait impl for you", "1"],
    [k("fmt::Formatter") + ", " + k("debug_struct"), "the writer behind {:?}, and its struct helper", "1"],
    [k("&impl Trait"), "a parameter: any type that keeps the promise", "1"],
    ["supertrait, " + k("trait A: B"), "to implement A you must also implement B", "1"],
    [k("-> impl Trait"), "return some type that keeps the promise, unnamed", "1"],
    ["default method", "a trait function with a body; types may keep it", "2"],
    [k("dyn Trait"), "a trait object: the type is found at run time", "2"],
    [k("Box<dyn Trait>"), "a trait object on the heap, fixed-size pointer", "2"],
    ["Sized", "a type whose size is known when you compile", "2"],
    ["vtable", "the table of function pointers behind a dyn call", "2"],
    ["polymorphism", "one call, different behaviour per type", "2"],
    ["inheritance", "class trees; Rust has none: compose instead", "2"],
    [k("Any") + ", " + k("downcast_ref"), "a type for anything / try to get the concrete type back", "2"],
    ["turbofish " + k("::<T>"), "naming a type parameter at the call", "2"],
    [k("std::ops::Add") + ", " + k("type Output"), "the + operator as a trait / its result type", "2"],
    ["generic, " + k("<T>"), "a type to be filled in when the code is used", "3"],
    ["trait bound, " + k("T: ToString"), "the rule a generic type must keep", "3"],
    [k("where"), "trait bounds written after the signature", "3"],
    ["monomorphization", "one compiled copy of a generic per type used", "3"],
    ["new type", "a one-field struct that gives a value its own type (Degrees)", "3"],
    [k("From") + " / " + k("Into"), "convert one type into another; Into comes free", "3"],
    ["generic struct", "a struct with type parameters, " + k("HashMapBucket<K, V>"), "3"],
    [k("entry") + ", " + k("or_insert"), "find a key's slot in a HashMap, or create it", "3"],
    [k("Eq") + ", " + k("Hash"), "what a HashMap key must be: comparable, hashable", "3"],
    ["iterator, " + k("next()"), "something you can ask for the next item, until None", "4"],
    [k("iter") + ", " + k("iter_mut") + ", " + k("into_iter") + ", " + k("drain"), "look / change / take and consume / take and keep the Vec", "4"],
    [k("type Item"), "what an iterator hands out", "4"],
    [k("ExactSizeIterator"), "an iterator that knows its length", "4"],
    ["loop unrolling", "the compiler writing a loop out step by step", "4"],
    ["linked list", "items that each point at the next", "5"],
    ["reference cycle", "Rc pointing round in a circle: never freed", "5"],
    ["stack overflow", "the stack runs out (endless recursion)", "5"],
    [k("Weak") + ", " + k("Rc::downgrade") + ", " + k("upgrade"), "a pointer that does not own / make one / check it still exists", "5"],
    ["doubly linked list", "links forward and back (back links weak)", "5"],
])

b.render(HERE / "road_train_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", OUT)
