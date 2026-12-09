"""The Test Bench: Book 19. Ultimate Rust 2: Intermediate Concepts (Part 5), Module 2 lessons 2.10-2.16 (common
traits, creating errors, handling errors, unit tests, integration tests, and the two exercises).

Source: the captured videos 5.2.10-5.2.16 (every detail in notes.md). Every output box is a real run on this PC:
python notes/book/u2b/code/ws_run.py.
Build: python notes/book/u2b/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, car, cross, svg, text, tick, truck  # noqa: E402

b = Book("The Test Bench - Ultimate Rust 2, Module 2 (part 2)", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "19_ultimate_rust_2_test_bench.pdf"


def k(s):
    return f"<code>{E(s)}</code>"


def src(rel, keep=None, label=None):
    rows = (HERE / "code" / "ws" / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if keep:
        rows = rows[keep[0] - 1:keep[1]]
    return f'<div class="lbl">{E(label or f"WRITTEN ({rel})")}</div><div class="code">{E(chr(10).join(rows))}</div>'


def code(txt, label="WRITTEN"):
    return f'<div class="lbl">{E(label)}</div><div class="code">{E(txt.strip(chr(10)))}</div>'


def rows_of(name, first=None, last=None, tight=True):
    rows = b.out_text(name).splitlines()
    if first or last:
        rows = rows[(first or 1) - 1:last]
    if tight:  # the compiler's lone '|' spacer lines carry nothing on paper
        rows = [r for r in rows if not re.fullmatch(r"\s*\|?\s*", r)]
    return rows


def outbox(name, label="THE MACHINE SAYS (real run)", first=None, last=None, tight=True):
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows_of(name, first, last, tight)))}</div>'


def shot(name, caption, width="100%"):
    return (f'<div class="lbl">{E(caption)}</div>'
            f'<img src="code/{name}" style="width:{width}; border:1.5px solid #000; filter: grayscale(1); '
            f'margin-bottom:2mm;">')


def panel(title, txt="", *blocks, after=""):
    s = '<div class="scene">' + (f"<h3>{E(title)}</h3>" if title else "")
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Test Bench · Chapter {n}", title, video, story)


def plc(s):
    b.raw(f'<div class="scene"><h3>{PLC}</h3><p>{s}</p></div>')


def your_road(title, steps, answer):
    li = "".join(f"<li>{s}</li>" for s in steps)
    b.raw(f'<div class="road"><b>Your road: {E(title)}</b><ol style="margin:1mm 0 1mm 0;">{li}</ol>'
          f'<p class="small">Try it before you turn the page. The Old Mechanic\'s walk-through is at the back: {answer}.'
          f"</p></div>")


def find(name, pat):
    m = re.search(pat, b.out_text(name))
    if not m:
        raise SystemExit(f"{name}: no match for {pat!r}")
    return m


# ---- facts from the real runs ---------------------------------------------------------------------------------
ANYHOW_V = find("handle_anyhow", r"anyhow-([\d.]+)").group(1)
assert "Stack backtrace:" in b.out_text("handle_anyhow")
assert "Doc-tests hello" not in b.out_text("tests_fail") and "Doc-tests hello" in b.out_text("tests_nofailfast")
assert "E0004" in b.out_text("errors_nonexhaustive") and "E0665" in b.out_text("traits_corners")

# ============================================================================== COVER
b.cover("The Test Bench",
        "Nathan's second week in the workshop: the standard fittings every part should carry, the fault report form, "
        "what to do when a fault comes in, the test bench and the road test (Ultimate Rust 2: Intermediate Concepts, "
        "Module 2 lessons 2.10 to 2.16)",
        svg(700, 300,
            car(20, 130, 0.9, ""),
            box(190, 20, 150, 44, ["1 the fittings", "common traits"], size=11, bold_first=True),
            box(350, 20, 150, 44, ["2 the fault form", "your error type"], size=11, bold_first=True),
            box(510, 20, 150, 44, ["3 a fault comes in", "handle or pass up"], size=11, bold_first=True),
            box(190, 84, 230, 44, ["4 the test bench", "unit tests, doc tests"], size=11, bold_first=True),
            box(430, 84, 230, 44, ["5 the road test", "integration tests"], size=11, bold_first=True),
            box(190, 148, 470, 44, ["at the back: the two exercise walk-throughs", "traits · errors"],
                size=11, bold_first=True),
            arrow(190, 236, 660, 236, "a part that says what it is, reports what went wrong, and is proven", ly=226),
            text(420, 284, "fit the standard fittings, fill in the form, put it on the bench", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The second of five books for Nathan Stocks' Ultimate Rust 2. Module 2 goes on in pairs, a "
      "lecture then an exercise, except the two testing lessons, which have their exercise in the next book. Each "
      "exercise is a 'Your road' job in its chapter; Nathan's walk-through is at the back. His examples and the course's "
      "exercises were run on this PC; where today's Rust differs from the 2021 videos, a 'Today's road' box says "
      "so.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["the standard fittings on every part", "the common traits: " + k("Debug") + ", " + k("Clone") + ", "
     + k("Copy") + ", " + k("Default") + ", " + k("PartialEq") + ", " + k("Eq") + ", " + k("From") + "/"
     + k("Into"), "standard interfaces every FB offers: monitor view, init values, compare, convert"],
    ["the fault report form", "your own error type: an enum, " + k("Debug") + " + " + k("Display") + " + "
     + k("Error"), "the machine's alarm list: number, text, class"],
    ["a fault comes in", k("panic!") + ", " + k("if let") + ", " + k("unwrap_or") + ", " + k("?") + ", anyhow",
     "E-stop, warning, substitute value, pass the alarm up"],
    ["the test bench", "unit tests: " + k("#[cfg(test)]") + ", " + k("#[test]") + ", the assert macros",
     "testing one FB in the simulator"],
    ["the road test", "integration tests in " + k("tests/"), "the factory acceptance test"],
])

# ============================================================================== CH 1  2.10
chap(1, "The standard fittings", "video 5.2.10 · 2.10 Common Traits (13:26)",
     "Every bolt in the store had a part number on it, came in a standard size, and could be copied on the lathe. "
     "'Your parts should be the same,' said Nathan. 'In Rust the standard fittings are a handful of traits.'")
b.raw(svg(700, 160,
          box(250, 10, 200, 56, ["Puzzle", "a part on the bench"], size=13, bold_first=True),
          box(10, 100, 100, 46, ["Debug", "{:?}"], size=12, bold_first=True),
          box(125, 100, 100, 46, ["Clone", ".clone()"], size=12, bold_first=True),
          box(240, 100, 100, 46, ["Copy", "marker"], size=12, bold_first=True, dash=True),
          box(355, 100, 100, 46, ["Default", "::default()"], size=12, bold_first=True),
          box(470, 100, 100, 46, ["PartialEq", "==   (Eq)"], size=12, bold_first=True),
          box(585, 100, 105, 46, ["From/Into", "convert"], size=12, bold_first=True),
          arrow(300, 66, 60, 100), arrow(330, 66, 175, 100), arrow(350, 66, 290, 100),
          arrow(370, 66, 405, 100), arrow(390, 66, 520, 100), arrow(420, 66, 637, 100)))
b.p("What can implement a trait? Four things: structs, enums, closures and functions. Closures and functions only "
    "implement a few advanced traits, so Nathan sticks to structs and enums. Some traits are DERIVABLE: the "
    + k("derive") + " attribute writes the code for you. A trait can be derived if it has a derive macro; its "
    "documentation usually says so.")
b.p(k("Debug") + " is derivable if everything inside it is Debug, and all the primitive types and most library "
    "types are. It powers debug formatting, " + k("{:?}") + ", a one-line description that looks a lot like the "
    "definition: the struct's name, braces, each field's name, a colon, its value. And pretty debug, " + k("{:#?}")
    + ", the same with lots of whitespace, indentation and newlines. It is not exactly code: pasted back, the text "
    "for the name would have to be turned into a String. Still a great representation.")
b.p(k("Clone") + " lets a value be cloned with " + k(".clone()") + "; derivable if everything inside is Clone, "
    "listed with a comma: " + k("#[derive(Clone, Debug)]") + ". Unlike Python or Ruby, there is no interpreter "
    "looking at objects while the program runs: if something can be cloned in Rust, it implemented Clone at compile "
    "time.")
b.p(k("Copy") + " is special: a MARKER trait. A Copy type is copied instead of moved, wherever a move would "
    "happen. That makes sense for small values that live entirely on the stack, like integers, floats and booleans. "
    "A type that uses the heap at all cannot be Copy, so " + k("Puzzle") + " cannot: its " + k("String") + " is not "
    "Copy. The enum " + k("PuzzleType") + " has a single unit variant (no data), and unit variants are Copy, so "
    "derive Copy... it will not compile.")
panel("Copy without Clone", "", outbox("traits_corners", first=1, last=32),
      after="Copy is a SUBTRAIT of Clone: to implement a trait you must implement all its parent traits. The "
            "compiler even shows the line in the standard library: " + k("pub trait Copy: Clone") + ". With "
            + k("#[derive(Clone, Copy)]") + " it works. Good use: tiny structs and enums with trivial data are "
            "faster to copy than to deal with references and moves.")
panel("Debug, pretty Debug, Clone, Copy", "", src("fittings/src/bin/derive.rs", (2, 26)), outbox("traits_derive"),
      after=k("take(kind)") + " got a copy; " + k("kind") + " is still there afterwards.")
b.p("Now implementing a trait by hand, in three easy steps. 1. Bring the trait into scope with " + k("use") + ". "
    "This is a common stumbling block: tutorials and Stack Overflow answers assume you already know. Some standard "
    "traits are in scope already through the standard prelude, including all of today's; for others, the trait's "
    "doc page has the full path at the top, or the IDE adds the " + k("use") + " for you. 2. The boilerplate: let "
    "the IDE generate the required functions, or copy them from the example section of the docs. 3. Fill them in.")
b.p(k("Default") + " is in the prelude and derivable, but the derived one gives zero for numbers, empty strings and "
    "empty collections. Not what Nathan wants for a puzzle, so by hand. rust-analyzer's boilerplate body is "
    + k("todo!()") + ", which panics with 'not yet implemented', so replace it. The default puzzle: "
    + k("PUZZLE_PIECES") + " pieces, named Forest Lake. Why not just a " + k("new()") + "? Because Default makes "
    "an idiomatic pattern possible: customise some fields, the rest default. " + k("..") + " is the range "
    "operator, and here it is STRUCT UPDATE SYNTAX: common, and used again in the Rusty Engine projects.")
panel("Default by hand, and struct update syntax", "", src("fittings/src/bin/default.rs", (2, 34)),
      outbox("traits_default"),
      after="The last line is the derived Default on a second struct: 0, an empty string, an empty vector. That is "
            "why Nathan wrote his own.")
b.p(k("PartialEq") + " and " + k("Eq") + " (Nathan says 'equal' for Eq, which is what it means in the standard "
    "library). PartialEq does the actual equality test. Eq is a marker you may add if equality is reflexive, "
    "transitive and symmetric; he skips the formal definitions, one example is enough: if a value is not equal to "
    "itself, the type cannot be Eq. Floats have NaN, which is not equal to itself, so floats are PartialEq but not "
    "Eq. Both are in the prelude. The boilerplate is " + k("fn eq(&self, other: &Self) -> bool") + ".")
b.p("Syntactic sugar, again ('repetition is the mother of learning'): " + k("&self") + " is short for "
    + k("self: &Self") + ", and " + k("Self") + " is " + k("Puzzle") + ". Written out, it is clear that " + k("eq")
    + " compares its own puzzle with another one, through immutable references; the short form is the idiomatic "
    "one. His first version: equal if both fields are equal. String equality means identical bytes, so that "
    "satisfies Eq as well, and " + k("impl Eq for Puzzle {}") + " with empty braces adds the marker. What does Eq "
    "buy you? Not a lot: a Puzzle can be a HashMap key, and a couple of other edge cases. Most equality checks only "
    "use PartialEq. Drop Eq and the comparison can be more flexible: ignore upper and lower case in the name. "
    "Flexible ('partial') comparison: just PartialEq. Fully reflexive, transitive, symmetric: add the Eq marker.")
panel("Equal, ignoring case; NaN; a HashMap key", "", src("fittings/src/bin/equal.rs", (4, 33)),
      outbox("traits_equal"))
panel("Asking for Eq on a float", "", outbox("traits_corners", first=34, last=72),
      after="The compiler lists the integer types that are Eq; " + k("f64") + " is not among them. Book 17's float "
            "chapter showed why: counting 5000 layers of 0.04 mm in f32 gave 199.99046, not 200.")
b.p(k("From") + " and " + k("Into") + ": implement From and you get Into for free, so always implement From. It "
    "is idiomatic to use Into in generic functions: implement From so that you can use Into. Both are in the "
    "prelude. Full forms: " + k("From<T> for U") + " and " + k("Into<U> for T") + ", the same conversion seen "
    "from two sides. Nathan wants Puzzle to be " + k("Into<String>") + ", so he implements "
    + k("From<Puzzle> for String") + " ('I know it's already confusing'). rust-analyzer's boilerplate left the "
    "parameter as " + k("_") + ": rename it " + k("puzzle") + "; keep the name, drop the piece count: the body is "
    + k("puzzle.name") + ". Use it as " + k("String::from(puzzle)") + " (as with a " + k("&str") + ") or "
    + k("puzzle.into()") + ".")
b.p("Then a generic function: " + k("fn show<T: Into<String>>(s: T)") + " prints anything that can become a "
    "String. The drawback: From and Into both CONSUME the puzzle, so you clone it just to show it. Fine today; "
    "expensive if the puzzle held a whole image file. So he changes it to " + k("From<&Puzzle> for String") + ". "
    "A name cannot be moved out of a reference, so " + k("puzzle.name.clone()") + ": it still clones a String, but "
    "that is far cheaper than cloning a struct with a 10 MB image inside, unless you do it a billion times a "
    "second. And " + k("show") + " needs no change at all ('systems programmers can have nice things too'): "
    + k("show(&puzzle)") + ". The reference is moved into " + k("show") + ", used to make a new String and dropped "
    "at the end; the puzzle itself is still usable.")
panel("Both versions side by side", "", src("fittings/src/bin/convert.rs", (8, 39)), outbox("traits_convert"))
panel("Without the reference version: the puzzle is gone", "", outbox("traits_corners", first=128),
      after="One " + k("show(puzzle)") + " moves it; the second has nothing left to show. The compiler's own note "
            "suggests borrowing or Clone, the two ways Nathan took.")
b.p("References to types are types of their own: you can implement traits for " + k("&T") + " and " + k("&mut T")
    + ", and a reference can have a different set of traits from the thing it refers to. The course's "
    + k("example/puzzles") + " library holds exactly this code: the Default, the case-insensitive PartialEq, "
    + k("From<&Puzzle> for String") + ", " + k("show") + ", and " + k("PuzzleType") + " with Clone and Copy.")
b.road("Today's road: an enum can derive Default now", [
    "In the exercise video Nathan says enums have no default unless you implement it by hand, so Default 'wouldn't "
    "even be derivable'. Since Rust 1.62 it is: mark one unit variant " + k("#[default]") + ". Without the mark, "
    "today's compiler says exactly that (E0665) and offers both variants:",
    outbox("traits_corners", first=74, last=126)])
your_road("the traits exercise (2.11)", [
    "Copy " + k("ardan/ultimate_rust2/exercise/traits") + "; it does not build as handed out (the first error below).",
    "Derive Debug on " + k("Cake") + ". Make Cake Copy so the cake is copied into " + k("admire_cake") + ".",
    "Debug on " + k("Party") + "; Default by hand (true, 8, Chocolate).",
    "Struct update syntax: a party with a MapleBacon cake, the rest default.",
    "PartialEq by hand: two parties are equal if their cakes are.",
    "Challenge: " + k("From<Party> for Cake") + ", then the reference version."], "Answer A")
panel("The exercise as handed out", "", outbox("tex_before"))
b.mentor("A part that cannot be printed, copied, defaulted or compared is a part nobody else can use. Fit the "
         "standard fittings; write by hand only the ones whose standard version would lie.")
plc("Every FB in a good library offers the same handful of things: an online monitor view of its data (Debug), "
    "initial values in its declaration (Default), a compare function (PartialEq; most PLCs cannot write "
    + k("IF stA = stB") + " on whole structures), and conversion functions like " + k("INT_TO_REAL") + " (From). "
    "BOOL and INT are copied on assignment, like Copy types.")

# ============================================================================== CH 2  2.12
chap(2, "The fault report form", "video 5.2.12 · 2.12 Creating Errors (8:28)",
     "A drive tripped and three people wrote three different notes about it. 'That is why every shop has one form,' "
     "said Nathan. 'In a library you write the form once: your error type.'")
b.p("Nathan has a lot to say about errors, and recommends hearing other approaches too: after this section, watch "
    "Jane Lusby's 2020 RustConf talk 'Error Handling Isn't All About Errors' (the link is in the ultimate_rust2 "
    "README, in the exercise section). Herbert's long errors lesson was Book 8's first chapter, the job slips; this "
    "one is about the shape of the form itself. Making an error type for a library you mean to publish: five "
    "things to remember.")
b.raw(svg(700, 190,
          box(20, 10, 330, 170, ["the fault report form", "1  an enum", "2  as few enums as makes sense",
                                 "3  only YOUR errors in the public API", "4  #[non_exhaustive]",
                                 "5  Debug + Display + Error, in that order"], size=13, bold_first=True, anchor="start"),
          box(400, 10, 280, 74, ["PuzzleError", "WontFit(u16)", "MissingPiece"], size=13, bold_first=True, mono=True),
          box(400, 106, 280, 74, ["FractalError (someone else's)", "convert it into a variant", "of PuzzleError"],
              size=12, bold_first=True, dash=True),
          arrow(540, 106, 540, 84)))
b.p("1. Errors should be ENUMS. Anything that implements the Error trait can be an error, so an error struct is "
    "possible, 'but just don't': the rule saves grief. His example is " + k("PuzzleError") + "; 'Error' in the name "
    "is optional, but helps when it is not obvious.")
b.p("2. Group your errors as variants of AS FEW ENUMS AS MAKES SENSE. His two conditions, " + k("WontFit") + " and "
    + k("MissingPiece") + ", go in one enum; add variants as you discover more errors. Something significant "
    "should justify a second error type; having many variants is no reason to split. The standard library's "
    + k("std::io::ErrorKind") + " groups file, socket and pipe errors (similar enough), while the integer errors "
    "are a separate enum (no sense grouping them with IO). Think hard about grouping, and do not fear a long list.")
b.p("3. Only return YOUR errors from your public library. If the puzzle library uses someone's fractal library to "
    "draw a pretty picture and it returns a " + k("FractalError") + ", do not pass that on to your users: turn it "
    "into a new PuzzleError variant. Passing external errors through (a) lets the dependency break your public API "
    "and (b) stops you changing your backend without breaking your API. The exception: standard library errors may "
    "make sense to pass straight through, such as the " + k("io::Error") + " from opening a puzzle file. Or not: "
    "judgment.")
b.p("4. Make the enum NON-EXHAUSTIVE: " + k("#[non_exhaustive]") + " above it. Then users cannot match on it "
    "without a wildcard arm: a match without one will not compile. That is good. Otherwise every new variant you add "
    "breaks their code; breaking code upsets users and forces a MAJOR version bump, when all you did was add a "
    "feature or fix a bug. With the attribute, users always have a default arm, and you can add variants without "
    "breaking anyone.")
panel("non_exhaustive, seen from another crate", "A small crate that depends on the course's " + k("puzzles")
      + " library and matches both variants:", outbox("errors_nonexhaustive"),
      after="Both variants listed, still E0004: 'marked as non-exhaustive, so a wildcard _ is necessary'. With the "
            "wildcard arm it runs. (Inside the puzzles crate itself the attribute changes nothing: it is a promise "
            "to other crates.)")
b.p("5. 'The big one': implement " + k("Debug") + ", " + k("Display") + " and " + k("Error") + ", IN THAT ORDER, "
    "because Error is a subtrait of both Debug and Display: you must implement both to implement Error. Debug: "
    "derive it ('one down, two to go'). Display is not in the prelude: import " + k("Display") + " and the "
    + k("Formatter") + " struct from " + k("std::fmt") + ", then " + k("impl Display for PuzzleError") + ". It has "
    "one method, " + k("fmt") + ", taking a mutable reference to a Formatter. Inside, " + k("use PuzzleError::*;")
    + ": bringing all of an enum's variants into local scope is 'one of the three times it is okay to use an "
    "asterisk in a use statement'. Then a match, each arm writing a different string into the formatter. Error: "
    "import " + k("std::error::Error") + " (not in the prelude either), then " + k("impl Error for PuzzleError {}")
    + ": nothing is required. 'You'd think there would be a derive macro... no, there isn't. No idea why not.'")
panel("The form filled in by hand", "", src("faults/src/bin/manual.rs", (2, 33)), outbox("errors_manual"),
      after="Display is the alarm text, Debug the variant's name. Boxed as " + k("Box<dyn Error>") + " it still "
            "prints its text: it is a real error now.")
b.p("Nathan's recap of the five on the full code: step 5 is a lot of work; without it the code is short, but it is "
    "not a usable error. So step 5b: the " + k("thiserror") + " crate. Add it under " + k("[dependencies]") + ", "
    + k("use thiserror::Error;") + ", a derive macro that implements Display AND Error: "
    + k("#[derive(Debug, Error)]") + ". Then an " + k("#[error(\"...\")]") + " line on each variant gives its "
    "Display text: " + k("#[error(\"Piece {0} doesn't fit!\")] WontFit(u16)") + ". A number in braces stands for "
    "the tuple data at that position; for a variant with named fields, use the field name in the braces. Side by "
    "side, 5 and 5b do the same thing. His advice: use 5b unless you have special needs.")
panel("The same form, with thiserror", "", src("faults/src/bin/derived.rs", (2, 25)), outbox("errors_derived"),
      after="The third variant is ours: named fields in the braces, as Nathan describes. No variant wraps another "
            "error, so " + k("source()") + " is " + k("None") + " for all three.")
b.road("Today's road: thiserror has a version 2", [
    "The course's " + k("puzzles") + " library asks for thiserror 1.0 (1.0.69 here); this book's own crate uses "
    "thiserror 2. The derive and the " + k("#[error]") + " lines are written the same way in both."])
b.mentor("Fill in the form for the faults you know, leave room for the ones you will find, and never staple "
         "somebody else's form to yours.")
plc("The machine's alarm list is the form: one list (an enum), grouped in classes rather than split into many "
    "lists, numbered and with a text (Debug and Display). A drive's own vendor fault code is translated into your "
    "alarm before it reaches the HMI (rule 3). And the HMI's CASE on the alarm number keeps an ELSE branch, so a new "
    "alarm in the next software version does not break it (rule 4).")

# ============================================================================== CH 3  2.13
chap(3, "A fault comes in", "video 5.2.13 · 2.13 Handling Errors (11:44)",
     "The form was ready, and then the first real fault arrived on it. 'Now you are the application,' said Nathan. "
     "'You can crash, you can handle it, or you can pass it up the line.'")
b.p("Handling errors in an APPLICATION. A refresher first: " + k("enum Result<T, E> { Ok(T), Err(E) }") + ": "
    + k("Ok") + " wraps the value we want, " + k("Err") + " some error type, like the one from the last chapter.")
b.raw(svg(700, 150,
          box(250, 5, 200, 40, ["a Result arrives"], size=13, bold_first=True),
          box(10, 85, 200, 56, ["cannot go on sanely", "panic! / expect / unwrap"], size=12, bold_first=True),
          box(250, 85, 200, 56, ["handle it", "if let · match · unwrap_or"], size=12, bold_first=True),
          box(490, 85, 200, 56, ["return it", "?  (the try operator)"], size=12, bold_first=True),
          arrow(300, 45, 110, 85), arrow(350, 45, 350, 85), arrow(400, 45, 590, 85)))
b.p("Non-recoverable: there is no way to go on sanely. The nuclear option, " + k("panic!(\"message\")") + ", "
    "crashes the program. " + k("expect") + " on an Err calls it under the hood with your message; " + k("unwrap")
    + " the same without one. Panic only when you are certain there is no other reasonable option ('why are you "
    "crashing the program?'). LIBRARY authors should never panic if they can possibly avoid it, nor call expect or "
    "unwrap. An application may panic when it is appropriate, still as the last resort. And do not try to catch "
    "panics (that defeats their purpose), unless you are doing something exotic like writing a test framework.")
panel("The nuclear option, three ways", "", src("faults/src/bin/crash.rs"), outbox("handle_crash", first=1, last=17))
b.p("Recoverable: handle it or return it. " + k("if let Err(e) = ...") + " is super useful when you care more about "
    "the error than the success value: if the pattern on the left matches, its variables are bound for the block; "
    "here, print a warning and carry on. For a default value on error, a " + k("match") + " with both arms "
    "giving the same type: the saved score cannot be loaded from disk, we do not care why, score 0. There are many "
    "such cases, so Result has helper methods (read Result's docs): this match is " + k("unwrap_or(0)") + ".")
b.p("If you do not know what to do with it: return it to the caller. " + k("fn poem() -> Result<String, io::Error>")
    + ": every call that can fail goes in a match that unwraps the Ok or returns the Err. That is so common that it "
    "has syntax: the QUESTION MARK operator, also called the TRY operator (it began life as the " + k("try!")
    + " macro in Rust 2015). Strip the match and put " + k("?") + " after the call: the same thing. Ok gives the "
    "value inside; Err is returned from the function.")
panel("Handle it, or return it", "", src("faults/src/bin/handle.rs", (5, 54)),
      outbox("handle_run"),
      after="No score file and no poem on this PC: a warning, two scores of 0, and the long and the short poem "
            "function returning the same NotFound.")
b.p("It chains nicely. Nathan's made-up example: " + k("optimus.stand()?.transform()?.rollout()?.chase()?") + ". "
    "On the happy path each call's value gets the next method; on the unhappy path it returns early: any " + k("?")
    + " may return a TransformerError, or the chain gives a Vehicle. Compare the old nesting, "
    + k("try!(try!(try!(try!(optimus.stand()).transform()).rollout()).chase())") + ", 'oof'. The long match form "
    "with variables in between is not bad, just long and repetitive. 'Systems programmers can have nice things too.'")
b.p("More than one error type. In a library: handle every error that is not yours and turn it into a variant of "
    "your own (with your own match), and use " + k("?") + " for your own errors up and down your call stack. In an "
    "application you are not tied to one type: traits make it possible. Doing it by hand has many pitfalls, so skip "
    "that and use the " + k("anyhow") + " crate (competitors: eyre and snafu; anyhow is 'the most mainstream choice "
    "right now'), with the puzzles library as a second dependency.")
b.p(k("use anyhow::Result;") + ": it does the right things with the Error trait and generics, and works with any "
    "error. " + k("fn get_puzzle(filename: &str) -> Result<Puzzle>") + ": anyhow's Result fixes the error type, so "
    "you give only the Ok type. " + k("File::open(filename)?") + ": an io::Error implements Error, so anyhow takes "
    "it. Then " + k("use anyhow::Context;") + ": context methods on Result add context to an error, like "
    + k("expect") + " without the crash, and with better handling. " + k(".context(\"...\")") + ", or "
    + k(".with_context(|| format!(...))") + ", whose closure runs only on an error, so nothing is allocated or "
    "formatted on success. " + k("Puzzle::from_file(fh)") + " returns " + k("Result<Puzzle, PuzzleError>") + ": "
    "two different error types, IO and Puzzle, both passed up with their context.")
b.p("And " + k("fn main() -> Result<()>") + ": main may return a Result, because Result implements the "
    "TERMINATION trait; here anyhow's Result around the unit type. Nobody handles anything: every error is passed "
    "out of main.")
panel("Every error out of main, with context", "", src("puzzle_game/src/bin/lecture.rs", (2, 17)),
      outbox("handle_anyhow", first=1, last=14))
b.p("The first build pulls in more dependencies: that is why some people avoid such crates (a longer first "
    "compile, a slightly bigger program), but they are convenient. anyhow printed the error because main returned "
    "it: " + k("Error:") + " the outermost context, then " + k("Caused by:") + " the chain from the highest level to "
    "the lowest: our message with the file name put in, then the io::Error's own text. With a puzzle.dat there, no "
    "recompile and less output: couldn't convert the data, because 'Missing a piece' ('why is it always that one "
    "piece?'). (The " + k("HERE") + " line is a leftover " + k("println!") + " inside the course's puzzles library.)")
b.road("Today's road: the backtrace is on stable", [
    "Nathan's bonus: 'nightly Rust plus the right environment variable' gives a backtrace, hard to get otherwise "
    "without crashing. Today stable is enough: Rust's " + k("std::backtrace") + " has been stable since 1.65, and "
    f"anyhow {ANYHOW_V} prints the trace with " + k("RUST_BACKTRACE=1") + ":",
    outbox("handle_anyhow", first=16),
    "On Windows the io error's text reads 'The system cannot find the file specified. (os error 2)'; the video, on "
    "a Mac, showed 'No such file or directory'."])
your_road("the errors exercise (2.14)", [
    "Copy " + k("exercise/errors") + " (its package is called " + k("aquarium") + "); start in " + k("lib.rs") + ".",
    "Write " + k("DolphinError") + ": Hungry, TooYoung, LongName, following the five rules; "
    + k("cargo build --lib") + " must be clean.",
    "In " + k("main.rs") + ": " + k("play_time") + " returns anyhow's " + k("Result<Vec<String>>") + "; push each "
    "trick's answer with " + k("?") + ".",
    "Challenge: main returns a Result and uses " + k("?") + "."], "Answer B")
panel("The exercise as handed out", "", outbox("eex_before", first=1, last=11),
      after="Three of these, one per method: the type the methods return does not exist yet.")
b.mentor("Crash only when the machine cannot go on. Otherwise deal with it where you know what to do, and pass it up, "
         "with a note of what you were doing, where you do not.")
plc("A panic is the E-stop. " + k("if let Err") + " is a warning on the HMI while production goes on. "
    + k("unwrap_or(0)") + " is the substitute value for a broken sensor. " + k("?") + " passes the alarm up to the "
    "sequence. anyhow's chain is the alarm with its causes: 'Axis Z fault', caused by 'drive fault', caused by "
    "'overcurrent'.")

# ============================================================================== CH 4  2.15
chap(4, "The test bench", "video 5.2.15 · 2.15 Unit Tests (10:40)",
     "Before a part went into the machine it went on the bench: one part, alone, clamped and measured. 'Rust has the "
     "bench built in,' said Nathan. 'Most compiled languages make you buy it separately.'")
b.p("Unit testing is testing small units of code. Say " + k("snuggle") + " is in your " + k("lib.rs") + " and you "
    "want to make sure it works. Where do the tests go? The idiomatic place is their own sub module at the bottom of "
    "the same file as the code they test, by convention written inline (curly braces right after " + k("mod")
    + ", not a separate file), and typically called " + k("test") + ".")
b.p("Left like that, the test module would be compiled into the library. We do not want to ship test code; we only "
    "want to compile and run it locally or in CI. So " + k("#[cfg(test)]") + " ('config'): the config attribute "
    "controls conditional compilation of the item it is on, and with " + k("test") + " that item is only compiled "
    "when tests run. To reach the things being tested, " + k("use super::*;") + ": one of the three places where a "
    "wildcard import is idiomatic, so everything above in the file is in scope.")
panel("The course's hello library, with its tests", "", src("hello/src/lib.rs", (1, 11)),
      src("hello/src/lib.rs", (28, 51), "WRITTEN (hello/src/lib.rs, the bottom)"))
b.p("The three parts of a test. 1. The " + k("#[test]") + " attribute: it tells cargo the test runner should run "
    "this function. 2. The signature: it may be private, any name you like, no parameters, and it returns nothing or "
    "a Result (later). 3. The body: " + k("assert_eq!(snuggle(2), 16);") + ".")
b.p("There are only three assert macros. " + k("assert_eq!") + " takes two arguments of the same type that "
    "implements PartialEq and fails if they are not equal. " + k("assert_ne!") + " (ne: not equal) fails if they "
    "are equal. " + k("assert!") + " covers all the other logical conditions: you do the comparison yourself and "
    "give it a bool; true passes, false fails. And panics? A panic fails the test, unless the test is marked "
    + k("#[should_panic]") + ": then panicking passes. Attributes stack, and their order does not matter.")
b.p("What runs the tests? Cargo, of course: " + k("cargo test") + ". The fact that Rust made testing a first-class "
    "part of the language is 'amazing for a mainstream compiled systems language'. Nathan wishes they would work a "
    "bit more on the output format, so he reads it line by line.")
panel("cargo test on the hello package", "", outbox("tests_hello", tight=False))
b.p("The first two lines (here only " + k("Finished") + ", the compile was done already) say cargo built hello in "
    "test mode and how long it took. Then sections. Each begins with one of cargo's bold green words, right-aligned "
    "to column 12, which makes the start of each section look indented ('sort of weird'). Its first line names the "
    "compiled test program: you can run it on its own, or hook a debugger to it. Next, how many tests will run. Then "
    "the important part, one line per test: " + k("test") + ", almost the absolute path to the test function (it "
    "misses the library crate's name 'for some reason'), " + k("...") + ", and the result.")
panel("The test programs, by themselves", "", outbox("tests_norun"),
      after=k("--no-run") + " builds them and lists the files, ready for a debugger.")
b.p("All the tests of the library crate are in that one section. Tests in the binary crate are in a SEPARATE "
    "section. But aren't the library and the binary in the same crate? There are two definitions of crate. 1. People "
    "talking to people: a crate is a PACKAGE, with zero or one library and any number of binaries ('Hey, did you hear "
    "about this cool crate?'). 2. The Rust language and cargo: a crate is ONE library or ONE binary; every one is its "
    "own crate, even inside one package. The module system, cargo's test output and pretty much all the official "
    "documentation use the second meaning. Nathan says 'package' for the first and 'crate' for the second.")
b.raw(svg(700, 170,
          box(10, 10, 680, 150, [], r=24),
          text(350, 40, "the package hello   (a 'crate' when people talk)", 14, weight="bold"),
          box(40, 60, 180, 80, ["src/lib.rs", "the library", "crate 1 (0 or 1 of these)"], size=12, bold_first=True),
          box(250, 60, 180, 80, ["src/main.rs", "a binary", "crate 2"], size=12, bold_first=True),
          box(460, 60, 200, 80, ["src/bin/*.rs", "more binaries", "a crate each"], size=12, bold_first=True, dash=True)))
b.p("Every crate in the second meaning gets its own section: here the library's, then the binary's (" + k("src/main.rs")
    + " has one test), then the integration test file (next chapter). The last line of each section is its "
    "summary: " + k("test result:") + ", the overall result for that crate (he wishes it said which one), the counts "
    "of each status, and the time.")
b.p("One special section is left: the doc tests. Cargo finds tests in your LIBRARY's documentation and runs them; "
    "'sorry, binaries, no doc tests for you'. Doc tests are documented examples, so by convention they go in an "
    "Examples section, with the code fenced by triple backticks, written as if inside a test function in a "
    "program outside the library. Did you catch the " + k("# ") + " (a hash with spaces round it) before the "
    + k("use") + " line? That hides a line the test needs from the documentation. In the doc-test section the line "
    "gives the file, the documented item (" + k("snuggle") + ") and the line number of the example.")
panel("The rendered example has no use line", "",
      shot("tests_doc.png", "THE MACHINE SAYS (real run: cargo doc -p hello --no-deps, the snuggle page)", width="85%"),
      after="The hidden line still ran in the doc test above.")
b.p("Tests can also return a Result. The success type is ignored, so it is usually " + k("()") + "; Nathan uses "
    + k("ParseIntError") + " as the error type, the only error he is concerned with (anyhow's error type would work "
    "too). Why? To use " + k("?") + " inside the test. Remember the " + k("Ok(())") + " at the end. The built-in "
    "parsing cannot turn the word 'four' into a number, so that is how he shows a failing test.")
panel("One test fails", "The hello package with " + k("\"4\"") + " changed to " + k("\"four\"") + ":",
      outbox("tests_fail", tight=False))
b.p("Much more output: a FAILED on the test's line; a " + k("failures:") + " header; the captured output of that "
    "test, where the useful line is the error itself; another " + k("failures:") + " header listing the failed test "
    "again (redundant); the summary. Any failing test fails the whole run. And what is missing? The doc tests, and "
    "the other sections too: Rust tests fail fast by default, stopping after the first section with a failure. Last, "
    "an odd line: its first half repeats that a test failed, its second suggests how to rerun the failing tests. "
    "Nathan's advice instead: give " + k("cargo test") + " a test path and run only the test you are working on.")
panel("Only the test you are working on", "", outbox("tests_filter", tight=False),
      after="'bunny' matches two test names; the third is counted as filtered out.")
b.road("Today's road: the run can go on after a failure", [
    "Fail-fast is still the default. " + k("cargo test --no-fail-fast") + " runs every section anyway and lists the "
    "failed targets at the end; here the doc test still runs:",
    outbox("tests_nofailfast", first=21, tight=False),
    "The captured output of the failed test is one line today ('Error: ParseIntError { kind: InvalidDigit }'); the "
    "video's run showed several lines around it.",
    "In a workspace the doc-test line names the file from the workspace root (" + k("hello\\src\\lib.rs") + "); in "
    "the package on its own, " + k("src\\lib.rs") + "."])
b.mentor("Put the part on the bench before it goes in the machine, and keep the bench out of the delivery.")
plc("Testing one FB alone in the simulator with a test harness that sets inputs and checks outputs: that is a unit "
    "test. " + k("#[cfg(test)]") + " is the simulation code you never download to the real PLC.")

# ============================================================================== CH 5  2.16
chap(5, "The road test", "video 5.2.16 · 2.16 Integration Tests (2:26)",
     "The parts had passed the bench. 'Now drive the car,' said Nathan, 'from the outside, like a customer. Way "
     "quicker to explain than the bench, because it is mostly the same.'")
b.p("First, a " + k("tests") + " directory at the root of the project, at the same level as " + k("src") + ". "
    "Every Rust file in it is searched for tests; Nathan makes one called " + k("anything.rs") + ". Then import "
    "something from the library, " + k("use hello::snuggle;") + ", the only thing there is. Usually an integration "
    "test tests a bunch of functions and structs TOGETHER, the integration of several components; with one function "
    "it looks a lot like a unit test. The same " + k("#[test]") + " attribute, the same signature, the same assert "
    "macros.")
panel("The road test file", "", src("hello/tests/anything.rs"),
      outbox("tests_hello", first=19, last=24, tight=False),
      after="'Remember the indentation is backwards.' The section sits between the library's section and the doc "
            "tests ('doesn't make a lot of sense to me'). The only new thing: the file's name, hidden in the "
            "section's first line, " + k("tests\\anything.rs") + ".")
b.p("And a binary? The convention: put the absolute bare minimum in the binary and everything you possibly can in "
    "the library, even in a private project you will never publish. The binary maybe handles command-line arguments "
    "and calls into the library, so small that it needs no test. If you really want to test it anyway, the typical "
    "way is " + k("std::process::Command") + ": run the compiled binary in a subprocess and work out whether it "
    "worked. That is all for integration tests.")
panel("Driving the binary from outside", "Nathan only describes it. Here it is, run: a copy of hello whose "
      + k("main") + " prints a line, and a test that starts the real program (cargo hands the test its path in "
      + k("CARGO_BIN_EXE_hello") + ").", outbox("tests_binary", tight=False))
b.mentor("The bench proves the part. The road test proves the parts work together. Keep the dashboard thin, so the "
         "engine is where the testing happens.")
plc("The road test is the factory acceptance test: the whole program, driven from outside, inputs in and outputs "
    "checked. A thin binary is the thin main program that only calls well-tested function blocks.")

# ============================================================================== ANSWERS
b.raw('<div class="chap"><div class="num">At the back of the book</div><h1>The walk-throughs</h1>'
      "<p class=\"story\">Nathan's own way through the two exercises, step by step, after you tried them.</p></div>")
panel("Answer A · the traits exercise (video 5.2.11 · 2.11, 10:20)",
      "Pause, do it, come back. Step 1: the code fails because " + k("Cake") + " does not implement Debug: "
      + k("#[derive(Debug)]") + " on the enum. " + k("cargo run") + ": 'What a nice Spice cake!' (" + k("admire_cake")
      + " uses the debug representation). He expected " + k("Cake::Spice") + "; it printed just " + k("Spice")
      + ". Do not rely on exact debug representations: there is no guarantee (it might be fully qualified, it might "
      "change between editions). If you need something you can count on, implement it by hand (Display).")
b.p("Step 2: uncomment the match. " + k("cake") + " was MOVED into " + k("admire_cake") + " (taken by ownership, "
    "and Cake is not Copy). Make Cake Copy so the call copies it: derive Copy; the IDE hints that Copy is a "
    "subtrait of Clone, so " + k("#[derive(Debug, Clone, Copy)]") + ". Run: 'Great, let's spice it up!'")
b.p("Step 3: uncomment the println: Party needs Debug and Default. " + k("#[derive(Debug)]") + " on Party. Default "
    "by hand: deriving would give false and 0, and the enum has no default ('all sorts of wrong'; see chapter 1's "
    "road box for today). He copies the given value with column selection, writes " + k("impl Default for Party")
    + ", and uses the IDE's 'implement missing members' (Cmd+. on a Mac) for " + k("fn default() -> Self") + ". "
    "The generated body is not wanted: paste the value and change " + k("Party") + " to " + k("Self") + " (more "
    "idiomatic inside an impl; sugar for Party). Run: the pretty debug of a Party, true, 8, Chocolate.")
b.p("Step 4: struct update syntax, " + k("Party { cake: Cake::MapleBacon, ..Default::default() }") + ": the "
    "fields you customise first, then " + k("..Default::default()") + " with NO trailing comma, 'one place where you "
    "can't use it, really annoying'. A list usually allows a trailing comma, but this is not a list.")
panel("The comma he warns about", "", outbox("tex_corners", first=1, last=30))
b.p("Step 5: parties are equal if they have the same cake. He uncomments the code first (the other party: not at a "
    "restaurant, 235 people, MapleBacon). " + k("impl PartialEq for Party") + " from the IDE's boilerplate (or "
    "copied from the docs); restaurant and people do not matter: " + k("self.cake == other.cake") + ". "
    + k("cargo run") + ": an error. He missed a step: the cakes themselves cannot be compared.")
panel("The step he missed", "", outbox("tex_corners", first=32),
      after="Derive PartialEq on Cake (the derived one is fine: Chocolate equals Chocolate). Party could not derive "
            "it, because only the cake counts.")
panel("The finished exercise", "", src("traits_done/src/main.rs", (1, 29)), outbox("tex_after"),
      after="'Your party is just like mine!' The challenge, " + k("From<Party> for Cake") + " and then the "
            "reference version, is yours.")

panel("Answer B · the errors exercise (video 5.2.14 · 2.14, 7:50)",
      k("main.rs") + " says to start in " + k("lib.rs") + ". Pause, do it as far as you can, come back. Step 1: "
      + k("pub enum DolphinError { Hungry, TooYoung, LongName }") + " against the five rules: an enum; one enum makes "
      "sense; no foreign errors to hide; " + k("#[non_exhaustive]") + "; and step 5b, thiserror's derive for Display "
      "and Error. " + k("Cargo.toml") + " already lists thiserror (and anyhow). " + k("#[derive(Debug, Error)]")
      + " (Debug separately); no autocomplete, so he types " + k("use thiserror::Error;") + " himself. Display needs "
      "a text per variant. " + k("cargo build --lib") + " builds only the library, without running main: clean.",
      src("errors_done/src/lib.rs", (17, 28)))
b.p("Step 2a in " + k("main.rs") + ": uncomment " + k("play_time") + ", bring in anyhow's Result (the IDE adds "
    + k("use anyhow::Result;") + "), return " + k("Result<Vec<String>>") + ": the Strings are the tricks that "
    "worked. 2b, the two-line way: " + k("let response = dolphin.say_your_name()?;") + " then "
    + k("responses.push(response);") + ". 2c, one line, shorter, the style he keeps: "
    + k("responses.push(dolphin.flip()?);") + ". The " + k("?") + " goes on the value, outside the call. 2d: the "
    "same for " + k("shake_hands") + ".")
panel("His two stumbles, run", "First he forgot a " + k("?") + ", then a closing angle bracket:",
      outbox("eex_corners"),
      after="Pushing a Result onto a Vec of Strings: 'expected String, found Result', and today's compiler offers the "
            + k("?") + " itself. The missing " + k(">") + " is a plain syntax error.")
panel("The finished exercise", "", src("errors_done/src/main.rs", (15, 25)), outbox("eex_after"),
      after="Most dolphins cannot perform (name too long, too young, too hungry). Devin is old enough, has a short "
            "name and is not hungry: he says his name, flips and shakes hands ('he doesn't have hands... whatever, "
            "dolphins'). The challenge, main returning a Result with " + k("?") + ", is yours.")

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Today\'s road</div><h1>Where the road has changed</h1>'
      "<p class=\"story\">Every place where a run on this PC (Rust 1.96; edition 2024 for this book's crates, 2021 "
      "for the course's own) differs from the 2021 videos.</p></div>")
b.table(["In the video", "Today, on this PC", "Ch"], [
    ["enums: Default 'not even derivable'", k("#[derive(Default)]") + " with " + k("#[default]") + " on one unit "
     "variant (Rust 1.62); without it E0665", "1, A"],
    ["thiserror 1.0", "1.0.69 for the course's library, 2.x for this book's crate; same syntax", "2"],
    ["anyhow backtrace: 'nightly Rust plus an environment variable'", "stable: " + k("RUST_BACKTRACE=1")
     + f" with anyhow {ANYHOW_V}", "3"],
    ["'No such file or directory' (macOS)", "'The system cannot find the file specified. (os error 2)' (Windows)", "3"],
    ["the failed test's captured output: several lines", "one line: the error", "4"],
    ["fail fast: no doc tests after a failure", "still the default; " + k("--no-fail-fast") + " runs every section", "4"],
    ["'expected String, found Result'", "the same, plus a help line offering the " + k("?"), "B"],
    ["testing a binary with " + k("std::process::Command") + " (described)", "run here, with "
     + k("CARGO_BIN_EXE_hello"), "5"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the second week</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">Arun's parts now carried the standard fittings, his faults came on one form, and nothing "
      "left the workshop without the bench and the road test. 'Next week,' said Nathan, 'the stopwatch on the dyno, "
      "the logbook, and mechanics passing parts through a hatch.'</p></div>")
b.table(["rcnc, stage S3 (shop-floor quality)", "From today"], [
    [k("Debug") + ", " + k("Clone") + ", " + k("PartialEq") + " derived on " + k("Axis") + " and " + k("Position")
     + "; " + k("Copy") + " on the small ones", "1"],
    [k("Default") + " by hand for " + k("Axis") + " (limits from the machine, not zero)", "1, A"],
    [k("From") + " to turn a command line into a " + k("Command"), "1"],
    [k("MachineError") + ": LimitExceeded, NotHomed, DriveFault, OxygenHigh; " + k("#[non_exhaustive]")
     + ", thiserror", "2, B"],
    ["no " + k("unwrap()") + " in the machine library; " + k("?") + " up to the console, anyhow with context there", "3"],
    ["a unit test per command at the bottom of each file; a doc test on " + k("move_to"), "4"],
    ["a road test in " + k("tests/") + " that runs a 5-layer build; the console binary kept thin", "5"],
])
b.wisdom("Fit the standard fittings, fill in the form, crash only at the E-stop, pass the rest up with a note, and "
         "prove every part on the bench and on the road.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the week</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["derivable, derive macro", "a trait whose code " + k("#[derive(...)]") + " can write for you", "1"],
    [k("Debug") + ", " + k("{:?}") + ", " + k("{:#?}"), "debug formatting / pretty debug", "1"],
    [k("Clone") + ", " + k("Copy"), "an explicit copy / copied instead of moved (a marker, needs Clone)", "1"],
    ["marker trait", "a trait with nothing to implement; it only promises something", "1"],
    ["subtrait, parent trait", "a trait that requires another one first", "1"],
    ["prelude", "the names every Rust file has in scope without a " + k("use"), "1"],
    [k("Default") + ", struct update syntax", "the default value / " + k("..Default::default()") + " for the rest", "1"],
    [k("todo!()"), "a placeholder that panics 'not yet implemented'", "1"],
    [k("PartialEq") + ", " + k("Eq"), k("==") + " / the marker: equality is reflexive, symmetric, transitive", "1"],
    ["NaN", "not a number: the float not equal to itself", "1"],
    [k("From") + ", " + k("Into"), "conversion; implement From, get Into", "1"],
    ["error type", "your own enum describing what can go wrong", "2"],
    [k("#[non_exhaustive]"), "users must keep a wildcard arm; you may add variants", "2"],
    [k("Display") + ", " + k("Formatter") + ", " + k("fmt"), "the user-facing text of a value", "2"],
    [k("Error") + " trait", "marks a type as an error; needs Debug and Display", "2"],
    ["thiserror", "derives Display and Error from " + k("#[error(\"...\")]") + " lines", "2"],
    [k("panic!") + ", " + k("expect") + ", " + k("unwrap"), "crash / crash with your message / crash without", "3"],
    [k("unwrap_or"), "the value, or this default on an error", "3"],
    [k("?") + ", try operator", "the value, or return the error now", "3"],
    ["anyhow, " + k("context") + ", " + k("with_context"), "any-error Result for applications / add a note to an error", "3"],
    ["Termination", "the trait that lets " + k("main") + " return a Result", "3"],
    ["backtrace", "the list of function calls that led to a point", "3"],
    ["unit test", "a test of one small piece, in a " + k("test") + " module in the same file", "4"],
    [k("#[cfg(test)]"), "compile this only when testing", "4"],
    [k("#[test]") + ", " + k("#[should_panic]"), "a test function / one that must panic", "4"],
    [k("assert!") + ", " + k("assert_eq!") + ", " + k("assert_ne!"), "the three assert macros", "4"],
    ["package, crate", "a cargo project / one library or one binary", "4"],
    ["doc test", "an example in the docs that cargo runs", "4"],
    ["fail fast", "stop after the first section with a failure", "4"],
    ["integration test", "a test in " + k("tests/") + " that uses the library from outside", "5"],
    [k("std::process::Command"), "start another program and read its output", "5"],
])

b.render(HERE / "test_bench_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
