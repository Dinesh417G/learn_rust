"""The Road to Rustpur, a side story: Foundations Module 1 Review (2.1.16) and Quiz (2.1.17).

Separate from the main Module 1 book (student's request, 2026-12-07). Source: review_notes.md (the
Review PDF read from the Ardan player, the quiz page with the student's earlier 5/5), checked
against the captured videos. No code here: a checklist and five questions. Build:
    python notes/book/f1/review_book.py
"""
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, car, cross, key, lines, svg, text, tick  # noqa: E402

b = Book("The Inspection Checklist - Foundations Module 1 review", HERE / "code")

b.cover("The Inspection Checklist",
        "A side story of the Road to Rustpur: the review and the quiz of Foundations Module 1",
        svg(700, 230,
            box(200, 20, 300, 190, [], sw=3),
            text(350, 50, "INSPECTION CHECKLIST", 16, weight="bold"),
            *[f'<rect x="225" y="{70 + i * 27}" width="16" height="16" fill="#fff" stroke="#000" stroke-width="2"/>'
              for i in range(5)],
            *[tick(233, 78 + i * 27, 9) for i in range(5)],
            lines(370, 83, ["tools ready", "boxes and keys", "gate register", "safe at the gate", "the control desk"], 13, gap=27),
            car(530, 130, 0.8)),
        "The checklist the Old Mechanic gives Arun after the first day in the Foundations workshop.")

b.raw('<div class="chap"><div class="num">The evening</div><h1>The checklist on the workbench</h1>'
      '<p class="story">At the end of the first long day in the Foundations workshop, the Old Mechanic laid a '
      'sheet on the bench. "Every inspector in Rustpur uses one of these. One line per job you did today. '
      'Read each line, and if you can see the job in your head, tick it." Arun read the sheet slowly. '
      'Halfway down he frowned. "Some lines are in the wrong place." The Old Mechanic smiled. '
      '"Good. A checklist is written by people. Trust the workshop more than the paper."</p></div>')

b.table(["Lesson", "The checklist line (the Review PDF, in short)", "In our story"], [
    ["1.0 Introduction", "Hands-on, beginner to intermediate and some advanced, five sessions; productive fast, "
                         "from setup to command-line apps.", "Day one of five in the workshop."],
    ["1.1 Setup & Update", "rustup installs and manages Rust versions, can pin one; package managers may lack the "
                           "newest version or the full cargo suite; rustup manages components (compiler, clippy). "
                           "Keep both updated.", "The tool supplier: one supplier, the right version, repeatable."],
    ["1.2 Dev Environment", "VS Code; rust-analyzer (highlighting, completion, live errors); CodeLLDB (breakpoints, "
                            "watching variables); Clippy (the linter that teaches idiomatic Rust).",
     "The workbench, the inspection lamp, and the friendly inspector."],
    ["1.3 IDE Configuration", "Workspaces share one target folder and dependencies (less disk); Cargo.toml = name, "
                              "version, dependencies; cargo new.", "One shared store room for every project."],
    ["1.4 Rust Fundamentals", "fn defines a function, ! marks a macro, cargo run builds and runs.",
     "Boxes, rooms, switches, owners and lent keys (see the misprints)."],
    ["1.5 Console Text Input", "stdin().read_line() into a mutable String buffer; String edits text, &str points at "
                               "memory; trim() removes whitespace and the newline.", "The speaking tube at the gate."],
    ["1.6 Create a Library", "Libraries (crates) share code; cargo new --lib; pub makes items public; modules group "
                             "code. (Printed under 1.8 in the PDF.)", "The parts store other workshops can use."],
    ["1.7 Simplest Login", "loop until break; if statements; a library shared by programs; counting attempts.",
     "The gate guard: three tries, then the gate stays shut."],
    ["1.8 Enumerations", "Enums: one value from a set, can carry data (algebraic data types); Option = Some or None; "
                         "pattern matching. (Printed under 1.6 in the PDF.)", "The gate's three lamps; the empty register line."],
    ["1.9 Structures", "Structs group data under one name; impl adds functions; iterators walk arrays and vectors.",
     "The driver's licence card."],
    ["1.10 Vectors", "Growable, contiguous, on the heap; vec!; capacity (reserved) vs length (used); iterators.",
     "The register book that grows: a new page block when full."],
    ["1.11 HashMaps", "Key -> value, fast lookup by key, built as a vector with an index; get() gives an Option; "
                      "insert(); slower insert, much faster search.", "The key cabinet: go straight to the hook."],
    ["1.12 Serde", "Serialise = structure -> storable format; deserialise = back; serde is the framework, serde_json "
                   "the JSON format; derive writes the code.", "Writing the register to paper and reading it back."],
    ["1.13 Hashing", "A hash: fixed size, hard to reverse; sha2 crate; salting adds extra data before hashing.",
     "The fingerprint instead of the secret word."],
    ["1.14 CLI App", "clap parses command-line arguments and writes the help; subcommands (add, delete, list) as an "
                     "enum.", "The register office's control desk."],
])

