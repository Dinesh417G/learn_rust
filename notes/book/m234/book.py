"""The Road to Rustpur, Book 0: Modules 2, 3 and 4 of the Ardan Ultimate Rust Crash Course.

Sources: the eleven captured concept videos (1.2.1 Cargo, 1.2.2 Variables, 1.2.3 Scope, 1.2.4 Memory
Safety, 1.2.6 Functions, 1.2.8 Module System, 1.3.1 Scalar Types, 1.3.2 Compound Types, 1.3.4 Control
Flow, 1.3.6 Strings, 1.3.7 String Literals) plus 1.4.1 Ownership and 1.4.2 References & Borrowing.
The exercise videos are left out (student's request, 2026-12-07). Every point of each video is kept.
Every code box is a real program in ./code, every output box is its real run. Build:
    python tools/book_run.py notes/book/m234/code
    python notes/book/m234/book.py
"""
import html
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import (Book, arrow, box, bus, car, cross, diamond, gate, key, lines, svg, text,  # noqa: E402
                     tick, truck)

b = Book("The Road to Rustpur - Modules 2, 3, 4", HERE / "code")


def k(s):  # inline code, escaped
    return f"<code>{html.escape(s)}</code>"


PLC = "On the PLC panel"
BS = chr(92)  # one backslash

# ============================================================================== COVER
b.cover("The Road to Rustpur",
        "Book 0: The First Miles. Modules 2, 3 and 4: tools, boxes, roads and the registration book",
        svg(700, 250,
            '<line x1="0" y1="200" x2="700" y2="200" stroke="#000" stroke-width="3"/>',
            '<line x1="0" y1="232" x2="700" y2="232" stroke="#000" stroke-width="3"/>',
            "".join(f'<line x1="{x}" y1="216" x2="{x+30}" y2="216" stroke="#000" stroke-width="3"/>' for x in range(10, 700, 60)),
            box(20, 60, 150, 130, ["THE VILLAGE", "WORKSHOP", "", "cargo"], size=15, bold_first=True),
            '<path d="M20,60 L95,20 L170,60" fill="#fff" stroke="#000" stroke-width="2.5"/>',
            car(250, 125, 0.9), key(440, 150, 1.2, "the key"),
            box(560, 60, 125, 130, ["RUSTPUR", "", "(Book 1:", "Module 5)"], size=14, bold_first=True)),
        "Every program in this book was really run. Every dashed box is what the machine really printed.")

# ============================================================================== HOW TO READ
b.raw('<div class="chap"><div class="num">Before the road</div><h1>How to read this book</h1></div>')
b.table(["You see", "It means"], [
    ["A solid grey box", "Code that was written (a real file in notes/book/m234/code)."],
    ["TYPED IN THE TERMINAL", "A command typed in the black window (cmd / PowerShell)."],
    ["A dashed box", "What the machine printed when that code ran. Never typed by hand."],
    ["The Gatekeeper", "The Rust compiler. It reads every plan before anything is built, and refuses mistakes. "
                       "It always says why, with a number like E0382."],
    ["The Old Mechanic", "Your teacher on the road. He says what the Ardan video says, in workshop words."],
    ["On the PLC panel", "The same idea in the words of your own trade: tags, POUs, CODESYS."],
])
b.p("This book comes <b>before</b> the Module 5 book. It follows the eleven concept videos of Modules 2 and 3 "
    "and the two videos of Module 4, in order. Exercise videos are left out. Nothing else in the videos is left out.")
b.raw(svg(700, 300,
          box(10, 10, 220, 280, [], dash=False),
          text(120, 35, "PART ONE  (Module 2)", 14, weight="bold"),
          lines(120, 62, ["1 The Toolbox: Cargo", "2 Boxes: Variables", "3 Rooms: Scope", "4 Pre-drive check",
                          "5 Switches: Functions", "6 Garage layout:", "   Modules"], 13, gap=30),
          box(240, 10, 220, 280, []),
          text(350, 35, "PART TWO  (Module 3)", 14, weight="bold"),
          lines(350, 62, ["7 Parts catalogue:", "   scalar types", "8 Boxes of parts:", "   compound types",
                          "9 Road signs: control flow", "10 Number plate: Strings", "11 Paint: string literals"], 13, gap=30),
          box(470, 10, 220, 280, []),
          text(580, 35, "PART THREE  (Module 4)", 14, weight="bold"),
          lines(580, 62, ["12 The registration book:", "    Ownership", "", "13 Lending the car:", "    References", "    and Borrowing"],
                13, gap=30),
          arrow(230, 150, 240, 150), arrow(460, 150, 470, 150)))

b.raw('<p class="story"><b>Prologue.</b> Arun was a driver who dreamed of a machine that drives itself. The Old Mechanic told him: '
      '"Before Rustpur there is a long road. First you learn the workshop: the tools, the boxes, the signs, '
      'and the one law that keeps every car safe, the registration book. Walk the first miles with me." '
      'Arun picked up his toolbox and followed.</p>')

# ============================================================================== PART ONE

# ---------------------------------------------------------------- 1 CARGO
b.chapter("Part One, The Workshop (Module 2) · Chapter 1", "The Toolbox", "video 1.2.1 Cargo",
          "On the first morning the Old Mechanic opened one big red toolbox. 'This box is called Cargo. "
          "It fetches parts, builds the car, tests it and writes its manual. You will open it every day.'")

b.scene("One box, many jobs",
        "Cargo was already installed by rustup. It is the general-purpose tool of Rust, and plugins can extend it.",
        svg(700, 175,
            box(250, 15, 200, 145, ["CARGO", "the toolbox"], size=18, bold_first=True, sw=3),
            box(10, 15, 210, 40, ["package manager"], size=13), text(115, 70, "search, install, manage parts", 11, italic=True),
            box(10, 100, 210, 40, ["build system"], size=13), text(115, 155, "no more make files", 11, italic=True),
            box(480, 15, 210, 40, ["test runner"], size=13), text(585, 70, "runs the checks", 11, italic=True),
            box(480, 100, 210, 40, ["documentation"], size=13), text(585, 155, "writes the manual", 11, italic=True),
            arrow(250, 50, 222, 35), arrow(250, 120, 222, 120), arrow(450, 50, 478, 35), arrow(450, 120, 478, 120)))
b.mentor("Like npm, pip, bundler and make together. A package manager for a systems language: finally. "
         "Systems programmers can have nice things too.")
b.mentor("Cargo is the CODESYS project plus its Library Manager plus the Build button, in one tool.", PLC)

b.scene("cargo new: a new car frame",
        "One command makes a package (a project) with a folder, a git repository and a .gitignore file "
        "(if git is installed), a config file and a src folder with main.rs.",
        cmd="cargo new hello", out="cargo_new",
        after="What it made:")
b.scene("", "", out="cargo_tree", out_label="FILES IN hello/ (real listing)",
        after="Config files use the TOML format. Rust source files end in .rs.")

