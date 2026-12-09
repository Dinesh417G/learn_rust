"""The House Style: Book 18. Ultimate Rust 2: Intermediate Concepts (Part 5), the course intro, Module 1
(introduction, exercises overview, review) and Module 2 lessons 2.1-2.9 (idiomatic code, documentation, publishing,
iterators, closures, and their exercises).

Source: the captured videos 5.1.1, 5.1.2, 5.2.1-5.2.9, the intro text 5.0.1 and the Module 1 review PDF 5.1.3 (every
detail in notes.md). Every output box is a real run on this PC: python notes/book/u2a/code/ws_run.py.
Build: python notes/book/u2a/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, car, cross, svg, text, tick, truck  # noqa: E402

b = Book("The House Style - Ultimate Rust 2, Modules 1-2 (part 1)", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "18_ultimate_rust_2_house_style.pdf"


def k(s):
    return f"<code>{E(s)}</code>"


def src(rel, keep=None, label=None):
    rows = (HERE / "code" / "ws" / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if keep:
        rows = rows[keep[0] - 1:keep[1]]
    return f'<div class="lbl">{E(label or f"WRITTEN ({rel})")}</div><div class="code">{E(chr(10).join(rows))}</div>'


def rows_of(name, first=None, last=None, tight=True):
    rows = b.out_text(name).splitlines()
    if first or last:
        rows = rows[(first or 1) - 1:last]
    if tight:  # the compiler's lone '|' spacer lines carry nothing on paper
        rows = [r for r in rows if not re.fullmatch(r"\s*\|?\s*", r)]
    return rows


def outbox(name, label="THE MACHINE SAYS (real run)", first=None, last=None, tight=True):
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows_of(name, first, last, tight)))}</div>'


def grepbox(name, keep, label="THE MACHINE SAYS (real run, excerpt)"):
    rows = [r for r in rows_of(name) if keep(r)]
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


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
    b.chapter(f"The House Style · Chapter {n}", title, video, story)


def side(title, sub, story):
    b.raw(f'<div class="chap"><div class="num">{E(sub)}</div><h1>{E(title)}</h1><p class="story">{E(story)}</p></div>')


def plc(s):
    b.raw(f'<div class="scene"><h3>{PLC}</h3><p>{s}</p></div>')


def your_road(title, steps, answer):
    li = "".join(f"<li>{s}</li>" for s in steps)
    b.raw(f'<div class="road"><b>Your road: {E(title)}</b><ol style="margin:1mm 0 1mm 0;">{li}</ol>'
          f'<p class="small">Try it before you turn the page. The Old Mechanic\'s walk-through is at the back: {answer}.'
          f"</p></div>")


# ---- numbers from the real runs ------------------------------------------------------------------------------
LC = b.out_text("lints_count")
N_LINTS = re.search(r"(\d+) Clippy lints listed", LC).group(1)
N_ON = re.search(r"(\d+) of them on by default", LC).group(1)
N_DENY = re.search(r"(\d+) deny", LC).group(1)
CLIPPY_V = re.search(r"clippy ([\d.]+)", LC).group(1)
GROUPS = dict(re.findall(r"clippy::(\w+): (\d+) lints", LC))
HEADS = [l for l in rows_of("clippy_idiomatic_heads") if not l.startswith(("error: could", "warning: `"))]
PKG = re.search(r"Packaged (\d+) files, ([\d.]+KiB) \(([\d.]+KiB) compressed\)", b.out_text("publish_dry"))

# ============================================================================== COVER
b.cover("The House Style",
        "A new teacher comes to the workshop: Nathan, who wrote the first course. He teaches Arun the house style, "
        "the manual, the national parts catalogue, the conveyor and the tool that remembers its setting "
        "(Ultimate Rust 2: Intermediate Concepts, the intro, Module 1 and Module 2 lessons 2.1 to 2.9)",
        svg(700, 300,
            truck(20, 120, 0.9, ""),
            box(190, 20, 150, 44, ["1 the new teacher", "Module 1"], size=11, bold_first=True),
            box(350, 20, 150, 44, ["2 the house style", "fmt + Clippy"], size=11, bold_first=True),
            box(510, 20, 150, 44, ["3 the manual", "cargo doc"], size=11, bold_first=True),
            box(190, 84, 150, 44, ["4 the catalogue", "crates.io"], size=11, bold_first=True),
            box(350, 84, 150, 44, ["5 the conveyor", "iterators"], size=11, bold_first=True),
            box(510, 84, 150, 44, ["6 the set tool", "closures"], size=11, bold_first=True),
            box(190, 148, 470, 44, ["at the back: the three exercise walk-throughs", "idiomatic · docs · closures and iterators"],
                size=11, bold_first=True),
            arrow(190, 236, 660, 236, "write Rust the way the whole trade writes it", ly=226),
            text(420, 284, "idiomatic: as a native speaker would say it", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">Books 3 to 17 were Herbert's courses. This one starts the second course by Nathan Stocks, the "
      "teacher of the crash course that came first: Ultimate Rust 2, Intermediate Concepts. It has five books. This is "
      "the first: the course intro, Module 1, and the first nine lessons of Module 2, which come in pairs, a lecture "
      "then an exercise. Each exercise is a 'Your road' job in the chapter; Nathan's walk-through of it is at the back, "
      "so you can try first. His examples and the course's exercises were run on this PC; where today's Rust differs "
      "from the video, a 'Today's road' box says so.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["the new teacher and his workbench", "Nathan's course and its repository (examples, exercises)", "the vendor's training rig"],
    ["the house style every mechanic keeps", "idiomatic code: " + k("cargo fmt") + " and " + k("cargo clippy"),
     "the company's naming and layout rules"],
    ["the owner's manual", k("///") + " and " + k("//!") + " doc comments, " + k("cargo doc"), "the block's help text and comments"],
    ["the national parts catalogue", "crates.io, " + k("cargo publish") + ", docs.rs", "the vendor's library catalogue"],
    ["the conveyor and its stations", "iterators, adapters, consumers", "a FOR loop over an array; array function blocks"],
    ["a tool that remembers its setting", "a closure: a function that captures values from around it",
     "an FB instance that keeps its own settings"],
])

# ============================================================================== CH 1  5.0.1 / 1.1 / 1.2
chap(1, "The new teacher", "text 5.0.1 · video 5.1.1 · 1.1 Introduction (2:08) · video 5.1.2 · 1.2 Exercises Overview (1:10)",
     "A new man came to the workshop on Monday. 'Nathan,' said the Old Mechanic. 'He taught you to drive the first "
     "time, in the crash course. Now he teaches you to drive like the people who do it every day.'")
b.p("The course page lists who it is for: anyone who needs code that is fast, efficient and secure under tight "
    "constraints, with few bugs; 'aspiring systems programmers, developers, engineers, wizards, warriors and "
    "hobbits'. Basic programming is the requirement; Python or C helps; Rust installed, because you learn more by "
    "doing. The outline: Module 1 Introduction (two lessons), Module 2 Lectures and Exercises (2.1 to 2.23), Module 3 "
    "a project that learns Rusty Engine, Module 4 the game Road Race, Module 5 the game Car Shoot.")
b.p("Nathan's introduction: more than twenty years as a developer, at start-ups and at Amazon and GitHub; teaching "
    "Rust since 2017 in conference talks, half-day workshops, company trainings and online courses. By the end you "
    "write idiomatic Rust, use standard-library features like threads and channels, and work with other professional "
    "Rust developers 'without stepping on their toes'. It is fun to watch like a movie, but 'practice makes perfect, "
    "not listening makes perfect': every topic has an exercise. Later, step by step, small game prototypes with "
    "Rusty Engine, a game engine he built for this course; it needs Vulkan drivers on Linux and Windows (a real "
    "machine with a graphics card) or a recent macOS. The courses are a side effect of his building Rust games; "
    "people learn better when it is interesting.")
b.p("His ideal student already gets non-trivial code to compile: syntax, control flow, simple types, structs, traits "
    "and above all ownership. If not, take the crash course first. The course is for the experienced developer who "
    "wants efficient, high-performance code, wants to work on bigger projects with other Rust developers 'without "
    "embarrassing themselves', and wants to deploy Rust to production.")
b.raw(svg(700, 150,
          box(20, 20, 200, 110, ["ultimate_rust2", "(CleanCut on GitHub)"], size=13, bold_first=True),
          arrow(220, 50, 300, 30), arrow(220, 100, 300, 120),
          box(300, 5, 380, 52, ["example/", "the code from the lectures"], size=12, bold_first=True),
          box(300, 95, 380, 52, ["exercise/<name>/", "one standalone project each: open it, read src/main.rs"],
              size=12, bold_first=True)))
b.p("Lesson 1.2: a companion repository on GitHub, user CleanCut, name ultimate_rust2. Clone it or download it. The "
    + k("example") + " folder holds code from many lectures; the " + k("exercise") + " folder the exercises. A "
    "virtual environment such as GitHub Codespaces is fine for the exercises; the games later need a physical machine "
    "with a modern graphics card. Every exercise folder is a standalone Rust project: open that directory as the "
    "project, open " + k("src/main.rs") + ", follow the numbered directions in the comments.")
b.p("On this PC the repository sits in " + k("ardan/ultimate_rust2") + " and is never edited. The book's runs use "
    "copies in " + k("notes/book/u2a/code/ws") + ": the exercises " + k("idiomatic") + ", " + k("docs") + " and "
    + k("closures_iterators") + " untouched, the same three with the walk-through done, the lecture's "
    + k("puzzles") + " library, and small crates for each lecture.")
b.mentor("He will say it in every exercise: pause the video, do it yourself, then come back. Watching a mechanic is "
         "not the same as holding the spanner.")
plc("The vendor's training rig: a demo project for the lectures and a set of small exercise projects, each opened on "
    "its own. Same shape.")

# ============================================================================== SIDE  5.1.3
side("The Module 1 review", "Side page · 5.1.3 Module 1 Review (PDF) · 5.1.4 Quiz",
     "Two printed pages, one per lesson; the quiz is yours, unopened here.")
b.table(["Lesson", "The review's key concepts", "Ch"], [
    ["1.1 Introduction", "Idiomatic Rust Code: 'the native, preferred style of experienced Rust developers', for "
                         "efficiency, performance and easy collaboration. Hands-on Course Structure: active participation, "
                         "not passive viewing. Rusty Engine: a game engine for this course, a simplification layer "
                         "wrapping the Bevy engine (a fact the video did not say aloud).", "1"],
    ["1.2 Exercises Overview", "Companion Repository (the PDF spells it UltimateRust2 under Cleancut). Standalone "
                               "Rust Project: each exercise independent and runnable. Project Structure: open the project "
                               "directory, follow " + k("src/main.rs") + " (the PDF writes 'source/main.rs').", "1"],
])

# ============================================================================== CH 2  2.1
chap(2, "The house style", "video 5.2.1 · 2.1 Idiomatic Code (6:30)",
     "Arun's first report was correct and nobody could read it. 'Every shop has a house style,' said Nathan. 'Rust's "
     "is so well agreed that two machines check it for you. You only have to run them.'")
b.raw(svg(700, 130,
          box(20, 20, 300, 90, ["the layout checker", "cargo fmt", "spaces, indents, commas: rewritten for you"],
              size=12, bold_first=True),
          box(380, 20, 300, 90, ["the inspector with a clipboard", "cargo clippy", "compiles, then lists what a "
                                                                                    "native would do differently"],
              size=12, bold_first=True)))
b.p("Idiomatic: if the language were English, using English like a native speaker. Here: Rust like someone who has "
    "used it every day for years. Nathan claims he can teach all of it in a few minutes, because the community "
    "distilled everything it could think of into two tools.")
b.p("The first is rustfmt ('f-m-t is pronounced format'). As with " + k("cargo run") + " instead of calling the "
    "compiler, we call it through cargo: " + k("cargo fmt") + ". It is the de facto Rust style guide: no thousand "
    "rules to memorise, just run it. His example: a struct all on one line with no spaces round the braces, an enum "
    "scattered over several lines, no indentation. After " + k("cargo fmt") + ": tidy, and a comma added after the "
    "last field and the last variant.")
panel("A messy cat, formatted", "", outbox("fmt_cat", first=1, last=55),
      after="Every comma, space and indent rewritten; the three blank lines became one. It added a trailing comma "
            "after " + k("age: u8") + " and after " + k("Sleepy") + ", as in the video. (The warning on the run is about two moods never used, not about the layout.)")
b.p("Two things it does not do: it adds no blank lines (it only collapses several into one), and it does not check "
    "that the code compiles. It takes care of most whitespace and punctuation so the layout is idiomatic.")
panel("Formatting code that does not build", "", outbox("fmt_cat", first=57),
      after="Formatted perfectly, and still wrong: " + k("cargo fmt") + " exit code 0, " + k("cargo build") + " "
            "E0308. The layout checker is not the inspector.")
b.p("Set your editor to run it on every save. In VS Code the global 'format on save' option, which rust-analyzer turns "
    "into rustfmt; in IntelliJ the rustfmt options in the Rust plugin's settings. The defaults are great and most "
    "people use them as they are; if you absolutely disagree with a choice, a config file at the project root changes "
    "it for that project (Book 16 showed " + k("rustfmt.toml") + ").")
b.p("The second, 'even more interesting' tool is Clippy (not the paper clip from Office 95, though that inspired the "
    "name). How do you run it? " + k("cargo clippy") + ": 'we use cargo for just about everything, I am not kidding'. "
    "It compiles your code and checks for over 450 specific problems, in four big categories.")
panel("Four kinds of warning in one small file", "", src("lints/src/main.rs"),
      outbox("lints_clippy"))
b.p("1. Style: a more idiomatic way exists. " + k("return x * 2;") + " on the last line works, but Clippy says "
    + k("needless_return") + ": use a tail expression, remove the " + k("return") + " and the semicolon.")
b.p("2. Correctness: code that compiles but is outright wrong or useless. Nathan's slide showed code that 'does "
    "absolutely nothing'; this book's example compares a number with itself. Look at the label: an " + k("error")
    + ", not a warning. Clippy's correctness lints are set to deny, so " + k("cargo clippy") + " fails, while "
    + k("cargo run") + " still builds the program.")
b.p("3. Complexity, in two flavours. Clippy knows for sure that extra parentheses are too complex: remove them. It "
    "can only guess that more than seven arguments make a function too complex: usually right, sometimes the code is "
    "fine. To silence it, take the lint's name from the warning's note line, " + k("clippy::too_many_arguments")
    + ", and put it in an allow attribute right above the function. An attribute starts with a hash and square "
    "brackets; " + k("allow") + " works like a function call with one or more warnings separated by commas; this one "
    "is an outer attribute, because it applies to the next item, outside of which it stands. Cheat: copy it from "
    "Clippy's output and change " + k("warn") + " to " + k("allow") + ". " + k("mix_allowed") + " above got no "
    "warning.")
b.p("4. Performance: Nathan's example clones every integer out of an iterator into a new vector only to read its "
    "length; Clippy says calling " + k("count()") + " on the iterator is much faster: no clones, no vector built and "
    "thrown away.")
b.road("Today's road: the inspector has more rules, and some moved", [
    f"Clippy {CLIPPY_V} on this PC lists {N_LINTS} lints (Nathan: 'over 450'). {N_ON} are on when you type "
    f"{k('cargo clippy')}, {N_DENY} of them at deny (the correctness group); the other {int(N_LINTS) - int(N_ON)} "
    "wait in groups you switch on: pedantic, restriction, nursery, cargo.",
    "The extra parentheses get two warnings here: Clippy's " + k("double_parens") + " and the compiler's own "
    + k("unused_parens") + ". The second also shows up in " + k("cargo run") + ".",
    "The performance example today gets a different hint: " + k("iter_cloned_collect") + ", 'call to_vec()'. The "
    + k("count()") + " advice from the video is the lint " + k("needless_collect") + ", now in the nursery group: "
    "ask for it and it says exactly that (below)."])
panel("Asking for the video's hint by name", "", outbox("lints_collect"))
panel("Today's Clippy, counted", "", outbox("lints_count"))
b.p("'Google clippy lints': the first result is the master list. If you want to get serious about Rust, reading the "
    "descriptions 'reads a lot like a list of tips and tricks to write better code'.")
your_road("the idiomatic exercise (2.2)", [
    "Copy " + k("ardan/ultimate_rust2/exercise/idiomatic") + " and open " + k("src/main.rs") + ". The code is one "
    "squashed line.",
    "Run " + k("cargo fmt") + ". Then add blank lines where they help: rustfmt never adds them.",
    "Run " + k("cargo clippy") + ". Fix the bottom warning, run again, until Clippy is silent.",
    "Challenge: Clippy does not find everything. What else would you change?"], "Answer A")
b.mentor("You do not argue with the house style. You run the two machines and spend your thinking on the work.")
plc("The company's naming rules for tags and the layout of every POU, checked by a static-analysis tool before a "
    "program goes on site: rustfmt is the layout half, Clippy the analysis half.")

# ============================================================================== CH 3  2.3
chap(3, "The owner's manual", "video 5.2.3 · 2.3 Documentation (7:09)",
     "A customer phoned: what does the number 42 on the puzzle machine mean? Arun did not know. 'Then the manual is "
     "missing a line,' said Nathan, 'and the manual is written in the code.'")
b.p("Documentation is only useful if it is readable, so " + k("cargo doc") + " builds a good-looking website from "
    "it. Nathan almost always types " + k("cargo doc --no-deps --open") + ": " + k("--no-deps") + " builds only your "
    "library's docs, not every dependency's; " + k("--open") + " opens the index page in your browser, instead of "
    "opening " + k("target/doc/<package>/index.html") + " by hand, 'a waste of valuable time'.")
b.p("His example is the course's " + k("puzzles") + " library. A public constant gets documented; public items go "
    "on the website. Private items can be documented too, but stay off the site unless you pass a special argument. A "
    "doc comment is a normal comment with an extra slash, " + k("///") + ", then a space and the text, as many lines "
    "as you like.")
panel("The puzzles library, documented", "", src("puzzles/src/lib.rs", (1, 22)),
      shot("docs_puzzle.png", "THE MACHINE SAYS (real run: cargo doc --no-deps -p puzzles, the constant's page)"))
b.p("The index page is the front page of the library's documentation. Only the first paragraph of each item shows "
    "there, so give it extra attention. Click the item and its own page has the whole text, with the item's code "
    "shown on top. Doc comments are CommonMark markdown, the flavour GitHub uses: one hash at the start of a line, "
    + k("# History") + ", makes a header, a linkable anchor ('snazzy'; yellow in his dark theme). Notice the header "
    "is not first: the description is. Put the header first and 'History' becomes the description on the index page, "
    "a terrible one. Rule: a description first, then sections with headers.")
panel("The header that went first", "", outbox("docs_corner", first=1, last=7, tight=False),
      shot("docs_corner.png", "THE MACHINE SAYS (real run: the index page)", width="80%"),
      after="The struct's one-line summary on the index page is 'History'. Exactly Nathan's warning.")
b.p("Block doc comments exist too, " + k("/** ... */") + ", a block comment with an extra asterisk; he uses line "
    "comments. The rest is standard markdown with a couple of exceptions; the notable one is the intra-doc link, a "
    "link to another part of the docs. For an item in scope, put its name in square brackets and backticks, "
    "[" + k("`PUZZLE_PIECES`") + "], and the link is built for you. The backticks are optional: with them a "
    "monospace code font (usually wanted for code), without them body text. If you don't want it to look like code, "
    "use the normal markdown form, any text in square brackets and the item in parentheses; an item not in scope "
    "gets its absolute path there.")
b.road("Today's road: what rustdoc says about stray brackets", [
    "The corner file above also had " + k("[1]") + " and " + k("[2]") + " (footnote marks, like the ones on a pasted "
    "web page) and a link to " + k("[Pumpkins]") + ", which does not exist. " + k("cargo doc") + " still builds, with "
    "three warnings 'unresolved link', and the help: escape the brackets as " + k("\\[") + " " + k("\\]") + ".",
    outbox("docs_corner", first=9, last=34)])
b.p("So far outer doc comments: outside the thing documented. For the thing you are inside of, the library itself "
    "or a module, an inner doc comment: " + k("//!") + " (an exclamation mark instead of the extra slash), block "
    "style " + k("/*! ... */") + ". The front page of a library is " + k("//!") + " lines at the top of "
    + k("lib.rs") + ", because there is no place outside " + k("lib.rs") + " to stand.")
b.p("The real page is more than his trimmed screenshots: a sidebar, a top bar, a fully searchable site; the gear "
    "for settings, a help button with tips and keyboard shortcuts. Inner comments for libraries and modules; outer "
    "for pretty much everything else.")
panel("A struct, its fields and its methods", "", src("puzzles/src/lib.rs", (14, 31)),
      shot("docs_puzzle_struct.png", "THE MACHINE SAYS (real run: the Puzzle page)"),
      after="The struct's text on top, each field's own " + k("///") + " in the Fields section, each method's text "
            "with the method. Nathan does not usually document the " + k("impl") + " block: there is rarely "
            "anything to say about the group that the struct docs did not say. If you do, it shows below the "
            "fields and above the methods. Do document every function and method.")
b.road("Today's road: the site has grown", [
    "The page lists 'Auto Trait Implementations' and 'Blanket Implementations' that the compiler worked out by itself; "
    "today's list includes " + k("UnsafeUnpin") + ", which the 2021 video could not show. The screenshots here are "
    "taken in the light theme for printing, with pictures switched off."])
your_road("the docs exercise (2.4)", [
    "Copy " + k("exercise/docs") + "; the work is in " + k("lib.rs") + ".",
    "Module docs with " + k("//!") + ", then a picture at the end: " + k("![alt text](url)") + ".",
    "Document " + k("Pumpkin") + ": 'Big orange thing', a Recipes header, each field's meaning.",
    "Document " + k("smash") + " and " + k("BURNT_ORANGE") + " (with a link to the struct).",
    "Challenge: the " + k("cargo doc") + " option that shows the private enum too."], "Answer B")
b.mentor("Write in the manual what the code cannot say: that roundness is a percentage, that orangeness runs from 8 "
         "to 27. The type it already says.")
plc("The help text of a function block and the comment on every input are the manual. A tag called "
    + k("rRoundness") + " says it is a REAL; only the comment says it is a percentage.")

# ============================================================================== CH 4  2.5 / 2.6
chap(4, "The national parts catalogue", "video 5.2.5 · 2.5 Publishing (5:50) · video 5.2.6 · 2.6 Exercise: Publishing (0:50)",
     "Arun's bracket was good enough for other workshops. 'Then put it in the national catalogue,' said Nathan. 'But "
     "think first. Whatever goes into that book is printed for ever.'")
b.p("crates.io is the Rust community's crate registry (Nathan says package and crate for the same thing). First "
    "rule: whatever you publish is permanent, no way to remove it, so take care. Never publish private credentials: "
    "passwords, private SSH keys, AWS access tokens. Don't publish useless packages nobody is meant to use. In 2021 "
    "names must be unique: one shared, global namespace. Publish one called Highlander and you know it is unique, "
    "'there can only be one'. The community was experimenting with namespaces.")
b.p("To publish: log in to crates.io with your GitHub account (no account: step zero, make a free one). The menu "
    "under your name, Account Settings, the API Access section near the bottom, the yellow New Token button. Then "
    + k("cargo login") + " with that token, once per machine. That is the authentication.")
panel("The catalogue card: Cargo.toml", "Nathan's example is the " + k("[package]") + " section of his own Rusty "
      "Engine. Only " + k("name") + " and " + k("version") + " are required; he strongly recommends the rest. Here "
      "the docs exercise's answer was dressed the same way, as a demo that is never uploaded.",
      outbox("publish_dry", first=1, last=14, label="WRITTEN (a copy of the docs answer, with catalogue fields)"))
b.table(["Field", "Nathan's advice"], [
    [k("description") + ", " + k("version") + " ...", "seen before; they show on crates.io, so make them look right"],
    [k("homepage"), "a website for the project; small projects like his reuse the repository link"],
    [k("repository"), "host it anywhere: GitHub is needed to log in to crates.io, not for the code; GitLab, Bitbucket, "
                      "self-hosted are fine. For issues and contributions he recommends GitHub: least friction"],
    [k("readme"), "a markdown file shown as the crate's page; almost always the README at the root"],
    [k("keywords"), "up to five, free form, to help crates.io search ('does it help? I don't know, it can't hurt')"],
    [k("categories"), "up to five from crates.io's list of valid category slugs; Rusty Engine fits only game engines"],
    [k("license"), "two licences in one string with OR: " + k("MIT OR Apache-2.0") + ", everywhere in Rust game engines"],
])
b.p(k("cargo publish") + " checks that nothing is uncommitted, recompiles the whole project to make sure it builds, "
    "checks that this version was never published, then logs in and uploads. The output looks like a build with "
    "extra packaging, verifying and uploading steps. Everything except the upload can be run safely on this PC:")
panel("Everything but the upload", "", outbox("publish_dry", first=16),
      after=f"The list of what would go up: {PKG.group(1)} files, {PKG.group(2)} ({PKG.group(3)} compressed). The "
            "verify step unpacks that and builds it as a stranger would. " + k("cargo publish --dry-run") + " "
            "itself wants to ask crates.io, so it stopped at the offline switch.")
panel("The uncommitted-changes check", "", outbox("publish_dirty"),
      after="In a git repository with one line changed and not committed, cargo refuses, and names the file.")
b.p("The really cool part: every published crate gets its documentation built and hosted on docs.rs, a site that "
    "exists only for that, for every crate. It is often the first place people look; it takes away the friction of "
    "publishing docs. No exercise for publishing (lesson 2.6 is a placeholder): it is not nice to use up unique names "
    "for practice. If namespaces arrive, he will add one that publishes under your own name.")
b.road("Today's road: the catalogue's rules, checked", [
    "Permanent? The Cargo book still says a publish is 'generally permanent'. crates.io's policy page now lets an "
    "owner delete a crate in its first 72 hours, or later if it has a single owner, under 1,000 downloads for each "
    "month published and no other crate depends on it. Read from the crates.io source on GitHub, 2026-12-09.",
    "Namespaces: the RFC 'Packages as (optional) namespaces' (3243) was accepted; its Cargo tracking issue is still "
    "open. Not here yet, so still no exercise.",
    "The token now has its own page, crates.io/settings/tokens (the Cargo book's link).",
    "Six keywords: " + k("cargo package") + " on this PC accepted six without a word. The limit of five is crates.io's, "
    "met only at upload: not tried."])
b.mentor("The catalogue is for parts other people will use. Your practice brackets stay on your own shelf.")
plc("The vendor's library catalogue: once a library version is released to customers it stays released. You bring "
    "out a new version; you do not pull the old one out of their projects.")

# ============================================================================== CH 5  2.7
chap(5, "The conveyor", "video 5.2.7 · 2.7 Iterators (10:34)",
     "On the line, parts rode a conveyor past stations: one painted, one sorted out the scratched ones, one counted. "
     "'Nothing moves,' said Nathan, 'until someone at the end takes the parts off. That is an iterator.'")
b.raw(svg(700, 150,
          box(10, 45, 110, 60, ["the bin", "vec![6, 7, 8]"], size=12, bold_first=True),
          arrow(120, 75, 160, 75, "into_iter", ly=65),
          box(165, 45, 120, 60, ["station: map", "x * 3", "(takes the part)"], size=11, bold_first=True),
          arrow(285, 75, 315, 75),
          box(320, 45, 130, 60, ["station: filter", "*y % 2 == 0", "(looks at &part)"], size=11, bold_first=True),
          arrow(450, 75, 480, 75),
          box(485, 45, 200, 60, ["the end: a consumer", "for_each / sum / collect", "pulls the parts through"],
              size=11, bold_first=True),
          text(350, 135, "adapters build the line; only a consumer starts the belt", 13, italic=True)))
b.p("In the crash course Nathan said a for loop iterates over anything iterable, because for loops use iterators "
    "under the hood. The vector is not used directly: the loop works on an iterator, and if it gets something else it "
    "calls " + k("into_iter()") + ", the method of the " + k("IntoIterator") + " trait. That iterator takes ownership "
    "of the collection and consumes it; that is why the crash course only looped over vectors it no longer needed.")
panel("After the loop, the vector is gone", "", outbox("iter_corners", first=1, last=33),
      after="The compiler names the culprit: 'moved due to this implicit call to " + k(".into_iter()") + "', and "
            "suggests " + k("&v") + ". More on that below.")
b.p("The same loop in functional style: call " + k("into_iter()") + " yourself and give " + k("for_each") + " a "
    "closure that does what the loop body did. Why? Iterators are typically faster than for loops, and you can use "
    "iterator adapters: tools from functional programming that take an iterator and give a different one, acting on "
    "values as they pass. Many of the " + k("Iterator") + " trait's methods are adapters.")
panel("The lesson's chain, run", "", src("iterators/src/bin/chain.rs"), outbox("iter_chain"))
b.p(k("map") + " transforms each item: its closure takes ownership of the value and whatever it returns is the new "
    "value, even of another type; here 6, 7, 8 become 18, 21, 24. " + k("filter") + " drops what fails a condition: "
    "its closure gets an immutable reference, because a kept value is left alone; true keeps, false drops. With "
    "annotations you can see it: " + k("|x: i32|") + " for map, " + k("|y: &i32|") + " for filter. How do you know? "
    "The documentation: every adapter is documented with examples. filter's page says the predicate (a general word "
    "for a function-like thing) takes " + k("&Self::Item") + ": a reference to an integer, so dereference it with "
    + k("*") + ". Even numbers stay: 18 and 24. 'Well, sort of.'")
panel("A line with no one at the end", "", src("iterators/src/bin/lazy.rs"), outbox("iter_lazy"),
      after="'map saw' never printed. Adapters only build new iterators; iterators are lazy and do nothing unless "
            "consumed. The compiler's own note says it in those words.")
b.p("So every chain ends in an iterator consumer, which consumes the last iterator and makes the whole chain do its "
    "work. " + k("for_each") + " is one: each value goes to a closure whose return value is thrown away. " + k("sum")
    + " adds them all up, but the plain version does not quite work: consumers use generics so heavily that they "
    "often cannot tell what type to return. Annotate the variable, " + k("let total: i32") + ", and it is 42. With no "
    "variable, say returning the sum from a block, it works only if the block's type is known.")
panel("The sum that could not choose", "", outbox("iter_corners", first=35, last=76),
      after="The video's words were 'cannot infer type for type parameter S declared on the associated function "
            "sum'; today's: 'cannot infer type of the type parameter S declared on the method sum', and the help at "
            "the end is the same: specify the generic argument, " + k("sum::<S>()") + ".")
b.p("That is the turbofish, " + k("::<>") + ", one of Rust's oddest quirks: the right side looks like a fish "
    "swimming fast to the right, in turbo mode, leaving bubbles. It gives the type of a generic function's parameter, "
    "and sits between the name and the argument list: " + k(".sum::<i32>()") + ". 'Someday this will hopefully be "
    "replaced with a simpler syntax.'")
b.p(k("collect") + " gathers the items into a new collection, but which? Annotate " + k("let v: Vec<i32>") + ". "
    "It only needs the container; it knows the item type, so " + k("Vec<_>") + " is enough, a great help with big "
    "complicated item types. Or the turbofish " + k(".collect::<Vec<_>>()") + ": 'despite the amusing name, one of "
    "the least favourite bits of Rust syntax'. The outer part is the turbofish, the inner part the same type as before.")
panel("collect without a container", "", outbox("iter_corners", first=78),
      after="Today's help line says it straight: 'consider giving " + k("all") + " an explicit type', "
            + k("Vec<_>") + ".")
b.p("Not wanting to destroy the collection: as you can borrow a variable immutably or mutably, iterators can hand "
    "out references to the items. " + k("into_iter") + " consumes and gives owned items. " + k("iter") + " gives "
    "immutable references, for looking: call it at the top of a for loop and the loop variable is a reference. "
    + k("iter_mut") + " gives mutable references to change items in place. These three flavours are everywhere, and "
    "there are others: a HashMap has iterators over just keys, just values, or both. The three are so common they "
    "have short forms: " + k("for x in v") + ", " + k("for x in &v") + ", " + k("for x in &mut v") + ".")
panel("Three flavours, other iterators, and drain", "", src("iterators/src/bin/flavours.rs", (4, 44)),
      outbox("iter_flavours"))
b.p("The last corner: emptying a collection without consuming the collection itself. " + k("drain") + " takes "
    "different arguments per collection, but always returns an iterator that takes ownership of some or all items, "
    "removing them and leaving the collection to be used again. Vec's takes a range; a bare " + k("..") + " empties "
    "it all. HashMap's takes none and gives every key-value pair. The other std collections do something similar.")
b.mentor("Build the line with adapters, start it with a consumer, and choose how the parts ride: handed over, "
         "looked at, or worked on in place. Book 17's 'plan the route' chapter is the same habit seen from the road.")
plc("A FOR loop over an array of parts is the hand-carried way. The conveyor is the array blocks you chain: select, "
    "scale, sum. And " + k("drain") + " is emptying the hopper while the hopper stays on the machine.")

# ============================================================================== CH 6  2.8
chap(6, "The tool that remembers its setting", "video 5.2.8 · 2.8 Closures (3:17)",
     "Nathan set a torque wrench to 40 newton-metres and handed it to Arun. 'Now it is not just a wrench. It is a "
     "wrench that remembers 40. Give it to anyone and it tightens to 40.'")
b.raw(svg(700, 140,
          box(20, 20, 200, 100, ["borrow (default)", "|| uses s", "s must outlive the tool"], size=12, bold_first=True),
          box(250, 20, 200, 100, ["move", "move || uses s", "the tool owns s now"], size=12, bold_first=True),
          box(480, 20, 200, 100, ["move a copy", "let c = s.clone();", "move || uses c; s stays"], size=12,
              bold_first=True)))
b.p("A closure is an anonymous function that can borrow or capture data from the scope it is nested in. The "
    "parameters go between two pipes, usually without type annotations, then an expression, often a block. You can "
    "assign it to a variable, pass it around, call it later. The syntax came from Ruby and Smalltalk. The compiler "
    "works out the argument and return types from how you use it: " + k("let add = |x, y| x + y;") + " and "
    + k("add(1, 2)") + " is 3. No parameters: empty pipes; no body: " + k("|| {}") + ", valid and not very "
    "interesting.")
panel("Borrow, move, clone", "", src("closures/src/bin/capture.rs"), outbox("closures_capture"))
b.p("The interesting part: a closure automatically borrows what it uses. The closure " + k("f") + " borrows "
    + k("s") + " and prints a strawberry each call. That is fine as long as the closure goes before the value; if the "
    "compiler cannot be sure the value lives longer, it will not compile.")
panel("A closure that would outlive its strawberry", "", outbox("closures_corners", first=1, last=32),
      after="Returned from the function, the borrowing closure would point at a " + k("s") + " that is gone. "
            "The compiler's help is Nathan's next sentence: use " + k("move") + ".")
b.p(k("move") + " before the pipes makes the closure move what it uses into itself and own it: " + k("s") + " is "
    "dropped only when the closure is. Now it can go to another thread (the last line above) or be returned from a "
    "function. The price: " + k("s") + " is gone from the outer scope. If you still need it there, clone it and "
    "move the clone in: the closure has its own strawberry and you keep yours.")
panel("Using what the closure took", "", outbox("closures_corners", first=34),
      after="Today the help writes the clone for you: " + k("let value = s.clone();") + ".")
b.p("Passing closures into or out of functions needs their type, written with one of three traits from "
    + k("std::ops") + ". Nathan leaves them out of the course as advanced: read up on them in the standard library "
    "if you need them. Here they are once, run, so the names are not strangers:")
panel("Fn, FnMut, FnOnce", "", src("closures/src/bin/traits.rs"), outbox("closures_traits"),
      after=k("Fn") + " may be called again and again and only reads; " + k("FnMut") + " may change what it captured "
            "(the counter); " + k("FnOnce") + " may give away what it owns, so it runs once. A function can return "
            "a closure as " + k("impl Fn(i32) -> i32") + ".")
your_road("the closures and iterators exercise (2.9)", [
    "Copy " + k("exercise/closures_iterators") + "; four blocks are commented out.",
    "A closure " + k("square") + "; then a " + k("map") + " over tuples that adds one to the first number.",
    "Multiply every number by three through mutable references (bonus: the short form).",
    "Words without an 'h', in capitals, collected into a vector.",
    "Challenge: step 2 as a for loop, step 3 without a for loop."], "Answer C")
b.mentor("A closure is a tool that carries its setting with it. Decide whether it borrows the setting, owns it, or "
         "owns a copy, and the compiler will hold you to it.")
plc("An FB instance keeps its own parameters between calls: a closure with " + k("move") + ". Handing a function "
    "block a pointer to someone else's settings is the borrowing closure, and it is only safe while that someone "
    "still exists.")

# ============================================================================== ANSWERS
b.raw('<div class="chap"><div class="num">At the back of the book</div><h1>The walk-throughs</h1>'
      "<p class=\"story\">Nathan's answers to the three exercises, in the order he did them, every step run here. Each "
      "exercise video opens the same way: 'pause the video, do the exercise yourself, then come back'.</p></div>")

panel("Answer A · the idiomatic exercise (video 5.2.2 · 2.2, 9:18)",
      "He repeats the repository for the first exercise: ultimate_rust2 under CleanCut, the " + k("exercise") + " "
      "folder, open the folder as the project, read " + k("main.rs") + "; any editor, but get the Rust plugin working "
      "(VS Code: rust-analyzer). He turns format-on-save off for this exercise only, so you see " + k("cargo fmt")
      + " work by hand.",
      outbox("fmt_idiomatic"),
      after="Step 1: proper indentation, nothing crammed onto one line, 'for a first pass, pretty good'. Step 2: "
            "blank lines between things like the constant and the functions, his taste; several blank lines in a row "
            "are collapsed to one, otherwise rustfmt leaves them alone.")
panel("", "Step 3, Clippy until silent. His method: fix the bottom warning first (no scrolling), run again, repeat. "
      "He started with six warnings; the headlines today, all in the first run:",
      f'<div class="lbl">THE MACHINE SAYS (real run, the headlines)</div><div class="out">{E(chr(10).join(HEADS))}</div>')
b.table(["Nathan's order", "What it said", "His fix"], [
    ["1", "constant " + k("pi") + " should have an upper-case name", "rename both places to " + k("PI") + " (VS Code rename)"],
    ["2", "manual implementation of an assign operation", k("foo += 1") + ": the expected way, also " + k("*=") + " and friends"],
    ["3", "'blacklisted' placeholder name " + k("foo") + " (foo, bar, baz mean nothing)", "rename to " + k("number")],
    ["4", "unneeded " + k("return"), "a tail expression"],
    ["5", "float has excessive precision: f32 cannot hold the digits", "copy Clippy's shorter literal (the underscores are "
                                                                        "only for looks)"],
    ["6", "an error: 'I recognise that constant, it is pi'", "delete the constant; " + k("use std::f32::consts::PI;")],
    ["7", "this " + k("if") + " can be collapsed", "one " + k("if") + " with " + k("&&") + "; " + k("cargo fmt")
                                                    + " tightens it; format-on-save back on"],
])
b.road("Today's road: the same inspector, newer words", [
    "All seven came in the first run here, the pi error included; in the video it appeared only after the precision "
    "fix. Nathan counted six warnings; today it says 6 warnings and 1 error.",
    "The upper-case constant warning is the compiler's own " + k("non_upper_case_globals") + ", not Clippy's.",
    "'Blacklisted name' is now " + k("disallowed_names") + ": 'use of a disallowed/placeholder name " + k("foo") + "'.",
    "Clippy's precision fix is " + k("3.141_592_7") + "; and the error's name is " + k("approx_constant") + "."])
panel("The answer, and the challenge's first clue", "", src("idiomatic_done/src/main.rs", (11, 36)),
      outbox("clippy_done"),
      after="Clippy silent, the program counts to 5, the test passes. The challenge Nathan leaves to you ('Clippy "
            "doesn't find everything'); one clue, found by asking Clippy to look at the tests too: " + k("--all-targets")
            + " flags " + k("assert_eq!(.., true)") + ". The rest of the challenge is still yours: what does "
            + k("count_to_5") + " really do before it returns 5?")

panel("Answer B · the docs exercise (video 5.2.4 · 2.4, 10:06)",
      k("main.rs") + " says the exercise is in " + k("lib.rs") + " this time. Before any work, the generated site "
      "already has a skeleton: a Structs section with Pumpkin, a Constants section with BURNT_ORANGE, no descriptions; "
      "the fields' types are there because they are structure, not documentation.",
      shot("docs_before.png", "THE MACHINE SAYS (real run: the exercise untouched, cargo doc --no-deps -p docs)", width="80%"))
b.p("Step 1: Wikipedia's first paragraph about pumpkins as module docs, with " + k("//!") + " because we are inside "
    "the library. The pasted paragraph has square brackets (citation marks): delete them, markdown takes them for "
    "links (the corner in chapter 3 shows the warnings). The lines reflow into one paragraph on the page, as markdown "
    "does. Step 2: the picture, " + k("![pumpkin image](url)") + " at the end. Step 3: " + k("///") + " on the struct: "
    "'Big orange thing' first (it is the index summary), a " + k("# Recipes") + " header, 'recipes will most "
    "assuredly be coming very, very soon'; then on the fields themselves, roundness is a percentage, orangeness a "
    "number from 8 to 27, in backticks for the code font. That is what docs are for: meaning that is not in the code, "
    "'pretty arbitrary, that is why it goes in the documentation'.")
panel("", "Step 4: " + k("smash") + " documented on the method, not above the " + k("impl") + " (that text would "
      "sit above all the implementations). Source code is UTF-8, so a real sobbing emoji replaces :'-(. Step 5: "
      + k("BURNT_ORANGE") + " with a link, " + k("[Pumpkin]") + ", in scope, so the link just works; not in scope, "
      "give the absolute path in parentheses; an ordinary URL works too.",
      src("docs_done/src/lib.rs", (1, 28), "WRITTEN (docs_done/src/lib.rs; the opening paragraph is the teacher's own "
                                            "words, not Wikipedia's)"))
panel("The finished manual", "", shot("docs_index.png", "THE MACHINE SAYS (real run: the index page; pictures off "
                                                       "for printing, so the alt text shows)"),
      shot("docs_struct.png", "THE MACHINE SAYS (real run: the Pumpkin page)"),
      shot("docs_const.png", "THE MACHINE SAYS (real run: the constant, with its link to Pumpkin)", width="85%"))
panel("The challenge, run", "Nathan leaves the private enum's option to you. Its name is in " + k("cargo doc -h")
      + "; the run with it:", outbox("docs_private"),
      shot("docs_private.png", "THE MACHINE SAYS (real run: the index page now has an Enums section)"))

panel("Answer C · the closures and iterators exercise (video 5.2.9 · 2.9, 9:50)",
      "Step 1: " + k("let square = |x| x * x;") + ". The semicolon is not part of the closure; it ends the "
      + k("let") + ". Everything between the pipe and the semicolon is the body; several statements would need "
      "braces. Step 2: " + k("|t| (t.0 + 1, t.1)") + " with tuple indexing, or destructure in the parameter list, "
      + k("|(x, y)| (x + 1, y)") + ", which reads nicer unless you need the whole tuple (works in functions and "
      + k("let") + " too). Step 3: " + k("numbers.iter_mut()") + ", then " + k("*x *= 3") + " (more idiomatic than "
      + k("*x = *x * 3") + ", from the idiomatic exercise), then the short form " + k("&mut numbers") + ". Step 4: "
      + k("into_iter") + " by hand (not a for loop); filter gets a reference (" + k("&&str") + " if annotated), and "
      + k("contains(\"h\")") + " would KEEP the h-words, so negate it; map takes ownership and returns the new value; "
      "still only adapters, so " + k("collect") + ", told the container by " + k("Vec<_>") + " or the turbofish.",
      src("closures_iterators_done/src/main.rs", (4, 43)), outbox("ex_after"))
b.road("Today's road: Clippy reads the exercise file too", [
    "The exercise's first lines put " + k("#[allow(unused_mut)]") + " above a blank line and then " + k("fn main")
    + ". Today's Clippy warns 'empty line after outer attribute': the attribute applies to " + k("main") + "; if "
    "you meant the whole file, write " + k("#![allow(unused_mut)]") + ".",
    outbox("ex_clippy")])
b.p("Untouched, the exercise prints nothing at all: everything is commented out (" + k("cargo run") + ", exit code "
    "0, no lines). The challenge, again, is yours.")

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Today\'s road</div><h1>Where the road has changed</h1>'
      "<p class=\"story\">Every place where a run on this PC (Rust 1.96, edition 2024 for the new crates, 2021 for "
      "the course's own) differs from the 2021 videos, or where something was not run.</p></div>")
b.table(["In the video", "Today, on this PC", "Ch"], [
    ["Clippy: 'over 450' lints", f"{N_LINTS} listed, {N_ON} on by default", "2"],
    ["clone-collect-len: 'call count()'", k("iter_cloned_collect") + ": 'call to_vec()'; the count() hint is "
                                                                    + k("needless_collect") + " in nursery", "2"],
    ["extra parentheses: a Clippy warning", "Clippy's " + k("double_parens") + " and rustc's " + k("unused_parens"), "2"],
    ["'blacklisted name'", k("disallowed_names") + ": 'disallowed/placeholder name'", "A"],
    ["six warnings, then the pi error after the fix", "6 warnings and the error in the first run", "A"],
    ["'cannot infer type for type parameter S'", "'cannot infer type of the type parameter S declared on the method "
                                                 "sum'; same turbofish help", "5"],
    ["publishing is permanent", "deletion allowed within 72 h, or for small single-owner crates (crates.io policy)", "4"],
    ["namespaces: 'experimenting'", "RFC 3243 accepted, Cargo tracking issue still open", "4"],
    ["Account Settings, API Access, New Token", "crates.io/settings/tokens", "4"],
    [k("cargo login") + ", " + k("cargo publish"), "not run: no uploads from a teaching PC; the package and verify "
                                                    "steps run instead", "4"],
    ["docs pages in a dark theme, with the pumpkin photo", "light theme and pictures off, for printing", "3, B"],
    ["the exercise's " + k("#[allow(unused_mut)]"), "Clippy: 'empty line after outer attribute'", "C"],
    ["Wikipedia's paragraph pasted", "the teacher's own two lines instead (the book is public)", "B"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the first week</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">Arun's code now looked like everyone else's, which was the point. It had a manual, it "
      "could go into the catalogue, its parts rode a conveyor, and his tools remembered their settings. 'Next week,' "
      "said Nathan, 'the standard fittings every part should have, the fault report form, and the test bench.'</p>"
      "</div>")
b.table(["rcnc, stage S3 (shop-floor quality)", "From today"], [
    [k("cargo fmt") + " and " + k("cargo clippy") + " clean before every commit; any " + k("allow") + " has a reason", "2, A"],
    ["axes and limits counted with consts, never hand-typed constants like pi", "A"],
    [k("//!") + " front page for the machine library; " + k("///") + " on every command: units and limits "
                                                                     "(Z in micrometres, laser 0-400 W)", "3, B"],
    ["the HMI's API docs built with " + k("cargo doc --no-deps"), "3"],
    [k("Cargo.toml") + " with description, licence and readme; no publishing, the machine stays in-house", "4"],
    ["the hatch-line generator for one layer: a range, " + k("map") + ", " + k("filter") + ", " + k("collect"), "5"],
    ["the layer loop's per-layer callbacks as closures; the recoater thread gets a " + k("move") + " closure (S5)", "6"],
])
b.wisdom("Run the two machines, write the meaning into the manual, think before the catalogue, build the line and "
         "start the belt, and know what your tool keeps.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["idiomatic", "written the way experienced users of the language write it", "2"],
    ["rustfmt, " + k("cargo fmt"), "the formatter: layout rewritten to the one house style", "2"],
    ["Clippy, lint", "the extra checker / one rule it checks", "2"],
    ["style, correctness, complexity, perf", "the four big lint groups Nathan names", "2"],
    ["pedantic, nursery, restriction", "lint groups that are off until you ask", "2"],
    ["attribute, " + k("#[allow(...)]"), "a note to the compiler on the next item / silence these lints", "2"],
    ["outer, inner", "applies to the next item / to the item you are inside (" + k("#!") + ", " + k("//!") + ")", "2, 3"],
    ["tail expression", "the last expression of a block, without " + k(";") + ": its value is returned", "2"],
    [k("cargo doc") + ", " + k("--no-deps") + ", " + k("--open"), "build the docs site / only yours / open it", "3"],
    ["doc comment " + k("///") + ", " + k("//!"), "outer / inner documentation", "3"],
    ["CommonMark", "the markdown flavour doc comments use", "3"],
    ["intra-doc link", "[" + k("`Name`") + "]: a link to another item in the docs", "3"],
    [k("--document-private-items"), "put private items in the docs too", "B"],
    ["crates.io, docs.rs", "the crate registry / the site that hosts every crate's docs", "4"],
    [k("cargo login") + ", " + k("cargo publish") + ", " + k("cargo package"), "store your token / upload / pack and "
                                                                                "verify without uploading", "4"],
    ["namespace", "a name space per owner, so names need not be globally unique", "4"],
    [k("IntoIterator") + ", " + k("into_iter"), "the trait a for loop uses / turn a collection into an iterator", "5"],
    ["iterator adapter", "takes an iterator, gives another: " + k("map") + ", " + k("filter"), "5"],
    ["iterator consumer", "pulls the items through: " + k("for_each") + ", " + k("sum") + ", " + k("collect"), "5"],
    ["lazy", "does nothing until asked", "5"],
    ["predicate", "a function-like thing that answers true or false", "5"],
    ["turbofish " + k("::<>"), "the type for a generic function, between name and arguments", "5"],
    [k("iter") + ", " + k("iter_mut"), "references to each item / mutable references", "5"],
    [k("drain"), "take items out, keep the collection", "5"],
    ["closure", "an anonymous function that can capture values around it", "6"],
    ["capture, " + k("move"), "use a value from the surrounding scope / take ownership of it", "6"],
    [k("Fn") + ", " + k("FnMut") + ", " + k("FnOnce"), "the closure traits: only reads / may change / may run once", "6"],
])

b.render(HERE / "house_style_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
