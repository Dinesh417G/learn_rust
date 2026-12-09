"""The Driving Lessons: Book 17. Ultimate Rust Best Practices (Part 4), Module 2 Code Best Practices (2.0-2.6),
Module 3 General Best Practices (3.0-3.3), the outro, and the three review PDFs.

Source: the captured videos 4.2.1-4.2.7, 4.3.1-4.3.4, 4.4.1 and the review PDFs 4.2.8, 4.3.6, 4.5.1 (every detail in
notes.md). Every output box is a real run on this PC: python notes/book/b4b/code/ws_run.py.
Build: python notes/book/b4b/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, car, cross, svg, text, tick, truck  # noqa: E402

b = Book("The Driving Lessons - Best Practices Modules 2-3", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "17_best_practices_2_driving_lessons.pdf"


def k(s):
    return f"<code>{E(s)}</code>"


def src(rel, keep=None, label=None):
    rows = (HERE / "code" / "ws" / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if keep:
        rows = rows[keep[0] - 1:keep[1]]
    return f'<div class="lbl">{E(label or f"WRITTEN ({rel})")}</div><div class="code">{E(chr(10).join(rows))}</div>'


def outbox(name, label="THE MACHINE SAYS (real run)", first=None, last=None):
    rows = b.out_text(name).splitlines()
    if first or last:
        rows = rows[(first or 1) - 1:last]
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


def excerpt(name, ranges, label="THE MACHINE SAYS (real run, excerpt)"):
    rows = b.out_text(name).splitlines()
    keep = []
    for i, (a, z) in enumerate(ranges):
        if i:
            keep.append("...")
        keep += rows[a - 1:z]
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(keep))}</div>'


def panel(title, txt="", *blocks, after=""):
    s = f'<div class="scene"><h3>{E(title)}</h3>'
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Driving Lessons · Chapter {n}", title, video, story)


def side(title, sub, story):
    b.raw(f'<div class="chap"><div class="num">{E(sub)}</div><h1>{E(title)}</h1><p class="story">{E(story)}</p></div>')


def plc(s):
    b.raw(f'<div class="scene"><h3>{PLC}</h3><p>{s}</p></div>')


# ---- numbers from the real runs ------------------------------------------------------------------------------
def grab(name, pattern, group=1):
    m = re.search(pattern, b.out_text(name))
    return m.group(group) if m else "?"


PR = b.out_text("iter_primes")
PR_DBG = re.findall(r"(\w+):\s+17984 primes in ([\d.]+) s", PR.split("--release")[0])
PR_REL = re.findall(r"(\w+):\s+17984 primes in ([\d.]+) s", PR.split("--release")[1])
TCP = grab("domain", r"localhost TCP \+ new\s+(\d+) ns")
THR = grab("domain", r"thread round trip\s+(\d+) ns")
TS = b.out_text("tanstaafl")
TS_BUILD = re.findall(r"exit code 0, ([\d.]+) s wall clock\)\n\$ target", TS)
TS_RUN = re.findall(r"primes.exe\n(?:.*\n){3}\(exit code 0, ([\d.]+) s wall clock\)", TS)
TS_SIZE = re.findall(r"file size ([\d,]+) bytes", TS)
CM = b.out_text("compile_macros")
CM_T = re.findall(r"\(exit code 0, ([\d.]+) s wall clock\)", CM)
CJ = b.out_text("compile_jobs")
CJ_T = re.findall(r"\(exit code 0, ([\d.]+) s wall clock\)", CJ)

# ============================================================================== COVER
b.cover("The Driving Lessons",
        "Arun can drive now. The Old Mechanic teaches him to drive well: plan the route, lend instead of copying, "
        "build from parts, keep trips short, sign the clever shortcut, trust the trip meter in whole steps, fit "
        "one dashboard to every country, pay the toll knowingly, leave the roof box at home, check the papers at "
        "every border, and keep the garage fast (Ultimate Rust Best Practices, Modules 2 and 3)",
        svg(700, 300,
            car(20, 120, 0.9, ""),
            box(170, 20, 120, 40, ["1 plan the route", "iterators"], size=11, bold_first=True),
            box(300, 20, 120, 40, ["2 lend, don't copy", "clone"], size=11, bold_first=True),
            box(430, 20, 120, 40, ["3 built from parts", "not OOP"], size=11, bold_first=True),
            box(560, 20, 120, 40, ["4 short trips", "small functions"], size=11, bold_first=True),
            box(170, 80, 120, 40, ["5 the shortcut", "clever code"], size=11, bold_first=True),
            box(300, 80, 120, 40, ["6 trip meter", "floats"], size=11, bold_first=True),
            box(430, 80, 120, 40, ["7 left/right drive", "platform code"], size=11, bold_first=True),
            box(560, 80, 120, 40, ["8 the toll road", "TANSTAAFL"], size=11, bold_first=True),
            box(170, 140, 120, 40, ["9 the roof box", "YAGNI"], size=11, bold_first=True),
            box(300, 140, 120, 40, ["10 the border", "domain boundaries"], size=11, bold_first=True),
            box(430, 140, 120, 40, ["11 the garage", "compile times"], size=11, bold_first=True),
            box(560, 140, 120, 40, ["12 the last mile", "the outro"], size=11, bold_first=True),
            arrow(170, 230, 680, 230, "twelve lessons, one road", ly=220),
            text(350, 280, "habits for code that future you can still read", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The van passed the inspection bay (Book 16). Now the driver. Module 2 of Best Practices "
      "is habits for the code itself, seven videos; Module 3 is general wisdom from Herbert's years of work, four "
      "short videos; then the outro, which ties the whole course together and names the books he recommends. Each "
      "lesson below is one video. Herbert's own examples were rebuilt and run on this PC; where today's Rust "
      "differs from the video, a 'Today's road' box says so.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["planning the whole route before setting off", "an iterator pipeline: filter, map, count", "a FOR loop over an array vs one block call on the whole array"],
    ["photocopying the logbook / lending it / the shared board", k("clone()") + " / " + k("&") + " / " + k("Arc"), "copying a DB vs passing a reference to it"],
    ["a car built from an engine, wheels and seats", "composition: a struct that has structs", "a DUT made of DUTs"],
    ["short trips, a passenger who hops in", "small functions; inlining", "small FBs and functions"],
    ["the secret shortcut, signed and on the map", "clever code behind a simple facade", "a vendor library with a clean interface"],
    ["the trip meter that drifts", "floating point", "REAL vs DINT counts"],
    ["left- and right-hand drive", k("#[cfg]") + " and feature flags", "conditional compile per target PLC"],
    ["the toll road", "TANSTAAFL: every gain has a price", "scan time vs features"],
    ["the roof box nobody opens", "YAGNI", "function blocks nobody calls"],
    ["the border post", "a domain boundary between teams or programs", "the fieldbus between two controllers"],
    ["the garage's waiting room", "compile time", "download and compile time of a big project"],
])

# ============================================================================== CH 1  2.0
chap(1, "Plan the route", "video 4.2.1 · 2.0 Favor Iterators (8:07)",
     "Arun drove the way he had been taught at first: at every junction he stopped, looked, decided, drove on. "
     "'Turn by turn,' said the Old Mechanic. 'It works. Now plan the route: take all the roads, keep the ones that "
     "go north, count the kilometres. Say what you want, not every turn of the wheel.'")
b.raw(svg(700, 140,
          box(20, 20, 300, 100, ["turn by turn (imperative)", "for row in rows {", "  if row.language == \"French\" {",
                                 "    print; break } }"], size=12, mono=True, bold_first=True, anchor="start"),
          arrow(330, 70, 380, 70),
          box(390, 20, 290, 100, ["the planned route (iterator)", "rows.iter()", "  .filter(french)",
                                  "  .for_each(print)"], size=12, mono=True, bold_first=True, anchor="start")))
b.p("Herbert calls this one of his favourite best practices, and a natural progression. Coming from an imperative "
    "language you first write " + k("for") + ", " + k("loop") + " and " + k("while") + "; as you understand how "
    "iterators and data pipelines work, you move to iterators, and they are frequently the better answer. Why is a "
    "mystery to a new Rust user, so he shows a few cases, plus a carrot at the end of the tunnel: an iterator "
    "converts to a stream, or to Rayon, often a huge speed-up for very little effort.")
b.p("His first example is a struct " + k("Row") + " with a language and a message, and a table of greetings: "
    "English hello, French bonjour, Spanish hola, and so on. Three ways to find the French one: a " + k("for") + " "
    "loop over " + k("rows.iter()") + " (at least not " + k("for i in 0..rows.len()") + ": Clippy tells you not to) "
    "with " + k("break") + " so you stop paying for the rest of the loop; " + k("filter") + " and "
    + k("for_each") + ", one statement that formats to three lines; and " + k("find") + ", which returns an Option: "
    "did it find something? Slightly less code still.")
panel("Three ways to find bonjour", "", src("greetings/src/bin/find_row.rs", (32, 57)),
      outbox("iter_find", first=1, last=22))
b.p("Herbert timed his: the imperative version took 187,500 ns, the iterator version 62,000 ns, in release mode too. "
    "That confused him, so he read the assembly: the compiler had optimised away most of the search, because the "
    "answer was always the same. The optimiser is more likely to find such things with iterators: the code handed to "
    "LLVM is easier to analyse, so it can prove only one row is ever needed and skip building the rest of the table.")
b.road("Today's road: the first one to speak pays for the microphone", [
    "Here too the imperative loop looks many times slower. But it is also the first code in the program to print, and "
    "the first " + k("println!") + " pays for setting up the screen output. The same loop run again last, after the "
    "others, is close to them: compare 'imperative' with 'imperative again' above.",
    "So measure fairly: warm up first, run each version several times, or use a benchmark tool (the course's benchmark "
    "lessons, 5.2.15-5.2.18). The habit stays right; this one number is not the reason for it."])
b.p("The way of thinking: take the collection, filter it, map it if you need to, emit what you need. A functional, "
    "data-pipeline approach instead of 'each step in turn': a mindset jump. And the toolbox is large: " + k("zip")
    + " combines two iterators an item from each, " + k("chain") + " gives everything from one source and then "
    "everything from another, " + k("fold") + ", " + k("reduce") + ", " + k("map") + ", " + k("skip") + ", "
    + k("nth") + " for the nth element, every other element with " + k("step_by") + ".")
panel("The toolbox on a week of layers", "", src("greetings/src/bin/chains.rs", (2, 27)), outbox("iter_chains"))
b.p("His second example is the deliberately slow prime finder from Foundations: a number is prime if every number "
    "from 2 to half of it fails to divide it, " + k("(2..=n/2).all(|i| n % i != 0)") + ". The imperative way "
    "checks each " + k("n") + " in turn; the iterator way makes a range, filters it, and calls the built-in "
    + k("count()") + " (count, sum, min and max are all there). Herbert found 17,984 primes in 1.09 s both ways: no "
    "speed-up, but less code, and the intent reads: with this range, filter it, count it. Then the magic, as at the "
    "end of Foundations' threads: an iterator becomes a parallel iterator with Rayon, spread over every CPU; his time "
    "fell to 0.1 s. Imperative code would have to be cut into chunks by hand, longer and harder to read.")
panel("17,984 primes, three ways", "", src("greetings/src/bin/primes.rs", (5, 29)), outbox("iter_primes"),
      after=f"Same count every time. In release: imperative {PR_REL[0][1]} s, iterator {PR_REL[1][1]} s (the same, "
            f"as Herbert found), Rayon {PR_REL[2][1]} s on this PC's 12 threads. One word changed: "
            + k("into_par_iter") + ".")
b.p("Last, a reminder: " + k(".iter()") + " and " + k(".into_iter()") + " look alike and are not (he thinks the "
    "names should be cleaned up). " + k("iter()") + " walks the collection without harming it: you get a reference to "
    "each item and the original is still there. " + k("into_iter()") + " turns the collection into an iterator, "
    "moving everything out of it: the original is destroyed. Use " + k("iter") + " when you will use the data again, "
    + k("into_iter") + " when this is the last time you look at it.")
panel("The vector that went into the iterator", "", outbox("iter_into", first=8),
      after="Exactly his example: " + k("v") + " was moved by " + k("into_iter") + ". Notice the compiler's help "
            "line: 'you can clone the value'. The next lesson is about that suggestion.")
b.mentor("The biggest jump from 'I write Rust' to 'I write Rust like a Rustacean' is thinking in iterators: data "
         "piped from one operation to the next. Imperative code is not wrong; when it says better what you mean, "
         "write it. When the job is 'here is data: filter it, adjust it, count it, sum it, do something with each', "
         "plan the route.")
plc("A FOR loop that walks an array with an index is the imperative way. Calling one library block on the whole "
    "array (a sum, a min/max, a search) is the planned route: shorter, and the vendor can make it fast.")

# ============================================================================== CH 2  2.1
chap(2, "Lend, don't photocopy", "video 4.2.2 · 2.1 Minimize Cloning (Cloning Can Be a Code Smell) (2:16)",
     "The build log was a thousand pages thick. The inspector wanted to count the faults in it, so Arun went to the "
     "photocopier. 'Stop,' said the Old Mechanic. 'He only wants to read it. Lend it to him and take it back.'")
b.raw(svg(700, 120,
          box(20, 20, 190, 80, ["photocopy", "clone(): a deep copy", "every page, every list"], size=12, bold_first=True),
          box(255, 20, 190, 80, ["lend it", "&log: a reference", "read, then give back"], size=12, bold_first=True),
          box(490, 20, 190, 80, ["the shared board", "Arc: one log, a count", "of who holds it"], size=12, bold_first=True)))
b.p("Herbert's word for it: a code smell. 'Like smelly underwear: if it starts to smell, consider treating it.' Stinky "
    "code might be bad code or only difficult code; a smell is not a guarantee. And " + k("clone") + " is the number "
    "one smell he finds in newcomers: that function wants ownership and does not give it back, I still need the "
    "value, so I spin off a clone and send it on its merry way.")
b.p("Some types are made to be cloned: " + k("Arc") + ", " + k("Rc") + ", a database connection pool. No smell "
    "at all. But a complicated type full of data gets slow to clone, because a clone is a deep copy: everything, every "
    "collection inside it, a complete copy. If speed matters, do not copy a giant data set when you can avoid it.")
panel("A million-line build log, three ways", "", src("depot/src/main.rs", (9, 23)), outbox("clone", last=7),
      after="Lending: about 12 ms to count. Cloning first and giving the copy away: about 70 ms; the copy alone "
            "takes about 40 ms, and throwing a million copied lines away afterwards costs more again. Cloning the " + k("Arc") + " costs next to nothing: it only adds one to the count of "
            "holders (strong count 2).")
b.p("His order of fixes: if the function only reads, change it to take a reference, and you keep ownership. If it "
    "really needs ownership and you need the value elsewhere too, use an " + k("Arc") + " or " + k("Rc") + ": the "
    "ownership problem goes away, the object owns itself, and whichever user stops last makes it go away. And if "
    "each function truly needs its own copy (the paths split for good), that is no smell; put a comment in the code "
    "to explain why you do something so expensive.")
plc("Passing a whole DB by value to a function copies it every scan; passing it VAR_IN_OUT or as a reference does "
    "not. Same smell, same cure.")

# ============================================================================== CH 3  2.2
chap(3, "A car is built from parts", "video 4.2.3 · 2.2 Don't Emulate OOP (5:08)",
     "Arun drew the family tree of vehicles from his old college book: a Vehicle, a WheeledVehicle under it, a Car "
     "under that. 'Where does the engine go?' asked the Old Mechanic. 'And the seat that is also a bed?' He turned "
     "the page over and drew a car as a box with an engine, four wheels and a seat inside. 'A car HAS these.'")
b.raw(svg(700, 150,
          box(20, 10, 140, 34, ["Vehicle"], size=12), box(20, 58, 140, 34, ["WheeledVehicle"], size=12),
          box(20, 106, 140, 34, ["Car"], size=12), arrow(90, 44, 90, 58), arrow(90, 92, 90, 106),
          cross(190, 75, 16),
          box(250, 10, 430, 130, ["Employee", "", "", "", ""], size=13, bold_first=True),
          box(270, 50, 120, 70, ["Name", "first, last"], size=12, bold_first=True),
          box(405, 50, 120, 70, ["Address", "(maybe none)"], size=12, bold_first=True),
          box(540, 50, 120, 70, ["salary", "u32"], size=12, bold_first=True)))
b.p("Rust is not an object-oriented language, but it gives you many ways that look like one: traits look just like "
    "interfaces, combining traits starts to look like inheritance, and " + k("Any") + " lets you pretend to be a "
    "dynamic language like Python, not worried about types, at a speed cost. Herbert's point: it is an illusion. "
    "Approach Rust as an OOP language and you give yourself pain and heartache.")
b.p("His own story: a tutorial for a roguelike game in Python. New to Rust, he wrote the same game with very Pythonic "
    "Rust. It worked in the end, and he came out thinking Rust is terrible and he never wanted to touch it again. He "
    "is still here only because a wise person on Discord showed him the error of his ways and he tried again.")
b.p("The OOP habit: an employee 'implements a name', 'implements an address', 'implements a salary', each a trait. "
    "Fine, until a function needs a name and an address together. Then either a new trait that requires both (it "
    "gets messy) or a function that uses " + k("Any") + " to downcast and check the named thing also has the address "
    "trait. Slow, nasty to read, and no longer Rust: 'Java 1.0, you just happen to have a Rust editor open'.")
panel("Both ways, side by side", "", src("employees/src/main.rs", (4, 37), "WRITTEN (the OOP way: a trait per part, a downcast to find the address)"),
      src("employees/src/main.rs", (39, 72), "WRITTEN (composition: an employee has parts)"),
      outbox("oop", last=5))
b.p("The cure is composition: attach structures to a structure. Not a trait for 'has a name' but a struct that is a "
    + k("Name") + ", a concrete type, because a name is a thing. The Name may implement traits for generic work, but "
    "the employee has a name or it doesn't: " + k("Option<Name>") + ". Then the borrow checker stops making your life "
    "miserable: a method on the employee with " + k("&mut self") + " reaches down into the name, the address and the "
    "salary and changes what it needs, as " + k("relocate") + " does above. Logic hung on the name that needs the "
    "address ties you in a knot: the name must find out whether this employee is also an address, and you must "
    "convince the borrow checker it is fine to borrow one part of yourself mutably and then another.")
panel("The knot, for real", "Reaching into two fields is two borrows of two different parts. Asking for the same "
      "two parts through methods borrows the whole employee:", outbox("oop", first=7),
      after="The direct field borrows compile; the getter pair does not (E0502). Inside one " + k("&mut self")
            + " method the employee can reach every part of itself, which is why composition plus methods on the "
              "owner works so well.")
b.mentor("Think top down, in ownership: the employee has a name, an address, a salary; the department has employees; "
         "the company has departments. Compose. Do not rebuild the clever OOP trees you learned in college.")
b.p("Nothing is wrong with OOP: a great paradigm, very useful for GUIs, and Herbert has sometimes wished for it while "
    "writing GUIs in Rust. It is not there; you can emulate it to an extent if you must, but Rust is not the best "
    "tool for it. Use the tool that matches the job.")
plc("A structured DUT built from smaller DUTs (Axis has Position, Limits, Drive) is composition. Function blocks "
    "that EXTEND other function blocks are the inheritance tree: possible in CODESYS, but not in Rust.")

# ============================================================================== CH 4  2.3
chap(4, "Short trips", "video 4.2.4 · 2.3 Favor Small Functions (3:21)",
     "Arun's delivery plan was one long trip: every stop, every detour, written on four pages. 'Split it,' said the "
     "Old Mechanic. 'One errand per trip, each with a name. And do not worry about the time between trips: on this "
     "road, the passenger simply hops into the next car while it is still moving.'")
b.p("For code design Herbert recommends two books: The Pragmatic Programmer (its 20th anniversary edition is out; "
    "almost everything in it is still true; it coined 'don't repeat yourself') and Code Complete from Microsoft Press "
    "(all C++, but nearly everything in it applies to good Rust). One big lesson in them: keep functions small.")
b.p("Not every language is as good as Rust at inlining. Inlining: the compiler notices you use a function once, or a "
    "few times, or that it is very short, and removes the overhead of calling it (push the variables to the stack, "
    "jump to the function, jump back) by pasting its body into your code. Rust is excellent at deciding when that "
    "helps; with link-time optimisation it does even better. So there is no excuse for giant multi-screen functions "
    "'for performance'.")
panel("Where did the small functions go?", "Two small, pure functions and a main that uses them. The same file "
      "compiled twice, without and with optimisation, and the assembly read by a script:",
      outbox("small"),
      after="Without optimisation both functions exist and main calls them 3 times. With optimisation they are gone: "
            "0 calls, only main is left; their bodies were pasted in. The multiplication 5000 x 40 is not done "
            "when the program runs: the compiler worked it out and wrote the answer, 200000, straight into the code. "
            "The assembly shrank from 2,767 lines to 587.")
b.p("His reasons, in order. A short function, half a screen to a screen, is easier to read: you see what it does "
    "without scrolling up and down to follow the logic. It is easier to test: one job, one or two branches, less to "
    "test, more certainty that you covered every possibility. It composes: in an iterator pipeline, filtering with a "
    "one-line closure or with a short predicate function beats something complicated; filtering twice with two small "
    "functions costs nothing you will notice, because Rust inlines and expands them in place. And the compiler "
    "optimises small functions better, especially pure ones, which change nothing outside: input in, output out. "
    "Occasionally the call becomes a constant, as above.")
b.mentor("Small functions with good names, so it is obvious what each does. In six months you will see at a glance "
         "what you meant, and why you came back: probably because something broke.")
plc("A 900-line PROGRAM with every step in it, against small functions and FBs with clear names: same machine, "
    "very different night shift when it stops.")

# ============================================================================== CH 5  2.4
chap(5, "The clever shortcut", "video 4.2.5 · 2.4 Clever Code (5:23)",
     "Arun found a shortcut through the industrial estate: two minutes faster, three unmarked turns. 'Clever,' said "
     "the Old Mechanic. 'Now put it on the map and put up signs. A shortcut only the clever driver can find is a "
     "trap for the next one.'")
b.p("Many Ardan students come from Go, where the saying is 'don't write clever code'. It does not mean 'don't be "
    "clever'; it means write code you can look at and understand, do not skip steps, and above all create something "
    "you can explain to someone. Rust is a clever language: with this many options it is easy to pat yourself on the "
    "back for something extremely clever and super fast. So Herbert's version: do not write code you cannot explain.")
b.p("If you find a superb optimisation, let it benefit everyone: wrap it in a library, document it well, and make "
    "the library not overly clever to use, so anyone on your team or later can use it. Document your cleverness, "
    "maybe with literate programming, name things well, so the next reader says 'that's ingenious, I see how you got "
    "there'. Wrap it in a user-friendly facade. Rust is low level (your own smart pointers, memory by hand, the "
    "operating system directly), so you often will need to be clever; all through Foundations the pattern was the "
    "same: take the difficult concept, wrap it nicely, offer an interface that does not need your genius level of "
    "that morning. Easier said than done.")
b.p("How not to do it: GIS code. There are amazing GIS libraries in Rust, and before you know it you hold five or six "
    "definitions of latitude and longitude, none compatible, because nobody settled on a standard; many wrap "
    "libraries from other languages. So you write your own (now there are six) and " + k("Into") + " conversions "
    "between them all. Everybody was clever ('strong types save the day'), but nobody talked to anybody about one "
    "standard. The closest is the " + k("proj") + " crate, which projects between the standards; not perfect, and it "
    "compiles some C. His own LIDAR-to-height-map project: the LIDAR library, the coordinate library and the "
    "great-circle distance library all disagreed on how to give a latitude and longitude.")
panel("Three libraries, three ideas of where you are", "Rebuilt in miniature: one library wants degrees latitude "
      "first, one radians LONGITUDE first, one whole micro-degrees. The facade is one plain type with every "
      "conversion in one file:", src("latlon/src/main.rs", (3, 20), "WRITTEN (the three libraries)"),
      src("latlon/src/main.rs", (22, 41), "WRITTEN (the facade)"), outbox("clever"),
      after="The first line is the trap without a facade: the transform library's pair, read as the LIDAR library's "
            "degrees, puts Bengaluru at latitude 1.35, longitude 0.23, in the sea off Africa, and nothing complains. "
            "Through the facade: 290 km from Chennai, plain to use. The tiny 12.971600000000002 is chapter 6 waving "
            "at you.")
b.p("So if you write GIS code with latitude and longitude: please offer feature flags to work with the existing "
    "standard types, and an easy way to get data in and out. Offer an escape hatch.")
b.mentor("When to be clever? Knuth said premature optimisation is the root of all evil. That does not mean 'write "
         "terrible code, run the profiler, fix the red part'. Write good, solid, readable code you could explain to "
         "your partner over dinner, in twenty minutes, ideally two. Profile, take timings, find the part that is "
         "awful, and there be as clever as you possibly can. Then wrap it, so whoever takes your job, or you after "
         "six months, has the faintest idea what is going on.")
plc("A vendor's motion library is clever inside and plain outside: MC_MoveAbsolute with a handful of inputs. Your own "
    "clever scan-time trick deserves the same: an FB with a plain interface and a comment that explains it.")

# ============================================================================== CH 6  2.5
chap(6, "The trip meter that drifts", "video 4.2.6 · 2.5 Floating Point Numbers (4:15)",
     "The printer's build plate went down 0.04 mm per layer, five thousand layers. Arun added it up on the trip meter "
     "and got 199.99. 'The plate travelled 200,' said the Old Mechanic. 'Your meter counts in a way that cannot hold "
     "0.04 exactly. Count whole micrometres instead, and the meter never drifts.'")
b.raw(svg(700, 110,
          box(20, 20, 270, 70, ["f32 trip meter: 199.99046 mm", "after 5000 x 0.04"], size=13, bold_first=True),
          box(380, 20, 270, 70, ["i64 counter: 200000 um", "= 200.000 mm, exact"], size=13, bold_first=True),
          cross(320, 55, 12), tick(670, 55, 10)))
b.p("From Python you may expect " + k("0.01 + 0.02") + " to give " + k("0.03") + ". But Rust implements standard "
    "IEEE 754 floating point (look it up if you are curious), and inaccuracy is built into how fractional numbers are "
    "stored. A 64-bit float is more accurate than a 32-bit one: his example works in 64 bits; add a few more zeros "
    "and it stops working again.")
panel("Small sums, money and the build plate", "", src("floats/src/main.rs", (4, 44)))
panel("What the meter showed", "", outbox("floats", last=21),
      after="Exactly as he said: 0.01 + 0.02 prints 0.03, two more zeros and it does not. One paisa added a million "
            "times: the f32 meter shows 9865.22 rupees, more than 134 rupees gone, never to be seen again; f64 is off "
            "in the tenth decimal; the fixed-point " + k("Decimal") + " says 10000.00. The build plate: f32 is "
            "almost 10 micrometres short after 5000 layers, f64 is close but not equal to 200.0, the whole-micrometre "
            "counter is exact.")
b.p("So: never, ever store money in a float. Your accountants will be upset when a balance gets big enough to lose "
    "precision and a few pennies vanish. Floats are not designed to store an exact number; they store an "
    "approximation with some precision. Your database probably has a money type (Postgres certainly does): use it. On "
    "the Rust side it usually maps to " + k("BigDecimal") + " from the crate " + k("bigdecimal") + ", pretty much "
    "the standard: fixed point, no lost pennies, the numbers add up.")
b.road("Today's road: the decimal used here", [
    k("bigdecimal") + " is not in this PC's crate cache (a download needs your word). The money run above uses "
    + k("rust_decimal") + " 1.42.1, which was in the cache: also a fixed-point decimal, the same lesson."])
b.p("And never compare two floats with " + k("==") + ". They may be very, very close, one ending in ...0001 and the "
    "other in ...9999, both fitting the standard, and not equal; sometimes there is more than one way to store the "
    "same number, which is even worse. To compare, use the crate " + k("approx") + ": helpers to check that numbers "
    "are absolutely equal, relatively equal, or equal within a margin of error; its documentation tells you "
    "everything. (Not in the cache either; the margin check by hand is in the run above: " + k("|diff| < 1e-9")
    + ".)")
panel("Who warns about float == ?", "Herbert: 'if you write float one equals float two, you get a compiler warning, "
      "incomprehensible until you follow the link'. Tried:", outbox("floats_clippy", last=13),
      after="No warning from the compiler, and none from plain Clippy: the lint " + k("float_cmp") + " now lives in "
                                                                                               "Clippy's pedantic group. Ask for pedantic (or for the lint by name) and it appears, with the link and a "
            "sensible help line.")
b.p("Porting C code built with the fast-math flag (which relaxes accuracy for trig functions and similar): you will "
    "almost never get Rust to give the same numbers. Rust's should be more accurate; the C version faster. If accuracy "
    "and precision matter more than speed, use a decimal type; arbitrary-precision numbers, stored effectively as "
    "strings, go far beyond the limits of normal numbers. 'I have yet to meet a programmer of more than a few years who "
    "was not bitten by something that looked as ordinary as adding 1.0 to 199.7.' (That one happens to print 200.7 "
    "here; 0.1 + 0.2 did not.)")
plc("The same rule as a PLC's REAL: position in a DINT of micrometres or encoder counts, converted to mm only for the "
    "HMI. Never test REAL = REAL; test ABS(a - b) < tolerance.")

# ============================================================================== CH 7  2.6
chap(7, "Left- and right-hand drive", "video 4.2.7 · 2.6 Platform & Feature Specific Code (6:20)",
     "The same van model was sold in India and in Germany. 'One dashboard,' said the Old Mechanic, 'the same buttons "
     "in the same order. Behind it, the wiring loom for the country. The driver never needs to know which loom is "
     "fitted, and the factory never fits both.'")
b.raw(svg(700, 140,
          box(250, 10, 200, 40, ["one dashboard: trait Backend"], size=12, bold_first=True),
          box(20, 90, 200, 40, ["text.rs (crossterm)"], size=12), box(250, 90, 200, 40, ["native_gl.rs (opengl)"], size=12),
          box(480, 90, 200, 40, ["web_gl.rs (opengl + wasm32)"], size=12),
          arrow(120, 90, 300, 50), arrow(350, 90, 350, 50), arrow(580, 90, 400, 50)))
b.p("Ninety-nine times out of a hundred Rust code works the same on every platform. Sometimes it is platform- or "
    "feature-specific: graphics through OpenGL, Vulkan, and Metal on a Mac. Rust has feature flags, and compiler "
    "directives that detect the platform. First question, though: most libraries take care of this for you, and do "
    "you even need cross-platform code? Deploying only to Linux, it is fine to use the " + k("nix") + " crate (POSIX "
    "only, some Linux-only features): you give up compatibility you will never need. Shipping to end users, not in a "
    "browser, you will meet Windows and Mac, and everything works until the one thing that is different; 'from "
    "experience, it's usually Windows'.")
b.p("Feature flags in Cargo.toml change which crates are available: that part is well documented. Less documented is "
    "making it work inside your library. His preferred way: multi-file modules (" + k("mod whatever;") + "). His "
    "example is from bracket-lib, a library he maintains: text rendering through crossterm or graphics through "
    "OpenGL, and OpenGL either native or in a browser through WebAssembly (a limited profile). That is where "
    "directives turn gnarly: " + k('#[cfg(all(not(feature = "opengl"), feature = "crossterm"))]') + ": compile the "
    "next line or block only if everything listed is true. The backends cannot be true together, so the attributes "
    "stack up: a combinatorial explosion with many backends.")
panel("One Renderer, three files", "Rebuilt in miniature: the same type " + k("Renderer") + " exported from three "
      "modules, each compiled only for its feature and target, all keeping one trait:",
      src("platform/Cargo.toml", (6, 9)), src("platform/src/backend/mod.rs"),
      src("platform/src/paths/mod.rs", (3, 16), "WRITTEN (platform/src/paths/mod.rs: one function, a file per platform)"))
panel("Built with different flags", "After each build a script looked inside the program file for the backend names:",
      outbox("platform_run"),
      after="Only the chosen backend is in the binary: no bloat. With no backend at all, the build stops with the "
            "message we wrote. On " + k("--features opengl") + " both features are on (crossterm is the default), "
            "and the " + k("not(feature = \"opengl\")") + " rule picks OpenGL.")
b.p("Platforms: " + k("#[cfg(windows)]") + ", Linux, Mac; and " + k("unix") + ", basically everything that is not "
    "Windows. Tie whole modules to a feature or platform, export the same type with the same interface from each, "
    "perhaps a shared trait they all implement, and flag the " + k("use") + " as well, importing into one generic "
    "module (the hardware abstraction layer) so there is only one " + k("Renderer") + ". Teams can split by platform; "
    "the build takes the module that matches. Cross-compiling still works: compiling for WebAssembly sets the wasm "
    "flag, " + k('target_arch = "wasm32"') + ".")
panel("Cross-compiling from this Windows PC", "Three targets and the flags each one sets, then a Linux check and a "
      "WebAssembly build:", outbox("platform_targets"),
      after="Linux sets " + k("unix") + ", so the unix file (which uses " + k("std::os::unix") + ") is compiled and "
            "checked here without a Linux machine. WebAssembly is neither windows nor unix: the third settings file "
            "and the WebGL backend went in, and nothing else.")
b.p("It gets messy; some mess is unavoidable. Save yourself complexity by always offering a trait or generic type as "
    "the interface, and tag whole files, not single lines. Do not mark this block for Windows and that block for Mac "
    "inside one function: it quickly becomes spaghetti, utterly unreadable. Maybe a whole function; better a module "
    "'figure out the file path', marked Windows as a whole, beside its Linux and Mac twins.")
panel("Why the tag goes on the file", "The settings function written once, for Linux only, with no " + k("cfg")
      + ", compiled on this Windows PC:", excerpt("platform_spaghetti", [(12, 18), (34, 42)]),
      after="On Windows " + k("std::os::unix") + " does not exist. Tagged per file, the Windows build never even "
            "reads that code.")
b.mentor("Like everything in Rust: take the complicated thing and give it a simple facade. Whoever does not work on "
         "platform code sees one interface; the platform people make it work underneath. Less work, easier teamwork, "
         "clearer code.")
plc("One project, several target PLCs: the same POU interfaces, with the I/O mapping and hardware-specific blocks "
    "chosen per device. The application code never asks which CPU it runs on.")

# ============================================================================== SIDE PAGE  4.2.8
side("The Module 2 review", "Side page · 4.2.8 Module 2 Review (PDF) · 4.2.9 Quiz",
     "Seven printed pages, one per lesson: a summary, the key takeaways, the key concepts. Everything in them is in "
     "chapters 1 to 7. The quiz is yours, and stays unopened here.")
b.table(["Lesson", "The review's key words", "Ch"], [
    ["2.0 iterators", "functional vs imperative style; chaining; compiler optimisations; Rayon; "
     + k(".iter()") + " gives " + k("&T") + ", " + k(".into_iter()") + " moves " + k("T"), "1"],
    ["2.1 cloning", "clone, code smell, deep copy, references, smart pointers (an Arc clone only bumps a count)", "2"],
    ["2.2 not OOP", "OOP, traits, composition ('A has a B'), borrow checker, idiomatic Rust", "3"],
    ["2.3 small functions", "small functions, inlining (by heuristics), readability, testability, composability", "4"],
    ["2.4 clever code", "clever code, readability, maintainability, facade (a simple interface hiding a subsystem), "
     "premature optimisation", "5"],
    ["2.5 floats", "floating point, precision, IEEE 754, fixed point (bigdecimal), approximate comparison (approx)", "6"],
    ["2.6 platform code", "cross-platform, feature flags (switched on with cargo arguments), " + k("#[cfg(...)]")
     + ", conditional compilation, abstraction layer", "7"],
])
b.p("One slip on the paper: page 1 (Lesson 2.0) is headed 'Module 1: Tooling'.")

# ============================================================================== CH 8  3.0
chap(8, "The toll road", "video 4.3.1 · 3.0 TANSTAAFL (3:58)",
     "The new highway saved an hour. At the end of it stood a toll booth. 'Every faster road has a booth somewhere,' "
     "said the Old Mechanic. 'Sometimes the toll is money, sometimes time, sometimes your patience. Pay it on purpose, "
     "and know what you bought.'")
b.p("Module 3 is general wisdom Herbert collected over the years. This one comes with a story: long ago, when the "
    "internet was young, on a forum for game developers, he talked to someone whose handle was Tanstaafl. For a long "
    "time he thought the man was German; in a one-to-one chat he learnt: 'No, I'm from New York, it's an acronym: "
    "There Ain't No Such Thing As A Free Lunch.' Probably true in New York, he thought; only later did he see it is a "
    "programming idiom to keep in mind always.")
b.p("Rust runs fast, and the price is a compiler that is slow compared with other languages: the more optimisations "
    "you switch on, the faster the program and the slower the compiler. The same build, three ways:")
panel("The primes program: build time against run time", "", outbox("tanstaafl"),
      after=f"Debug builds in {TS_BUILD[0]} s and runs for {TS_RUN[0]} s. Release builds in {TS_BUILD[1]} s and runs "
            f"in {TS_RUN[1]} s. The heaviest optimisation (link-time optimisation over the whole program, one code "
            f"unit) takes {TS_BUILD[2]} s to build and runs in... {TS_RUN[2]} s: the toll was paid and, for this "
            f"program, nothing was bought except a smaller file ({TS_SIZE[2]} against {TS_SIZE[1]} bytes). Measure "
            f"before you pay.")
b.p("Every trade-off in Foundations and in his other classes is exactly that, a trade, not a free lunch:")
b.table(["You can trade", "for", "His note"], [
    ["developer time spent optimising", "execution time, cheaper servers and data-centre space",
     "or the reverse: accept more run time and cost to keep the developers fast. No right answer; your company "
     "chooses where on the spectrum"],
    ["readability", "performance", "clever code gets messy to look at; more time documenting can keep it "
                                   "maintainable, but 'it's quite a dance' and it takes time: is it worth wading knee-deep into the swamp, "
                                   "when Rust already beats many high-level languages?"],
    ["compile time", "execution time and developer speed", "traits, generics and especially macros make the compiler "
                                                            "work harder but give a friendly interface; buying the developers a faster computer may be worth it"],
])
b.mentor("Everything is a trade-off: performance, cost, compile time, development time, the cognitive load of "
         "understanding what you look at. Nothing is free.")
plc("A faster task cycle costs CPU load; more diagnostics cost scan time; a richer HMI costs commissioning days. The "
    "good engineer knows which toll he is paying.")

# ============================================================================== CH 9  3.1
chap(9, "The roof box", "video 4.3.2 · 3.1 YAGNI: You Ain't Gonna Need It (4:34)",
     "Arun fitted the van with a roof box, a bike rack, a second spare wheel and a fridge, for every trip he could "
     "imagine. The first delivery went across town. 'You ain't gonna need it,' said the Old Mechanic, and nothing "
     "more.")
b.p("Early in his career Herbert wrote a truly beautiful piece of code. He had sorted through everything that could "
    "possibly interact with it and spent a week gold-plating it: by mid-90s Windows DLL standards it did everything, "
    "with interfaces for every way you might use it. He sent it to the team and got a one-word reply: 'YAGNI'. "
    "Someone explained the acronym: You Ain't Gonna Need It. He still did not get it, so he read how they used his "
    "library: one function of the fifty or more he wrote. He still felt good, because it was fine code, but nobody "
    "used it: a little depressing. It all got deleted, because compilers then were not as good at removing code you "
    "do not use: very depressing. It ended up on a floppy disk in his cupboard; he does not even remember how it worked.")
panel("Today the compiler says it for you", "A library of six ways to count layers, a program that uses one:",
      excerpt("yagni", [(1, 11), (13, 20), (36, 42)]),
      after="Five warnings, one for each function nobody calls (the three in the middle are cut out here). In a "
            "program the compiler does not even keep them. In a library they stay public and quiet, so the question "
            "is yours to ask.")
b.p("A valuable lesson, for life and for development: focus on what your code needs to do, and make the hot path, "
    "what you need first, first. You will be brimming with ideas for other uses: great. Note them down, document how "
    "you could build them; that is good personal development. But the company pays you for code it is going to use, "
    "and you want to avoid the sad-panda moment of a thousand lines written and two of them used (or three: 'I put up "
    "three fingers and said two').")
b.p("His advice to lower-level managers: walk around saying 'YAGNI' to your junior developers. Do not explain, look "
    "wise, look grumpy, walk past; when someone asks, explain. Otherwise you end up writing Windows: one of the most "
    "amazing pieces of code ever written, which never throws anything away. There are still calls for parts of 16-bit "
    "Windows from the early 90s: CreateWindow, CreateWindowEx, 'with options', 'with options Ex', version after "
    "version, never removable because code from twenty years ago must still run.")
b.mentor("Focus on what you need and finish the project. If your idea really matters, go and talk to the people "
         "who will use your code; persuade them they want it, and then you ARE going to need it. That is the other "
         "way to use YAGNI. Do not invent things just because they are cool.")
plc("The library full of function blocks 'for the next machine' that nobody ever instantiates, and that every new "
    "engineer must still read to find the three that run.")

# ============================================================================== CH 10  3.2
chap(10, "Doors and corners", "video 4.3.3 · 3.2 Domain Boundaries (4:50)",
     "The van crossed the border twice a week. Both customs offices were friendly, both followed their rules, and "
     "every month a load was still held up: one office wanted the weight in kilograms, the other read it as pounds. "
     "'Nothing wrong on either side,' said the Old Mechanic. 'Everything wrong in the middle.'")
b.raw(svg(700, 110,
          box(20, 20, 220, 70, ["team one's code", "unit tests: all pass"], size=12, bold_first=True),
          box(460, 20, 220, 70, ["team two's code", "unit tests: all pass"], size=12, bold_first=True),
          arrow(240, 55, 460, 55, "the boundary: the bugs live here", ly=45), cross(350, 80, 10)))
b.p("In large systems, especially distributed ones, the bugs are at the domain boundaries, together with the things "
    "that are technically not bugs but become integration bugs: what you thought you expressed is not what the user of "
    "your code thought you expressed. Very common. In one of his books Herbert slipped in a line: 'doors and corners, "
    "that's where they get you'. A doorway is a connection between two chunks of code. Team one writes its code and "
    "unit-tests it: it works. Team two the same. Join them, and the bugs are almost always where they connect, "
    "because something in the documentation was not clear and neither side quite knew what to expect.")
b.p("Worst with FFI: you link a C library twenty years old, whose users know its fifteen-year-old bugs and work around "
    "them; unless you wade through discussions such as the Linux kernel mailing list you may never learn what not to "
    "do. So it is partly communication, partly defensive programming: even if you like team two (down the hall, lunch "
    "together), check the preconditions of all data coming in from them, and the postconditions of what you send out; "
    "explain what will not work and why, and write it down. Otherwise you get integration issues no unit test in the "
    "world catches. Integration testing belongs in your pipeline: test both modules together, do not only mock each "
    "other and test in isolation.")
panel("Say plainly what you cannot do", "His line-level advice: 'this function never works if x is less than 3', so "
      "make the error message say exactly that, and maybe the docs say why:",
      src("domain/src/main.rs", (7, 41)), outbox("domain", last=4),
      after="Whoever calls it with a 10 um layer learns the reason from the message, not from a meeting.")
b.p("Boundaries are also where performance problems appear. Sharing data through network calls is great, and on one "
    "box through localhost it is almost instant; across several boxes you add bandwidth. Calling Go from C or Rust and "
    "back costs a small delay for marshalling (much faster than it was, but always there). Even creating a thread and "
    "sending it data is the same question. Do enough work to justify the call: making a network connection is probably "
    "the slowest thing you do if your functions are tiny, 'a hundred, two hundred microseconds on some platforms', and "
    "worse when far away.")
panel("What one request costs, on this PC", "The same tiny job (add one) a thousand times: as a function call, as a "
      "round trip to a worker thread, and as a fresh localhost TCP connection each time:",
      outbox("domain", first=5),
      after=f"A function call: about 1 ns. A thread round trip: about {THR} ns. A new localhost connection: about "
            f"{int(TCP) // 1000} microseconds, right where Herbert said, and that is without leaving the machine.")
b.mentor("Think about how your benchmarks meet your external dependencies, and remember those are where the bugs "
         "happen; they are communication bugs more than code bugs. Keep the conversation open, so what you send is "
         "what they think you send, and what they do with it is what you think they do. That is why architects have "
         "the jobs they have.")
plc("Two controllers on a fieldbus, each commissioned alone and both fine: the trouble is the byte order, the scaling "
    "and the unit of the shared words. Write the interface list first, and check every received value's range.")

# ============================================================================== CH 11  3.3
chap(11, "The garage's waiting room", "video 4.3.4 · 3.3 Taming Compile Times (2:50)",
     "Every change to the van meant an hour in the garage's waiting room. The Old Mechanic did not make the mechanics "
     "faster. He bought a faster lift, split the van's jobs into small bays that work at the same time, and stopped "
     "rebuilding the parts that never change.")
b.p("Herbert loves Go's compiler: write the code, hit compile, it is done. With Rust the program runs very fast, but "
    "you wait for the compiler, and as more and more modules come in it gets painful. To keep the team happy: fast "
    "storage. More RAM in his laptop helped; a fast M.2 internal drive made a massive difference, 'link times went "
    "through the floor'. Beyond a certain amount of RAM, faster storage means faster links. Use workspaces, so you "
    "are not recompiling everything every time.")
panel("Cargo is very parallel", "The same crate built from clean on one core and on all twelve; then rebuilt with "
      "nothing changed, and with one file touched:", outbox("compile_jobs"),
      after=f"One core {CJ_T[0]} s, all cores {CJ_T[1]} s. Nothing changed: nothing compiled. One file touched: only "
            "that crate compiled again, in a fraction of a second. That is incremental compilation: break a big, "
            "settled piece of code into its own crate and it compiles once and almost never again, unless the "
            "compiler flags change.")
b.p("Cargo is very parallel; Rust is all about parallelism. Code broken into many small module files compiles a lot "
    "faster than a handful of big files, because they compile at the same time and the linker, mostly disk speed, "
    "becomes the bottleneck when it combines them.")
panel("One target folder for every project", "An environment variable, " + k("CARGO_TARGET_DIR") + ", sends every "
      "project's build to the same place. Two shops that both use the decimal crate:", outbox("compile_shared"),
      after="The second project compiled only itself: the dependencies were already in the shared folder. His "
            "warning: with different compiler flags you cannot rely on everything in a shared folder being "
            "compatible, and you get recompiles that way.")
b.p("And be aware that macros add a whole extra layer of work for the compiler. Use them, they are really cool, but "
    "there is no such thing as a free lunch, 'and macros are quite an expensive lunch'.")
panel("The price of a derive", "Four hundred small structs, plain, and the same with five derives each (two of them "
      "serde's macros):", outbox("compile_macros"),
      after=f"From clean: {CM_T[0]} s plain against {CM_T[2]} s derived (the macro machinery itself must be built "
            f"first). One file touched: {CM_T[1]} s against {CM_T[3]} s, because every derive runs again on every "
            "build of that crate.")
plc("A big CODESYS project that downloads the whole application after a one-line change, against one where the "
    "settled libraries are compiled once and only the changed POU goes down.")

# ============================================================================== SIDE PAGE  4.3.6
side("The Module 3 review", "Side page · 4.3.5 Quiz · 4.3.6 Module 3 Review (PDF)",
     "Four printed pages. The quiz is yours, unopened here.")
b.table(["Lesson", "The review's key words", "Ch"], [
    ["3.0 TANSTAAFL", "(the page under this title repeats Lesson 2.6's text word for word: TANSTAAFL has no summary in "
                      "any of the reviews; chapter 8 is the summary)", "8"],
    ["3.1 YAGNI", "YAGNI, scope creep (requirements growing uncontrolled), complexity, maintainability, the hot path; "
                  "'note ideas down, build them when they are required and agreed by users'", "9"],
    ["3.2 domain boundaries", "boundaries (API endpoints, calls between modules, inter-process communication), "
                              "integration bugs, communication bugs, preconditions and postconditions, performance across boundaries; "
                              "'document inputs, outputs, errors and when a function may panic'", "10"],
    ["3.3 compile times", "compile times, link times, workspaces, parallel compilation, incremental compilation; "
                          "fast SSD and enough RAM; small crates and modules; macros cost", "11"],
])

# ============================================================================== CH 12  outro
chap(12, "The last mile", "video 4.4.1 · The Best Practices Outro (4:31)",
     "On the last evening the Old Mechanic did not teach anything new. He walked round the van with Arun and touched "
     "each thing they had fixed, one by one, and then handed him four books for the road.")
b.p("Herbert's summary, in three parts. Tooling: cargo is very powerful, it supports plug-ins, it is extensible. "
    "Format your code, and connect git to the formatter so unformatted code is never committed: that has nasty "
    "repercussions in a shared repository, because blame should show who made a change, not the last person who "
    "remembered to run " + k("cargo fmt") + ". Clippy is the friend who follows you around nagging you towards "
    "idiomatic code; it can be irritating, you learn to live with it, and after a while it stops nagging because you "
    "do the right thing. Documentation, everyone's least favourite topic: why it matters, and the Rust way with its "
    "tooling. Dependencies: thousands of crates, growing all the time, hard to know the good ones, easy to import a "
    "vulnerability or a licence problem; so cargo audit and cargo deny, so you are not caught by a well-known or "
    "freshly found vulnerability (the databases update fast) and you do not open-source your project by linking "
    "something GPL; keep dependencies up to date; vendor them for repeatable builds. (Book 16.)")
b.p("Code: favour iterators (more options in the future, and idiomatic Rust), minimise cloning, do not emulate "
    "object-oriented programming, favour small functions; 'don't write clever code' applies to Rust too, but Rust "
    "encourages cleverness, so handle it without making something unreadable or unmanageable; the caveats of floating "
    "point; the differences between Mac, Windows and Linux. General: TANSTAAFL, always true; YAGNI, do not write what "
    "you do not need; the doors and corners between systems, where communication bugs hide more than code bugs; and "
    "how to speed up the compiler. (Chapters 1 to 11.)")
b.p("With Ultimate Rust Foundations beside it, 'you've got an arsenal to get you going'. His reading list:")
b.table(["Book", "Why, in his words"], [
    ["Code Complete (Steve McConnell, Microsoft Press)", "makes you a better programmer in any language"],
    ["The Pragmatic Programmer", "the same; it coined 'don't repeat yourself'"],
    ["Zero To Production in Rust", "walks through building an enterprise application, from zero to production"],
    ["Rust in Action (Tim McNamara)", "short and sweet examples: 'I want to do this with Rust, here is the idiomatic way'"],
    ["The Rust Programming Language", "for whenever you are really stuck: the whole language well defined, explained "
                                      "well by Steve Klabnik"],
])
b.p("'So thank you for joining me.'")

# ============================================================================== SIDE PAGE  4.5.1
side("The full final review", "Side page · 4.5.1 Full Final Review (PDF) · 4.5.2 Final Exam",
     "Nineteen printed pages: the three module reviews one after the other (Module 1 on pages 1 to 8, Module 2 on 9 "
     "to 15, Module 3 on 16 to 19). Nothing new beyond them, and the same three slips: page 8 repeats page 7's key "
     "concepts, page 9 is headed Module 1, page 16 gives TANSTAAFL the platform lesson's text. The final exam is "
     "yours, unopened here.")

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Today\'s road</div><h1>Where the road has changed</h1>'
      "<p class=\"story\">Every place where a run on this PC (Rust 1.96, edition 2024) differs from the video, or "
      "where something could not be run.</p></div>")
b.table(["In the video", "Today, on this PC", "Ch"], [
    ["imperative 187,500 ns vs iterator 62,000 ns", "the first loop also pays for the first print; run again last it "
                                                   "is close to the others", "1"],
    ["17,984 primes, 1.09 s both ways, Rayon 0.1 s", f"17,984; {PR_REL[0][1]} s both ways, Rayon {PR_REL[2][1]} s "
                                                     "(release, 12 threads)", "1"],
    ["'a compiler warning' on float ==", "none from rustc or plain Clippy: " + k("float_cmp") + " is in Clippy's "
                                                                                                 "pedantic group", "6"],
    [k("bigdecimal") + ", " + k("approx"), "not in the crate cache (downloads need your word); "
                                         + k("rust_decimal") + " and a margin check by hand used instead", "6"],
    ["'add 1.0 to 199.7 and be surprised'", "prints 200.7 here; 0.1 + 0.2 and 0.0001 + 0.0002 do surprise", "6"],
    ["'more optimisation: faster program'", "lto = fat built slower and ran no faster for the primes program", "8"],
    ["new connection '100, 200 microseconds'", f"about {int(TCP) // 1000} microseconds on localhost", "10"],
    ["Module 3 review, TANSTAAFL page", "a copy of the 2.6 page; no TANSTAAFL summary anywhere", "side"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the road</div><h1>What the driver knows now</h1>'
      "<p class=\"story\">Arun planned his routes, lent the logbook instead of copying it, built his van from parts, "
      "kept his trips short, put his shortcut on the map, counted the plate in whole micrometres, fitted one dashboard "
      "to every country, paid only the tolls he meant to, left the roof box at home, read the papers at every border "
      "and kept the garage quick. 'Ultimate Rust Best Practices, done,' said the Old Mechanic. 'Now drive the "
      "machine.'</p></div>")
b.table(["rcnc, stage S3 (shop-floor quality) and later", "From today"], [
    ["the hatch-line generator for one layer as an iterator pipeline; all layers with Rayon (S5)", "ch 1"],
    ["status passed as " + k("&Machine") + "; shared state in an " + k("Arc") + " (S5)", "ch 2"],
    [k("Machine") + " has axes, a laser, a recoater: composition, no trait trees", "ch 3"],
    ["each command a short function with a test (S3 boss)", "ch 4"],
    ["Z and W counted in whole micrometres (5000 x 0.04 mm = 200000 um), mm only on the HMI", "ch 6"],
    ["the LinuxCNC HAL part behind " + k("#[cfg(target_os = \"linux\")]") + ", a simulator elsewhere (S9)", "ch 7"],
    [k("MachineError") + " messages that say the limit and the reason (S3)", "ch 10"],
    ["the machine library as its own crate in a workspace", "ch 11"],
])
b.wisdom("Plan the route, lend before you copy, build from parts, keep trips short, sign your shortcuts, count in "
         "whole steps, give every country the same dashboard, know your tolls, leave the roof box, check the papers "
         "at the border.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["imperative, functional", "step-by-step instructions / a pipeline of operations on data", "1"],
    ["iterator, adapter", "something that hands out items one at a time / a step like filter or map", "1"],
    [k("zip") + ", " + k("chain") + ", " + k("fold") + ", " + k("reduce"), "pair two iterators / one after another / "
                                                                          "accumulate / combine pairwise", "1"],
    [k("skip") + ", " + k("nth") + ", " + k("step_by"), "drop the first n / take item n / every n-th item", "1"],
    [k("iter()") + ", " + k("into_iter()"), "borrow each item / move each item out (the collection is used up)", "1"],
    ["Rayon, " + k("into_par_iter"), "the crate that spreads an iterator over all cores", "1"],
    ["code smell", "a sign that something may be wrong; not proof", "2"],
    ["deep copy", "a copy of everything, all the way down", "2"],
    ["OOP, inheritance", "objects in class trees / a class taking over another's insides", "3"],
    ["composition", "a struct made of other structs: A has a B", "3"],
    [k("Any") + ", downcast", "a type checked at run time / turning it back into a concrete type", "3"],
    ["inlining", "the compiler pastes a small function's body into the caller", "4"],
    ["LTO", "link-time optimisation: optimise across the whole program", "4, 8"],
    ["pure function", "changes nothing outside; same input, same output", "4"],
    ["facade", "a simple interface in front of something complicated", "5"],
    ["premature optimisation, profiler", "making code fast before knowing where it is slow / the tool that measures "
                                         "where the time goes", "5"],
    ["IEEE 754", "the standard for floating-point numbers", "6"],
    ["fixed point, decimal", "a number with a fixed count of decimal places, exact", "6"],
    ["fast-math", "a C compiler flag that trades accuracy for speed", "6"],
    ["feature flag, " + k("#[cfg]"), "an optional part of a crate / compile this only when a condition holds", "7"],
    ["target, cross-compiling", "the platform you build for / building for another platform", "7"],
    [k("compile_error!"), "stop the build with your own message", "7"],
    ["TANSTAAFL, YAGNI", "There Ain't No Such Thing As A Free Lunch / You Ain't Gonna Need It", "8, 9"],
    ["hot path, scope creep", "the code that runs most / requirements that keep growing", "9"],
    ["domain boundary", "where two parts, teams or programs meet", "10"],
    ["precondition, postcondition", "what must hold before a call / what the call promises after", "10"],
    ["integration test", "testing parts together, not each alone", "10"],
    ["marshalling", "packing data to cross from one language or process to another", "10"],
    ["incremental compilation, " + k("CARGO_TARGET_DIR"), "only recompiling what changed / where cargo puts its "
                                                            "build output", "11"],
    ["derive macro", "code the compiler writes for you from " + k("#[derive(...)]"), "11"],
])

b.render(HERE / "driving_lessons_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