b.scene("Cargo.toml: the nameplate",
        "Cargo.toml is the authoritative source of information about the package. <b>name</b> is the real name of the "
        "package: the folder name and the git repository name do not matter.",
        out="cargo_toml", out_label="Cargo.toml (as cargo wrote it, real file)")
b.raw(svg(700, 165,
          text(350, 25, "version = MAJOR . MINOR . PATCH   (semantic versioning, semver.org)", 15, weight="bold"),
          box(60, 45, 160, 60, ["0", "MAJOR"], size=18, bold_first=True),
          box(270, 45, 160, 60, ["1", "MINOR"], size=18, bold_first=True),
          box(480, 45, 160, 60, ["0", "PATCH"], size=18, bold_first=True),
          lines(140, 125, ["breaking change:", "the old plug no longer fits"], 12),
          lines(350, 125, ["new feature added:", "old plugs still fit"], 12),
          lines(560, 125, ["bug fixed:", "nothing else changes"], 12)))
b.p("Below 1.0 there are extra rules (semver.org). An old <b>authors</b> line used to sit between version and edition; "
    "since Rust 1.53 it is ignored and Cargo no longer writes it.")
b.p(f"<b>edition</b>: a new Rust edition comes every three years and may bring small breaking changes. The video "
    f"says 2021; the cargo on this PC wrote {k('2024')}, the newer one. Editions mix freely: a 2021 package and a 2024 "
    f"package work together. The setting only changes your own package. <b>[dependencies]</b>: the parts you add "
    f"from outside appear here.")
b.mentor("Cargo.toml is the Project Information page and the device nameplate. MAJOR.MINOR.PATCH reads like a "
         "firmware version: a MAJOR jump means the old configuration may not load.", PLC)

b.scene("main.rs: hello world is already there", "", out="cargo_main", out_label="src/main.rs (as cargo wrote it)")
b.scene("cargo run: build, then drive",
        "One command builds and runs. It works from any folder inside the package.",
        cmd="cargo run", out="cargo_run1",
        after="(build times are shown as 0.XXs)")
b.scene("Run it again",
        "Nothing changed in the code, so Cargo does not build again. It just drives.",
        cmd="cargo run", out="cargo_run2")
b.scene("The target folder",
        "Everything Cargo builds goes into <b>target/</b>. Version control should ignore it, and the .gitignore that "
        "Cargo made already says so. The program itself can also be started directly from target/debug.",
        out="cargo_gitignore", out_label=".gitignore (as cargo wrote it)")

b.raw(svg(700, 170,
          box(20, 15, 310, 140, ["DEBUG  (default)", "target/debug/", "no optimisation, debug symbols", "builds for checking"],
              size=14, bold_first=True),
          box(370, 15, 310, 140, ["RELEASE  (--release or -r)", "target/release/", "optimised, no debug symbols",
                                  "runs much faster, smaller file"], size=14, bold_first=True, sw=3),
          arrow(330, 85, 368, 85)))
b.scene("cargo run --release: the production build",
        "Release used to always build slower. Today it depends on the platform and the settings: if build time "
        "matters, measure it, do not assume. A debugger (LLDB) works with debug builds, but most Rust programmers "
        "rarely need one, so the course does not teach it.",
        cmd="cargo run --release", out="cargo_release")
b.mentor("Debug = online with the PC attached, breakpoints possible. Release = the boot application that runs the "
         "machine on its own.", PLC)
b.scene("cargo clean and cargo build",
        "cargo clean empties target/ (forces a fresh build, frees disk space). cargo build builds without running: "
        "for a library, or when you only want to check that it builds.",
        cmd="cargo clean", out="cargo_clean")
b.scene("", "", cmd="cargo build", out="cargo_build")
b.scene("cargo add: fetch a part from outside",
        "cargo add finds the newest version of a package (here rand, the random number generator), writes it into "
        "Cargo.toml and lists its features: + switched on by default, - switched off.",
        cmd="cargo add rand", out="cargo_add")
b.scene("", "", out="cargo_deps", out_label="Cargo.toml now ends with (real file)",
        after="You can type this line by hand too. To remove a dependency, delete its line.")
b.wisdom("You can know a whole language and still be stuck if you cannot build and run it. Learn the toolbox first.")

# ---------------------------------------------------------------- 2 VARIABLES
b.chapter("Part One, The Workshop (Module 2) · Chapter 2", "Boxes on the Dashboard", "video 1.2.2 Variables",
          "The Old Mechanic drew boxes on the dashboard. 'Every number the car needs lives in a labelled box. "
          "Most boxes are sealed once filled. A few may change. And a few are cast into the metal itself.'")

b.p("Rust uses braces { } for blocks and ends statements with a semicolon. Its syntax is deliberately unoriginal: "
    "it copies C and Python where it can, so it feels familiar.")
b.scene("let: fill a box",
        f"{k('let')} declares a variable. Rust is strongly typed, but when the Gatekeeper can work the type out, you may "
        f"leave it off (no 'auto' needed). Written out: a colon after the name, then the type. {k('i32')} = a signed "
        f"32-bit whole number. A let can also <b>destructure</b>: a pattern on the left (here a tuple) unpacks the value "
        f"on the right and fills several boxes at once.",
        code="v_let", out="v_let")

b.raw(svg(700, 150,
          text(350, 22, "Why are boxes sealed (immutable) by default?", 15, weight="bold"),
          box(20, 40, 200, 95, ["SAFETY", "a value that never changes", "cannot cause many bugs"], size=13, bold_first=True),
          box(250, 40, 200, 95, ["CONCURRENCY", "many threads may read it", "with no locks"], size=13, bold_first=True),
          box(480, 40, 200, 95, ["SPEED", "the compiler optimises", "what it knows is fixed"], size=13, bold_first=True)))
b.scene("Change a sealed box: the Gatekeeper's first letter",
        "Most languages let every box change. Rust does not, unless you ask.",
        code="v_immut", out="v_immut",
        after="Read it in four parts: the summary (cannot assign twice), the place (file, line 3, column 5), the "
              "explanation drawn on your own code (line 2 sealed it, line 3 tries again), and the suggestion "
              "(make it mutable, in the help line). For the full story the video asks you to run this:")
b.scene("", "", cmd="rustc --explain E0384", out="explain_e0384",
        out_label="THE MACHINE SAYS (real run, first 14 lines)",
        after="rustc is the real compiler; Cargo calls it for you.")
b.scene("mut: a box that may change", f"{k('let mut bunnies = 32;')}", code="v_mut", out="v_mut")

b.raw(svg(700, 120,
          box(10, 20, 155, 80, ["let x", "sealed after filling"], size=13, bold_first=True),
          box(185, 20, 155, 80, ["let mut x", "may change"], size=13, bold_first=True),
          box(360, 20, 330, 80, ["const X: u32 = 120;", "cast into the metal: even more sealed", "known when the car is built"],
              size=13, bold_first=True, sw=3)))