b.raw('<div class="chap"><div class="num">Arun\'s pencil</div><h1>Four misprints on the checklist</h1></div>')
b.raw(svg(700, 120,
          box(20, 15, 300, 90, ["THE PAPER SAYS", "\"Workspaces: used to", "define functions\""], size=14, bold_first=True),
          cross(345, 60), arrow(370, 60, 395, 60),
          box(400, 15, 280, 90, ["THE WORKSHOP SAYS", "fn defines a function;", "a workspace groups projects"], size=14, bold_first=True, sw=3)))
b.table(["Line", "What the checklist says", "What the video really did"], [
    ["1.4", "Only hello world: fn, !, cargo run. And \"Workspaces: used to define functions\".",
     "The longest lesson: let and mut, shadowing, scopes, the unit type (), functions with return and tail "
     "expressions, ownership and moves, clone, borrowing with & and &mut, and the two borrow-checker rules. "
     "fn defines functions; workspaces group projects."],
    ["1.6 and 1.8", "Swapped: library topics printed under 1.8, enums under 1.6.",
     "1.6 = create the library (cargo new --lib, unit tests, pub, a path dependency). 1.8 = enums, Option, match."],
    ["1.13", "Salting = adding random data before hashing.",
     "The video: a predetermined, repeatable extra (even the word bob before every password) defeats rainbow "
     "tables. Real systems use a random salt per user, stored next to the hash. Both are worth talking about."],
    ["typing", "\"VHands-on\", \"TPackage\", \"cargo.tml\".", "Just typos: Hands-on, Package, Cargo.toml."],
])
b.mentor("A checklist is written by people. When paper and workshop disagree, run the machine and believe it.")

b.raw('<div class="chap"><div class="num">At the gate</div><h1>The Gatekeeper\'s five questions</h1>'
      '<p class="story">Before Arun could leave, the Gatekeeper asked five questions. He had answered them once '
      'before, all five right. Here they are again, each with its reason, so the answers mean something.</p></div>')
b.raw(svg(700, 110,
          key(60, 55, 1.4), arrow(120, 55, 220, 55),
          box(225, 15, 250, 80, ["THE GATEKEEPER", "five questions", "you scored 5 / 5"], size=14, bold_first=True, sw=3),
          arrow(475, 55, 560, 55), car(570, 25, 0.8)))
b.table(["#", "The question", "The answer, and why"], [
    ["1", "Why install with rustup and not a package manager?",
     "rustup can pin a project to one Rust version, so every build is the same (repeatable builds). Package "
     "managers often lack that control and the newest version."],
    ["2", "Vector or array: the main difference?",
     "A vector grows and shrinks and lives on the heap. An array's size is fixed when the program is compiled."],
    ["3", "When is a HashMap better than a Vec?",
     "When you search by key: insert is slower, but lookup is far faster, most of all with big data. A Vec is "
     "better for bulk storage, keeping order and walking through everything."],
    ["4", "What is serde's derive feature for?",
     "It writes the serialise/deserialise code for your own types, so one derive line turns a struct into JSON "
     "and back."],
    ["5", "What does cargo check -- -A clippy do?",
     "The quiz says: it turns on the linter. Careful: as written that is not right. -A means allow (silence) a "
     "lint. The linter runs with cargo clippy; in the video, rust-analyzer's check command is switched from "
     "check to clippy so the linter runs as you type."],
])
b.wisdom("Ticking a checklist is not the job. Seeing the job in your head is.")

b.render(HERE / "review_story.html", (HERE.parents[2] / "books" / "4_foundations_1_review.pdf"), pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", (HERE.parents[2] / "books" / "4_foundations_1_review.pdf"))
