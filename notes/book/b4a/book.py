"""The Inspection Bay: Book 16. Ultimate Rust Best Practices (Part 4), Module 1 Tooling: the intro (4.0.2) and
lessons 1.0-1.7 (formatting, Clippy, documentation, dependencies, in-house crates, audit, outdated, cargo deny),
plus the Module 1 review.

Source: the captured videos 4.0.2 and 4.1.1-4.1.8 and the Review PDF 4.1.9 (every detail in notes.md). Every output
box is a real run on this PC: python notes/book/b4a/code/ws_run.py. Build: python notes/book/b4a/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, cross, svg, text, tick, truck  # noqa: E402

b = Book("The Inspection Bay - Best Practices Module 1", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "16_best_practices_1_inspection_bay.pdf"


def k(s):
    return f"<code>{E(s)}</code>"


def filebox(label, rel, keep=None):
    rows = (HERE / "code" / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if keep:
        rows = rows[keep[0] - 1:keep[1]]
    return f'<div class="lbl">{E(label)}</div><div class="code">{E(chr(10).join(rows))}</div>'


def src(rel, keep=None, label=None):
    return filebox(label or f"WRITTEN ({rel})", "ws/" + rel, keep)


def outbox(name, label="THE MACHINE SAYS (real run)", first=None, last=None):
    rows = b.out_text(name).splitlines()
    if first or last:
        rows = rows[(first or 1) - 1:last]
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


def textbox(label, rows):
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


def panel(title, txt="", *blocks, after=""):
    s = f'<div class="scene"><h3>{E(title)}</h3>'
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Inspection Bay · Chapter {n}", title, video, story)


def side(title, sub, story):
    b.raw(f'<div class="chap"><div class="num">{E(sub)}</div><h1>{E(title)}</h1><p class="story">{E(story)}</p></div>')


# ---- drawings ---------------------------------------------------------------------------------------------------
def pegboard(x, y, w=200, h=110, tidy=True):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2.4"/>'
    for r in range(4):
        for c in range(8):
            s += f'<circle cx="{x + 14 + c * 24}" cy="{y + 14 + r * 26}" r="1.6" fill="#000"/>'
    tools = [(18, 20, 10, 70), (48, 20, 10, 55), (78, 20, 10, 70), (108, 20, 10, 45), (138, 20, 10, 60), (168, 20, 10, 70)]
    for i, (tx, ty, tw, th) in enumerate(tools):
        if tidy:
            s += f'<rect x="{x + tx}" y="{y + ty}" width="{tw}" height="{th}" fill="#bbb" stroke="#000" stroke-width="1.5"/>'
        else:
            ang = [25, -40, 70, -15, 55, -60][i]
            s += (f'<rect x="{x + tx}" y="{y + ty + 10}" width="{tw}" height="{th}" fill="#bbb" stroke="#000" '
                  f'stroke-width="1.5" transform="rotate({ang} {x + tx + 5} {y + ty + 40})"/>')
    return s


def clipboard(x, y, w=46, h=60, lab=""):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2.2"/>'
         f'<rect x="{x + w / 2 - 10}" y="{y - 6}" width="20" height="10" fill="#000"/>')
    for i in range(4):
        s += f'<line x1="{x + 8}" y1="{y + 16 + i * 11}" x2="{x + w - 8}" y2="{y + 16 + i * 11}" stroke="#000" stroke-width="1.2"/>'
    return s + (text(x + w / 2, y + h + 15, lab, 11) if lab else "")


def manual(x, y, w=56, h=72, lab=""):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2.2"/>'
         f'<rect x="{x}" y="{y}" width="8" height="{h}" fill="#000"/>'
         f'<rect x="{x + 16}" y="{y + 10}" width="{w - 24}" height="14" fill="#ddd" stroke="#000" stroke-width="1"/>')
    for i in range(3):
        s += f'<line x1="{x + 16}" y1="{y + 36 + i * 10}" x2="{x + w - 8}" y2="{y + 36 + i * 10}" stroke="#000" stroke-width="1.1"/>'
    return s + (text(x + w / 2, y + h + 15, lab, 11) if lab else "")


def crate_box(x, y, w=44, h=30, lab=""):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="2"/>'
         f'<line x1="{x}" y1="{y}" x2="{x + w}" y2="{y + h}" stroke="#000" stroke-width="1"/>'
         f'<line x1="{x + w}" y1="{y}" x2="{x}" y2="{y + h}" stroke="#000" stroke-width="1"/>')
    return s + (text(x + w / 2, y + h + 13, lab, 10) if lab else "")


def bell(x, y):
    return (f'<path d="M{x - 16},{y + 20} Q{x - 16},{y - 14} {x},{y - 16} Q{x + 16},{y - 14} {x + 16},{y + 20} Z" '
            f'fill="#fff" stroke="#000" stroke-width="2"/><circle cx="{x}" cy="{y + 25}" r="4" fill="#000"/>')


def gate(x, y, w=120, h=70, shut=True):
    s = (f'<rect x="{x}" y="{y}" width="8" height="{h}" fill="#000"/><rect x="{x + w - 8}" y="{y}" width="8" height="{h}" fill="#000"/>')
    if shut:
        for i in range(5):
            s += f'<line x1="{x + 8}" y1="{y + 10 + i * 12}" x2="{x + w - 8}" y2="{y + 10 + i * 12}" stroke="#000" stroke-width="2"/>'
    return s


# ---- real numbers from the runs --------------------------------------------------------------------------------
DOCS_DOC = b.out_text("docs_doc")
DOC_SMALL = re.search(r"target/doc: (\d+) files, ([\d.]+) MB; crates documented: documented", DOCS_DOC)
DOC_BIG = re.search(r"target/doc: (\d+) files, ([\d.]+) MB; crates documented: (\d+)", DOCS_DOC.split("$ cargo doc -p deps_demo")[1])
DOCTEST = re.search(r"test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored", b.out_text("docs_test"))
TREE = b.out_text("deps_tree")
FULL_N = int(re.search(r'tokio "full": (\d+)', TREE).group(1))
FEW_N = re.findall(r"tokio \[[^\]]+\]: (\d+)", TREE)
SERVER_N = re.search(r"(\d+) under the server alone", b.out_text("deps_dupes")).group(1)
VEND = re.search(r"vendor/: (\d+) crates, (\d+) files, ([\d.]+) MB, in (\d+) s", b.out_text("deps_vendor"))
AUDIT = b.out_text("audit")
AUD_N = re.findall(r"vulnerabilities \((\d+) crate dependencies\)", AUDIT)
ADV_N = re.search(r"Loaded (\d+) security advisories", AUDIT).group(1)
DB_DATE = re.search(r"last fetched (\S+);", AUDIT).group(1)
DENY_INIT = re.search(r"deny\.toml: (\d+) lines, (\d+) of them comments", b.out_text("deny_init"))
PED = len(re.findall(r"implied by `#\[warn\(clippy::pedantic\)\]`", b.out_text("clippy_pedantic")))


def audit_block(n):
    """The n-th cargo audit block (0 = Book 13), without the Loaded line."""
    blocks = AUDIT.split("$ cargo audit")[1:]
    rows = ("$ cargo audit" + blocks[n]).strip().splitlines()
    return [r for r in rows if not r.lstrip().startswith("Loaded")]


b.raw("<style>.out { overflow-wrap: anywhere; } .scene { break-inside: avoid; } img { display: block; margin: 4px 0 10px; }</style>")

# ============================================================================== COVER
b.cover("The Inspection Bay",
        "Before a vehicle leaves the workshop it passes eight stations: the tool board, the inspector, the manual, "
        "the parts list, the company parts store, the recall notices, the service dates and the import papers "
        "(Ultimate Rust Best Practices, Module 1: Tooling)",
        svg(700, 330,
            truck(10, 150, 0.7, ""),
            box(170, 40, 110, 46, ["1 tool board", "cargo fmt"], size=11, bold_first=True),
            box(300, 40, 110, 46, ["2 inspector", "cargo clippy"], size=11, bold_first=True),
            box(430, 40, 110, 46, ["3 the manual", "cargo doc"], size=11, bold_first=True),
            box(560, 40, 120, 46, ["4 parts list", "cargo tree"], size=11, bold_first=True),
            box(170, 230, 110, 46, ["5 parts store", "git, path, patch"], size=11, bold_first=True),
            box(300, 230, 110, 46, ["6 recalls", "cargo audit"], size=11, bold_first=True),
            box(430, 230, 110, 46, ["7 service dates", "cargo outdated"], size=11, bold_first=True),
            box(560, 230, 120, 46, ["8 import papers", "cargo deny"], size=11, bold_first=True),
            arrow(190, 160, 620, 160, "the vehicle rolls through the bay", ly=150),
            text(350, 318, "let the tooling help you: every station is a cargo command", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the gate opens</div><h1>How to read this story</h1>'
      "<p class=\"story\">The yard of Rustpur has become a workshop that ships vehicles to customers, and a shipped "
      "vehicle must be right every time. Best Practices is the course for that: Module 1 is the tooling, eight short "
      "videos, a review and a quiz. Herbert's plan for the whole course: first let the tooling help you, then a few "
      "habits for the code itself, then some general wisdom from years of development and a couple of books. 'The "
      "cargo ecosystem is enormous,' he says, 'it can do just about everything, because it is pluggable.' Each "
      "station below is one cargo command, run for real on this PC, offline, from the crates already in its cache.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["the tool board with chalk outlines", "rustfmt, " + k("cargo fmt"), "the company template for rungs and names"],
    ["the gate that checks the board", "a git pre-commit hook", "a release checklist before download"],
    ["the inspector with the clipboard", "Clippy, " + k("cargo clippy"), "the IDE's static analysis"],
    ["the cranky senior inspector", "Clippy's pedantic mode", "a strict code review"],
    ["the owner's manual", "doc comments, " + k("cargo doc"), "the comment on every POU and every I/O"],
    ["the parts list", "the dependency tree, " + k("cargo tree"), "the library manager"],
    ["a crate of every spare part in the store room", k("cargo vendor"), "a project archive with its libraries"],
    ["the company parts store", "git and path dependencies", "the company library repository"],
    ["the recall notice", "a security advisory, " + k("cargo audit"), "a vendor's firmware advisory"],
    ["the service date", "a newer version, " + k("cargo outdated"), "a firmware update planned for a shutdown"],
    ["the import papers", "licenses, " + k("cargo deny"), "the license terms of a bought library"],
])

# ============================================================================== CH 1  1.0
chap(1, "The tool board", "video 4.1.1 · 1.0 Introduction - Formatting (8:28)",
     "On Arun's first morning in the workshop, every wrench hung inside a chalk outline. 'Why so fussy?' he asked. "
     "'Because six people use this board,' said the Old Mechanic. 'When every tool hangs in the same place, nobody "
     "wastes a minute, and nobody argues about where things go. Rust has the same board, and it draws the outlines "
     "for you.'")
b.raw(svg(700, 150,
          pegboard(40, 20, 200, 110, tidy=False), text(140, 145, "before: icky code", 12, italic=True),
          arrow(270, 75, 420, 75, "cargo fmt", ly=67),
          pegboard(450, 20, 200, 110, tidy=True), text(550, 145, "after: the common Rust style", 12, italic=True)))
b.p("Cargo includes a code formatter, just like Go does, and Herbert's advice is strong: go with the default and use "
    "it all the time. " + k("cargo fmt") + " runs next to your Cargo.toml, like running the code; it formats the "
    "whole package or workspace, and it takes a lot of options. Here is the workshop's own icky file: three axis "
    "limits lined up in columns on purpose, a " + k("main") + " squashed onto three lines, and a file that a code "
    "generator writes again on every build.")
panel("The icky file", "", src("ugly/ugly_main.rs.txt", label="WRITTEN (ugly/src/main.rs, before)"),
      src("ugly/ugly_generated.rs.txt", label="WRITTEN (ugly/src/generated.rs, as a generator would write it)"),
      src("ugly/rustfmt.toml", label="WRITTEN (ugly/rustfmt.toml)"))
panel("Is it formatted? cargo fmt --check", "His check before changing anything: it says the code is not "
      "formatted and shows exactly what it would do, as a difference.", outbox("fmt_check"),
      after="Exit code 1: a script or a hook can test that. The " + k("#[rustfmt::skip]") + " module of limits is "
            "left out of the difference, as promised. The generated file is not: the first line of the output "
            "says why.")
panel("Format it: cargo fmt", "", outbox("fmt_after"),
      after="The program does the same as before; only the layout changed. Run it often, and before every "
            "commit. Otherwise you commit icky code, a colleague formats it, and now their pull request is full of "
            "formatting changes in code they never wrote; the commit history no longer shows which file anybody "
            "was really editing. In an editor it is one key: in VS Code the command palette's Format Document, "
            "Shift+Alt+F.")
b.road("Today's road: rustfmt.toml cannot ignore a file on stable Rust", [
    "Herbert lists generated files (bindgen output, for example) under " + k("ignore") + " in rustfmt.toml: 'since "
    "it's always going to be generated wrong, it might as well stay wrong'.",
    "On stable rustfmt 1.9.0 that key is refused: 'unstable features are only available in nightly channel', and the "
    "generated file is formatted anyway (above). Two stable ways were tried, below."])
panel("Keeping the generated file out, on stable", "", outbox("fmt_skip_file", "TWO WAYS, TRIED (real run)"),
      after="So on stable: put " + k("#[rustfmt::skip]") + " on the line " + k("mod generated;") + " and the "
            "whole file is left alone. The " + k("@generated") + " comment did not keep this file out.")
panel("A gate in front of the repository", "His tip: a pre-commit hook, a small script git runs before every "
      "commit. Widely available online; this one is four lines. Tried for real in a fresh repository holding the "
      "icky crate:", outbox("hook"),
      after="The first commit is refused, nothing is stored; after " + k("cargo fmt") + " it goes through. On "
            "Windows git runs the hook with its own sh. The hook lives in .git/hooks, which git does not share: "
            "every clone needs it installed again.")
panel("The apprentice who tidies when you put a tool down", k("cargo install cargo-watch") + " (already on this "
      "PC), then " + k("cargo watch -x fmt") + ": a cross-platform helper that runs a cargo command every time a "
      "file is saved, in any editor; nano or vim included. Left running while an ugly line was saved:",
      outbox("watch"),
      after="It ran once at the start and again after the save; within a moment the line was tidy. Editors do the "
            "same in their own way (VS Code's format on save in settings.json; Neovim through its hook system and "
            "a plugin bundle he names, NvChad). cargo watch also helps elsewhere: recompiling a web server every time "
            "the HTML it bundles changes.")
b.p("His lesson: format early, format often, only commit formatted code, and all agree on it. rustfmt.toml has many "
    "customizations, but stay as close to the standard Rust style as you can, especially when you share the code.")
b.mentor("One board, one layout, no arguments. Tidy the board before you hand the van over, not after.")
b.mentor("The same reason a plant has a programming standard: rung layout, variable prefixes, comments in one "
         "style, so any engineer on the night shift can read any project.", PLC)

# ============================================================================== CH 2  1.1
chap(2, "The inspector with the clipboard", "video 4.1.2 · 1.1 Clippy (the linter) (6:07)",
     "The workshop's inspector carried a clipboard and never touched a tool. 'This van is not broken,' he said, "
     "walking round it, 'but you did the long way round here, and here.' Arun grumbled. The Old Mechanic laughed: "
     "'He is right ninety-nine times in a hundred. The hundredth time, he will drive you crazy.'")
b.raw(svg(700, 120, truck(30, 30, 0.6, ""), clipboard(260, 25, 50, 66, "Clippy"),
          text(470, 40, "the loop variable i is only", 12, italic=True), text(470, 58, "used to index numbers", 12, italic=True),
          text(470, 86, "consider using an iterator", 12, italic=True), arrow(320, 60, 380, 60)))
b.p("Clippy is the Rust linter, 'not to be confused with the old annoying paperclip from Microsoft Office', though "
    "he is sure that is where the name came from. A linter reads your code and suggests improvements, on top of the "
    "compiler's errors and warnings. His example is perfectly good code: a vector of 0 to 99, a loop with an index, "
    "every number printed.")
panel("Perfectly good code", "", src("linty/src/main.rs"), outbox("clippy"),
      after="Two voices. The first warning is the compiler's: " + k("ignore_me") + " is never used. The second is "
            "Clippy's: " + k("i") + " only indexes " + k("numbers") + ", so loop over the items: "
            + k("for item in &numbers") + ". Less typing, and the code no longer looks inside by number. "
            "rust-analyzer often offers to apply such a fix for you (his editor offered a " + k("for_each") + "; he "
            "prefers the plain loop).")
panel("The van after the inspection", "The loop over " + k("&numbers") + ", the item printed straight inside "
      "the braces (his next Clippy tip), and " + k("ignore_me") + " kept with a waiver and a reason:",
      src("linty/src/bin/fixed.rs"), outbox("clippy_fixed"),
      after="Not a word: both voices are satisfied. The waiver " + k("#[allow(dead_code)]") + " covers that one "
            "function only. 'Do not apply it globally' (" + k("#![allow(...)]") + " with the exclamation mark, at "
            "the top of a file, silences it everywhere). Write the reason next to it, so a reviewer knows why you "
            "went against the advice: 'I'll use this function in the future' is fine; 'pure laziness' is harder to "
            "justify.")
panel("The cranky senior inspector: pedantic mode", "One line at the top of a module, "
      + k("#![warn(clippy::pedantic)]") + ", turns on Clippy's super-picky mode for everything in it.",
      src("linty/src/bin/pedantic.rs"), outbox("clippy_pedantic"),
      after=f"{PED} pedantic warnings on eleven lines that run fine: take a slice instead of the Vec you never "
            "consume; " + k("f64::from") + " instead of an " + k("as") + " cast that could become lossy if the "
            "types change later; and a usize that may not fit an f64 exactly. Smart, and sometimes a little "
            "irritating (now and then it suggests a tweak, then suggests turning it back). Think of it as a mini "
            "automated code review: the things people would point out if you posted the code on Reddit.")
b.p("In VS Code, rust-analyzer checks your code with " + k("cargo check") + " every time you save: fast, and a "
    "great thing. In the settings (Ctrl+, then search for 'check') the check command can be " + k("clippy") + " "
    "instead: the yellow squiggles of the full linter appear while you type. He recommends that until the project "
    "grows huge, especially while you are learning the language.")
b.p("His rules: run regular Clippy regularly and fix what it says, it is very accurate. Run pedantic now and then, "
    "never all the time ('you will go crazy'). Some teams put Clippy in the CI pipeline; he does not recommend it, "
    "because of the one time in a hundred. The review page adds the attribute family: " + k("#[allow]") + ", "
    + k("#[warn]") + ", " + k("#[deny]") + ", and " + k("#[allow(clippy::lint_name)]") + " to silence one Clippy "
    "lint in one place.")
b.mentor("Let the inspector walk round every van. When you overrule him, sign the waiver and write down why.")
b.mentor("The IDE's static analysis on a PLC project: unused variables, a timer written in two places, a CASE "
         "without ELSE. Nothing is broken yet; the check finds where it will break.", PLC)

# ============================================================================== CH 3  1.2
chap(3, "The owner's manual", "video 4.1.3 · 1.2 Documentation (9:08)",
     "A customer phoned: how do I reset the recoater on the van you sold me? Nobody in the workshop remembered. "
     "'Six months ago,' said the Old Mechanic, 'the person who built it knew. Now he stares at it like a stranger. "
     "That is why the manual is written while the van is built, not after.'")
b.raw(svg(700, 110, manual(40, 15, 60, 78, "//! the crate"), manual(170, 15, 60, 78, "/// a function"),
          text(420, 30, "# Arguments  # Returns  # Examples", 12, mono=True),
          text(420, 55, "# Safety (unsafe)   # Panics", 12, mono=True),
          text(420, 85, "cargo doc -> an HTML site with search", 12, italic=True)))
b.p("'The best practice that everybody knows and nobody likes.' Herbert admits he has let GitHub Copilot write some "
    "of the documentation in his open-source code. Rust has a full documentation system built in, very much like "
    "Go's, and the docs are written in Markdown inside the code.")
panel("The crate with a manual", "The first and most important line goes at the top of lib.rs: "
      + k("#![warn(missing_docs)]") + ", with the exclamation mark so it covers the whole crate. Then " + k("//!")
      + " for the scope (the whole crate here; every file once you split into files): a heading, what it does, an "
      "example. Then " + k("///") + " right before every public function: one sentence of what it does, "
      + k("# Arguments") + ", " + k("# Returns") + ", " + k("# Examples") + ". A function that can panic gets "
      + k("# Panics") + ". Links are Markdown: " + k("[text](address)") + ", or the name of an item in "
      "square brackets.", src("documented/src/lib.rs"))
panel("The warning that keeps you honest", "", outbox("docs_build"),
      after="One public function has no documentation, and the build says so. Internal functions are not "
            "checked: the lint only asks for what other people will use.")
panel("Unsafe needs a Safety section", "", outbox("docs_clippy", first=1, last=9),
      after="Here the warning came from Clippy, not from the compiler. It checks only that the heading exists: "
            "'blah' under it would silence it. Don't: a reader expects to learn why unsafe was needed and why it is "
            "better than safe code.")
b.p("The examples are tested. Like Go, " + k("cargo test") + " also compiles and runs the code in your "
    "documentation, so a change that breaks the example breaks a test, and you are warned. Never put anything "
    "destructive in there. For blocks that must not run, he names two words after the three backticks, 'skip' and "
    "'ignore', and corrects himself mid-sentence about which does what. The frobnicator (his name for an example "
    "module) tries one of each, and the real answer:")
panel("Three kinds of example block", "", src("documented/src/frobnicator.rs"), outbox("docs_test", first=14),
      after=f"{DOCTEST.group(1)} passed, {DOCTEST.group(3)} ignored. " + k("ignore") + " is listed but neither "
            "compiled nor run: its code does not even compile, and nobody notices. " + k("no_run") + " is "
            "compiled and not run (the word 'compile' in its line): that is the one that 'makes sure it compiles'. "
            + k("skip") + " is not a rustdoc word at all: the block is taken for another language and silently "
            "left out, not even listed. Edition 2024 also merges the doc tests into one program to compile them "
            "faster (the last line).")
panel("cargo doc: the manual as a website", "", outbox("docs_doc", first=1),
      after=f"With " + k("--no-deps") + f": {DOC_SMALL.group(1)} files, {DOC_SMALL.group(2)} MB, one crate. Without "
            f"it, for a tiny program that uses tokio: {DOC_BIG.group(1)} files, {DOC_BIG.group(2)} MB, "
            f"{DOC_BIG.group(3)} crates, because every dependency is documented too. The site looks exactly like "
            "the official Rust documentation, search included, 'because they use this tool too'; a company can put "
            "it on the intranet as one source of truth. Mouse over a documented function in VS Code and the same "
            "text appears. Not in the video: rustdoc also checks the square-bracket links, and the one to "
            + k("frobnicate_twice") + " points at nothing.")
panel("Spelling", "His last tool: " + k("cargo install cargo-spellcheck") + ", then " + k("cargo spellcheck") + " "
      "lists the misspelled words in your docs.", outbox("docs_spell"),
      after="Not installed here: it is a download, so it waits for your word.")
b.p("Where the rules live: search for 'Rust RFC 1574' (the 'mega-pedantic version') and for the Rust API Guidelines, "
    "full of best practices with a section on documentation. His last advice: do not leave documentation to the "
    "end, or you will face 110 functions in one boring day. Write it while the function is fresh. Copilot does a "
    "good job after the three slashes, but not every company allows AI; turn on missing_docs early, and ask your "
    "managers what the company standard is.")
b.mentor("Write the manual while the van is on the lift. Six months from now you are the customer.")
b.mentor("A POU without a header comment, an I/O without a description: the commissioning engineer pays for it at "
         "3 a.m. The I/O list is the manual of the panel.", PLC)

# ============================================================================== CH 4  1.3
chap(4, "The parts list", "video 4.1.4 · 1.3 Understanding Dependencies (4:57)",
     "The customer from Bharuch wanted a second van exactly like the first, built five years ago. 'Exactly,' said "
     "the Old Mechanic, 'means the same parts, not the newest parts. Do we still have them?' Arun opened the store "
     "room and found a crate with the van's name on it, every spare inside.")
b.p("Two questions about the crates you depend on. What is actually in the van? And will the same build give the "
    "same binary every time? Cargo is 'this giant almost NPM-like setup' that downloads from the internet, and "
    "what it downloads keeps being updated; a 'gold build' shipped to customers has to be repeatable.")
panel("What is in the van? cargo tree", "A two-line tokio program, first with the feature everyone types, "
      + k('features = ["full"]') + ":", src("deps_demo/src/main.rs"), outbox("deps_tree"),
      after=f"With full: {FULL_N} crates under the program. With only the features it uses: {FEW_N[0]}, but the "
            "first try did not build, because " + k("#[tokio::main]") + " starts the multi-threaded runtime, and "
            "that is a feature of its own (" + k("rt-multi-thread") + "); the error says so. With it: "
            f"{FEW_N[1]} crates, and the program runs. That is his advice: 'full' brings in the kitchen sink; near a "
            "release, look at what you actually use. " + k("derive") + " is always fine. " + k("cargo bloat") + " "
            "(Book 15) shows where the bytes went.")
panel("Two of the same part", "His other check: the same crate in two versions. Book 15's workspace, which holds "
      "the server with Axum and SQLx:", outbox("deps_dupes"),
      after=f"{SERVER_N} crates under the server alone; he scrolls a list like that in the video to show how many a "
            "real project has. Two versions of one crate means both are built and both are in the binary; sometimes "
            "relaxing a version number lets both users share one. bincode 1 and 3 are Book 14's own doing: 3.0.0 "
            "was kept in a corner crate to show it is a stub. Build-only and test-only dependencies show up in "
            "the tree too, marked as such.")
panel("An exact part number: pinning", "During development a version like " + k('"0.6"') + " or even "
      + k('"0"') + " lets " + k("cargo update") + " take the newest. Near a release he pins it with an equals "
      "sign, so the exact version is fetched and never updated:", outbox("deps_pin"),
      after="Pinned at the version in the lockfile, the request to move it is refused outright.")
panel("A crate of every spare part: cargo vendor", "It copies the source of every crate the build needs into "
      + k("vendor/") + " and prints the lines that make cargo build from there instead of the internet. On a big "
      "project, 'don't do this unless you've got a nice lunch break'.", outbox("deps_vendor"),
      after=f"For a tokio program: {VEND.group(1)} crates, {VEND.group(2)} files, {VEND.group(3)} MB, in "
            f"{VEND.group(4)} s (from the local cache; from the internet it takes longer). With the printed lines in "
            ".cargo/config.toml it built from the folder alone. Share the whole tree and everybody builds the same "
            "versions; it also works as an offline mode.")
b.p("How much it matters depends on the company. Pushing updates to a cluster every day: less. Software shipped on "
    "drives or for download: keep a repository with everything needed to rebuild 1.0 exactly, and 1.1 exactly, "
    "because 'sooner or later you will get a call from a customer that you forgot you had five years ago' asking why "
    "1.1 just broke. Vendoring is long-term support.")
b.mentor("Know every part in the van, buy only the ones you use, and keep a crate of spares for every van you sold.")
b.mentor("Archive the PLC project with its libraries, at the exact versions, the day the machine ships. The "
         "library on the next laptop will be newer, and newer is not the same.", PLC)

# ============================================================================== CH 5  1.4
chap(5, "The company parts store", "video 4.1.5 · 1.4 Managing Your Own Dependencies (5:06)",
     "The workshop had started making its own parts: a bracket, a sensor mount, a better hinge. 'Do we sell them at "
     "the market?' asked Arun. 'Only what we mean to give the world,' said the Old Mechanic. 'The rest goes in the "
     "company store, where every bay can fetch it.'")
b.raw(svg(700, 120, box(20, 20, 150, 60, ["the public market", "crates.io"], size=12, bold_first=True),
          box(275, 20, 150, 60, ["the company store", "git repository"], size=12, bold_first=True),
          box(530, 20, 150, 60, ["the next bay", "path = \"../...\""], size=12, bold_first=True),
          text(95, 105, "only what you mean to share", 11, italic=True), text(350, 105, "cargo update pulls changes", 11, italic=True),
          text(605, 105, "cargo follows the path", 11, italic=True)))
b.p("As a company uses more Rust, it has more crates of its own to share, and the same debates as in every other "
    "language. Option one, publish everything: fill in the metadata, " + k("cargo publish") + ", and the crate is on "
    "crates.io for anyone on the internet. Only if you mean to give it away, with a license that lets people use it, "
    "and after talking about it in the company.")
panel("His usual choice: a git repository, and a path", "An internal GitLab, private GitHub repos: in Cargo.toml the "
      "dependency names the repository (git understands the same addresses as everywhere else, mostly https; a "
      "branch can be named). Crates side by side use a relative path; a workspace or a monorepo works the same way. "
      "Tried with a git repository on this disk:", outbox("inhouse"),
      after="Cargo refuses to check out even a repository on the same disk in offline mode; with no crates.io crate "
            "involved it needs no internet, so it simply runs. The lockfile remembers the commit: a new commit in the "
            "office changes nothing until " + k("cargo update") + " fetches it. That is how the company's change "
            "reaches every bay, on purpose.")
panel("A changed part from the market: [patch.crates-io]", "Sometimes a crates.io crate needs a fix of your own. "
      "The patch section says: wherever uuid is asked for, use this copy instead. Here the office copy of uuid "
      "has one extra function:", outbox("inhouse_patch"),
      after="The program calls a function that only the office copy has, and it builds and runs.")
PUB, _skip = [], 0
for _l in b.out_text("inhouse_publish").splitlines():
    if _l == "[[bin]]":
        _skip = 3  # the [[bin]] block only repeats cargo's defaults
    if _skip:
        _skip -= 1
        continue
    if not re.match(r"^(auto\w+|build|readme) = ", _l):
        PUB.append(_l)
panel("Why such a crate is not published", "He says: once you patch, you cannot publish the crate to crates.io. "
      "The real behaviour, tried offline:", textbox("THE MACHINE SAYS (real run; lines that only repeat cargo's "
                                                    "defaults cut from the packed Cargo.toml)", PUB),
      after="Publishing needs the internet even for a dry run. Packaging (what publish would upload) works, and the "
            "packed Cargo.toml has no patch section at all: the patch is dropped. Everyone who downloaded it would "
            "get the real uuid, without " + k("office_copy") + ", and the crate would not build for them. A path "
            "dependency without a version is refused outright.")
b.p("His plea: do not turn cargo into NPM, with crates so small they do one thing. In the left-pad story a package of "
    "one line was pulled and left whole projects high and dry. crates.io should hold useful things; he would like "
    "a little more gatekeeping, and namespaces were being tried (a user name in front, so everybody can have a 'file "
    "server'). If you publish, be ready, and be ready for email from people asking what you wrote if you did not "
    "document it.")
b.mentor("Sell at the market only what you mean to give away. Everything else stays in the company store.")
b.mentor("The company's own function blocks belong in the company library repository, versioned, never copied by "
         "hand from one project into the next.", PLC)

# ============================================================================== CH 6  1.5
chap(6, "The recall notice", "video 4.1.6 · 1.5 Checking for Vulnerabilities (1:45)",
     "A letter came from a brake maker: a batch of pads could crack. 'Which of our vans have them?' asked the Old "
     "Mechanic, and Arun went through the parts list of every van in the yard, line by line.")
b.raw(svg(700, 110, bell(60, 40), text(160, 35, "RUSTSEC advisory", 12, weight="bold", anchor="start"),
          text(160, 55, "crate, versions, what is wrong, the fix", 11, italic=True, anchor="start"),
          arrow(420, 45, 500, 45), clipboard(520, 15, 44, 60, "Cargo.lock"), text(630, 50, "every line", 11, italic=True)))
b.p("Many dependencies means some risk that one has a horrible bug that opens a security hole. " + k("cargo install "
    "cargo-audit") + ", then " + k("cargo audit") + ": it downloads the list of known vulnerabilities (updated all "
    "the time) and checks everything you depend on, the crates of your crates included. GitHub has it built in: "
    "turn it on in the repository's security settings.")
b.p(f"Run here on the lockfiles of the last three books, with the advisory database as it was last fetched on this PC "
    f"({DB_DATE}, {ADV_N} advisories; " + k("--no-fetch") + " keeps it from going online):")
panel("Book 13: the courier run", "", textbox("THE MACHINE SAYS (real run)", audit_block(0)),
      after=f"{AUD_N[0]} crates, no vulnerability; four warnings of the kind 'yanked': the cached index on this PC "
            "says those exact versions were pulled back by their authors. The fix is usually " + k("cargo update") + ".")
panel("Book 15: the return road", "", textbox("THE MACHINE SAYS (real run)", audit_block(2)),
      after=f"{AUD_N[2]} crates and two real advisories. The SQLite inside sqlx has a CVE, fixed in a newer "
            "libsqlite3-sys; and rsa has the 'Marvin attack' (key recovery through timing). bincode is now flagged "
            "unmaintained, the same story as his memmap screenshot: nobody will fix it if something goes wrong. "
            "Exit code 1: in a CI pipeline the build stops here.")
panel("Who brought them in?", "", outbox("audit", first=118),
      after="libsqlite3-sys comes with sqlx's SQLite driver. rsa is in the lockfile (sqlx lists the drivers it "
            "could use) but is never built for this workspace: cargo tree has nothing to print. cargo audit reads "
            "the lockfile, so it warns anyway. Worth knowing before a panic.")
b.p("His own screenshot: he had used " + k("memmap") + " where he meant " + k("memmap2") + "; the only warning was "
    "'unmaintained', and switching was easy. Now and then it finds something real (he mentions an unsoundness in a "
    "tokio version); most of the time " + k("cargo update") + " is the fix. Run it periodically, put it in the "
    "pipeline: due diligence.")
b.mentor("Read every recall notice against every van you have. It costs a minute and saves the customer.")
b.mentor("The PLC vendor's security advisories for firmware and runtime: someone has to read them, and check them "
         "against the list of installed controllers.", PLC)

# ============================================================================== CH 7  1.6
chap(7, "Service dates", "video 4.1.7 · 1.6 Check for Outdated Dependencies (1:42)",
     "Every part in the store had a date on it. 'Newer parts are out for half of these,' said Arun. 'Then we plan a "
     "service day,' said the Old Mechanic. 'Not every morning. A van that is rebuilt every morning never leaves the "
     "workshop.'")
b.p("The other side of the same coin: updates come out, and you decide whether to take them. "
    + k("cargo install cargo-outdated") + ", then " + k("cargo outdated") + " checks the package you are in, "
    + k("cargo outdated -w") + " the whole workspace. Here offline, so it compares with the crate index cached on "
    "this PC, not with crates.io today:")
panel("Up to date, yay", "", outbox("outdated", first=1, last=4),
      after="'A nice and enthusiastic tool.' Otherwise it lists what " + k("cargo update") + " can take within "
            "your version numbers, and the new versions after a big jump:")
panel("A shop with old parts", "", outbox("outdated", first=6, last=15),
      after="rand 0.8 against 0.10, and bincode 1 against 3.0.0, the stub from Book 14: the newest is not always the "
            "one you want. A big version number jump means your code may need changes (semantic versioning: "
            "MAJOR.MINOR.PATCH, the review page adds).")
panel("And where the cache runs short", "", outbox("outdated", first=17),
      after="On Book 15's server the offline check stops: the cached index marks both cached versions of "
            "pin-project-lite as yanked, so cargo outdated cannot build its comparison offline. The tool needs the "
            "real index; that is a download.")
b.p("Not in the CI pipeline: crates like tokio seem to bump the minor version every few days. Run it periodically, "
    "when you decide you are ready to work on an update; apply the updates gradually, in a controlled way, because "
    "they may break things. And it dovetails with the next tool.")
b.mentor("Plan the service day. Change one part at a time, test, then the next.")
b.mentor("Firmware and library updates wait for the planned shutdown, one at a time, with the old version archived. "
         "Never in the middle of production.", PLC)

# ============================================================================== CH 8  1.7
chap(8, "The import papers", "video 4.1.8 · 1.7 Denying Dependencies by Licensing (5:04)",
     "At the border every part needed papers. 'This hinge is free,' said the customs officer, 'but its papers say "
     "that any vehicle it is bolted to becomes free too, plans and all.' The Old Mechanic sent it back. 'The lawyers "
     "would have our heads.'")
b.raw(svg(700, 150, gate(280, 20, 140, 70), crate_box(60, 45, 60, 36, "MIT"), crate_box(150, 45, 60, 36, "Apache-2.0"),
          crate_box(470, 45, 70, 36, "GPL-3.0"), cross(505, 128, 12), tick(90, 128), tick(180, 128),
          text(350, 112, "cargo deny check licenses", 12, mono=True)))
b.p("cargo deny checks many things, CVEs included, but it does not tie into GitHub's automatic security check the "
    "way cargo audit does; for that he uses cargo audit. What cargo deny adds is a happy legal department: you say "
    "which licenses are OK. The GPL (1, 2, 3) is viral: code that links to it, and static linking counts, becomes GPL "
    "too, with the duty to ship the source with the program. Not what a large proprietary system wants; maybe what "
    "an open-source one wants. Either way, the tool catches a mismatch early.")
panel("A shop with a GPL part", "A proprietary program that uses a widget licensed GPL-3.0 and rand. First "
      + k("cargo deny init") + ":", outbox("deny_init"),
      after=f"An enormous deny.toml: {DENY_INIT.group(1)} lines, {DENY_INIT.group(2)} of them comments. The part that "
            "matters for the lawyers is the " + k("[licenses]") + " section.")
panel("His [licenses] section, as in the video", "Unlicensed crates allowed (usually the license is stated "
      "somewhere and they forgot the field; he often allows them after reading the source), an allow list, the GPLs "
      "denied, copyleft as a warning:", outbox("deny_video"),
      after="Today's cargo-deny 0.20 refuses to run with that file: " + k("unlicensed") + ", " + k("deny") + " and "
            + k("copyleft") + " were removed from the format. The policy now is the allow list alone: whatever is "
            "not on it is refused.")
panel("Today's papers, and a banned crate", "The allow list, an exception for the shop's own license, and a ban "
      "list with one entry and its reason:", outbox("deny_today"),
      after="The GPL widget is rejected, with the path that brought it in and the license's properties (copyleft "
            "among them). Unicode-3.0 was allowed but never met: a warning, not an error. And " + k("rand_chacha")
            + ", banned 'after a bad night with it', fails the bans check through rand. In a CI pipeline, either "
            "failure stops the build.")
b.p("The allow list can grow very long (the SPDX list of licenses is huge), which is why he liked naming the few he "
    "did not want; today that is no longer a choice. cargo deny can also limit where code may come from (no git "
    "dependencies from GitHub, for example). Run " + k("cargo deny check licenses") + " before every release and "
    "whenever you add a dependency. 'Cargo is as much for your legal department as it is for you': how do we know we "
    "have not accidentally open-sourced our program? There is your answer.")
b.mentor("Check the papers at the border, not after the van is sold.")
b.mentor("A bought library, a runtime license, an open-source tool on the HMI panel: read the terms before it goes "
         "into the machine you sell.", PLC)

# ============================================================================== SIDE PAGE
side("The Module 1 review and its quiz", "Side page · items 4.1.9 and 4.1.10",
     "The review is 8 pages, one per lesson: a two-line summary, four key takeaways, and key concepts. The file is "
     "named 'Full Review', but it covers Module 1 only. Page 8 (cargo deny) repeats page 7's key concepts (cargo "
     "outdated) by mistake, so the last lesson has none of its own. The quiz after it was not opened: it is yours.")
b.table(["Lesson", "The review adds", "Ch"], [
    ["1.0 Formatting", k("cargo fmt --check") + " verifies without changing anything", "1"],
    ["1.1 Clippy", k("#[allow]") + ", " + k("#[warn]") + ", " + k("#[deny]") + "; " + k("#[allow(clippy::lint_name)]"), "2"],
    ["1.2 Documentation", k("cargo doc") + " writes target/doc; doc tests run with cargo test", "3"],
    ["1.3 Understanding Dependencies", "pin as " + k('crate = "=1.2.3"') + "; vendoring for offline, repeatable builds", "4"],
    ["1.4 Managing Your Own Dependencies", k("[patch.crates-io]") + " for a local or git replacement", "5"],
    ["1.5 Checking for Vulnerabilities", "the crates of your crates are checked too; put it in CI", "6"],
    ["1.6 Check for Outdated Dependencies", "semver; current, compatible and latest version", "7"],
    ["1.7 Denying Dependencies by Licensing", "deny.toml; unlisted licenses; ban crates; CI", "8"],
])

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "Today (Rust 1.96, edition 2024, this PC)", "Ch"], [
    [k("ignore = [...]") + " in rustfmt.toml", "unstable: refused on stable, the file is formatted anyway; "
     + k("#[rustfmt::skip]") + " on " + k("mod generated;") + " works", "1"],
    ["'ignore compiles but does not run'", k("ignore") + " is neither compiled nor run; " + k("no_run") + " compiles; "
     + k("skip") + " is not a doc-test word (silently left out)", "3"],
    ["a warning without # Safety", "from Clippy (" + k("missing_safety_doc") + "), not from the compiler", "3"],
    ["tokio with fewer features", f"{FULL_N} crates with full, {FEW_N[1]} without; " + k("#[tokio::main]") + " needs "
     + k("rt-multi-thread"), "4"],
    ["'once you patch you cannot publish'", "packaging drops the patch section; the uploaded crate would not build", "5"],
    ["memmap unmaintained", "bincode unmaintained; SQLite CVE in libsqlite3-sys; rsa in the lockfile but never built", "6"],
    ["cargo outdated", "offline it reads the cached index; yanked versions can stop it", "7"],
    [k("unlicensed") + ", " + k("deny") + ", " + k("copyleft") + " keys", "removed in cargo-deny 0.20: only the allow list", "8"],
    ["cargo spellcheck", "not installed here (a download)", "3"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the road</div><h1>What the workshop knows now</h1>'
      "<p class=\"story\">The van rolled out of the bay with every tool back in its outline, the inspector's "
      "clipboard signed, a manual in the glove box, a parts list, a crate of spares in the store room, no open recall, "
      "a service day on the calendar and its papers in order. 'Eight stations,' said the Old Mechanic, 'and not one of "
      "them needed a person to remember. That is the point of tooling.'</p></div>")
b.table(["rcnc, stage S3 (shop-floor quality)", "From today"], [
    ["rustfmt on every file and a pre-commit hook in the repo", "ch 1"],
    ["Clippy clean; pedantic once per stage; every #[allow] with a reason", "ch 2"],
    [k("#![warn(missing_docs)]") + " in the machine library; " + k("# Panics") + " on every function that can stop the machine", "ch 3"],
    ["tokio with the features it uses; the release pinned and vendored", "ch 4"],
    ["cargo audit before each release; cargo outdated on a planned day", "ch 6, 7"],
    ["a deny.toml with the licence allow list (the S3 boss)", "ch 8"],
])
b.wisdom("Tidy the board, listen to the inspector, write the manual, know your parts, read the recalls, plan the "
         "service, check the papers.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["rustfmt, " + k("cargo fmt"), "Rust's formatter; formats the whole package", "1"],
    [k("--check"), "only report what would change; exit code 1 if anything", "1"],
    [k("#[rustfmt::skip]"), "leave this item exactly as written", "1"],
    ["rustfmt.toml", "the formatter's settings file", "1"],
    ["git hook, pre-commit", "a script git runs before a commit; it can refuse it", "1"],
    ["cargo watch", "runs a cargo command every time a file is saved", "1"],
    ["linter, Clippy", "a tool that suggests better code beyond errors and warnings", "2"],
    ["pedantic", "Clippy's extra-strict group of lints", "2"],
    [k("#[allow(...)]") + ", " + k("#![allow(...)]"), "silence a warning on one item / the whole module", "2"],
    ["rust-analyzer", "the language server behind VS Code's Rust support", "2"],
    [k("//!") + ", " + k("///"), "doc comment for the enclosing scope / the next item", "3"],
    [k("missing_docs"), "lint: a public item has no documentation", "3"],
    ["doc test", "an example in the docs, compiled and run by cargo test", "3"],
    [k("ignore") + ", " + k("no_run"), "doc test not built / built but not run", "3"],
    ["intra-doc link", "a link to an item by its name in square brackets", "3"],
    [k("cargo doc") + ", " + k("--no-deps"), "build the HTML docs / only for your own crates", "3"],
    ["dependency, transitive dependency", "a crate you use / a crate your crates use", "4"],
    ["feature flag", "an optional part of a crate, switched on in Cargo.toml", "4"],
    ["pinning, " + k('"=1.2.3"'), "allow exactly one version", "4"],
    [k("cargo vendor"), "copy every dependency's source into the project", "4"],
    ["repeatable build", "the same sources give the same binary, every time", "4"],
    ["git dependency, path dependency", "a crate fetched from a repository / from a folder", "5"],
    [k("[patch.crates-io]"), "replace a crates.io crate with your own copy", "5"],
    ["left-pad", "a tiny package pulled from npm that broke thousands of builds", "5"],
    ["vulnerability, advisory, CVE", "a security hole; the notice about it; its public number", "6"],
    ["RUSTSEC, cargo audit", "Rust's advisory database; the tool that checks a lockfile against it", "6"],
    ["yanked", "a version pulled back by its author: no new lockfile will pick it", "6"],
    ["unmaintained", "nobody fixes the crate any more", "6"],
    ["CI pipeline", "the automatic build and test on every change", "6"],
    ["cargo outdated", "lists dependencies with newer versions", "7"],
    ["semantic versioning", "MAJOR.MINOR.PATCH: a new major may break your code", "7"],
    ["license, SPDX", "the terms of use; the standard list of license names", "8"],
    ["copyleft, GPL", "licenses that spread to the program that uses them", "8"],
    ["cargo deny, deny.toml", "the policy checker and its settings file", "8"],
])

b.render(HERE / "inspection_bay_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", OUT)