b.scene("const: four differences",
        f"1 {k('const')} instead of {k('let')}. 2 Name in SCREAMING_SNAKE_CASE. 3 The type must be written. 4 The value "
        f"must be known at compile time (a literal, or one of the growing list of const standard functions). "
        f"Why bother? A const can sit outside every function and be used anywhere, and it is pasted in (inlined) "
        f"where it is used, so it is very fast.",
        code="v_const", out="v_const")
b.scene("Forget the type of a const", "", code="v_const_notype", out="v_const_notype")
b.mentor("let = a tag written once at start-up and then read-only, like a read-only HMI tag. let mut = a read/write "
         "tag. const = VAR_GLOBAL CONSTANT: compiled into the program.", PLC)

# ---------------------------------------------------------------- 3 SCOPE
b.chapter("Part One, The Workshop (Module 2) · Chapter 3", "The Rooms of the Car", "video 1.2.3 Scope",
          "'A box lives in a room,' said the Old Mechanic. 'It is born where you make it and dies at the end of its "
          "room. From a small room inside you can still see the boxes of the big room around it.'")
b.raw(svg(700, 170,
          box(10, 10, 680, 150, [], sw=3), text(80, 32, "main { }", 14, mono=True, weight="bold"),
          box(30, 45, 130, 45, ["x = 5"], size=15, mono=True),
          box(220, 40, 300, 105, [], dash=True), text(300, 60, "inner block { }", 13, mono=True),
          box(240, 75, 120, 45, ["y = 99"], size=15, mono=True), arrow(160, 67, 238, 90), text(95, 112, "x visible inside", 12, italic=True),
          text(450, 100, "y dies here", 13, italic=True), arrow(450, 108, 515, 140),
          box(560, 75, 110, 45, ["print y?"], size=14), cross(615, 135)))
b.scene("A block is a room",
        "A block = statements inside { }, function bodies too. Scope starts where the variable is made and ends at "
        "the end of the block. There is no garbage collector: a value is dropped (thrown away) immediately at the end "
        "of its scope.",
        code="sc_block", out="sc_block")
b.scene("Use y after its room has closed",
        "The Gatekeeper finds it before the car is built. Two fixes: move the print up into y's room, or move y down "
        "into the print's room.",
        code="sc_gone", out="sc_gone")
b.scene("Shadowing: a new box with the same label",
        "Variables are always local to their scope. A new x in the inner block hides the outer x; they are two "
        "different boxes that overlap. When the inner block ends, the outer x is visible again. You can also shadow "
        "in the same scope: to change mutability (mut speed becomes sealed speed), or even the type (the text \"3\" "
        "becomes the number 3). People use this in data pipelines that throw away the in-between form; in the video "
        "the text \"more cowbell\" becomes a picture of the meme.",
        code="sc_shadow", out="sc_shadow")
b.mentor("Scope = a local VAR of a function block: it exists only while that POU runs. Shadowing = a local tag with "
         "the same name as a global one hides the global inside that POU.", PLC)

# ---------------------------------------------------------------- 4 MEMORY SAFETY
b.chapter("Part One, The Workshop (Module 2) · Chapter 4", "The Pre-drive Check", "video 1.2.4 Memory Safety",
          "'The car will not start until every gauge reads a real value,' said the Old Mechanic. "
          "'An empty gauge is not zero. It is a lie waiting to happen.'")
b.scene("Use a box before filling it",
        "Rust guarantees memory safety at compile time. Part of that: a variable must be initialised before it is used.",
        code="ms_uninit", out="ms_uninit")
b.scene("Fill it only if...",
        "The Gatekeeper does not work out conditions while checking, not even a plain true. Conditions are decided "
        "when the car runs, so it cannot promise the box is filled.",
        code="ms_maybe", out="ms_maybe")
b.scene("Filled on every road: allowed",
        "Whenever the Gatekeeper can prove something is safe, it lets you do it.",
        code="ms_sure", out="ms_sure")
b.raw(svg(700, 120,
          box(20, 15, 300, 90, ["C language", "declared, not filled, printed", "= undefined behaviour", "(the author got 1)"],
              size=13, bold_first=True), cross(345, 60),
          box(380, 15, 300, 90, ["Rust", "declared, not filled, printed", "= refused before the build", "E0381"],
              size=13, bold_first=True, sw=3), tick(660, 30)))
b.mentor("In C the compiler may do anything at all with that code: whatever bits were lying in memory come out. "
         "Leave C to its craziness.")
b.mentor("Like a compile check that refuses an output that is read before any rung writes it, instead of letting "
         "the PLC start with a random value.", PLC)

# ---------------------------------------------------------------- 5 FUNCTIONS
b.chapter("Part One, The Workshop (Module 2) · Chapter 5", "Switches on the Dashboard", "video 1.2.6 Functions",
          "'Every switch does one job,' said the Old Mechanic, pressing the window switch. "
          "'You give it something, it may give something back. That is a function.'")
b.raw(svg(700, 165,
          text(350, 25, "fn fuel_needed(km: u32, km_per_litre: u32) -> u32 { ... }", 15, mono=True, weight="bold"),
          box(10, 45, 120, 50, ["fn"], size=15, bold_first=True), text(70, 115, "keyword, said 'fun'", 12),
          box(145, 45, 160, 50, ["fuel_needed"], size=15), text(225, 115, "snake_case name", 12),
          box(320, 45, 200, 50, ["km: u32, ..."], size=15), text(420, 115, "name: type, comma between", 12),
          box(535, 45, 70, 50, ["-> u32"], size=14), text(570, 115, "returns", 12),
          box(615, 45, 75, 50, ["{ }"], size=15), text(652, 115, "body", 12),
          text(350, 150, "main may stay at the top: a function can be written below the code that calls it", 12, italic=True)))
b.scene("return, or the tail expression",
        f"{k('return')} works as everywhere. Shorter: leave the semicolon off the last expression of a block and it "
        f"becomes the value of the block (any block, not only a function). That is a <b>tail expression</b>, the "
        f"preferred way in idiomatic Rust. Both functions below give the same answer.",
        code="f_fn", out="f_fn")
b.scene("Call it: every argument, in order",
        "There are no named arguments at the call site, no variable number of arguments, and no different types for "
        "the same argument.",
        code="f_args", out="f_args")
b.scene("Macros: name ends with !",
        f"A macro call looks like a function call, but its name always ends with {k('!')}. Macros such as "
        f"{k('println!')} may take any number of arguments of any type. The course uses a few; writing macros is "
        f"not taught.",
        code="f_macro", out="f_macro")
b.mentor("A function = a FUNCTION POU: VAR_INPUT are the parameters, the function's own name holds the result. "
         "The tail expression is the last line that sets that result.", PLC)

# ---------------------------------------------------------------- 6 MODULE SYSTEM
b.chapter("Part One, The Workshop (Module 2) · Chapter 6", "The Garage Layout", "video 1.2.8 Module System",
          "The Old Mechanic showed Arun a garage with a front desk and back rooms. 'The front desk drives cars: that "
          "is main.rs, the program. The back rooms keep the parts: that is lib.rs, the library. Every room is locked "
          "unless you put up a pub sign.'")
