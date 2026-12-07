"""The Road to Rustpur, Foundations Day One: The Gate Register (Ultimate Rust Foundations, Module 1).

Sources: the captured videos 2.1.1-2.1.15 (notes.md keeps every detail; this book retells all of it).
The CLI app of the module is told as the Rustpur workshop gate: a register of who may enter, a gate
guard (login), a parts store (authentication library) and the register office's control desk
(login_manager). Every code box is a real file in ./code, every output box its real run. Build:
    python tools/book_run.py notes/book/f1/code
    python notes/book/f1/code/ws_run.py
    python notes/book/f1/book.py
"""
import html
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import (Book, arrow, box, car, cross, diamond, gate, key, lines, svg, text,  # noqa: E402
                     tick, truck)

b = Book("The Gate Register - Foundations Module 1", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
NOW = "The road today"


def k(s):  # inline code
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
    b.chapter(f"Foundations, Day One · Chapter {n}", title, video, story)


LIB = "ws/authentication/src/lib.rs"
DESK = "ws/login_manager/src/main.rs"
GUARD = "ws/login/src/main.rs"

# ============================================================================== COVER
b.raw("<style>.scene { break-inside: avoid; } h2 { break-after: avoid; font-family: Arial, sans-serif; "
      "font-size: 15pt; margin: 4mm 0 2mm 0; }</style>")
b.cover("The Gate Register",
        "The Road to Rustpur, Foundations Day One: how Arun built the workshop gate, its register "
        "and the office desk that keeps it (Ultimate Rust Foundations, Module 1)",
        svg(700, 260,
            '<line x1="0" y1="215" x2="700" y2="215" stroke="#000" stroke-width="3"/>',
            box(20, 40, 170, 160, ["REGISTER", "OFFICE", "", "list · add", "delete", "change-password"], size=14, bold_first=True),
            '<path d="M20,40 L105,5 L190,40" fill="#fff" stroke="#000" stroke-width="2.5"/>',
            box(250, 95, 120, 105, ["THE", "REGISTER", "users.json"], size=13, bold_first=True, sw=3),
            arrow(190, 145, 248, 145), arrow(372, 145, 430, 145),
            box(430, 95, 90, 105, ["GATE", "GUARD", "", "3 tries"], size=13, bold_first=True),
            gate(530, 150, open_=False),
            car(600, 170, 0.7),
            text(350, 245, "one parts store (the authentication library) serves both buildings", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the road</div><h1>How to read this book</h1>'
      '<p class="story">Arun has reached Rustpur. The Foundations workshop runs for five days, and on '
      "the first day the foreman gives him one job: the workshop gate has no register. Anyone can walk "
      "in. By evening Arun must build the gate guard, the register it reads, and the office desk where "
      "the register is kept. The Old Mechanic walks beside him and explains each tool as it is needed. "
      "Each chapter is one video of the course, in the same order, and nothing the video says is "
      "left out.</p></div>")
b.table(["You see", "It means"], [
    ["WRITTEN (file)", "a real file in notes/book/f1/code: the program as typed."],
    ["THE MACHINE SAYS (real run)", "what the compiler or the program printed on this PC. Nothing typed by hand."],
    ["> hello", "what was typed at the keyboard (piped in; the terminal would echo it)."],
    ["The Old Mechanic", "the voice of the video (Herbert Wolverson), retold."],
    [PLC, "the same idea in your own trade: tags, POUs, HMI user levels, CODESYS."],
    [NOW, "a place where today's Rust (1.96, this PC) differs from the video. Checked by a real run."],
])
b.road("How the gate grows, chapter by chapter", [
    "Ch 1-4: tools on the bench, one shared store room (workspace).",
    "Ch 5: the rules of boxes: let, mut, scopes, functions, owners and lent keys.",
    "Ch 6: the speaking tube: read a line from the keyboard.",
    "Ch 7: the parts store opens: a library with a test, used by a program.",
    "Ch 8: the first guard: one name, one word, true or false, three tries.",
    "Ch 9: lamps instead of yes/no: enums, match, Option.",
    "Ch 10: licence cards in a fixed rack: struct, impl, array, find.",
    "Ch 11: the register book that grows: Vec.",
    "Ch 12: the key cabinet: HashMap.",
    "Ch 13: the register goes on paper: serde, users.json.",
    "Ch 14: fingerprints instead of secret words: sha2.",
    "Ch 15: the control desk: clap, list, add, delete, change-password.",
])

# ============================================================================== THE JOB
b.raw('<div class="chap"><div class="num">The job card</div><h1>The whole gate in one picture</h1>'
      '<p class="story">"Before you cut metal, look at the drawing," said the Old Mechanic, and unrolled it '
      "on the bench. Three buildings, one register, one parts store. Everything in this book builds one "
      "of these boxes.</p></div>")
b.raw(svg(700, 330,
          box(10, 20, 200, 90, ["GATE GUARD", "program: login", "asks name + secret word"], size=13, bold_first=True, sw=3),
          box(490, 20, 200, 90, ["CONTROL DESK", "program: login_manager", "list add delete passwd"], size=13, bold_first=True, sw=3),
          box(220, 150, 260, 95, ["PARTS STORE", "library: authentication", "User, LoginRole, login(),", "hash_password(), get/save_users"], size=13, bold_first=True, sw=3),
          box(270, 275, 160, 48, ["REGISTER", "users.json"], size=13, bold_first=True),
          arrow(110, 112, 260, 150, "uses", lx=140, ly=142), arrow(590, 112, 440, 150, "uses", lx=565, ly=142),
          arrow(350, 247, 350, 273, ""),
          text(470, 300, "read and written through serde", 12, italic=True, anchor="start"),
          key(20, 150, 1.0, "operator"), arrow(60, 145, 70, 112),
          text(600, 150, "the office clerk", 12, italic=True), arrow(600, 140, 600, 112)))
b.table(["In the story", "In Rust (course name)", "On the PLC panel"], [
    ["the register of who may enter", E("users.json, a HashMap<String, User>"), "the HMI user database"],
    ["a licence card (one line)", "struct User { username, password, role }", "a DUT / STRUCT"],
    ["foreman's master badge / mechanic's badge", "LoginRole::Admin / LoginRole::User", "user level Administrator / Operator"],
    ["the gate lamps", "LoginAction::Granted(role) / Denied", "the login result bits"],
    ["no such name in the register", "Option: None", "the user is not configured"],
    ["the gate guard", "the login program, 3 tries", "the HMI login dialog"],
    ["the parts store", "the authentication library crate", "a library in the Library Manager"],
    ["the control desk", "login_manager with clap", "the user-management page"],
    ["writing the register on paper", "serde + serde_json", "recipe save / load to a file"],
    ["a fingerprint, not the secret word", "sha2: SHA-256 hash", "passwords stored hashed in the PLC"],
])

# ============================================================================== CH 1  2.1.1
chap(1, "Day one of five", "video 2.1.1 · 1.0 Introduction (1:56)",
     "The foreman of the Foundations workshop met Arun at the door. 'Five days. By the last one you "
     "will build real machines with Rust, every day. Today: from hello world to a working program the "
     "office can use.'")
b.p("The course goes from beginner (hello world) to intermediate and a bit of advanced Rust. It is "
    "hands-on: the aim is to make you productive fast, with Rust you use every day. This is part 1 of 5 "
    "sessions (the five-day class). The course page links a GitHub repository with the whole curriculum.")
b.p("The teacher, Herbert Wolverson, has written software for about 20 years (BASIC, Pascal, C, C++) and "
    "moved to Rust a few years ago. He wrote the books Hands-on Rust and Rust Brain Teasers (Pragmatic "
    "Bookshelf).")
b.road("Today's route (the plan of day one)", [
    "a working Rust install · VS Code tweaks · hello world · workspaces (keep some disk space)",
    "Rust fundamentals · keyboard input · the first library ('hello library')",
    "the world's simplest login system, and through it the data structures: enums, structs, vectors, hash maps",
    "saving to and loading from disk as JSON · hashing passwords",
    "a full command-line application that takes its orders from the command line",
])
b.mentor("Every stop on that route is one box of the drawing. By tonight the gate works.")

# ============================================================================== CH 2  2.1.2
chap(2, "The tool supplier", "video 2.1.2 · 1.1 Setup & Update Rust (4:07)",
     "'Buy your tools from one supplier,' said the Old Mechanic, 'the one who also keeps the old "
     "models, so a machine built last year can be repaired with the same spanner.'")
b.p(f"Install Rust with {k('rustup')} (from rustup.rs), not with the operating system's package manager. "
    "The instructions differ per system. On Windows, WSL (Windows Subsystem for Linux) is a bit more "
    "complicated to set up but probably the easiest to work in; Herbert mostly uses WSL.")
b.raw(svg(700, 150,
          box(10, 20, 200, 110, ["rustup", "the supplier", "latest + any old version"], size=14, bold_first=True, sw=3),
          box(250, 10, 210, 55, ["apt install rust", "no full cargo suite"], size=13, bold_first=True, dash=True),
          box(250, 85, 210, 55, ["Homebrew", "older, cannot pin"], size=13, bold_first=True, dash=True),
          cross(480, 37), cross(480, 112),
          box(510, 20, 180, 110, ["PINNED", "one project = one", "compiler version", "= repeatable builds"], size=13, bold_first=True),
          arrow(212, 75, 508, 75)))
b.table(["Why rustup", "What it means"], [
    ["the latest version", "package managers lag behind and miss parts: Ubuntu's apt package lacks the full cargo suite; Homebrew is better but not the newest and cannot pin."],
    ["pinning", "rustup can fix a project to one Rust version: on a big, long project with a frozen compiler every build is the same (repeatable builds)."],
    ["the installer's questions", "Windows: install the Visual Studio build tools. Mac: it says the environment is set. Linux: install LLVM. Follow what it asks."],
])
b.table(["Command", "What it does"], [
    [k("rustup --version"), "shows the installed version (his screenshot is old, 1.25; everything in the course works from there up)"],
    [k("rustup self update"), "rustup updates itself"],
    [k("rustup update"), "updates Rust itself (a giant screen of text; not shown live, he was up to date)"],
    [k("rustup target add <target>"), "build for another platform: from Windows or Mac for Linux, or " + k("wasm32-unknown-unknown") + " for WebAssembly; rustup lists the targets"],
    [k("cargo clippy"), "if it says not installed: " + k("rustup component add clippy") + ". Then every tool of the class is there."],
])
panel("The supplier's stamp on this PC", "The same version commands, run here:",
      outbox("ws_versions"),
      after="The video shows 1.25 on an old screenshot; this PC runs 1.96. Everything in the course still works.")
b.mentor("rustup is the CODESYS installer plus the compiler-version setting in the project: a project "
         "opened next year builds with the same compiler it was commissioned with.", PLC)

# ============================================================================== CH 3  2.1.3
chap(3, "The workbench and the inspection lamp", "video 2.1.3 · 1.2 Setup Dev Environment (4:16)",
     "Arun's bench had a lamp that lit up every fault while he worked, and a friendly inspector who "
     "tapped his shoulder: 'that works, but there is a cleaner way'.")
b.table(["Tool", "What it gives you"], [
    ["Visual Studio Code", "the editor in the videos. Any editor works; Neovim is popular and uses the same extensions. (You use RustRover.)"],
    ["rust-analyzer", "the main extension: highlighting, shows the types Rust inferred, expands macros, some debugger integration. Part of the core Rust distribution, updated with Rust."],
    ["CodeLLDB", "interactive debugging: breakpoints, watching variables. Optional, not shown."],
    ["crates", "tells you when a dependency in Cargo.toml is out of date."],
    ["Even Better TOML", "makes the TOML configuration files easier to read. (Ignore his Jupyter extensions: those are for his Python teaching.)"],
])
b.table(["Setting", "Why"], [
    ["Debug: Allow Breakpoints Everywhere: ON", "with optimisation on, a breakpoint still stops close to where you set it."],
    ["rust-analyzer Check: Command = clippy", "the default is cargo check: a very quick compile that gives live red squiggles. With clippy the linter runs as you type. A bit slower (switch back on a huge project), but while learning it is the thing to turn on. In RustRover: Run external linter = Clippy."],
])
panel("The friendly inspector at work",
      "This program compiles and runs. Clippy still has something to say:",
      filebox("WRITTEN (extra/needless.rs)", "extra/needless.rs"),
      outbox("ws_clippy", "CLIPPY SAYS (real run)"),
      after="It says what works but is not idiomatic, and what you did that you did not need to. "
            "A pair programmer, 'less irritating than the old Microsoft Office paperclip'.")
b.mentor("Clippy is the static analysis of CODESYS: the program already compiles, and it still points "
         "at the line that will confuse the next engineer.", PLC)

# ============================================================================== CH 4  2.1.4
chap(4, "One store room for every project", "video 2.1.4 · 1.3 IDE Configuration (3:42)",
     "'If every car in the yard keeps its own spare parts,' said the Old Mechanic, 'the yard fills up "
     "with the same bolts. Build one store room and let every car use it.'")
b.raw(svg(700, 170,
          text(170, 18, "WITHOUT a workspace", 14, weight="bold"),
          box(10, 30, 100, 50, ["hello"], size=13), box(120, 30, 100, 50, ["login"], size=13), box(230, 30, 100, 50, ["desk"], size=13),
          box(10, 100, 100, 50, ["target/"], size=12, dash=True), box(120, 100, 100, 50, ["target/"], size=12, dash=True),
          box(230, 100, 100, 50, ["target/"], size=12, dash=True),
          arrow(60, 82, 60, 98), arrow(170, 82, 170, 98), arrow(280, 82, 280, 98),
          text(530, 18, "WITH a workspace", 14, weight="bold"),
          box(380, 30, 100, 50, ["hello"], size=13), box(490, 30, 100, 50, ["login"], size=13), box(600, 30, 90, 50, ["desk"], size=13),
          box(430, 100, 220, 50, ["ONE target/", "shared, built once"], size=13, bold_first=True, sw=3),
          arrow(430, 82, 500, 98), arrow(540, 82, 540, 98), arrow(645, 82, 590, 98)))
b.p("Herbert keeps all the course code in one <b>workspace</b>. A plain " + k("cargo new") + " or " + k("cargo init")
    + " gives a Cargo.toml with no " + k("[workspace]") + " section; his root Cargo.toml adds "
    + k('[workspace] members = ["session1/hello_world", ...]') + ".")
b.p("Why: every build writes into " + k("target/") + ", with every dependency. Without a workspace each program "
    "has its own target folder: it grows enormous, fills the disk, and builds are slower because the library "
    "work is not shared, so everything is compiled again per program. In a workspace all members share ONE "
    "target folder. (He says 'not shared' by a slip of the tongue; he means shared.) Space and time saved.")
panel("Our gate's workspace", "The three buildings of the drawing are the three members:",
      filebox("WRITTEN (ws/Cargo.toml)", "ws/Cargo.toml"))
b.table(["Cargo.toml line", "Meaning"], [
    [k("name"), "the program's name, and the name of the executable (.exe on Windows)"],
    [k("version"), "semantic versioning ('don't worry for now')"],
    [k("edition"), "Rust updates its syntax now and then; 2021 was current in the video. Leave it unless you need compatibility with old Rust."],
])
b.mentor("cargo on this PC writes edition = \"2024\" into a new project. The gate in this book is "
         "built with 2021, as in the video; nothing in it changes between the two.", NOW)
b.p("cargo writes hello world for you. First things to notice: " + k("fn") + " (Rust is terse, no wasted letters) and "
    + k("!") + " in " + k("println!") + " (a macro: an extended syntax, not a plain function call). "
    + k("cargo run") + " prints Hello, world!")
b.mentor("A workspace is one CODESYS project holding several applications that share one library "
         "repository, instead of a copy of every library in every project folder.", PLC)

# ============================================================================== CH 5  2.1.5
chap(5, "Boxes, rooms, owners and lent keys", "video 2.1.5 · 1.4 Rust Fundamentals (28:55)",
     "Before the gate, the rules of the yard. 'Every part here sits in a labelled box,' said the Old "
     "Mechanic. 'Every box sits in a room. Every box has one owner. Learn those three and the rest "
     "of today is easy.'")
panel("A new member joins the store room",
      "In the video, " + k("cargo new variables") + " inside the workspace only warned that the package was not a "
      "member, and said what to add, without doing it ('like a lot of Rust, it tells you what it wants'). "
      "He added " + k('"session1/variables"') + " to " + k("members") + " by hand (a trailing comma is fine). "
      "Every cargo new writes a hello world whether you want it or not.",
      outbox("ws_new_member"),
      after="<b>" + NOW + ":</b> cargo 1.96 adds the new member to the list by itself.")

b.raw('<h2>Boxes: let, mut and shadowing</h2>')
b.p(k("let n = 5;") + " needs no type: Rust infers it from the first use that cares. You may write one. "
    + k('println!("{n}")') + " prints it. Lines end with a semicolon; the last line of a function is forgiven "
    "(see tail expressions below).")
b.scene("A sealed box", "Boxes are sealed (immutable) by default. Try to change one:",
        code="fu_mut", out="fu_mut",
        after="Fix: " + k("let mut n") + " (said 'mut' or 'mute', depending on who you ask).")
b.scene("Two ways to get a 6", "mut changes the box in place. Shadowing, the functional style, makes a NEW box "
        "with the same name; the old one still exists but is hidden from the namespace.",
        code="fu_shadow", out="fu_shadow",
        after="Written as " + k("let n = 5; let n = n + 1;") + " with nothing reading the first n in between, Rust warns that "
              "the first n is never used. A shadow made inside an inner room disappears with it, and the outer one is "
              "visible again.")

b.raw('<h2>Rooms: scopes and the unit type</h2>')
b.raw(svg(700, 140,
          box(10, 10, 680, 120, [], sw=3), text(80, 32, "main { }", 14, weight="bold"),
          box(30, 45, 120, 50, ["n = 5"], size=14, mono=True),
          box(220, 40, 220, 80, [], dash=True), text(330, 58, "inner { }", 13, weight="bold"),
          box(270, 68, 120, 40, ["n = 6"], size=14, mono=True),
          text(560, 60, "leave the room:", 13), text(560, 80, "the inner n is gone,", 13), text(560, 100, "the outer n is back", 13)))
b.scene("Same name, two boxes", "A scope is a block: the code between { }. Blocks nest; what is made inside "
        "lives only until you leave the block. main's braces are its scope, and a block may sit inside a function.",
        code="fu_scope", out="fu_scope",
        after="When a box leaves its room, it stops existing: this is the root of how Rust manages memory "
              "(later sessions). A room also hands back a value: the last line without a semicolon falls out. "
              "With a semicolon, the room gives the <b>unit type</b> " + k("()") + ": 'nothing at all', and it can even be printed "
              "with " + k("{:?}") + ". Everything in Rust returns something, seen or not; a function that 'returns nothing' "
              "secretly returns " + k("()") + ".")

b.raw('<h2>Machines: functions</h2>')
b.p("Rust is a hybrid: functional by inspiration (the ML family of languages) and imperative (its makers at "
    "Mozilla wanted to replace C and C++). Hence some odd syntax, and a habit of many small functions. "
    "A function is its own room: isolated, only its input and output matter (closures are the exception, later).")
b.scene("double, and double_or_nothing", "Parameters carry types, " + k("->") + " names the return type.",
        code="fu_fn", out="fu_fn",
        after=k("return n * 2;") + " also works and reads well; idiomatic Rust writes just " + k("n * 2") + " (maths-like, the ML "
              "heritage). For an early return from inside the body Herbert recommends writing " + k("return") + ": easier "
              "to read, and the else may be skipped after it. Also possible: " + k("if n > 0 { n * 2 } else { 0 }") + " (both arms "
              "the same type, the if is the last expression). Logic can sit in a bare room instead of a function: "
              + k("let n = { if i == 5 { 6 } else { 0 } };") + " or without the braces, as in the program. (He named it i, "
              "'I recommend longer names normally', and slipped into " + k("i = 5") + ", 'I'm doing assignment', then fixed it to "
              + k("==") + ".) Rule of thumb: pretend any scope is a function; it returns explicitly or implicitly. "
              + k("let x =") + " a block, an if or a match is common in real Rust.")
b.mentor("A function is a POU of type FUNCTION: inputs in, one result out, no memory of its own between calls. "
         "The tail expression is the last line that sets the result.", PLC)

b.raw('<h2>Owners: move, move back, clone, borrow</h2>')
b.raw(svg(700, 150,
          box(10, 30, 130, 80, ["main", "owns name"], size=14, bold_first=True),
          arrow(142, 55, 268, 55, "greet(name): MOVE", lx=205, ly=45),
          box(270, 30, 130, 80, ["greet", "owns it now"], size=14, bold_first=True),
          arrow(268, 95, 142, 95, "-> String: back", dash=True, lx=205, ly=115),
          box(460, 30, 230, 80, ["main tries again:", "greet(name)", "E0382 moved"], size=14, bold_first=True),
          cross(675, 30)))
b.scene("The key goes with the car", "A String handed to a function by value MOVES its ownership: main "
        "gives it away, greet owns it. That happens on every assignment and every plain-type parameter.",
        code="fu_move", out="fu_move")
b.p("Why so strict: in C++, using a value after moving it out is undefined behaviour ('may work, may not, the "
    "spec does not say'). Rust makes that bug impossible and makes you think 'my data belongs to me'. Picture "
    "a data pipeline: data comes in (mine), goes to step 1 (theirs), then step 2 (theirs); cleaning up is the "
    "last step's job. No 'everyone refers to it and someone must remember to delete it' (garbage collection, "
    "or something complicated).")
b.scene("Fix 1: hand it back", "greet returns the String; shadowing catches it. Only one owner at a time: "
        "greet owns it ('its problem'), then hands it back. It makes a few memory copies the optimiser removes.",
        code="fu_moveback", out="fu_moveback")
b.scene("Fix 2: clone", "A complete deep copy goes in; the original stays. Common, found in production "
        "code ('sometimes hard to avoid'), but a clone can be slow: not the best choice.",
        code="fu_clone", out="fu_clone")
b.scene("Fix 3: lend the keys", k("&") + " = 'do not take my car, just use it; it stays mine'. The friend may "
        "not change it, so it comes back exactly as lent. Any number of read-only loans at once. "
        + k("&mut") + " = 'take the car and the keys; paint it blue by next Tuesday if you like; if you paint it pink "
        "I can't stop you'.", code="fu_borrow", out="fu_borrow",
        after=k("*s") + " dereferences: it reaches through the loan to the value (more later). " + k("format!") + " works "
              "exactly like println! but gives a String. Output: the string really changed to Hello Hello; main "
              "owned it all the way through.")
b.raw(svg(700, 120,
          box(10, 15, 210, 90, ["1. the box may change", "let mut name"], size=14, bold_first=True),
          box(245, 15, 210, 90, ["2. the function asks", "s: &mut String"], size=14, bold_first=True),
          box(480, 15, 210, 90, ["3. the caller grants", "greet_borrow_mut(&mut name)"], size=13, bold_first=True),
          arrow(222, 60, 243, 60), arrow(457, 60, 478, 60)))
b.scene("Three layers of permission", "Change needs all three. Here the caller grants only a read-only loan:",
        code="fu_borrow_nomut", out="fu_borrow_nomut")
b.table(["The borrow checker's two rules", "Why"], [
    ["as many read-only loans (&) as you like", "looking is always safe"],
    ["only ONE changing loan (&mut) at a time, even with 100 threads", "so no two writers ever race: no data races"],
])
b.p("The borrow checker is infamous; a whole section on it comes later in the course.")
b.mentor("One coil, one writer: a variable has one owner. & is a read-only HMI tag: any number of screens "
         "may show it. &mut is the one write access, granted by the program that owns the tag.", PLC)

# ============================================================================== CH 6  2.1.6
chap(6, "The speaking tube", "video 2.1.6 · 1.5 Console Text Input (7:49)",
     "The gate guard cannot see the visitor; he listens through a speaking tube. 'Whatever comes down "
     "the tube lands in a bucket,' said the Old Mechanic. 'Bring a bucket.'")
b.p("Recap: make variables, move them or lend them, mutable or not. Aside: prefer immutable when you can; "
    "it is easier to see which parts of a program change. Tip for writing a function: think what it should "
    "do, then what it naturally returns. The goal here: " + k("read_line() -> String") + ", used for the rest of the day.")
b.raw(svg(700, 140,
          key(10, 50, 1.0, "keyboard"), arrow(80, 60, 175, 60, "OS", lx=128, ly=50),
          box(178, 20, 180, 85, ["std::io::stdin()", ".read_line(&mut input)"], size=13, mono=True),
          arrow(360, 60, 455, 60, "fills", lx=408, ly=50),
          box(458, 20, 230, 85, ["the bucket", "let mut input =", "String::new();"], size=13, bold_first=True)))
b.table(["Piece", "Why"], [
    ["the buffer " + k("let mut input = String::new();"), "standard input belongs to the operating system; the OS call needs somewhere to store what is typed. Mutable, because stdin will change it (not you). " + k('"".to_string()') + " also works; String::new() is a tiny optimisation (less memory in debug builds, no difference in release)."],
    [k("std::io::stdin()"), "everything in the standard library sits under std; io = input/output (also stdout, stderr). It works the same on Windows and Unix."],
    [k(".read_line(&mut input)"), "its signature asks for a mutable reference, so we lend it the bucket. It fills it with what was typed, up to Enter."],
])
b.scene("Test as you go", "Square brackets show exactly what arrived:",
        out="ws_rl_raw", after="The closing ] dropped to the next line: stdin also delivers the Enter (a line feed; on "
        "Windows carriage return + line feed). It surprises everybody the first time.")
b.scene("trim: cut the Enter off", "Return " + k("input.trim().to_string()") + " instead:",
        out="ws_rl_trim")
b.table(["Type", "What it is"], [
    ["String", "text you edit in memory: change it, add to it, alter it."],
    ["&str", "just a block of memory you point at. trim() returns one that points into the original string: no copy, very efficient. To hand back a String, add .to_string()."],
])
b.p("Two idioms in one line: returning from the bottom of the function, and <b>chaining</b> methods (trim, then "
    "to_string; you could add .to_uppercase()): 'part of what makes Rust nice'.")
b.p("The warning 'unused Result': reading stdin can fail (a platform without it, an embedded device with no "
    "keyboard, a keyboard locked by another program). " + k(".unwrap()") + " takes the Ok value out 'like unwrapping "
    "a present' and stops the program on an error: fine when the program cannot work without a keyboard. "
    + k('.expect("Stdin not working")') + " does the same with a readable message.")
panel("The tube as it stands in the parts store", "", filebox("WRITTEN (" + LIB + ")", LIB, (11, 18)))
b.mentor("stdin is the operator keypad. The buffer is the STRING tag the keypad writes into; trim is "
         "what you do before comparing it with a recipe name, or the CR/LF makes it never match.", PLC)

# ============================================================================== CH 7  2.1.7
chap(7, "The parts store opens", "video 2.1.7 · 1.6 Create a Library (15:04)",
     "Two buildings will need the same parts: the gate guard and the office. 'Do not make each part "
     "twice,' said the Old Mechanic. 'Open a store, label what may leave it, and test every part on "
     "the shelf.'")
b.p("Recap of section 1: setup, IDE, variables, mut, scopes, scopes vs functions, move by default vs "
    "borrowing, owning data, the input function.")
b.p("A library is shared code used by several programs. In Rust it is a <b>crate</b> (Cargo, crates): usually "
    "a library, though the word is used loosely ('utility'). Crates are divided into <b>modules</b>.")
b.table(["Step", "What happens"], [
    [k("cargo new --lib authentication"), "a library (forgot --lib? fixable by renaming a file). Add it to the workspace members: with libraries a workspace matters even more: no recompiling per program, one target."],
    ["Cargo.toml + src/lib.rs", "a library has lib.rs instead of main.rs. The only difference: an application must have main.rs with fn main (where it starts); a library is used by programs, so it has none."],
    [k("pub fn add(left: usize, right: usize) -> usize"), "cargo's hello world of libraries. usize = the native size of the platform: unsigned 64-bit on a 64-bit system, 32-bit on 32-bit."],
])
b.raw(svg(700, 120,
          box(10, 10, 330, 100, ["#[cfg(test)]", "mod tests {", "  use super::*;", "  #[test] fn ...", "}"], size=13, mono=True, anchor="start"),
          text(520, 25, "#[cfg(test)]: compiled only by cargo test", 12),
          text(520, 47, "mod tests: a module, tests::name outside", 12),
          text(520, 69, "use super::*: everything of the parent", 12),
          text(520, 91, "#[test]: this function is a test", 12)))
b.p(k("#[cfg(...)]") + " (hash sign plus square brackets) checks the configuration at compile time and compiles the item "
    "only if it matches. So tests are not built into the library: no bloat; only cargo test compiles them. Tests in the "
    "same source file cost nothing in production. " + k("super") + " = the module above in the tree (here the library "
    "root); " + k("*") + " = wildcard. Unit testing is built in from the ground up.")
b.p("'The next billion-dollar idea: Hello World as a service': remove add, keep " + k("use super::*") + ", write "
    + k("greet_user") + ". " + k("&str") + " is a pointer to characters somewhere in memory; a String becomes a &str just by "
    "borrowing it. A str cannot be changed: read it, delete it, or make a new one. greet_user returns a String "
    "instead of printing: the library may be used outside a terminal, so abstract a little. " + k("format!") + " = println! "
    "that returns a String.")
panel("The first part on the shelf, and its test", "",
      filebox("WRITTEN (" + LIB + ")", LIB, (6, 9)), filebox("WRITTEN (tests at the bottom of lib.rs)", LIB, (105, 127)),
      outbox("ws_test", "cargo test SAYS (real run)"),
      after="The video's test is " + k('assert_eq!("Hello Herbert", greet_user("Herbert"))') + " (assert_ne! also exists). "
            "The two fingerprint tests belong to chapter 14.")
b.scene("A store cannot drive", "cargo run on the library fails: some code somewhere must use it.", out="ws_run_lib")
panel("The guard's order form", "A new program " + k("cargo new login") + ", added to the members. Its Cargo.toml names "
      "the store by path. Other ways: a version number from crates.io, or " + k('git = "<url>"') + ".",
      filebox("WRITTEN (ws/login/Cargo.toml)", "ws/login/Cargo.toml"))
panel("The shelf label", "A plain " + k("fn") + " is usable inside the library (the same module) but not from outside:",
      filebox("WRITTEN (extra/private.rs)", "extra/private.rs"), outbox("ws_private"),
      after=k("pub fn") + " exports it. Use this to split a library into what users may call and internal helpers. Then "
            + k("use authentication::greet_user;") + " and " + k('println!("{}", greet_user("Herbert"));') + " prints "
            "Hello Herbert: 'Congratulations, your first library'. Libraries are how you share code with friends and teammates.")
b.mentor("A crate is a library in the CODESYS Library Manager. pub is the difference between a POU in the "
         "library's interface and an internal helper the project cannot see. The test module is a test POU "
         "that never gets downloaded to the PLC.", PLC)

# ============================================================================== CH 8  2.1.8
chap(8, "The first gate guard", "video 2.1.8 · 1.7 World's Simplest Login System (9:09)",
     "The first guard was simple. He knew one name and one secret word. Right name and right word: "
     "the gate opens. Anything else: shut. Three wrong tries and he stopped listening.")
b.p("Why libraries again: they bundle code shared by several programs, and builds get faster: Rust compiles "
    "several crates at once in a big project, and an unchanged library is not compiled again.")
b.scene("One user, true or false", k("&str") + " because the inputs will not change. A comparison already gives "
        "true or false, so no if is needed. " + k("==") + " compares, " + k("&&") + " is logical AND: both must be true. "
        "Names are lowered first, so Herbert and herbert are the same visitor.",
        code="lg_bool", out="lg_bool",
        after="The video tests it with " + k('assert!(login("admin", "password"));') + " (passes if true), "
              + k('assert!(!login("admin-not", "password"));') + " and " + k('assert!(!login("admin", "not-password"));') + ", "
              "plus one for ADMIN after adding to_lowercase. (Something this simple usually does not need tests.)")
b.p(k("read_line") + " moves into the library: everyone who uses the store gets an easy way to read the console. In "
    "login's main: " + k("use authentication::{login, read_line};") + " (curly brackets = a list). " + k("*") + " would import "
    "everything: fine when you use masses of a namespace. Herbert prefers listing items, or letting rust-analyzer "
    "add them: stop using one and you get a warning, a clue to clean up.")
b.raw(svg(700, 300,
          box(250, 5, 200, 40, ["tries = 0"], size=14, mono=True),
          arrow(350, 47, 350, 65),
          box(220, 67, 260, 50, ["ask name, ask word", "read_line() twice"], size=13),
          arrow(350, 119, 350, 137),
          diamond(350, 170, 200, 62, ["login(&u, &p)", "granted?"]),
          arrow(450, 170, 540, 170, "yes", lx=495, ly=160),
          box(542, 148, 150, 44, ["Welcome!", "break"], size=13, bold_first=True),
          arrow(350, 201, 350, 222, "no", lx=365, ly=213),
          box(250, 224, 200, 30, ["tries += 1"], size=13, mono=True),
          diamond(350, 278, 150, 40, ["tries >= 3 ?"]),
          arrow(425, 278, 540, 278, "yes", lx=480, ly=270),
          box(542, 258, 150, 40, ["Too many failed", "logins · break"], size=12),
          '<path d="M275,278 L120,278 L120,92 L218,92" fill="none" stroke="#000" stroke-width="2" marker-end="url(#ar)"/>',
          text(100, 190, "no: loop", 12, anchor="end")))
b.p(k("loop") + " runs forever until " + k("break") + ". " + k("&username") + " lends the String as a &str. if/else works as in "
    "other languages; a counter counts the tries. In the video: herbert / password three times gives 'Too many "
    "failed logins' (the password is not masked); admin / password gives 'Welcome!'.")
panel("The guard as he stands at the end of the day",
      "The guard you will run grew through chapters 9 to 14 (lamps, Option, the register file, fingerprints), "
      "but the loop and the three tries are this chapter's:",
      filebox("WRITTEN (" + GUARD + ")", GUARD), outbox("ws_gate_three"),
      after="Each wrong try costs one of the three. (In the video's version of chapter 9, the Denied arm does nothing and "
            "the loop simply goes on; the counter here keeps the three-tries rule of this chapter.)")
b.mentor("The guard is the HMI login dialog: a counter of failed attempts and a lockout after three. loop with "
         "break is a WHILE TRUE with an EXIT.", PLC)

# ============================================================================== CH 9  2.1.9
chap(9, "Three lamps and an empty line", "video 2.1.9 · 1.8 Enumerations (23:40)",
     "'Yes or no is not enough,' said the foreman. 'I want to know if it is my foreman with the master "
     "badge, a mechanic, a wrong secret word, or a stranger who is not in the register at all.' Arun "
     "fitted the gate with lamps.")
b.p("Rust enums go far beyond C enums: they are full data types, from a plain list down to structured data inside. "
    "They act like a 'sum type': several options, but a value is always exactly ONE of them.")
b.raw(svg(700, 120,
          box(10, 15, 200, 90, ["LoginAction::Admin"], size=13, mono=True),
          box(250, 15, 200, 90, ["LoginAction::User"], size=13, mono=True),
          box(490, 15, 200, 90, ["LoginAction::Denied"], size=13, mono=True),
          '<circle cx="110" cy="38" r="12" fill="#000"/>', '<circle cx="350" cy="38" r="12" fill="#888"/>',
          '<circle cx="590" cy="38" r="12" fill="#fff" stroke="#000" stroke-width="3"/>',
          text(350, 118, "exactly one lamp is lit at a time", 12, italic=True)))
b.p("Step 1: " + k("pub enum LoginAction { Admin, User, Denied }") + ", and login returns it: far more readable than "
    "true/false. " + k("let username = username.to_lowercase();") + " shadows once, so no converting in every check. "
    "A layered if: admin/password gives Admin; else bob/password (Bob's password is also 'password', easy to "
    "remember) gives User; else Denied.")
b.scene("The tests cannot compare two lamps", "Rust implements very little on a type by default (with many fields, "
        "comparing may not be easy):", code="lg_enum_noeq", out="lg_enum_noeq")
b.scene("derive writes the boilerplate", k("#[derive(PartialEq, Debug)]") + ": PartialEq = the equality check (Eq = full "
        "equality, 'always accurate'); Debug, because a failing assert must print the value. On the way Rust also "
        "caught a typo: = (assign) instead of == (compare), and a leftover ! (not) was removed.",
        code="lg_enum", out="lg_enum")
b.p("His summary: you can make an enum; plain variants are just numbers underneath; derive PartialEq / Eq to compare.")
b.p("Step 2, data inside the lamp: " + k("pub enum LoginRole { Admin, User }") + " and " + k("pub enum LoginAction { Granted(LoginRole), Denied }")
    + ". It reads like the real thing: granted as an admin, granted as a regular user, denied; it matches what an "
      "authentication database would store. A variant holding values in brackets is a <b>tuple variant</b>: the inside is "
      + k(".0") + ". Eq is dropped here (it would need full equality all the way down). Enums can keep growing data and "
      "can use struct-like syntax too (that comes in chapter 15). The unit tests break and are set aside for now.")
b.p(k("if login(..)") + " no longer works. <b>match</b> is Rust's pattern matching: heavily optimised at compile time, easy "
    "to read, it matches nearly anything. " + k("Granted(role)") + " is a capture: the inside is unpacked into " + k("role")
    + " for that arm, after the fat arrow " + k("=>") + ". Like switch/case elsewhere, far more flexible. Patterns nest: "
    + k("LoginAction::Granted(LoginRole::Admin) => ...") + ": 'enums all the way down, match all the way down'. There are ways "
      "to match several things at once, even slices of arrays (later).")
b.scene("Forget a lamp and the gate will not build", "Not covering every variant is a compile error (or acknowledge "
        "the rest with " + k("_") + "):", code="lg_match_missing", out="lg_match_missing",
        after="Good: add a variant later and every match on that enum is flagged, 'saving you from updates making "
              "your life miserable'. It protects against combinatorial explosions and forgotten options.")
b.p("Step 3, is the visitor in the register at all? <b>Option</b> (a NewUser variant would also do). Option, like "
    "stdin's Result, is an enum underneath: " + k("None") + " (no data) or " + k("Some(value)") + " (the type comes from "
    "generics, later). Where other languages return null or nil, Rust returns None, and you cannot reach the "
    "contents without checking: a match, " + k("if let") + " (a match with one arm), or " + k("unwrap") + " (say out loud: "
    "'crash here if there is nothing'). So there is no null dereference.")
b.scene("Four visitors at the lamps", "login returns " + k("Option<LoginAction>") + "; the results are wrapped in Some. "
        "An early " + k("return None") + " for names not in the register needs the explicit return: it is not at the end of "
        "the function (and it is not the final else, which assumes the name matched). The two enums are the ones above.",
        code="lg_option", out="lg_option", keep=(14, 45),
        after="A web app might say 'Bob, you don't exist yet: join us'. In the video main prints 'New user system' for "
              "None ('just add Some to the match'). Enums describe everything a value can be; Option describes "
              "whether a value exists at all.")
b.mentor("enum + match is a CASE on a state variable, except the compiler refuses to build when a state has "
         "no branch. Option is the 'valid' bit that travels with the value: you cannot read the value without "
         "looking at the bit first.", PLC)

# ============================================================================== CH 10  2.1.10
chap(10, "The licence card", "video 2.1.10 · 1.9 Structures (14:55)",
     "Every visitor allowed in got a licence card: name, secret word, badge, all on one card, like a "
     "line in a record book. The first cards hung in a rack with exactly two slots.")
b.p("Recap: enums when exactly one of several things is true and you want to store data (granted with a role, or "
    "denied); Option for 'the user does not exist' (for the program, not necessarily shown to users).")
b.raw(svg(700, 150,
          box(20, 10, 300, 130, [], sw=3), text(170, 35, "struct User", 16, weight="bold", mono=True),
          lines(40, 65, ["username: String", "password: String", "role: LoginRole"], 14, gap=24, anchor="start", mono=True),
          box(380, 10, 300, 130, [], dash=True), text(530, 35, "impl User", 16, weight="bold", mono=True),
          lines(400, 70, ["fn new(..) -> Self", "the card printer:", "lowercase the name, fill the card"], 13, gap=24, anchor="start"),
          arrow(322, 75, 378, 75)))
b.p("A <b>struct</b> puts everything about a user in one place, like a database record: "
    + k("pub struct User { pub username: String, pub password: String, pub role: LoginRole }") + ". Structs and enums are "
      "the baseline building blocks of Rust. Each field is private unless marked pub (here all pub; 'generally you "
      "don't always want that'). The password is plain text for now ('worry later'). Enums can sit inside structs, "
      "and structs inside enums.")
b.p("Rust is not object-oriented in the sense of inheritance, but you can attach functions to data with " + k("impl User")
    + ". A <b>constructor</b> is nothing special, just a convention: an associated function in the User namespace that "
      "needs no existing card (Self only as a type), takes data and returns a card. Common names: new and default. "
    + k("Self") + " (capital S) = the type being implemented: 'probably the only time capitalisation really matters'. Field "
      "shorthand: a parameter that needs no change is just listed (" + k("role") + "). You can also build one directly with "
    + k("User { username: ..., password: ..., role: ... }") + " (defaults later).")
b.p("A fake database: " + k("pub fn get_users() -> [User; 2]") + ": static array syntax, type and count. Arrays never change "
    "length: 'you don't use static arrays often; vectors next'.")
b.p("The new login body: " + k("users.iter().find(|user| user.username == username)") + ". " + k(".iter()") + " starts an "
    "<b>iterator</b> (used all through the class); " + k(".find(...)") + " checks a <b>predicate</b> against each card. The "
    "predicate is a <b>closure</b>: an inline function that can use things from the local scope (later). Parameters "
    "sit between pipes " + k("|user|") + ". Each call gets a reference to a card: a pointer, nothing moves. For bob: card 1 "
    "(admin) does not match, card 2 does. find checks only the name (exists or not); then the password; None if no such "
    "user: the same behaviour as before. " + k("if let") + " = a match with only the arm you care about.")
b.scene("Taking the badge off a card you only borrowed", "Without Clone, hand the role out of a borrowed card (login only; the rest is the full program below):",
        code="st_user_noclone", out="st_user_noclone", keep=(37, 48),
        after="'Not very helpful as error messages go.' Meaning: you hold a reference; the users array owns the card, "
              "and the array dies at the end of the function. The borrow checker prevented an easy C bug. "
              + k("user.role.clone()") + " alone fails too: the type must support cloning.")
b.scene("derive Clone, and copy the badge", k("#[derive(Clone)]") + " on LoginRole (and LoginAction): anything that "
        "contains nothing un-cloneable can derive Clone.", code="st_user", out="st_user",
        after="main did not change at all: same interface, a new back end (an array instead of hard-coded ifs). "
              "Learned: a data structure (enums inside structs and back), derive Clone and PartialEq, arrays, an iterator "
              "to search one. C programmers have told him 'everything is a vector', 'and they're right. Everything "
              "really is a vector, unless it's not.'")
b.mentor("struct = a DUT (STRUCT ... END_STRUCT). impl = the methods of a FUNCTION_BLOCK, kept apart from the data. "
         "[User; 2] = ARRAY[0..1] OF User: the size is fixed at compile time, exactly like in a PLC.", PLC)

# ============================================================================== CH 11  2.1.11
chap(11, "The register book that grows", "video 2.1.11 · 1.10 Vectors (12:10)",
     "The two-slot rack was full on the first morning. Arun bought a register book instead: when its "
     "pages ran out, the binder swapped in a book twice as thick and copied every line across.")
b.p("A vector is an array that can change size (a list in other languages). It lives on the <b>heap</b>, not the stack: "
    "slightly slower (always a pointer to follow) but still very fast, and its contents are guaranteed <b>contiguous</b> "
    "like an array: once the CPU cache starts reading, it keeps reading forward. So almost everything in Rust boils down "
    "to a vector (a queue is a vector with nice access; hash maps too). Like a C++ vector, but safe by default (unsafe "
    "options exist); C++'s is unsafe by default unless you remember the safe version.")
b.p(k("get_users() -> Vec<User>") + " with " + k("vec![ User::new(...), User::new(...) ]") + ": the vec! macro takes the "
    "array syntax. The other way: " + k("let mut users = Vec::new(); users.push(User::new(..));") + ". Prefer vec! for a "
    "fixed starting list: easier, and optimised (less stack used while building). login and main need <b>no change at "
    "all</b>: arrays, vectors, queues, hash maps all support iterators. You gain add, remove and change, and lose nothing.")
b.raw(svg(700, 130,
          *[box(10 + i * 21, 20, 19, 30, [], fill="#000" if i < 4 else "#fff") for i in range(4)],
          text(52, 70, "cap 4", 12),
          *[box(140 + i * 21, 20, 19, 30, [], fill="#000" if i < 5 else "#fff") for i in range(8)],
          text(224, 70, "5th push: cap 8", 12),
          *[box(330 + i * 21, 20, 19, 30, [], fill="#000" if i < 9 else "#fff") for i in range(16)],
          text(498, 70, "9th push: cap 16, every line copied across", 12),
          text(350, 110, "length = lines written (black) · capacity = pages bound in (all boxes)", 13, italic=True)))
b.scene("Watch the book get thicker", "Under the hood: " + k("Vec::new()") + " has capacity and length 0, just a pointer "
        "meaning 'no data'. The first push allocates a block: the item plus slack. At capacity the whole vector doubles "
        "(memory may move, depending on the allocator).", code="vc_capacity", out="vc_capacity",
        after="Exactly as in the video: 33 items added one at a time give capacity 64. Each growth costs a little, and "
              "no longer a little when a multi-megabyte vector must be resized and copied. With 1.2 million items, or on "
              "an embedded device, the spare space adds up: " + k("shrink_to_fit()") + " brings capacity down to the length. "
              "Call it only when needed (it takes a moment): after loading a lot of data you will not add to. "
              + k("Vec::with_capacity(n)") + " reserves up front (not in the video).")
b.scene("Lend the register, or hand it over", k(".iter()") + " lends a reference to each item. " + k(".into_iter()") + " is "
        "<b>destructive</b>: it consumes the vector, moving each item out. Iterators are about filtering and mapping: "
        + k(".filter(|u| u.role == LoginRole::Admin)") + " keeps matching items; " + k(".map(...)") + " transforms each; "
        + k(".collect()") + " turns the iterator back into a collection. " + k("retain") + " is the most useful vector function "
        "for really removing things; filter + collect gives a similar result. (User and LoginRole as in chapter 10, now with Debug and Clone.)",
        code="vc_users", out="vc_users", keep=(21, 49),
        after="filter then " + k(".map(|u| u.username)") + " gives a Vec&lt;String&gt; of admin names, no passwords (you could also "
              "blank the passwords): the video's get-admin-users example. To keep the users list, use .iter(); then you "
              "get references (or clone into the new vector).")
b.scene("Reading a register you gave away", "", code="vc_intoiter_used", out="vc_intoiter_used")
b.scene("collect into what?", "collect can build many collection types (more in crates), so it needs a type "
        "annotation, e.g. " + k("let admins: Vec<User> = ...") + ":", code="vc_collect_noty", out="vc_collect_noty")
b.p("Next: HashMap, which Rust builds internally as a vector plus a second vector as an index; from outside it is a "
    "different type with different characteristics.")
b.mentor("A Vec is a FIFO or a dynamic array the PLC does not have: an ARRAY whose upper bound grows at run time. "
         "Capacity is the memory you reserved; length is how many entries are valid.", PLC)

# ============================================================================== CH 12  2.1.12
chap(12, "The key cabinet", "video 2.1.12 · 1.11 HashMaps (10:01)",
     "Searching the register book for one name meant reading line after line. The Old Mechanic hung a "
     "key cabinet by the gate: one hook per name. 'Hanging a new key takes a moment longer. Finding one "
     "takes no time at all.'")
b.raw(svg(700, 150,
          box(10, 10, 300, 130, [], sw=2), text(160, 32, "REGISTER BOOK (Vec)", 14, weight="bold"),
          lines(30, 60, ["line 1 ... line 2 ... line 3 ...", "find: read one by one", "until the name turns up"], 13, gap=24, anchor="start"),
          box(380, 10, 310, 130, [], sw=3), text(535, 32, "KEY CABINET (HashMap)", 14, weight="bold"),
          *[key(400 + i * 70, 55, 0.7) for i in range(4)],
          text(535, 115, "name -> hash -> straight to the hook", 13, italic=True)))
b.p("A vector keeps everything in consecutive memory, but find reads every item: a needle in a haystack of a million. "
    "A <b>HashMap</b> is a map or dictionary: indexed by a <b>key</b>, storing <b>values</b>. Inserting is much slower than "
    "into a vector; searching is massively faster. It is in the standard library: common. " + k("use std::collections::HashMap;")
    + " (collections = where the standard collection types live). " + k("HashMap<K, V>") + " = key type and value type. The "
      "key, the username String, is <b>hashed</b>: hash once, look the hash up, instead of walking every item.")
b.p("Derive " + k("Debug") + " (easy printing) and " + k("Clone") + " (an extra copy of a user to work on) on User. The old "
    "vector get_users is commented out (kept for copy-paste); the get-admin-users demo is commented out too (it would not "
    "compile). There is no macro like vec! for hash maps ('sometimes I wish there was'; easier ways exist): "
    + k("let mut users = HashMap::new();") + " then " + k("insert") + " instead of push.")
b.scene("The cabinet's moves", "In login, find on a HashMap is not idiomatic: " + k("users.get(&username)") + " goes "
        "straight to the hook. " + k("entry(key).or_insert(...)") + " adds what was not found (not needed for the gate). (User as before.)",
        code="hm_users", out="hm_users", keep=(23, 54),
        after="Again main does not change; login changed one line (iterator find becomes get).")
b.p("Why insert is slower: hash the key (some maths; it need not be cryptographically secure unless you need that), check "
    "capacity, grow if needed, insert: extra steps. Search: hash once and look up instead of scanning; beyond a certain size "
    "far faster. Hash maps are an <b>index</b> over lots of data; vectors are bulk storage.")
b.table(["His benchmark (work laptop, numbers as he says them)", "Vec", "HashMap"], [
    ["insert about 13 million elements", "about 5,000 us", "about 68,000 us (a bit worse than 10x slower; still faster than lists in some languages)"],
    ["find one item near the end of a million", "about 9,000 us debug, about 1,000 us release", "about 110 us debug, about 107 us release"],
])
b.scene("The same race on this PC", "200,000 names, debug build, looking for the last one:",
        code="hm_vs_vec", out="hm_vs_vec",
        after="Insert: the cabinet is slower. Search: the book read every line; the cabinet hashed once. The benchmark "
              "code of the video is in the course repository. Trade-off, like everything in computer science: searching "
              "matters, take a HashMap; bulk insertion and large data, take a vector.")
b.mentor("A HashMap is a lookup table you index by name instead of by number: like finding a recipe by its "
         "name in the recipe manager instead of scanning recipe 1, 2, 3...", PLC)

# ============================================================================== CH 13  2.1.13
chap(13, "Writing the register on paper", "video 2.1.13 · 1.12 Serialization/Deserialization (15:47)",
     "Every evening the gate's register vanished when the lamps went out, and every morning it was "
     "built again from the drawing. 'Write it on paper,' said the foreman, 'and read it in the morning. "
     "And I will not rebuild the gate each time a mechanic joins.'")
b.p("Recap: users in an array, then a vector (growable), then a HashMap (fast search); own data structures, enums, "
    "iterating. Users should not be hard-coded: recompiling and redeploying for every sign-up 'won't make you popular'. "
    "Data comes from outside. Serialisation is one of the things Rust does best; this is where Herbert began to see "
    "Rust's power.")
b.raw(svg(700, 120,
          box(10, 25, 170, 70, ["HashMap<String, User>", "in memory"], size=13, bold_first=True),
          arrow(182, 45, 330, 45, "serde_json::to_string", lx=256, ly=35),
          arrow(330, 80, 182, 80, "serde_json::from_str", lx=256, ly=100),
          box(332, 25, 140, 70, ["JSON text", "a String"], size=13, bold_first=True),
          arrow(474, 45, 540, 45, "fs::write", lx=507, ly=35),
          arrow(540, 80, 474, 80, "read_to_string", lx=507, ly=100),
          box(542, 25, 148, 70, ["users.json", "on disk"], size=13, bold_first=True)))
b.table(["Step", "What and why"], [
    [k("cargo add serde -F derive"), "serde = SERialize/DEserialize. Dependencies have <b>features</b>: flags that choose which parts are compiled in. serde's derive is near essential; many crates have a derive feature, off by default to keep compiling fast. cargo add checks crates.io for the latest version ('cargo add is relatively new')."],
    [k("cargo add serde_json"), "serde gives the framework and is format-agnostic (JSON, YAML, binary, protobuf...); a second crate gives the format. JSON is the lingua franca of the internet. Both crates are well trusted; everybody uses them. (His VS Code crates plugin lagged behind the versions.)"],
    [k("use serde::{Serialize, Deserialize};"), "the crate name is the namespace; a curly list."],
    [k("#[derive(Serialize, Deserialize)]"), "writes the conversion code for you, using compile-time reflection over the fields. On User alone it fails: LoginRole must be serialisable too. Every type inside must support it, all the way down. 'Written a ton of code on your behalf'; you can write it by hand later."],
])
panel("The register's two pages of code", "get_users is copied into " + k("get_default_users()") + " (the starting list, so "
      "no hand-written JSON file). The new get_users looks for the file first:",
      filebox("WRITTEN (" + LIB + ")", LIB, (60, 81)),
      after=k("Path::new") + " is a constructor; " + k(".exists()") + " is true or false. " + k("serde_json::to_string(&value)")
            + " borrows the value and works for anything Serialize (binary formats may give bytes instead of a String; "
              + k("to_string_pretty") + " formats nicely; he keeps machine JSON). Serialising can fail: unwrap = crash for "
              "now, proper error handling later. " + k("std::fs::write(path, contents)") + " (fs = file system) can fail too. "
              "Return the list already in memory instead of reading it back. " + k("read_to_string") + " opens a file and "
              "reads it all into a String (streaming is more efficient, not now). The type " + k("HashMap<String, User>")
            + " is spelled out so serde knows what to build, and can fail if the data does not match. (Returning "
              "from_str directly would also do.)")
panel("The first morning with paper", "No users.json yet: the guard writes the first page and lets admin in.",
      outbox("ws_gate_first"), outbox("ws_register", "THE PAGE ON DISK (real file, laid out)"),
      after="One line to serialise, one to write. In the video the file appears in the login folder (he auto-formats it "
            "to look pretty; serde reads pretty JSON as happily as ugly). On the second run the file is not recreated "
            "and admin/password still works. The round trip: struct, JSON, disk, JSON, struct, strongly typed all the "
            "way back. 'Absurdly easy' (a dad joke: serde, absurd). The passwords here are already fingerprints: that "
            "is chapter 14. In the video, at this point, they are still plain text; he edits Bob's password in the file "
            "to password2 (typed passsword, with 3 s, by mistake) and logs in with it.")
b.mentor("serde is recipe save and load: the recipe structure is written to a file and read back into the same "
         "STRUCT, and the read fails if the file does not fit the structure.", PLC)

# ============================================================================== CH 14  2.1.14
chap(14, "Fingerprints, not secret words", "video 2.1.14 · 1.13 Hashing Passwords (11:09)",
     "A thief who reads the paper register can read every secret word on it. 'So we stop writing the "
     "words,' said the Old Mechanic. 'We write a fingerprint of each word. At the gate we take the "
     "visitor's fingerprint and compare the two. The word itself is kept nowhere.'")
b.p("The passwords sat in plain text in users.json: anyone who reads the file sees them ('all password, except the "
    "misspelled one, probably the strongest'). Normal practice: store a <b>hash</b> (as HashMap hashes its keys). A hash is "
    "one-way: text in, maths applied, a fixed length out. Its quality = how hard it is to find two inputs with the same "
    "hash. A bad hash is easy to reverse: with the old Unix crypt logins of the 90s, web pages told you how to recover "
    "passwords from a stolen password file.")
b.raw(svg(700, 130,
          box(10, 30, 140, 60, ["password"], size=15, mono=True),
          arrow(152, 60, 245, 60, "SHA-256", lx=198, ly=50),
          box(248, 20, 280, 80, ["5E884898DA280471...", "64 hex characters, always"], size=13, mono=True),
          arrow(530, 60, 600, 60, "", dash=True), cross(570, 60),
          text(640, 55, "no way", 13, weight="bold"), text(640, 75, "back", 13, weight="bold")))
b.p("Hash functions keep improving, so the standard library gives the framework plus fast hashes that are not "
    "cryptographically secure (for HashMap); better ones come as crates. Today SHA-2 is a good choice. The plan: hash the "
    "stored passwords; hash what is typed at the keyboard; compare the two hashes; the real password is stored nowhere.")
b.table(["Choosing the crate", ""], [
    [k("cargo search <keyword>"), "another way to find crates (sha2 has many implementations)."],
    ["version strings", "need not be exact: 1.0.180 is very specific; " + k('sha2 = "0"') + " = any 0.x (will not jump to 1.0, but 0.10 to 0.11 is fine): flexible, Cargo decides. Sometimes wanted, sometimes not."],
    ["checking code before use", "a policy question: 'protecting your nuclear missiles is quite different from protecting your blog'."],
])
panel("The fingerprint machine", "Normally you read the sha2 docs; he 'read them on your behalf':",
      filebox("WRITTEN (" + LIB + ")", LIB, (20, 26)),
      after="&str in: handing a pointer is faster than copying the string. String out: what the card stores, and easier "
            "to return than a pointer to text. " + k("use") + " need not be at the top of the file: inside one function or "
            "block is often cleaner. Digest = the technical name: the whole string is digested into a hash. A <b>hasher</b> "
            "is a state machine: data keeps being fed in, the hash keeps being rotated; a good hash changes a lot when one "
            "character changes, so changes are easy to see. Sha256 is chosen; the crate supports all the major SHA types. "
            + k("{:X}") + " in format! = the hexadecimal form of a number (format! has many such options). No semicolon: "
            "the String is returned.")
b.scene("When the crate moved on", "With " + k('sha2 = "0"') + " or plain " + k("cargo add sha2") + ", today's Cargo picks "
        "sha2 0.11, and the same line no longer builds:", out="ws_sha2_011",
        after="<b>" + NOW + ":</b> sha2 0.11 hands back a new array type that has no hex printing. Exactly the "
              "'0.10 to 0.11 is fine' case from the table above, going wrong. The gate in this book pins "
              + k('sha2 = "0.10"') + ", the version of the video; then the line builds. (Another fix: print each byte, "
              + k('format!("{b:02X}")') + ", and join them.)")
b.p("In " + k("User::new") + " the card stores " + k("hash_password(password)") + " instead of the plain word. Delete the old "
    "users.json and run login: login now fails, but the new users.json holds big unguessable hashes: 'good luck "
    "reversing that'.")
b.scene("The old register meets the fingerprint guard", "A users.json still written in plain words (chapter 13's "
        "register), read by today's guard:", out="ws_gate_cleartext",
        after="The guard hashes 'password' and compares it with the plain word on the card: they never match. Delete "
              "the old file and the guard writes a fresh page of fingerprints (chapter 13, first morning).")
b.p("In login, one line: " + k("let password = hash_password(password);") + " (shadowing again): now hashes are compared, and "
    "admin/password works: 'a somewhat secure login system', the plain password stored nowhere. It shows how easily crates "
    "add features and how a good type system makes extensions easy. The two fingerprint tests of chapter 7's test run "
    "check exactly this: the same word gives the same fingerprint, and a card never holds the plain word.")
b.p("Real programs also add a <b>salt</b>: an extra applied before hashing. Salting is 'an art form', worth a class of its "
    "own (whole books): it must be repeatable and nearly unguessable. Even putting 'bob' in front of every password stops "
    "<b>rainbow tables</b> (precomputed lists of hash to password) unless the attacker knows the trick. (Real systems use a "
    "random salt per user, stored next to the hash.)")
b.mentor("The PLC never stores the HMI password either: it stores a hash, and the login dialog compares hashes. "
         "A salt is why two operators with the same password still have different entries.", PLC)

# ============================================================================== CH 15  2.1.15
chap(15, "The register office's control desk", "video 2.1.15 · 1.14 Start a CLI App (41:04)",
     "The gate worked, but every change to the register still needed Arun with a text editor. The "
     "foreman wanted a desk in the office: a clerk types an order, the desk changes the register, "
     "and a plate on the desk says which orders it understands.")
b.p("The capstone of day one: an application using everything so far. A command-line <b>login manager</b> built with the "
    "<b>clap</b> crate, which parses command-line parameters and builds a help system ('a good example of a crate that "
    "makes life easier'). It is the basic <b>CRUD</b> pattern (create, read, update, delete) on the command line; the same "
    "logic could later sit behind a web app or a service (the next days).")
b.raw(svg(700, 250,
          box(10, 10, 210, 50, ["$ login_manager add fred pw"], size=12, mono=True),
          arrow(115, 62, 115, 88, ""),
          box(10, 90, 210, 50, ["clap: Args::parse()", "words -> Commands enum"], size=12, bold_first=True),
          arrow(222, 115, 270, 115),
          box(272, 80, 160, 70, ["match", "cli.command"], size=14, bold_first=True, mono=True),
          arrow(434, 100, 488, 30), arrow(434, 108, 488, 80), arrow(434, 120, 488, 130), arrow(434, 132, 488, 180),
          box(490, 10, 200, 40, ["list_users()"], size=12, mono=True),
          box(490, 60, 200, 40, ["add_user(..)"], size=12, mono=True),
          box(490, 110, 200, 40, ["delete_user(..)"], size=12, mono=True),
          box(490, 160, 200, 40, ["change_password(..)"], size=12, mono=True),
          box(140, 190, 300, 50, ["get_users() -> change -> save_users()", "the register: read, edit, write back"], size=12, bold_first=True, sw=3),
          arrow(488, 205, 442, 215)))
b.table(["Building the desk", "What and why"], [
    [k("cargo new login_manager"), "added to the workspace off camera; depends on authentication by path, like login."],
    [k("cargo add clap -F derive"), "derive = helper macros, simpler code. clap's default features: colour, error context, automatic help, usage suggestions."],
    ["the boilerplate", "'pretty much cut and pasted from the clap instructions' (docs.rs explains Parser and Subcommand well; normally read them first)."],
    [k("#[derive(Parser)] struct Args"), "holds an <i>optional</i> command; " + k("#[command(author, version, about, long_about = None)]") + ". Procedural macros ('compile-time macro magic') write the parsing code. Subcommands can nest further."],
    [k("/// List all users"), "Rust has a built-in documentation system (like Go's): /// doc comments. clap goes further: through the derive macros it reads those comments and uses them as the help text of each command and argument."],
    [k("let cli = Args::parse();"), "clap walks every argument and handles a quoted string with spaces as one; 'the de facto standard'."],
    [k("match cli.command"), "Some(Commands::List) does the work; None prints 'Run with --help to see instructions' (todo!() would also do; println does not stop the program)."],
])
panel("The desk, whole (1): the order plate", "The full program at the end of the video. First the orders it understands:",
      filebox("WRITTEN (" + DESK + ", lines 1-38)", DESK, (1, 38)))
panel("The desk, whole (2): the clerks and the switchboard", "Then one function per order, and main sends each order to its clerk:",
      filebox("WRITTEN (" + DESK + ", lines 40-90)", DESK, (40, 90)))
b.scene("No order given", "", out="ws_desk_none")
b.scene("The plate clap writes from the /// comments", "In the video: " + k("cargo run -- --help") + ". The " + k("--")
        + " ends cargo's own parameters; the rest goes to your program (the same for cargo test etc.). It is the same as "
          "running the program with --help. The first build pulls more dependencies: clap links OS-specific parts; serde "
          "and sha2 pile up.", out="ws_desk_help",
        after="The command list, the automatic help, -h / --help. Each subcommand gets its own help too: 'quite impressive "
              "in so little code'.")

b.raw('<h2>Read: list</h2>')
b.p("A separate function " + k("fn list_users()") + ": separate functions are smaller test targets. " + k("{:<20}") + " = "
    "left-align and pad to 20 characters ('left pad without loading something from npm'). With " + k("?") + " in it, "
    + k("{:<20?}") + " uses Debug to print the role without writing Display for it. " + k('{:-<40}') + " with an empty string = "
    "fill with - forty times: no counting dashes. Rust's format documentation is full of such options. get_users must be "
    "pub in the library; rust-analyzer adds the use line.")
b.p(k("users.iter().for_each(|(_, user)| ...)") + ": iterating a HashMap gives (key, value) tuples; " + k("_") + " deliberately "
    "ignores the key (it repeats the username; an unnamed unused variable would warn). into_iter would do the same here (the "
    "list is dropped right away). for_each is another way to write a for loop: sometimes faster with an iterator, and "
    "considered more idiomatic ('Rustacean').")
b.scene("The register, read at the desk", "Roles shown, never passwords:", out="ws_desk_list")
b.p(k("pub fn save_users(users: HashMap<String, User>)") + " joins the library ('save the users, save the world'): the same "
    "path, serde_json::to_string, std::fs::write. Real code would return a Result (saving may fail); later.")

b.raw('<h2>Create: add</h2>')
b.p("The Add variant is <b>struct-like</b>: named fields, not a tuple, and variants need not look like each other. "
    + k("admin: Option<bool>") + " may be left out; " + k("#[arg(long)]") + " makes it a long flag, --admin. At once the "
      "program stops compiling: the match is no longer exhaustive. Good: you cannot forget the new command. The arm "
    + k("Some(Commands::Add { username, password, admin }) => add_user(username, password, admin.unwrap_or(false))")
    + " (rust-analyzer fills in the fields). " + k("unwrap_or(false)") + " = unwrap with a default: not an admin.")
b.scene("The plate for add", "", out="ws_desk_add_help")
b.scene("Three clerks at the desk", "add_user: get the register (mutable), pick the role with " + k("if admin { .. } else { .. }")
        + ", print a card with User::new, insert key and value, save.",
        out="ws_desk_add",
        after="fred appears as User; fred2 is Admin. The bare --admin was refused: the flag needs a value, so "
              + k("--admin true") + ". (In the video it failed first with 'unexpected argument'.) 'In a few minutes, a "
              "command-line app with list and add.' Notice the order of the list: it changed between runs. The key "
              "cabinet keeps no order; a HashMap gives its keys in whatever order its hooks happen to be in.")

b.raw('<h2>Delete: delete</h2>')
b.p("The arm " + k("Some(Commands::Delete { username }) => delete_user(username)") + ". The most likely failure: the user is "
    "not in the list, so " + k("contains_key") + " (just 'is it there?'; if let ... else would also work, but we remove, not "
    "edit). " + k("remove") + " is the opposite of insert, by key (a Vec removes by index). Save only when something "
    "changed. Why not one global users list shared by everything? Possible: tomorrow's topic.")
b.scene("Taking cards out", "", out="ws_desk_delete",
        after="delete fred2 prints nothing (you might want a message), but fred2 is gone from the file.")

b.raw('<h2>Update: change-password</h2>')
b.p("Changing a password is usually handled apart from changing everything else about a user (changing the username is "
    "left as homework: 'you have everything you need'). The variant " + k("ChangePassword { username, new_password }")
    + " becomes the command change-password: clap derives the name from the variant (a Unix person would demand passwd; "
      "Herbert prefers readable). No 'type it twice' (you know how). " + k("if let") + " = a match with one condition. "
    + k("get_mut") + " instead of get: change the card in place in the cabinet instead of taking it out and hanging it back. "
      "Most Rust collections offer get and get_mut; the usual borrow rule applies (changing several records at once is a "
      "pain: the borrow checker, later). 'Simple code is more likely to work.' hash_password must be pub.")
b.scene("bob gets a new secret word", "'parsword': like password, but all badly.", out="ws_desk_passwd",
        after="Bob's fingerprint now differs from all the 'password' fingerprints.")
b.scene("And the gate agrees", "The guard reads the same register the desk just changed:", out="ws_gate_newword")
b.scene("A clerk with a typo", "Not in the video: clap's usage suggestions (a default feature) at work.", out="ws_desk_typo")
b.p("The wrap-up of the day: from hello world to a useful command-line app that reads a JSON user list into strong types, "
    "lists, adds, deletes, updates, saves back, with instructions it writes itself. Used: arrays, vectors, enums, HashMaps, "
    "serde, hashing, clap. Next session (day 2): system threads, using every CPU core, sharing data between threads, why "
    "Rust often makes you think multi-threaded even in one thread, and how its safety guarantees save you from data "
    "corruption, crashes and security problems.")
b.mentor("login_manager is the user-management page of the HMI, as a command line: list the users, add one "
         "with a level, delete one, reset a password. The --help plate is the operator manual the machine "
         "prints for itself.", PLC)

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">Evening</div><h1>The gate, end to end</h1>'
      '<p class="story">At closing time the foreman tried it himself. The clerk added a new mechanic at the '
      "desk; the mechanic walked to the gate, spoke his name and his word into the tube, and the lamp lit. "
      "Nobody opened a text editor. 'Good,' said the foreman. 'Tomorrow, many visitors at once.'</p></div>")
b.raw(svg(700, 200,
          box(10, 20, 150, 60, ["clerk", "add fred pw"], size=13, bold_first=True),
          arrow(162, 50, 238, 50, "desk", lx=200, ly=40),
          box(240, 20, 200, 60, ["users.json", "fred: fingerprint, User"], size=13, bold_first=True, sw=3),
          arrow(340, 82, 340, 118, ""),
          box(240, 120, 200, 60, ["gate guard", "hash(pw) == card?"], size=13, bold_first=True),
          arrow(162, 150, 238, 150, "fred, pw", lx=200, ly=140),
          box(10, 120, 150, 60, ["fred at", "the gate"], size=13, bold_first=True),
          arrow(442, 150, 520, 150, "Granted(User)", lx=481, ly=140),
          gate(560, 120, open_=True), car(600, 140, 0.6)))
b.table(["Your own machine (rcnc, stage S2)", "Built from this book's gate"], [
    ["operator login with roles Operator / Service / Admin", "LoginRole with three variants; match on the role (ch 9)"],
    ["users.json with hashed passwords", "serde + sha2, get_users / save_users (ch 13, 14)"],
    ["machine.json: limits, layer height", "the same serde round trip, a different struct (ch 13)"],
    [k("rcnc home") + ", " + k("rcnc jog x 10") + ", " + k("rcnc run --layers 5"), "clap subcommands with fields and a --long flag (ch 15)"],
    ["a machine library + a console program", "the authentication store + login / login_manager (ch 7)"],
])
b.wisdom("A register, a guard and a desk: three small programs that share one store. Most real software is that shape.")

# ============================================================================== ROAD CHANGED
b.raw('<div class="chap"><div class="num">Notes from the road</div><h1>Where today\'s road differs from the video</h1></div>')
b.table(["In the video", "On this PC (Rust 1.96), checked by a real run", "Chapter"], [
    ["rustup 1.25 screenshot", "rustup 1.29, rustc / cargo 1.96, clippy 0.1.96", "2"],
    ["cargo new writes edition 2021", "cargo new writes edition 2024 (this book's gate uses 2021; nothing changes)", "4"],
    ["cargo new in a workspace warns, you add the member by hand", "cargo adds the member to [workspace] members itself", "5"],
    [k('sha2 = "0"') + " resolves to 0.10 and " + k('format!("{:X}", ..)') + " builds", "cargo add sha2 gives 0.11; that line fails with E0277; pin " + k('"0.10"'), "14"],
    ["add fred2 password --admin: 'unexpected argument'", "today's clap: 'a value is required for --admin'", "15"],
])

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the day</h1></div>')
GARAGE = [
    ["rustup", "installs, updates and pins Rust versions; adds targets and components", "2"],
    ["clippy", "the linter: compiles fine, but here is the idiomatic way", "3"],
    ["rust-analyzer", "the editor's engine: types, errors, completion as you type", "3"],
    ["workspace", "several packages sharing one target folder", "4"],
    ["edition", "the syntax generation of a package (2021, 2024)", "4"],
    ["macro (!)", "extended syntax that writes code, e.g. println!, vec!, format!", "4"],
    ["let / mut", "a sealed box / a box you may change", "5"],
    ["shadowing", "a new box with an old name", "5"],
    ["scope", "a block { }; what is made inside dies at its end", "5"],
    ["unit type ()", "the value of 'nothing at all'", "5"],
    ["tail expression", "the last line without ; is the result", "5"],
    ["move", "ownership goes with the value; the old name is dead", "5"],
    ["clone", "a full deep copy", "5"],
    ["borrow & / &mut", "lend to read / lend to change; many readers or one writer", "5"],
    ["dereference *", "reach through a borrow to the value", "5"],
    ["buffer", "the String that read_line fills", "6"],
    ["String / &str", "text you own and edit / a view of text somewhere", "6"],
    ["trim", "cut whitespace and the Enter off both ends", "6"],
    ["unwrap / expect", "take the Ok value or stop the program (with a message)", "6"],
    ["crate / module", "a library or program / a named part inside it", "7"],
    ["pub", "visible from outside the module", "7"],
    ["#[cfg(test)] / #[test]", "compile only for cargo test / this function is a test", "7"],
    ["usize", "an unsigned number the size of a pointer on this platform", "7"],
    ["path dependency", "a crate used from a folder: path = \"../authentication\"", "7"],
    ["loop / break", "repeat forever / leave the loop", "8"],
    ["enum (sum type)", "a value that is exactly one of several variants", "9"],
    ["tuple variant", "a variant carrying values: Granted(LoginRole)", "9"],
    ["derive", "let the compiler write PartialEq, Debug, Clone, Serialize...", "9"],
    ["match", "pattern matching, every case covered", "9"],
    ["Option: Some / None", "a value, or none at all; no null", "9"],
    ["if let", "a match with one arm", "9"],
    ["struct / impl", "a record / the functions attached to it", "10"],
    ["constructor new / Self", "a convention: an associated function that builds the type", "10"],
    ["array [T; N]", "fixed length, known when compiled", "10"],
    ["iterator / closure / predicate", "walk items / an inline function |x| ... / a yes-no test", "10"],
    ["Vec / vec!", "a growable array on the heap / its starting-list macro", "11"],
    ["capacity / length", "room reserved / items stored", "11"],
    ["iter / into_iter", "lend each item / hand each item over (the Vec is used up)", "11"],
    ["filter / map / collect / retain", "keep some / change each / build a collection / remove in place", "11"],
    ["HashMap / key / value", "a cabinet indexed by key", "12"],
    ["get / get_mut / insert / remove / entry", "the cabinet's moves", "12, 15"],
    ["serialise / deserialise", "structure to storable format and back", "13"],
    ["feature (-F)", "a flag choosing which parts of a crate are compiled in", "13"],
    ["hash / SHA-256 / hex {:X}", "a one-way fingerprint / the algorithm / how it is printed", "14"],
    ["salt / rainbow table", "an extra before hashing / a precomputed hash-to-password list", "14"],
    ["CRUD", "create, read, update, delete", "15"],
    ["clap Parser / Subcommand", "derive macros that turn command-line words into your struct and enum", "15"],
    ["/// doc comment", "documentation; clap uses it as the help text", "15"],
    ["struct-like variant", "a variant with named fields: Add { username, password, admin }", "15"],
    ["unwrap_or", "unwrap with a default", "15"],
    ["for_each", "a for loop written as an iterator call", "15"],
]
for i in range(0, len(GARAGE), 27):
    b.table(["Word", "In one line", "Ch"], GARAGE[i:i + 27])

b.render(HERE / "foundations1_story.html", (HERE.parents[2] / "books" / "3_foundations_1_gate_register.pdf"),
         pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", (HERE.parents[2] / "books" / "3_foundations_1_gate_register.pdf"))