b.raw(svg(700, 230,
          box(10, 10, 210, 210, [], sw=3), text(115, 35, "src/main.rs", 15, mono=True, weight="bold"),
          lines(115, 60, ["the BINARY", "(the program you run)", "", "use garage::engine;", "engine::start()"], 13),
          box(250, 10, 440, 210, [], sw=3), text(470, 35, "src/lib.rs  = root of the LIBRARY", 15, mono=True, weight="bold"),
          box(265, 50, 130, 70, ["pub mod engine", "{ inline }"], size=13, bold_first=True),
          box(410, 50, 130, 70, ["pub mod brakes;", "-> brakes.rs"], size=13, bold_first=True),
          box(555, 50, 125, 70, ["pub mod lights;", "-> lights.rs"], size=13, bold_first=True),
          box(555, 140, 125, 70, ["lights/", "indicator.rs"], size=13, bold_first=True), arrow(617, 120, 617, 138),
          box(265, 140, 275, 70, ["path:  garage :: lights :: indicator", "super = parent room", "crate = the root, from anywhere"],
              size=12),
          arrow(220, 100, 263, 85, "uses")))
b.scene("lib.rs: the library root",
        "main.rs is special: it becomes the binary. lib.rs is special: it is the root of the library. The absolute path "
        "to an item = the package name (from Cargo.toml), the scope operator ::, then the item. Everything in a library "
        "is private by default, even to the binary of the same package.",
        code="mod_private", out="mod_private",
        after=f"Put {k('pub')} in front of it and it works.")
b.scene("The whole garage, working",
        f"{k('use')} brings an item from a path into a scope; at the top of a file it serves the whole file. "
        f"Module 1 is written inline: {k('pub mod engine { }')}; pub lets the outside see it. Inside a module you are in "
        f"a new scope: reach out with {k('super')} (the parent module) or {k('crate')} (the root of this library, from "
        f"anywhere inside it). Modules 2 and 3 live in their own files.",
        code="garage/src/lib", out="garage_tree", out_label="FILES (real listing)")
b.p("For a top-level module, <code>pub mod brakes;</code> (semicolon, no block) makes Rust look for "
    "<b>src/brakes.rs</b>. A submodule of lights goes in a folder named after its parent: <b>src/lights/indicator.rs</b>. "
    "The old way was a file named mod.rs inside the folder (src/lights/mod.rs); it still works if lights.rs is missing, "
    "but the author does not recommend it: too many files called mod.rs.")
b.scene("Using it from main.rs",
        "Outside the library the path starts with the package name. Most items are brought in by their full path. "
        "For functions the custom is different: bring the <b>module</b> in and call through it "
        f"({k('engine::start()')}). Why? In the words of the Rust book's authors, it is just the convention that "
        f"emerged. The standard library is always there: {k('std')}, read aloud as 'standard', so "
        f"{k('std::collections::HashMap')} is 'standard collections hash map'. A package from crates.io (rand) is "
        f"used exactly like your own library, starting with its name.",
        code="garage/src/main", out="garage_run")
b.raw(svg(700, 120,
          box(10, 15, 210, 90, ["std", "always in the box", "search: rust std vector"], size=13, bold_first=True),
          box(245, 15, 210, 90, ["crates.io", "the parts market", "crate = package (here)"], size=13, bold_first=True),
          box(480, 15, 210, 90, ["cargo add rand", "writes Cargo.toml", "then: use rand::..."], size=13, bold_first=True),
          arrow(455, 60, 478, 60)))
b.mentor("To find any standard item, search the web for 'rust std' plus the thing: the first result is nearly "
         "always its page. 'Crate' has a second, technical meaning, taught in Ultimate Rust 2; here crate = package.")
b.mentor("Modules = the folders of the CODESYS device tree, with namespaces. pub = what a library exposes; "
         "everything else is internal. crates.io = the library repository; cargo add = adding a library in the "
         "Library Manager.", PLC)

# ============================================================================== PART TWO

# ---------------------------------------------------------------- 7 SCALAR TYPES
b.chapter("Part Two, The Parts (Module 3) · Chapter 7", "The Parts Catalogue", "video 1.3.1 Scalar Types",
          "In the parts store every bin holds one kind of part, and every bin has a size written on it. "
          "'Five kinds of single parts,' said the Old Mechanic: 'nothing, whole numbers, decimals, yes/no, and one letter.'")
b.raw(svg(700, 110,
          *[box(10 + i * 138, 15, 125, 80, [a, c], size=13, bold_first=True) for i, (a, c) in enumerate([
              ("unit  ()", "nothing"), ("integers", "u8 ... i128"), ("floats", "f32 f64"),
              ("bool", "true / false"), ("char", "one Unicode")])]))
b.scene("The unit type: an empty bin",
        f"{k('()')} is both the type and its only value. Zero bits. A function that returns nothing really returns "
        f"(). The Gatekeeper tracks it; at run time nothing happens. Put it where a type or value is required but you "
        f"have nothing to put.",
        code="st_unit", out="st_unit")
b.raw(svg(700, 150,
          text(350, 20, "Whole numbers: u = unsigned (0 and up), i = signed (+ and -), then the number of bits", 14, weight="bold"),
          *[box(20 + i * 112, 35, 100, 40, [t], size=14, mono=True) for i, t in enumerate(["u8", "u16", "u32", "u64", "u128", "usize"])],
          *[box(20 + i * 112, 90, 100, 40, [t], size=14, mono=True) for i, t in enumerate(["i8", "i16", "i32", "i64", "i128", "isize"])],
          text(350, 147, "usize / isize = as wide as an address on this machine", 12, italic=True)))
b.scene("Integer sizes and literals",
        "The bit count is the same on every platform, except usize and isize: they are as wide as the platform's "
        "pointer (address). usize can hold every memory address and is the type for indexing arrays and vectors. "
        "The largest isize is the upper limit of an object's size; you will rarely use isize. With no type written, "
        "a whole number is i32: usually the fastest, even on 64-bit machines. Not every type works everywhere: a "
        "16-bit microcontroller may support only the small ones. Literals: decimal, hex 0x, octal 0o, binary 0b, and "
        "b'A' for one ASCII byte (u8, also just called a byte). Underscores inside or at the end are ignored.",
        code="st_ints", out="st_ints")
b.scene("Floats: f32 and f64",
        "f64 is the default (more precision) but can be slow on machines smaller than 64 bits. They follow IEEE 754. "
        "A suffix sets the type of a literal (3.0_f32, 5_u8): handy for a generic function that takes many number "
        "types. The author likes the underscore before the suffix.",
        code="st_floats", out="st_floats")
b.scene("A float needs a digit before the dot", "", code="st_float_dot", out="st_float_dot")
b.scene("bool: true or false",
        "All lowercase. A bool is not a number: arithmetic works only after a cast.",
        code="st_bool", out="st_bool")
b.scene("Do maths on a bool", "", code="st_bool_math", out="st_bool_math")
b.scene("char: one Unicode scalar value",
        "Spelled char, written in single quotes. It may be a letter of any alphabet, an ideograph, a diacritic, an "
        "emoji, or an invisible control character. Always 4 bytes, so an array of chars is a UTF-32 (UCS-4) string. "
        "Useful when you work with single characters (a terminal arcade game). But strings are UTF-8 and do not use "
        "chars inside; source files are UTF-8 too. Most text you meet is a UTF-8 string.",
        code="st_char", out="st_char")
b.mentor("u8 = USINT/BYTE, i16 = INT, i32 = DINT, i64 = LINT, u16 = UINT/WORD, u32 = UDINT/DWORD, f32 = REAL, "
         "f64 = LREAL, bool = BOOL, () = a function with no return value (VOID). usize = the pointer size of the CPU.", PLC)

# ---------------------------------------------------------------- 8 COMPOUND TYPES
b.chapter("Part Two, The Parts (Module 3) · Chapter 8", "Boxes of Parts", "video 1.3.2 Compound Types",
          "'Single parts are not enough,' said the Old Mechanic. 'A service kit holds different parts together. "
          "A tyre rack holds parts that are all the same.'")
b.raw(svg(700, 140,
          box(10, 10, 330, 120, [], sw=3), text(175, 32, "TUPLE = the service kit", 15, weight="bold"),
          *[box(25 + i * 105, 50, 95, 55, [t, f".{i}"], size=13) for i, t in enumerate(["u8: 1", "f64: 3.3", "i32: 999"])],
          text(175, 122, "different types, no names, dot + position", 12, italic=True),
          box(360, 10, 330, 120, [], sw=3), text(525, 32, "ARRAY = the tyre rack", 15, weight="bold"),
          *[box(375 + i * 105, 50, 95, 55, [t, f"[{i}]"], size=13) for i, t in enumerate(["40", "60", "80"])],
          text(525, 122, "one type, fixed count: [u8; 3]", 12, italic=True)))
b.scene("Tuples",
        "Round brackets, values separated by commas; the type is written the same way with types. Two ways in: dot "
        "syntax with the position from 0 (dots, not square brackets, because the members may be of different types), "
        "or a pattern that unpacks all of them at once.",
        code="ct_tuple", out="ct_tuple")
b.scene("A baker's dozen: 13 members",
        "Arity = how many members. Full support goes up to 12. A tuple of 13 still exists, but with limited "
        "functionality: here it cannot even be printed.",
        code="ct_tuple13", out="ct_tuple13")
b.scene("Arrays",
        "Square brackets with commas, or [value; how many]. The type always uses the semicolon form: [type; count]. "
        "Index with square brackets.",
        code="ct_array", out="ct_array")
b.scene("Make the rack longer",
        "Arrays are fixed size: the size is fixed when the car is built. That is why many people use vectors, which "
        "can grow at run time (taught in the Collections video, Module 5).",
        code="ct_array_grow", out="ct_array_grow")
b.mentor("Tuple = a small STRUCT without field names. Array = ARRAY[0..2] OF USINT: its size is fixed when you "
         "compile, exactly like in a PLC.", PLC)

# ---------------------------------------------------------------- 9 CONTROL FLOW
b.chapter("Part Two, The Parts (Module 3) · Chapter 9", "The Road Signs", "video 1.3.4 Control Flow",
          "At the junction stood signs: IF the road is wet, slow down. KEEP GOING round the track until the race is "
          "over. FOR every car in the line, wash it. 'The signs decide where the car goes,' said the Old Mechanic.")
b.raw(svg(700, 170,
          diamond(130, 85, 220, 120, ["speed > 80 ?"], size=15),
          arrow(240, 85, 330, 85, "true"), box(335, 60, 150, 50, ["\"slow down\""], size=14, mono=True),
          arrow(130, 145, 130, 160), text(160, 165, "false", 12), box(500, 110, 190, 50, ["\"carry on\""], size=14, mono=True),
          '<path d="M130,160 L495,160" fill="none" stroke="#000" stroke-width="2" marker-end="url(#ar)"/>',
          text(590, 50, "the whole if gives", 13, italic=True), text(590, 68, "ONE value", 13, italic=True)))
b.scene("if, else if, else",
        "No round brackets: everything between if and { is the condition. It must be a real bool: Rust does not "
        "convert types for you, so there is no 'truthy' or 'falsy'. Chains use else if. <b>if is an expression</b>: it "
        "gives a value. Four notes: no semicolons after the values in the branches (tail expressions); return cannot "
        "be used for this (it only works for function blocks); every branch gives the same type; and a semicolon "
        "after the closing brace when the value is used. Braces are never optional. Since if gives a value, Rust has "
        "no C ternary (a ? b : c); nested ifs stay readable.",
        code="cf_if", out="cf_if")
b.scene("A number is not a yes/no", "", code="cf_truthy", out="cf_truthy")
b.scene("Two branches, two types", "", code="cf_types", out="cf_types")
b.mentor("In C, a second line added under an if without braces runs every time, whatever the indentation says. "
         "Rust's compulsory braces make that bug impossible.")
b.raw(svg(700, 170,
          box(10, 10, 160, 150, ["loop", "", "round and round", "until break"], size=13, bold_first=True),
          box(185, 10, 160, 150, ["'bob: loop", "", "a label: break 'bob", "leaves the outer", "loop at once"], size=13, bold_first=True),
          box(360, 10, 160, 150, ["while cond", "", "checks at the top,", "stops when the", "condition is false"], size=13, bold_first=True),
          box(535, 10, 155, 150, ["do-while", "", "loop { ...", "if done { break } }", "check at the bottom"], size=13, bold_first=True)))
b.scene("loop, labels, continue, while, do-while",
        "An unconditional loop lets the compiler optimise more; it still ends with break. To leave a nested loop, "
        "label the outer one: an apostrophe and a name ('bob), then break 'bob. continue skips to the next round of "
        "the innermost loop, or of a labelled one. while ends when its condition is exactly false (no conversion); "
        "it is a loop with a negated break at the top. Rust has no do-while: put the check at the bottom of a loop.",
        code="cf_loop", out="cf_loop")
b.scene("for: walk along anything you can step through",
        "for walks over any iterable value. Compound and collection types have several methods that give an "
        "iterator; the iterator decides which items come and in what order (more in Ultimate Rust 2). The for "
        "can take a pattern to unpack each item, like let, and those boxes live only inside the loop. Ranges: "
        f"{k('0..50')} counts 0 to 49 (end left out), {k('0..=50')} counts 0 to 50 (end included).",
        code="cf_for", out="cf_for")
b.mentor("if = IF / ELSIF / ELSE. while = WHILE. do-while = REPEAT ... UNTIL. break = EXIT, continue = CONTINUE. "
         "FOR i := 0 TO 4 includes the 4, like 0..=4.", PLC)

# ---------------------------------------------------------------- 10 STRINGS
b.chapter("Part Two, The Parts (Module 3) · Chapter 10", "Writing on the Number Plate", "video 1.3.6 Strings",
          "'Here be dragons,' said the Old Mechanic, pointing at a number plate. 'Writing looks simple. "
          "It is not. The world has more than 6,900 living languages, and emoji on top.'")
b.raw(svg(700, 190,
          text(350, 20, "At least eight string types in std. Two matter:", 14, weight="bold"),
          box(10, 35, 320, 145, [], sw=3), text(170, 58, "&str  borrowed string slice", 15, weight="bold"),
          box(25, 72, 90, 40, ["pointer"], size=13), box(120, 72, 90, 40, ["length"], size=13),
          lines(170, 135, ["read-only: cannot be changed", "\"TN02\" in quotes is one"], 13),
          box(370, 35, 320, 145, [], sw=3), text(530, 58, "String  (capital S)", 15, weight="bold"),
          box(385, 72, 90, 40, ["pointer"], size=13), box(480, 72, 90, 40, ["length"], size=13),
          box(575, 72, 100, 40, ["capacity"], size=13),
          lines(530, 135, ["owned: can grow and change", "capacity may be more than used"], 13),
          arrow(330, 92, 368, 92)))
b.scene("&str and String",
        f"A string literal is always a borrowed string slice ({k('&str')}). People often call it 'a string', which "
        f"is confusing next to String. Make a String with {k('.to_string()')} or {k('String::from(..)')}. Both are "
        f"always valid UTF-8 (by definition, by the Gatekeeper, and by run-time checks).",
        code="s_two", out="s_two")
b.scene("Change a &str", "", code="s_slice_fixed", out="s_slice_fixed")
b.scene("Ask for letter number 0",
        "Strings cannot be indexed by character position. Why not? Because English is not the only language.",
        code="s_index", out="s_index")
b.raw(svg(700, 230,
          text(350, 20, "Chennai in Tamil: the video uses the Thai word 'sawasdee'; the story is the same", 13, italic=True),
          box(10, 35, 680, 45, [], dash=True), text(25, 63, "BYTES  18", 14, anchor="start", weight="bold"),
          *[box(150 + i * 29, 43, 26, 29, [], size=10) for i in range(18)],
          box(10, 90, 680, 50, [], dash=True), text(25, 120, "CHARS  6", 14, anchor="start", weight="bold"),
          *[box(150 + i * 87, 97, 84, 36, [], size=12) for i in range(6)],
          box(10, 150, 680, 55, [], dash=True), text(25, 182, "GRAPHEMES 3", 14, anchor="start", weight="bold"),
          *[box(150 + i * 174, 157, 170, 42, [], size=12) for i in range(3)],
          text(350, 222, "1 to 4 bytes per Unicode scalar (here 3 each)", 11, italic=True)))
b.p("A <b>grapheme</b> is what a reader calls one letter. Graphemes are made of a varying number of Unicode scalars "
    "(the char type), because diacritics (vowel signs, dots) combine with the letter before them. Scalars are made of "
    "a varying number of bytes. Rust promises that indexing a standard collection is always constant time (instant). "
    "Bytes can be indexed fast but are not what people want; graphemes are what people want but can only be found by "
    "walking through the bytes slowly. So: no [ ] on strings.")
b.scene("Three ways in, and nth",
        f"1 {k('.bytes()')} (or .as_bytes()): the UTF-8 bytes, fixed size, indexable; fine for plain English, the "
        f"ASCII part. 2 {k('.chars()')}: an iterator over the Unicode scalars as 4-byte chars. 3 a package like "
        f"unicode-segmentation, for graphemes. If you can index, it is fast and constant time; if you iterate, each "
        f"step reads a varying number of bytes. Iterators have {k('.nth(n)')} to use instead of indexing.",
        code="s_bytes", out="s_bytes")
b.scene("Graphemes, with the unicode-segmentation package",
        "A small Cargo package (code/letters) with one dependency, cargo add unicode-segmentation.",
        code="letters/src/main", out="letters_run")
b.mentor("Most of the time you sidestep all this with one of the many ready-made string methods.")
b.mentor("&str = a STRING constant you can only read. String = a STRING[80] variable: length used now, capacity 80 "
         "reserved. In a PLC STRING one character is one byte; in Rust a letter may take 1 to 4 bytes.", PLC)

# ---------------------------------------------------------------- 11 STRING LITERALS
b.chapter("Part Two, The Parts (Module 3) · Chapter 11", "Paint on the Sign", "video 1.3.7 String Literals",
          "The sign painter had tricks: a mark for a new line, a mark for quotes, and a special brush that paints "
          "exactly what you draw, backslashes and all.")
b.scene("Escape sequences: start with \\",
        "Rust Analyzer colours them in the editor. " + k(BS + "n") + " new line (the most common), " + k(BS + '"') +
        " a quote, " + k(BS + BS) + " one backslash, " + k(BS + "u{1F33B}") +
        " a Unicode code point in hex (1F33B = sunflower).",
        code="sl_escape", out="sl_escape")
b.scene("Strings span lines",
        "1 Press Enter inside the string: the new line and the indentation spaces go into the value. 2 End the line "
        "with \\ : the new line and the spaces at the start of the next line are removed (it went a little too far: "
        "no new lines left). 3 \\n followed by \\ : a clean new line, and the code stays indented. The best of both.",
        code="sl_multi", out="sl_multi")
b.scene("Raw strings: r\"...\"",
        "An r before the first quote: escape sequences are not read. So a quote cannot be escaped inside; instead add "
        "any balanced number of # outside the quotes. More # lets one raw string hold another. Most often a raw "
        "string is a regular expression pattern or a Windows path.",
        code="sl_raw", out="sl_raw")
b.wisdom("Systems programmers can have nice things too.")

# ============================================================================== PART THREE

# ---------------------------------------------------------------- 12 OWNERSHIP
b.chapter("Part Three, The Law of the Road (Module 4) · Chapter 12", "The Registration Book", "video 1.4.1 Ownership",
          "At the town gate the Old Mechanic opened a thick book. 'Every car in this land is written in here, "
          "with exactly one owner. This book is why Rust is safe. In 2016 I looked at every systems language for a "
          "month: C, C++, or the young Rust. I picked Rust because of this book.'")
b.raw(svg(700, 180,
          text(350, 22, "THE THREE RULES", 16, weight="bold"),
          box(10, 35, 220, 135, ["1  Every value", "has an owner", "", "no car without", "a name in the book"], size=13, bold_first=True),
          box(240, 35, 220, 135, ["2  Only ONE owner", "", "others may borrow", "(next chapter),", "never co-own"], size=13, bold_first=True),
          box(470, 35, 220, 135, ["3  Owner leaves the", "scope: value dropped", "", "at once; no garbage", "collector"], size=13, bold_first=True)))
b.mentor("Ownership makes Rust's safety promises possible, and it is why the compiler messages are so detailed "
         "(and so needed).")
b.scene("let s2 = s1: a handover, not a copy",
        "Only one owner, so the value moves from s1 to s2. Using s1 afterwards is refused.",
        code="o_move", out="o_move")
b.raw(svg(700, 250,
          text(170, 20, "STACK = the dashboard slots", 14, weight="bold"),
          text(170, 38, "fixed size, in order, last in first out, fast", 11, italic=True),
          text(530, 20, "HEAP = the big parking yard", 14, weight="bold"),
          text(530, 38, "any size, anywhere, slower to reach", 11, italic=True),
          box(20, 50, 300, 85, [], sw=2), text(45, 70, "s1", 14, weight="bold"),
          box(60, 80, 80, 40, ["ptr"], size=13), box(150, 80, 70, 40, ["len 3"], size=13), box(230, 80, 80, 40, ["cap 3"], size=13),
          box(20, 150, 300, 85, [], sw=2), text(45, 170, "s2", 14, weight="bold"),
          box(60, 180, 80, 40, ["ptr"], size=13), box(150, 180, 70, 40, ["len 3"], size=13), box(230, 180, 80, 40, ["cap 3"], size=13),
          box(420, 110, 220, 60, ["a  b  c"], size=18, mono=True, sw=3),
          arrow(320, 92, 418, 128, dash=True), cross(365, 108, 14), arrow(320, 192, 418, 158),
          text(530, 95, "s1: invalidated", 13, italic=True), text(530, 192, "s2: the one owner", 13, italic=True)))
b.p("What happens: s1 puts three things on the stack (pointer, length 3, capacity 3); the pointer points at new bytes "
    "on the heap. All of it together is the value of s1. On the move, the pointer, length and capacity are copied onto "
    "the stack as s2. If it stopped there, two owners would point at the same bytes: no memory safety. So Rust "
    "invalidates s1 at once. s1 still sits on the stack, untouched, but the Gatekeeper treats it as uninitialised. "
    "More than a shallow copy: a <b>move</b>.")
b.scene("A moved-from mut box can be filled again",
        "If s1 is mutable you may give it a new value and use it again. If it is immutable it is just garbage now.",
        code="o_reinit", out="o_reinit")
b.scene("clone: build a second car",
        "To copy instead of move, call .clone(). It copies the stack part and also the heap bytes, and points s2 at "
        "the new bytes. Other languages call this a deep copy. Both cases keep the three rules.",
        code="o_clone", out="o_clone")
b.scene("copy: only for stack-only values",
        "Rust says <b>copy</b> when only stack data is copied (numbers, bool, char). When heap data and pointer "
        "updates are involved, it says <b>clone</b>.",
        code="o_copy", out="o_copy")
b.scene("Rule 3 in action: dropped at once",
        "Dropping a value: its destructor runs (if it has one), the heap part is freed and the stack part is popped. "
        "Immediately. No leaks, no dangling pointers. (The Drop code below is taught later in the bundle; it only "
        "prints the moment of the drop.)",
        code="o_drop", out="o_drop")
b.scene("Give it to a function: also a move",
        "Passing s1 to do_stuff moves it into the function's local variable s. s1 cannot be used afterwards.",
        code="o_fn_move", out="o_fn_move")
b.scene("Move it back",
        "One way out: make s1 mutable, give do_stuff a return type, and hand s back to re-fill s1. Usually not the "
        "pattern you want: handing ownership to a function normally means the function consumes the value. For "
        "most other cases use references (next chapter) and skip these gymnastics.",
        code="o_fn_back", out="o_fn_back")
b.mentor("One coil, one writer. Two rungs writing the same coil fight each other; the Gatekeeper forbids it before "
         "download. A move = handing the write rights to another POU: the old one may no longer write. "
         "clone = copying a whole recipe DB into a second DB.", PLC)

# ---------------------------------------------------------------- 13 REFERENCES & BORROWING
b.chapter("Part Three, The Law of the Road (Module 4) · Chapter 13", "Lending the Car", "video 1.4.2 References and Borrowing",
          "Arun's neighbour needed his car for an hour. 'Do not sell it to him,' laughed the Old Mechanic. "
          "'Lend him the key. The book still says Arun. When the hour is over, the key comes back.'")
b.raw(svg(700, 150,
          car(20, 40, 0.9, "owner: s1"), arrow(230, 75, 330, 75, "&s1  (lend a key)"),
          key(380, 75, 1.3), arrow(430, 75, 520, 75),
          box(525, 40, 165, 70, ["do_stuff(s: &String)", "borrows, looks", "key back at the }"], size=12, bold_first=True)))
b.scene("& = a reference: lend, don't hand over",
        "The & before a type means 'a reference to'. When do_stuff is called with &s1, s1 keeps ownership; do_stuff "
        "borrows. The reference, not the value, is moved into the function, and at the end of the function the "
        "reference is dropped: the borrowing ends. s1 can be used as normal afterwards.",
        code="b_ref", out="b_ref")
b.scene("Lifetimes: a reference is never left pointing at nothing",
        "Under the hood a reference is a pointer, but in Rust you almost never talk about pointers: the language "
        "makes and destroys them and keeps them valid through <b>lifetimes</b>. The rule: references must always be "
        "valid. No reference may outlive the data it points at, and nothing ever points to null.",
        code="b_dangle", out="b_dangle")
b.scene("A reference is read-only by default",
        "Even when the variable itself is mut, a plain & does not allow changes.",
        code="b_immut", out="b_immut")
b.scene("&mut: lend with permission to change",
        f"A mutable reference to a mutable value can change it. The syntax: {k('&mut')}, a space, then the variable "
        f"or type. No * was needed before insert_str: the dot operator dereferences automatically, through a "
        f"reference, or even a reference to a reference.",
        code="b_mut", out="b_mut")
b.scene("* : go from the key to the car",
        f"Dereferencing by hand: an asterisk right before the reference, as in C. It has low precedence, so with a "
        f"method or field after it you need brackets: {k('(*s).insert_str(..)')}. Only the dot dereferences "
        f"automatically; every other operator needs the *.",
        code="b_deref", out="b_deref")
b.scene("Forget the * on a number", "", code="b_deref_missing", out="b_deref_missing")
b.table(["You have", "You write", "You get"], [
    ["a variable x", k("&x"), "an immutable reference to its value"],
    ["a variable x", k("&mut x"), "a mutable reference to its value"],
    ["a type T", k("&T"), "the type of an immutable reference"],
    ["a type T", k("&mut T"), "the type of a mutable reference"],
    ["x: &mut T", k("*x"), "mutable access to the value"],
    ["x: &T", k("*x"), "immutable (read-only) access to the value"],
])
b.raw(svg(700, 175,
          text(350, 22, "AT ANY GIVEN TIME:  exactly ONE &mut   OR   any number of &", 15, weight="bold"),
          box(20, 40, 300, 125, [], sw=3), text(170, 62, "many readers: SHARED", 14, weight="bold"),
          car(110, 75, 0.7), key(60, 145, 0.8), key(150, 145, 0.8), key(240, 145, 0.8), tick(300, 60),
          box(380, 40, 300, 125, [], sw=3), text(530, 62, "one changer: EXCLUSIVE", 14, weight="bold"),
          car(470, 75, 0.7), key(530, 145, 0.8, "&mut"), tick(660, 60)))
b.scene("Many read-only keys: fine", "", code="b_shared", out="b_shared")
b.scene("Two keys that may change it: refused", "", code="b_two_mut", out="b_two_mut")
b.scene("A reader and a changer at once: refused", "", code="b_mix", out="b_mix")
b.p("The rule holds across all threads. Several threads changing the same value at once, without a lock, is unsafe; "
    "many threads only reading is fine. That is why & is also called a <b>shared</b> reference and &mut an "
    "<b>exclusive</b> reference.")
b.mentor("All these rules are enforced by the compiler: errors, lots of errors. At first you hate it. Then you notice "
         "there are no mysterious crashes (segfaults) any more, the messages are helpful, and if it compiles, it "
         "works. That is an amazing feeling.")
b.mentor("& = a read-only HMI tag: any number of screens may display it. &mut = write access: only one writer at a "
         "time, and while it writes, nobody reads half a value.", PLC)

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">Appendix</div><h1>The Word Garage</h1></div>')
b.table(["Word", "In the workshop"], [
    ["package / crate", "One project with a Cargo.toml. crates.io = the market of packages."],
    ["binary / library", "binary = a program you run (main.rs). library = parts for other programs (lib.rs)."],
    ["compile, compile time", "The Gatekeeper turns code into a program. Compile time = while building, before any run."],
    ["run time", "While the program runs."],
    ["debug symbols, optimise", "Notes kept for a debugger / making the code faster and smaller (release)."],
    ["semver, edition", "MAJOR.MINOR.PATCH version / the Rust language edition, every 3 years."],
    ["dependency", "A package your package uses (rand)."],
    ["variable, immutable, mutable", "A labelled box / sealed / may change (mut)."],
    ["constant (const)", "A value fixed at compile time, pasted in where used (inlined)."],
    ["type, annotation, inferred", "The shape of a value / writing it after a colon / worked out by the Gatekeeper."],
    ["destructure, pattern", "Unpack a value into several boxes: let (a, b) = (1, 2);"],
    ["scope, block", "Where a box exists / statements inside { }."],
    ["drop, garbage collector", "Throw a value away / a cleaner some languages run later; Rust has none."],
    ["shadowing", "A new box with the same name hides the old one."],
    ["undefined behaviour", "Code whose result nobody promises (C reading an unfilled box)."],
    ["function, parameter, argument", "A switch / what it accepts (name: type) / what you give when calling."],
    ["return type, tail expression", "-> type / the last expression without ; is the value of the block."],
    ["expression, statement", "Gives a value (if, blocks) / does something, gives nothing."],
    ["macro", "A call whose name ends with ! (println!). Takes any number of arguments."],
    ["module, path, use, pub", "A room of the library / garage::lights::indicator / bring into scope / public."],
    ["super, crate (in a path)", "The parent module / the root of this library."],
    ["std", "The standard library, always available. Say 'standard'."],
    ["scalar / compound", "One single value / several values in one (tuple, array)."],
    ["unit ()", "The empty type and value: nothing, zero bits."],
    ["signed / unsigned", "i: can be negative / u: 0 and up."],
    ["pointer, address", "A number that says where in memory something is (the parking slot number)."],
    ["float, IEEE 754", "A number with a fractional part / the standard for how floats are stored."],
    ["Unicode, UTF-8, scalar, grapheme", "All the world's characters / a way to store them in 1-4 bytes / one char / one letter as people see it."],
    ["tuple, arity", "A kit of different types / how many members."],
    ["array, vector", "A fixed row of one type / a row that can grow (Module 5)."],
    ["iterator, range", "Hands out items one by one / 0..4 (end out), 0..=4 (end in)."],
    ["label", "A name on a loop ('bob) for break and continue."],
    ["stack, heap", "Dashboard slots (fixed, in order, fast) / the parking yard (any size, slower)."],
    ["move, clone, copy", "Hand over / build a second one, heap too (deep copy) / stack-only duplicate."],
    ["destructor", "Code that runs when a value is dropped (Drop)."],
    ["reference, borrow", "&x, a lent key / using a value through a reference."],
    ["dereference *", "From the key to the car."],
    ["lifetime", "How long a reference is valid; never longer than its data."],
    ["null, segfault", "'Points at nothing' (Rust has none) / a crash from touching wrong memory."],
    ["thread, lock", "A second worker running at the same time / what keeps two writers apart."],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">Epilogue</div><h1>The Map of the First Miles</h1></div>')
b.raw(svg(700, 430,
          box(10, 10, 680, 95, [], sw=3), text(350, 32, "THE WORKSHOP (Module 2)", 15, weight="bold"),
          lines(350, 55, ["cargo new / run / --release / build / clean / add  ·  let, mut, const",
                          "scope + shadowing  ·  fill before use  ·  fn, -> , tail expression, macros!  ·  mod, pub, use, super, crate"], 12, gap=22),
          arrow(350, 105, 350, 130),
          box(10, 130, 680, 115, [], sw=3), text(350, 152, "THE PARTS (Module 3)", 15, weight="bold"),
          lines(350, 175, ["() · u8..u128 i8..i128 usize isize (default i32) · f32 f64 (default f64) · bool · char (4 bytes)",
                           "tuple (.0, max 12) · array [T; n] fixed  ·  if = expression · loop / 'label / while / for, 0..n, 0..=n",
                           "&str (ptr+len) vs String (ptr+len+cap) · UTF-8: bytes / chars / graphemes · \\n  \\  r#\"..\"#"], 12, gap=22),
          arrow(350, 245, 350, 270),
          box(10, 270, 680, 150, [], sw=3), text(350, 292, "THE LAW OF THE ROAD (Module 4)", 15, weight="bold"),
          lines(350, 318, ["1 every value has an owner  ·  2 only one  ·  3 owner leaves: dropped at once",
                           "move (s1 dead) · clone (deep copy) · copy (stack only)",
                           "& = shared key, many at once  ·  &mut = exclusive key, one at a time",
                           "a reference never outlives its value · dot auto-derefs, * by hand"], 12, gap=22),
          text(350, 412, "next: Book 1, Module 5, the Meat of Rust", 13, italic=True)))
b.wisdom("If it compiles, it works. The Gatekeeper is not your enemy; it is the friend who checks the brakes.")

b.render(HERE / "modules234_story.html", (HERE.parents[2] / "books" / "1_crash_course_modules_2-4.pdf"),
         pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
print("pdf:", (HERE.parents[2] / "books" / "1_crash_course_modules_2-4.pdf"))
