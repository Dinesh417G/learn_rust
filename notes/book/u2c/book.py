"""The Hatch: Book 20. Ultimate Rust 2: Intermediate Concepts (Part 5), Module 2 lessons 2.17-2.23 (benchmarks,
logging, multithreading, channels, and the three exercises) plus the Module 2 review PDF.

Source: the captured videos 5.2.17-5.2.23 and the review PDF 5.2.24 (every detail in notes.md). Every output box is
a real run on this PC: python notes/book/u2c/code/ws_run.py.
Build: python notes/book/u2c/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, car, cross, svg, text, tick  # noqa: E402

b = Book("The Hatch - Ultimate Rust 2, Module 2 (part 3)", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "20_ultimate_rust_2_hatch.pdf"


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


def panel(title, txt="", *blocks, after=""):
    s = '<div class="scene">' + (f"<h3>{E(title)}</h3>" if title else "")
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Hatch · Chapter {n}", title, video, story)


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
NS = {f: find("bench_nightly", rf"snuggle_2_{f}\s+\.\.\. bench:\s+([\d.]+) ns").group(1)
      for f in ("multiply", "loop", "shift")}
NIGHTLY = find("bench_versions", r"rustc (1\.\d+\.\d+-nightly)").group(1)
CPUS = find("threads_two_cores", r"logical CPUs here: (\d+)").group(1)
ONE = find("threads_two_cores", r"one thread : sum \d+ in ([\d.]+) s").group(1)
TWO = find("threads_two_cores", r"two threads: sum \d+ in ([\d.]+) s").group(1)
KITCHEN = find("threads_kitchen", r"([\d.]+) s wall clock").group(1)
DEAD = find("chan_deadlock", r"([\d.]+) s wall clock").group(1)
assert "E0554" in b.out_text("bench_stable") and "E0432" in b.out_text("bench_hello")
assert "missing tokens in macro arguments" in b.out_text("tex_corners")
assert "E0277" in b.out_text("threads_not_send") and "E0599" in b.out_text("chan_mpsc_clone")
assert "unused `Result` that must be used" in b.out_text("thex_corners")
assert b.out_text("log_noinit").count("\n") <= 3 and "standard error : 3" in b.out_text("log_streams")

# ============================================================================== COVER
b.cover("The Hatch",
        "Nathan's third week in the workshop: the stopwatch on the dyno, the logbook, two cooks in one kitchen and "
        "the hatch between the bays (Ultimate Rust 2: Intermediate Concepts, Module 2 lessons 2.17 to 2.23, and "
        "the Module 2 review)",
        svg(700, 300,
            car(20, 130, 0.9, ""),
            box(190, 20, 150, 44, ["1 the stopwatch", "benchmarks"], size=11, bold_first=True),
            box(350, 20, 150, 44, ["2 the logbook", "log + env_logger"], size=11, bold_first=True),
            box(510, 20, 150, 44, ["3 two cooks", "threads"], size=11, bold_first=True),
            box(190, 84, 470, 44, ["4 the hatch", "channels: one way, one kind of part"], size=11, bold_first=True),
            box(190, 148, 470, 44, ["at the back: three exercise walk-throughs, the review side page",
                                    "testing · logging · threads and channels"], size=11, bold_first=True),
            arrow(190, 236, 660, 236, "measured, written down, and shared between the bays", ly=226),
            text(420, 284, "time it, log it, split the work, pass it through the hatch", 13, italic=True)),
        "Black and white, for printing. Every box marked real run was printed by the machine.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The third of five books for Nathan Stocks' Ultimate Rust 2, and the end of its Module 2. "
      "The testing exercise that belongs to the last book's test bench comes first here, then logging, threads and "
      "channels, each with its exercise. Each exercise is a 'Your road' job in its chapter; Nathan's walk-through is "
      "at the back. His examples and the course's exercises were run on this PC; where today's Rust differs from "
      "the 2021 videos, a 'Today's road' box says so. One part was not run: Criterion, the benchmark library the "
      "video uses, is not on this PC, and downloads wait for your word. Rust's own built-in stopwatch ran "
      "instead.</p></div>")
b.table(["In the story", "In Rust", PLC], [
    ["the stopwatch on the dyno", "benchmarks: Criterion, or the nightly " + k("#[bench]"), "the cycle-time monitor"],
    ["the logbook", k("log") + " (the plumbing) + " + k("env_logger") + " (the tap)",
     "the alarm and event log on the HMI"],
    ["two cooks in one kitchen", k("thread::spawn") + ", " + k("join"), "a second task in the task configuration"],
    ["the hatch between the bays", "a channel: " + k("crossbeam::channel") + ", " + k("Sender") + ", "
     + k("Receiver"), "a FIFO buffer between two tasks"],
])

# ============================================================================== CH 1  2.17
chap(1, "The stopwatch on the dyno", "video 5.2.17 · 2.17 Benchmarks (6:29)",
     "On the dyno the car runs on rollers and a stopwatch says how fast it really is. 'Guessing is cheap,' said "
     "Nathan. 'Measure. And measure on the same kind of road the customer drives.'")
b.raw(svg(700, 150,
          car(20, 40, 0.8, "snuggle"),
          box(200, 20, 150, 50, ["warm-up 3 s", "Criterion"], size=12, bold_first=True),
          box(370, 20, 150, 50, ["measure 5 s", "many runs"], size=12, bold_first=True),
          box(540, 20, 150, 50, ["the report", "faster or slower?"], size=12, bold_first=True),
          arrow(150, 45, 200, 45), arrow(350, 45, 370, 45), arrow(520, 45, 540, 45),
          text(350, 110, "black_box(2): the compiler may not fold the call away", 13, italic=True),
          text(350, 136, "nightly Rust has its own stopwatch: #[bench]", 12)))
b.p("A short introduction to a more advanced topic. Rust has a built-in way to benchmark, but it is not really "
    "finished: it is only in the nightly compiler, and folks don't use it a whole lot yet. So Nathan uses "
    "<b>Criterion</b>, 'how everybody does their benchmarking right now': really powerful, more involved than "
    "testing; he hand-waves some of it and points to Criterion's documentation.")
b.p("In " + k("Cargo.toml") + " a " + k("[dev-dependencies]") + " section: development dependencies are compiled "
    "only for development commands like " + k("cargo test") + " and " + k("cargo bench") + ", so tests and "
    "benchmarks can use extra libraries that never reach your release product. Instead of a bare version, Criterion "
    "gets a list of features: " + k('criterion = { version = "0.3", features = ["html_reports"] }') + ", the one "
    "feature being HTML reports. Then a " + k("[[bench]]") + " section: two square brackets is TOML for a section "
    "you can have more than one of, one per benchmark file. " + k("name") + " is the Rust file holding those "
    "benchmarks; " + k("harness = false") + " switches off the built-in benchmarking so Criterion can do it.")
b.p("A " + k("benches") + " directory at the root of the project, like the integration tests' " + k("tests")
    + ", holds " + k("snuggle_speed.rs") + " (the file name must match the bench name). Import everything; a "
    "benchmark function with any name, taking a mutable reference to a " + k("Criterion") + "; on it "
    + k("bench_function") + " with a name (shown in the output, the key for the stored statistics) and a closure "
    "taking a bencher; inside, the bencher's " + k("iter") + " with a closure that calls " + k("snuggle")
    + ". Literals go inside " + k("black_box") + ", so the compiler cannot be clever and fold the call away. Then "
    "Criterion's macros " + k("criterion_group!") + " and " + k("criterion_main!") + " write the rest.")
panel("The course's benchmark file (not run: no Criterion on this PC)", "",
      src("hello/benches/snuggle_speed.rs", label="WRITTEN (hello/benches/snuggle_speed.rs, Nathan's file)"),
      outbox("bench_hello", label="THE MACHINE SAYS (real run, without the criterion line in Cargo.toml)"))
b.p("Why all the trouble? Pretty reports that say whether you are making things faster or slower: the whole "
    "point. " + k("cargo bench") + ", 'naturally'. Slow in real time: besides compiling Criterion's dependencies, "
    "every benchmark gets 3 seconds of warm-up and 5 seconds of measurement. Again a section starts with an "
    "indented " + k("Running") + " line naming the exact binary; then the statistics, the bold one the important "
    "one: snuggle(2) takes about two nanoseconds. Outliers are sorted and listed: the fewer other things run on "
    "the computer the better, and many outliers usually means too much in the background ('like maybe you're "
    "streaming video for an online course'). Never benchmark on public CI servers: super noisy. For benchmarks in "
    "CI, a custom runner on dedicated hardware, one benchmark job at a time.")
b.p("Results are kept in " + k("target") + ", so a change shows its effect. First run: multiplication. Then "
    "addition in a loop, which he expected to be slower: 'almost 10% faster'. Then a bit shift (the same as times "
    "8), which he expected to be fastest: faster than multiplication but still slower than the loop. 'Who knew?' "
    "That was macOS on an Intel CPU with his Rust version; another OS, CPU or Rust version can give a completely "
    "different answer. If speed matters, measure on hardware, OS and Rust version as close to production as you "
    "can. Start with idiomatic code, find something slow, write the benchmark, then optimise and measure. The HTML "
    "report, rebuilt on every run, lives in " + k("target/criterion/report/index.html") + ": statistics, graphs, "
    "and this run against the last (red the loop, blue the shift).")
panel("Arun's dyno: the three versions on Rust's own stopwatch",
      "Without Criterion, the three snuggles went on the built-in harness Nathan mentions, which needs nightly "
      "Rust (" + k(NIGHTLY) + " here).",
      src("snuggle_bench/src/lib.rs", (4, 21), label="WRITTEN (snuggle_bench/src/lib.rs)"),
      src("snuggle_bench/benches/builtin.rs", label="WRITTEN (snuggle_bench/benches/builtin.rs)"),
      outbox("bench_nightly"),
      after=f"All three take the same time here: multiply {NS['multiply']} ns, loop {NS['loop']} ns, shift "
            f"{NS['shift']} ns. On this PC's compiler the optimiser turned all three into the same machine code, "
            "which is Nathan's lesson in its strongest form: you never know what the compiler does until you "
            "measure. On stable Rust the same file is refused:")
panel("", "", outbox("bench_stable"))
b.road("Today's road: black_box is in the standard library", [
    "Criterion brought its own " + k("black_box") + " in 2021. Since Rust 1.66 the same tool is stable as "
    + k("std::hint::black_box") + ", for any code, no library needed. The built-in " + k("#[bench]")
    + " harness is still nightly-only, as Nathan says."])
b.mentor("A guess about speed is worth nothing until the stopwatch has seen it. Time it on the road the customer "
         "drives, with nothing else running.")
plc("The cycle-time monitor in the PLC's task configuration: the last, minimum and maximum time of a task. Nobody "
    "trusts a guess about scan time; you read the monitor, on the real CPU, with the real program loaded.")

# ============================================================================== Your road: the testing exercise
your_road("the testing exercise (2.18)", [
    "Copy " + k("ardan/ultimate_rust2/exercise/testing") + " (a library only: " + k("sploosh") + " and "
    + k("splish") + "). As handed out it has no tests at all (the run below).",
    "Mark a test module with the config attribute; bring the library's items into scope.",
    k("test_the_conditions") + ": sploosh(1, 2, 3) is 4; sploosh(5, 6, 7) is not 4; sploosh(-100, 1, 2) is 99.",
    k("second_test") + " with " + k("assert!") + ": splish(100, 10) negative, splish(40, 20) positive, "
    "splish(9, 3) zero.",
    "An integration test in " + k("tests/more_tests.rs") + ": sploosh(splish(-1, 0), splish(1, 1), splish(3, 2)) "
    "is 4.",
    "Challenge: a Criterion benchmark of sploosh(8, 9, 10), then make it faster."], "Answer A")
panel("The exercise as handed out", "", outbox("tex_before"))

# ============================================================================== CH 2  2.19
chap(2, "The logbook", "video 5.2.19 · 2.19 Logging (7:21)",
     "Every workshop keeps a logbook: what came in, what went wrong, what was done. 'Pipes in the wall are not "
     "enough,' said Nathan. 'Somebody has to put a tap on the end.'")
b.raw(svg(700, 190,
          box(10, 20, 190, 54, ["puzzles (library)", "error! info!"], size=12, bold_first=True),
          box(10, 110, 190, 54, ["puzzle_game (app)", "info!"], size=12, bold_first=True),
          box(260, 55, 180, 74, ["log", "the plumbing", "(traits, macros)"], size=12, bold_first=True),
          box(500, 55, 190, 74, ["env_logger", "the tap: RUST_LOG", "-> standard error"], size=12,
              bold_first=True),
          arrow(200, 47, 260, 80), arrow(200, 137, 260, 105), arrow(440, 92, 500, 92, "init()", ly=84),
          text(350, 180, "libraries use only log; the application also picks where it goes", 13, italic=True)))
b.p("Logging is not in the standard library: Rust supports its standard library forever, so they add nothing "
    "before they are sure the API will last a long, long time. But there is an official library, " + k("log")
    + ", the foundation of all Rust logging; every library should use it for simple logging. It is on the 0.4 "
    "series. Five levels, each with its own macro, in falling priority: " + k("error") + ", " + k("warn") + ", "
    + k("info") + ", " + k("debug") + ", " + k("trace") + ". The " + k("!") + " is not part of a macro's name, it "
    "is how you call it: import " + k("info") + ", call " + k("info!") + ".")
b.p("At run time the level is one of the five: everything of equal or higher priority goes out, everything lower "
    "is skipped. Level error: only errors. Level debug: debug and above. Each macro needs a message and may take a "
    "first <b>target</b> argument, written " + k("target: value") + ": a macro can invent its own syntax, because "
    "it receives a stream of tokens and can parse anything; a function call could not. Without a target it is the "
    "name of the module you are in, 'which is nice'. The message works like " + k("println!") + ": a template if "
    "arguments follow.")
b.p("In the puzzles library, " + k("new") + " now takes a puzzle from Default, logs its debug form with "
    + k("info!") + " and returns it; " + k("from_file") + " gets an " + k("error!") + " saying what goes wrong: "
    "the puzzle is always missing a piece. The puzzle game from the errors lesson gets " + k("log") + " too; its "
    + k("println!") + " becomes " + k("info!") + ", so the message goes through the logging system instead of "
    "straight to standard out. The " + k("?") + " on the hard-coded failing " + k("get_puzzle") + " is opened "
    "back into a match that ignores the error and calls " + k("Puzzle::new()") + ", to trigger its logging.")
b.p("'So we're all set, right? Wrong!' Run it over and over: never any output. The " + k("log") + " library is a "
    "common interface, traits every basic logger conforms to, so logging from different libraries and applications "
    "fits together: the plumbing. But pipes in the wall are not enough; the output needs somewhere to go. Libraries "
    "use only " + k("log") + ". An application uses " + k("log") + " too, but must also pick a logging library that "
    "routes the output somewhere: standard out, syslog, a file, Splunk, a cloud service, your own program. 'The most "
    "important concept I can teach you about logging in Rust. Lots of people get confused about this.'")
panel("The plumbing with no tap: env_logger::init() taken out", "", outbox("log_noinit"),
      after="The " + k("HERE") + " is not a log line: the course's own puzzles library still holds a leftover "
            + k('println!("HERE");') + " in " + k("from_file") + ", and " + k("println!") + " always prints.")
b.p("One of the simplest taps is " + k("env_logger") + ": it reads an environment variable for the level and "
    "writes to standard <b>error</b>. Add it to the game (Nathan: version 0.9), and one call sets it up: "
    + k("env_logger::init()") + ". The default level is error, so only the error shows. The variable is "
    + k("RUST_LOG") + "; at " + k("info") + " all three entries appear.")
panel("The puzzle game with the tap on", "",
      src("puzzle_game/src/main.rs", (13, 24), label="WRITTEN (puzzle_game/src/main.rs)"),
      outbox("log_game"),
      after="In the square brackets: a timestamp added by env_logger, the level (in colour on a terminal), and the "
            "<b>target</b>: not set, so the module the entry came from, " + k("puzzles") + " for the two from the "
            "library's lib.rs, " + k("puzzle_game") + " for the one from the binary's root. Then the message: the "
            "one-line debug form of the puzzle reads well in a log line.")
panel("Which pipe? The same run with the two streams read apart", "", outbox("log_streams"),
      after="Only " + k("HERE") + " came out on standard output; the three log lines went to standard error.")
b.p("Ubiquitous, well designed, simple and basic. 'Systems programmers can have nice things too.' For structured "
    "logging, context, spans, following requests through async code or across threads, look at the "
    + k("tracing") + " framework; 'if you don't know what I'm talking about, then don't worry, you probably don't "
    "need it.'")
b.road("Today's road: env_logger 0.11", [
    "The video adds env_logger 0.9; this PC has 0.11 and the code is the same. The timestamp now ends in "
    + k("Z") + " (UTC): the log above was written at 23:37 in India as " + k("18:07:00Z") + "."])
your_road("the logging exercise (2.20)", [
    "Copy " + k("ardan/ultimate_rust2/exercise/logging") + " (the package is called " + k("frogger") + "). As "
    "handed out it prints nothing (the run below).",
    "Bring " + k("error, warn, info, debug, trace") + " into scope from " + k("log") + " (add log to Cargo.toml "
    "first); " + k("cargo build --lib") + " after each step.",
    k("debug!") + " that a new Frog was created; " + k("info!") + " that it hopped and how much energy is left.",
    k("warn!") + " that it will go to sleep; " + k("error!") + " that it is already asleep.",
    k("trace!") + " the debug form of a default Frog.",
    "In main.rs: env_logger in Cargo.toml, " + k("env_logger::init()") + ", then run at the default level, at "
    + k("RUST_LOG=info") + " and at " + k("trace") + ".",
    "Challenge: give every call a " + k("target:") + " naming its function, e.g. " + k("Frog::new") + "."],
    "Answer B")
panel("The exercise as handed out", "", outbox("lex_before"))
b.mentor("The library lays the pipes; the application fits the tap. If nothing comes out, look for the tap before "
         "you look at the pipes.")
plc("The alarm and event log of an HMI: every FB raises its events in one standard way, and the HMI project "
    "decides where they go (the alarm screen, a CSV file, an SQL server) and from which class up they are kept. An "
    "FB that raises events into a project with no alarm view configured shows nothing, like a library without a "
    "logger.")

# ============================================================================== CH 3  2.21
chap(3, "Two cooks in one kitchen", "video 5.2.21 · 2.21 Multithreading (8:40)",
     "Dinner for the night shift: spaghetti, sauce, and a table to set. 'One cook does it in order,' said Nathan. "
     "'Two cooks do it at the same time, if you tell them when to meet.'")
b.raw(svg(700, 170,
          box(10, 20, 160, 50, ["main thread", "mom: sauce, table"], size=12, bold_first=True),
          box(10, 100, 160, 50, ["child thread", "dad: spaghetti"], size=12, bold_first=True),
          arrow(170, 45, 560, 45, "cooking the sauce, setting the table", ly=37),
          arrow(170, 125, 500, 125, "cooking the spaghetti (4 s)", ly=117),
          box(560, 20, 130, 130, ["join()", "main waits", "for dad", "then dinner"], size=12, bold_first=True),
          arrow(500, 125, 560, 110),
          text(350, 166, "spawn starts the child; join waits for it and hands back what it returned", 12,
               italic=True)))
b.p("Rust has a portable API over the operating system's own threads, so this code works on any major platform "
    "that has them: macOS, Linux, Windows. Some systems (smaller embedded ones) have no native threads; there it "
    "simply won't compile. A refresher: every process starts with one thread, the <b>main thread</b>, and can "
    "launch more. Why threads and not another process? Threads are cheaper, and threads in one process can share "
    "memory. Then multi-core CPUs came: each logical core runs one thread at a time (switching fast enough to look "
    "like several), so two threads on two cores can in theory run twice as fast, minus the overhead of talking to "
    "each other. Spending time on several CPUs at once is <b>parallel processing</b>.")
b.p("The smallest example: " + k("use std::thread;") + ", then " + k("thread::spawn") + " starts the native thread. "
    "It takes a closure with no arguments, which is the thread's main function; common practice is to call a "
    "function from it rather than write a lot inline. Whatever the closure returns goes to whoever joins it. "
    + k("spawn") + " returns a <b>handle</b>; " + k("join") + " on the handle pauses the current thread until that "
    "thread has finished, and returns a Result: the value, or an error if the thread panicked.")
panel("Arun's first two cooks", "", src("threads/src/bin/spawn.rs", label="WRITTEN (threads/src/bin/spawn.rs)"),
      outbox("threads_spawn"))
b.p("Threads aren't free. Each new one gets its own stack in RAM, usually a couple of megabytes. Moving a CPU from "
    "one thread to another is an expensive <b>context switch</b>: the more threads share a core, the more overhead. "
    "Threads are for using CPU and memory in parallel. If you only want to keep working while you wait for the disk "
    "or the network, the tool is async/await, much more efficient for waiting on many things on one thread (an "
    "advanced topic outside this course).")
panel(f"Two cores, one job: is it really twice as fast? ({CPUS} logical CPUs here)", "",
      src("threads/src/bin/two_cores.rs", label="WRITTEN (threads/src/bin/two_cores.rs)"),
      outbox("threads_two_cores", label="THE MACHINE SAYS (real run, release build)"),
      after=f"The same sum, {ONE} s on one thread and {TWO} s split over two: twice as fast, because the two halves "
            "never need to talk to each other.")
b.p("Now something realistic: cooking spaghetti (with sauce, naturally). Three tasks: cook the spaghetti, cook the "
    "sauce, set the table. The " + k("kitchen") + " project uses " + k("log") + " and " + k("env_logger") + " for "
    "output with timestamps and module names. A helper " + k("sleep(seconds: f32)") + " hands a Duration to "
    + k("thread::sleep") + " (less typing). An inline module " + k("dad") + " brings " + k("info") + " and "
    + k("sleep") + " into scope; " + k("cook_spaghetti() -> bool") + " cooks for 4 seconds (the thread is blocked), "
    "reports, and returns true for success. It runs on the child thread, so the bool comes back inside a Result. "
    "What can a thread return? Anything that implements the <b>Send</b> trait (more in the next chapter). Module "
    + k("mom") + " has " + k("cook_sauce_and_set_table()") + ", a series of steps with no return value, run on the "
    "main thread.")
panel("The kitchen", "", src("kitchen/src/main.rs", label="WRITTEN (kitchen/src/main.rs, Nathan's file)"),
      outbox("threads_kitchen"),
      after=f"main starts env_logger, spawns a thread for dad, keeps the handle, and while the OS builds and launches "
            "the child in the background goes on with mom's work: both at once. When mom is done, main reaches "
            + k("join") + " and waits for dad if he is not finished. " + k("unwrap_or(false)") + " gives dad's true, "
            "or false if the child crashed. The seconds in the timestamps show real time passing; the target shows "
            f"who wrote each line: " + k("kitchen::dad") + ", " + k("kitchen::mom") + ", or " + k("kitchen")
            + f" itself. Dinner in {KITCHEN} s. 'Man, if it only took five seconds in real life.'")
b.p("Sleeping is a cheat: real work would be something CPU-hungry, 'like compute a fractal or actually cook "
    "spaghetti', but sleep saves typing a long algorithm 'or hooking up a hot plate'. The error branch only runs if "
    "the child crashes, 'pretty unlikely'. Arun made it happen:")
panel("When dad drops the pot", "", src("threads/src/bin/crashed_dad.rs", (1, 17),
                                        label="WRITTEN (threads/src/bin/crashed_dad.rs)"),
      outbox("threads_crashed_dad"),
      after="The child's panic is printed, but the program goes on: " + k("join") + " hands the panic to main as an "
            + k("Err") + ", and " + k("unwrap_or(false)") + " turns it into the pizza message.")
b.p("If you don't join a child thread, it is killed when the main thread exits: bad hygiene. Always join your "
    "threads and exit cleanly when you can.")
panel("What 'killed' looks like", "", src("threads/src/bin/no_join.rs", label="WRITTEN (threads/src/bin/no_join.rs)"),
      outbox("threads_no_join"),
      after="Five ticks were planned; main left after 250 ms and took the child with it after three.")
b.road("Today's road: the panic names the thread", [
    "A panic on a child thread now prints the thread's OS id next to its name: "
    + k(find("threads_crashed_dad", r"thread '<unnamed>' \(\d+\)").group(0)) + "."])
b.mentor("Hand each cook a job, let them work at the same time, and wait at the table until everyone is done. A "
         "cook you never wait for is sent home in the middle of the job.")
plc("A second task in the task configuration: its own cycle, running beside the main task. The difference is the "
    "join: a PLC task never ends, while a Rust thread runs its function once and hands back a result to whoever "
    "waits for it.")

# ============================================================================== CH 4  2.22
chap(4, "The hatch", "video 5.2.22 · 2.22 Channels (10:55)",
     "Between the kitchen and the counter there is a hatch. Plates go one way, one kind of thing, in order. 'If you "
     "want something back,' said Nathan, 'build a second hatch, and think hard before you do.'")
b.raw(svg(700, 200,
          box(10, 60, 130, 60, ["main", "the counter"], size=12, bold_first=True),
          box(290, 10, 130, 50, ["alice", "worker thread"], size=12, bold_first=True),
          box(290, 120, 130, 50, ["zack", "worker thread"], size=12, bold_first=True),
          box(560, 60, 130, 60, ["main", "Order Up!"], size=12, bold_first=True),
          arrow(140, 75, 290, 35, "orders (&str)", ly=46), arrow(140, 105, 290, 145),
          arrow(420, 35, 560, 75, "lunches (Lunch)", ly=46), arrow(420, 145, 560, 105),
          text(350, 196, "one-way, one type; cloned receivers share the work, cloned senders share the hatch", 12,
               italic=True)))
b.p("So far a thread gets information moved into its closure at the start and gives a value back when joined. "
    "<b>Channels</b> let threads talk while they run. The standard library has one in " + k("std::sync::mpsc")
    + ", made by the Rust core developers for Servo, a part of Firefox. Nathan doesn't recommend it: a great first "
    "try, but once it was in std they found design choices they could not fix without breaking compatibility, and "
    "the core team won't break the standard library. So they re-implemented channels from scratch, better, in the "
    + k("crossbeam") + " library: faster, more efficient, way more features. Use crossbeam.")
b.p("A channel is a one-way queue that threads use to send <b>one type</b> of value to another thread. The value "
    "must be <b>Send</b>: a marker trait like Copy or Eq, but the compiler implements it by itself for anything safe "
    "to send between threads. All primitives are Send, and most standard library types. 'If you're the type of "
    "genius who implements his own inter-thread communication primitives', there is a way to implement Send by "
    "hand; for 'us mere mortals', if the compiler says your thing isn't Send, rethink the design.")
panel("Something that is not Send", "Rc counts its owners without locking, so it may never cross to another thread:",
      outbox("threads_not_send", first=11))
b.p("Two flavours. <b>Bounded</b>: a fixed capacity; when full, the sender <b>blocks</b> on send until a receiver "
    "takes something off: a great way to apply <b>back pressure</b>, so one thread cannot make more work than the "
    "others can handle. <b>Unbounded</b>: grows without end ('well, until you run out of memory and crash anyway'), "
    "good for bursty loads you are sure will never use up the memory.")
panel("Back pressure: a fast cook, a slow waiter, a pass with room for two",
      "", src("channels/src/bin/bounded.rs", label="WRITTEN (channels/src/bin/bounded.rs)"), outbox("chan_bounded"),
      after="Plate 1 went straight into the waiter's hands, plates 2 and 3 filled the pass, and the cook stood with "
            "plate 4 until 300 ms, when the waiter took plate 2 and made room. From then on the cook works at the "
            "waiter's pace.")
b.p("Both flavours can have several receivers: only one of them gets each value, and which one is undefined. "
    "Several senders: whoever sends first is first in. Several of both at once. But the flow is always one way: "
    "for answers back you need a second channel, carefully. A <b>cyclical</b> flow can <b>deadlock</b>: two threads "
    "each fill the other's bounded channel, block waiting for room, and neither can get free to receive. Keep "
    "channels flowing in a <b>directed acyclic graph</b>.")
panel("Two hatches in a circle", "", src("channels/src/bin/deadlock.rs", (6, 35),
                                         label="WRITTEN (channels/src/bin/deadlock.rs)"),
      outbox("chan_deadlock"),
      after=f"Each put one number through the other's hatch (capacity 1), then both stood holding the second, each "
            f"waiting for the other to take one. Nobody ever reached the receiving loop; main gave up after 2 s "
            f"({DEAD} s on the clock).")
b.p("The " + k("cafeteria") + ": crossbeam in the dependencies, a cafeteria worker per thread turning lunch orders "
    "into lunches. Only unbounded channels here ('confident we won't produce enough lunches to run out of memory'); "
    "a realistic program would usually use a bounded one with a sensible size. The worker's signature uses "
    + k("Receiver") + " and " + k("Sender") + " (Nathan calls them traits; they are crossbeam's structs). "
    + k("enum Lunch { Soup, Salad, Sandwich, HotDog }") + ": orders travel as string slices, lunches come back as "
    "Lunch variants.")
panel("The cafeteria", "", src("cafeteria/src/main.rs", label="WRITTEN (cafeteria/src/main.rs, Nathan's file)"))
b.p(k("cafeteria_worker(name, orders, lunches)") + " runs on each child: a name to recognise the worker, the "
    "receiving end of the orders channel, the sending end of the lunches channel. Its body is a for loop: a "
    "receiver implements IntoIterator and <b>pauses</b> until something arrives; when the channel is closed the "
    "loop ends, the function falls off its end, and the thread terminates. So main ends its children cleanly by "
    "closing the channels.")
b.p("Two new things in the match. It matches " + k("&order") + ", a reference, not " + k("order") + ": this match "
    "would move the value into itself, and he wants " + k("order") + " again afterwards. And <b>match guards</b>: "
    "a mini if, " + k("if") + " plus a boolean that can use the pattern's bound names, between the pattern and "
    + k("=>") + ". A plain name like " + k("x") + " is a pattern that matches anything and binds all of it. Soup if "
    "the order contains 'soup', and so on; the wildcard gives a hot dog, so if you order cake, you get a hot dog. "
    "Cooking sleeps 0.1 s per character, so long orders take longer. " + k("lunches.send(lunch)") + " would block "
    "on a full bounded channel; unbounded returns at once. It returns a Result, an error if the channel is closed, "
    "so " + k("is_err()") + " breaks out of the loop: 'better safe than sorry'.")
b.p("main: " + k("channel::unbounded()") + " returns a tuple, " + k("tx") + " for the transmitting (sending) side, "
    + k("rx") + " for the receiving side. A turbofish could name the type, but the worker's signature lets the "
    "compiler work it out. Clone the receiver: two workers, two receivers on one channel. For lunches, clone the "
    "sender instead. Spawn Alice and Zack; send four orders in quick succession (polish dog, caesar salad, onion "
    "soup, reuben sandwich), printing each and ignoring send errors. Then " + k("drop(orders_tx)") + " at once: it "
    "does not touch what is already in the channel, but an empty channel with no sender closes, and the workers' "
    "loops end. Then receive all lunches, print their debug form, join, exit cleanly. 'Easy peasy.'")
panel("The cafeteria, run twice", "", outbox("chan_cafeteria"),
      after="The output can differ between runs, depending on timing. In Nathan's run main sent all four orders "
            "before either worker started; here a worker took the first order before main sent the second, and the "
            "two runs gave the polish dog to different workers.")
b.p("'Fun fact': " + k("drop") + " does exactly what it says. Its implementation takes ownership of a value of "
    "type " + k("T") + " (literally any type), names it with an underscore (no unused warning), and does nothing "
    "with it; at the end of the empty block the value goes out of scope and the compiler drops it. 'Fun stuff, "
    "huh?'")
panel("drop, in this PC's copy of the Rust source", "", outbox("chan_drop_source"),
      after="The comment still shows the one-liner Nathan shows. The real function is now a " + k("const fn")
            + " with a " + k("Destruct") + " bound, so it can one day be used in constants; it still does nothing.")
panel("Why Nathan prefers crossbeam: std's receiver cannot be cloned", "",
      src("channels/src/bin/std_mpsc.rs", label="WRITTEN (channels/src/bin/std_mpsc.rs)"), outbox("chan_std_mpsc"),
      outbox("chan_mpsc_clone", first=10, label="AND (real run: a second receiver)"),
      after="std's mpsc is multi-producer, single-consumer: senders clone, the receiver does not. The cafeteria's "
            "two workers on one order channel need crossbeam (or a newer std type, below).")
b.road("Today's road: std's channel is crossbeam inside", [
    "Since Rust 1.67 the implementation of " + k("std::sync::mpsc") + " is based on crossbeam-channel, with no API "
    "changes: the speed problem is gone, the API is the same (one receiver). For many receivers, crossbeam is still "
    "the tool.",
    k("drop") + " is a " + k("const fn") + " now (above)."])
b.mentor("A hatch goes one way and carries one kind of part. Make it small enough that the kitchen cannot bury the "
         "counter, and never build two hatches that wait on each other.")
plc("A FIFO buffer between two tasks: the producer task writes, the consumer task reads, one data type, one "
    "direction. A full FIFO makes the producer wait or drop: that is the bounded channel. Two tasks each waiting for "
    "the other's FIFO to empty is the classic deadlock of handshakes in a circle.")

your_road("the threads and channels exercise (2.23)", [
    "Copy " + k("ardan/ultimate_rust2/exercise/threads_channels") + " (crossbeam 0.8). As handed out, only main "
    "prints (the run below).",
    "Spawn a thread that computes " + k("expensive_sum(my_vector)") + " and keep the handle.",
    "Join it, get the sum out of the Result, print it.",
    "Remove the block comment around the channel part: make " + k("(tx, rx)") + " with "
    + k("channel::unbounded()") + ", clone " + k("tx") + " for a second thread.",
    "Read threads A and B; change A's first sleep so both of B's messages come first.",
    "Join A and B at the end of main.",
    "Challenge: two child threads each with a receiving end; main sends values, drops " + k("tx") + ", joins."],
    "Answer C")
panel("The exercise as handed out", "", outbox("thex_before"))

# ============================================================================== REVIEW SIDE PAGE
b.raw('<div class="chap"><div class="num">Side page · the Module 2 review (5.2.24)</div>'
      "<h1>The review sheet on the notice board</h1>"
      "<p class=\"story\">A study guide for all of Module 2, lessons 2.1 to 2.23, one page per lesson: a summary, the "
      "key takeaways, the key concepts. There is no page for 2.6, the publishing placeholder. The quiz (5.2.25) is "
      "yours.</p></div>")
b.p("What it says in its own words: " + k("cargo publish") + " verifies the package (uncommitted changes, a "
    "rebuild), checks that the version is new, then uploads; crates.io is a single global namespace 'at the time of "
    "recording'; " + k("Eq") + " is needed, for example, for a HashMap key; Send is a marker trait the compiler "
    "implements itself; black_box 'tricks the compiler into believing a value is used in an unpredictable way'; "
    "bounded channels give back pressure, unbounded ones use heap memory until it runs out; channels should flow "
    "'directed acyclic'; and 'proper thread hygiene requires calling .join() on all handles, even if the result is "
    "unused (" + k("let _ = handle.join()") + ")'.")
b.table(["The review sheet says", "The videos and this PC say"], [
    ["cargo format", k("cargo fmt")],
    ["cargo doc noDeps open", k("cargo doc --no-deps --open")],
    ["nvlogger, nvlogger::init()", k("env_logger") + ", " + k("env_logger::init()") + " (the spoken name, written "
     "down by ear)"],
    ["2.11 Traits: a summary about errors", "a copy of the 2.12 summary; the takeaways under it are right"],
    ["the unit test module is 'typically named tests'", "Nathan names it " + k("test") + "; either works"],
    [k("use testing::{splish, splush}"), k("use testing::{splish, sploosh}")],
    ["2.22's last takeaway: '... until a value arrives or the channel'", "cut off; it means: or the channel is "
     "closed"],
])

# ============================================================================== ANSWERS
b.raw('<div class="chap"><div class="num">At the back of the book</div><h1>The walk-throughs</h1>'
      "<p class=\"story\">Nathan's own way through the three exercises, step by step, after you tried them.</p></div>")
panel("Answer A · the testing exercise (video 5.2.18 · 2.18, 8:49)",
      "No main.rs: straight to lib.rs. Pause, do it, come back. Step 1: the config attribute "
      + k("#[cfg(test)]") + " on the test module. Without it the test code is compiled into your library and "
      "shipped ('I don't think anyone's gonna call your private test code... there's no way to'). Step 2: "
      + k("use super::*;") + ". This is one of the three times a " + k("*") + " in a use statement is fine. At the "
      "library root " + k("crate::*") + " would also work, but most test modules sit at the bottom of some other "
      "file, and " + k("super::*") + " always works. Now sploosh and splish are in scope inside the test module, "
      "which has its own namespace.")
b.p("Step 3: " + k("fn test_the_conditions()") + " (no parameters; it could return a Result, he chooses not to): "
    + k("assert_eq!(sploosh(1, 2, 3), 4);") + " " + k("assert_ne!(sploosh(5, 6, 7), 4);") + " "
    + k("assert_eq!(sploosh(-100, 1, 2), 99);") + " (-100 is negative; the others don't matter). " + k("cargo test")
    + "... 'did we forget something?' The " + k("#[test]") + " attribute: the runner skips a function without it. "
    "Then an error, 'missing tokens in macro arguments': he forgot the 99.")
panel("Both slips, on this PC", "", outbox("tex_corners", last=35),
      after="Without the 99 the macro cannot even be expanded. Without " + k("#[test]") + " the run passes with one "
            "test fewer, and only a dead-code warning gives it away.")
b.p("Step 4: " + k("#[test] fn second_test()") + " with " + k("assert!") + ", where you write the boolean: "
    + k("assert!(splish(100, 10) < 0);") + " " + k("assert!(splish(40, 20) > 0);") + " "
    + k("assert!(splish(9, 3) == 0);") + ". Remember the " + k("!") + ". Two tests, both ok. (He notes the next "
    "comment's number should say 5: 'I'll go fix that in the repo'.)")
b.p("Step 5: a " + k("tests") + " directory with " + k("more_tests.rs") + " (more files are possible). Like unit "
    "tests without the module: " + k("#[test] fn integration_test()") + " with the given expression. An "
    "integration test is a separate binary that uses the code as a library, by the <b>library's</b> name, which is "
    "not necessarily the directory's: Cargo.toml says " + k("testing") + ", so " + k("use testing::{sploosh, splish};")
    + " (braces for several).")
panel("Imported by the folder's name instead", "", outbox("tex_corners", first=37))
panel("The finished exercise", "", src("testing_done/src/lib.rs", (15, 56), label="WRITTEN (testing/src/lib.rs, the end)"),
      src("testing_done/tests/more_tests.rs", label="WRITTEN (testing/tests/more_tests.rs)"), outbox("tex_after"),
      after="The more_tests section with its exact binary: " + k("integration_test ... ok") + ". The challenge, a "
            "Criterion benchmark of sploosh(8, 9, 10), is yours.")

panel("Answer B · the logging exercise (video 5.2.20 · 2.20, 7:17)",
      k("main.rs") + " says start in " + k("lib.rs") + ". Pause, do it, come back. Step 1: log is not in the "
      "standard library, so Cargo.toml first: 'doop doop, it's all ready for us' (a commented line to uncomment). "
      + k("use log::{debug, error, info, trace, warn};") + " (copy-paste). rust-analyzer thinks " + k("error")
      + " is something else; it is the macro ('maybe they'll fix that by the time you're going through this'). "
      + k("cargo build --lib") + " builds only the library: fine, with warnings that the imports are unused.")
b.p("Step 2: " + k('debug!("A new Frog has been created");') + ", 'probably one of the easiest exercises'. Step 3: "
    + k('info!("A Frog hopped, it has {} energy left", self.energy);') + ". Build after every step: still warnings, "
    "fewer. Step 4: " + k("warn!") + " the frog will go to sleep, out of energy. Step 5: " + k("error!") + ", a "
    "non-fatal error: the frog is already asleep.")
b.p("Step 6: " + k("trace!") + " the debug form of a default Frog. He believes the macros don't pass their values "
    "through, so an intermediate variable: " + k("let frog = Frog { ... };") + " (now with a semicolon), the trace "
    "line with " + k("{:?}") + " (it takes a reference, like println!), and " + k("frog") + " as the tail. "
    "'Sometimes you have to refactor things just a little bit to log things about them.' No warnings left.")
b.p("main.rs. Step 7: env_logger in Cargo.toml, 'all ready and waiting' (0.9). Step 8: " + k("env_logger::init();")
    + ", no use statement: the idiomatic way to call a library function is through its parent module, and init is "
    "in the root. Step 9: " + k("cargo run") + ": only 'the Frog is already asleep', the default level is error. "
    + k("RUST_LOG=info") + ": infos, the warn, the error. " + k("RUST_LOG=trace") + ": 'a veritable rainbow': the "
    "one-line debug form of the frog, the energy values, the hops, the sleep.")
panel("The finished library and its three runs", "", src("logging_done/src/lib.rs", (1, 52),
                                                          label="WRITTEN (logging/src/lib.rs)"),
      outbox("lex_after"),
      after="The challenge, a " + k("target:") + " on every call naming its function, is yours.")

panel("Answer C · the threads and channels exercise (video 5.2.23 · 2.23, 13:52)",
      "Pause, do it, come back. Two helpers: " + k("sleep_ms") + " (shorter to call; Nathan says it takes a float, "
      "the code says " + k("u64") + ") and " + k("expensive_sum") + ". Step 1: "
      + k("let handle = thread::spawn(move || expensive_sum(my_vector));") + " A closure that captures nothing "
      "needn't be " + k("move") + "; he always writes it, so he never has to come back after a tweak (and this one "
      "captures my_vector). It returns a JoinHandle. main prints a to f every 200 ms; the sum sleeps 500 ms, so "
      "'just about finished' lands between c and d.")
b.p("Step 2: " + k("let result = handle.join();") + ", the whole Result. main does not return a Result, so no "
    + k("?") + "; the old-fashioned way, " + k("let sum = result.unwrap();") + ": it only crashes if the thread "
    "crashed (pretty much out of memory, and then you have other problems). 'The child thread's expensive sum is "
    "20': information in at the start, out at the end, the easy part.")
b.p("Step 3: channels pass values while the threads run. Remove the " + k("/*") + " and " + k("*/") + "; format on "
    "save tidies it. " + k("tx") + "/" + k("rx") + ": transmit (another word for send) and receive. "
    + k("let (tx, rx) = channel::unbounded();") + " destructures the tuple. " + k("let tx2 = tx.clone();")
    + " showed an error at first, not enough information for the channel's type; the file was just not saved. "
    "Once saved, the compiler sees " + k("&str") + " being sent.")
b.p("Step 4: thread A sleeps 0, sends 'Thread A: 1', sleeps 200, sends 'Thread A: 2', and ends. main sleeps 100 "
    "before spawning B, which does the same. Expected A1, B1, A2, B2, and so it was. For both B's first, A's "
    "first sleep must be at least 300 (100 + 200); to be safe even on a busy CPU, 1000. ('Sometimes I hit this "
    "error': every once in a while his " + k("cargo run") + " just crashed, VS Code, the Mac or that Rust version, "
    "he was not sure.) The receiver as an iterator is convenient until the channel closes, which it does by itself "
    "once all senders are gone (both threads end, their senders go out of scope); then the loop finishes. That is "
    "IntoIterator. Other methods look at the channel once without looping forever: see the docs.")
panel("Step 4 before the change", "", outbox("thex_corners", last=15))
b.p("Step 5: he forgot to join A and B: bad hygiene. At the end of main the children are simply killed; here they "
    "had already finished, but any returned values would be lost. " + k("handle_a.join()") + " alone gives a "
    "warning:")
panel("", "", outbox("thex_corners", first=17),
      after="Option 1: " + k(".unwrap()") + " (crash on an error; the value is the unit type, nothing). Option 2, "
            "his: " + k("let _ = handle_a.join();") + ". An underscore says 'I am ignoring this'. Any name starting "
            "with one works (" + k("_ignored_result") + "), but then you usually write just " + k("_") + ".")
panel("The finished exercise", "", src("threads_channels_done/src/main.rs", (18, 99),
                                       label="WRITTEN (threads_channels/src/main.rs, from step 1)"),
      outbox("thex_after"),
      after="B1, B2, then A1, A2. The challenge, two child threads each with a receiving end, main sending, dropping "
            + k("tx") + " and joining, is yours ('So I'll go do the challenge', he says; he means you).")

# ============================================================================== ROAD TODAY
b.raw('<div class="chap"><div class="num">Today\'s road</div><h1>Where the road has changed</h1>'
      "<p class=\"story\">Every place where a run on this PC (Rust 1.96 stable, " + E(NIGHTLY) + " for the "
      "built-in benchmark; edition 2024 for this book's own crates, 2021 for the course's) differs from the "
      "2021 videos.</p></div>")
b.table(["In the video", "Today, on this PC", "Ch"], [
    ["Criterion 0.3 with " + k("html_reports"), "not run: not on this PC (download waits for your word); the "
     "built-in " + k("#[bench]") + " on nightly ran instead", "1"],
    ["multiply, loop, shift: three different times", f"{NS['multiply']}, {NS['loop']}, {NS['shift']} ns: the "
     "optimiser made them the same", "1"],
    [k("black_box") + " from Criterion", k("std::hint::black_box") + ", stable since Rust 1.66", "1"],
    ["env_logger 0.9", "0.11, same code; timestamps in UTC with a " + k("Z"), "2, B"],
    ["the puzzle game prints only log lines", "a leftover " + k('println!("HERE")') + " in the course's puzzles "
     "library prints too, on standard output", "2"],
    ["a child's panic", "the message names the thread's OS id", "3"],
    [k("std::sync::mpsc") + ": 'don't use it'", "crossbeam-based inside since Rust 1.67, same API (one receiver)", "4"],
    [k("pub fn drop<T>(_x: T) {}"), "a " + k("const fn") + " with a " + k("Destruct") + " bound; the doc comment "
     "still shows the one-liner", "4"],
    ["'sometimes I hit this error' (cargo run crashed)", "no crash in any run here", "C"],
])

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the third week</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">Arun's parts were timed on the dyno, every fault went into the logbook, two cooks worked "
      "in one kitchen and plates went through the hatch. 'That's the end of the intermediate concepts,' said "
      "Nathan. 'Next week we build something you can see: a game engine, a window, and cars on the road.'</p></div>")
b.table(["rcnc, stages S3 and S5", "From today"], [
    ["a benchmark of the layer loop (" + k("std::hint::black_box") + "), measured on the real machine's PC", "1"],
    ["a unit test per command, a road test of a 5-layer build", "A"],
    [k("log") + " macros in the machine library (" + k("info!") + " per layer, " + k("warn!") + " on O₂ high, "
     + k("error!") + " on a drive fault); the console binary picks the logger", "2, B"],
    ["the recoater on its own thread; main joins it before the next layer", "3"],
    ["a bounded command channel into the motion thread: the console cannot flood it", "4"],
    ["status back on a second channel, one way only: no circle between console and motion", "4, C"],
])
b.wisdom("Time it before you trust it, write it in the logbook, give each cook a job, wait for them at the table, "
         "and pass the plates one way through a small hatch.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the week</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["benchmark", "a measured run of a piece of code, many times over", "1"],
    ["Criterion", "the benchmark library everybody uses (2021)", "1"],
    [k("[dev-dependencies]"), "libraries only for tests and benchmarks, not in the release", "1"],
    [k("[[bench]]") + ", " + k("harness = false"), "one section per benchmark file / switch off the built-in one", "1"],
    [k("benches/"), "the directory for benchmark files", "1"],
    [k("black_box"), "hides a value from the optimiser so the call is not folded away", "1"],
    ["outlier", "a measurement far from the rest, usually from background load", "1"],
    ["nightly, " + k("#[bench]"), "the daily-build compiler / its built-in benchmark attribute", "1"],
    [k("log"), "the logging interface every library uses: the plumbing", "2"],
    [k("error!") + " " + k("warn!") + " " + k("info!") + " " + k("debug!") + " " + k("trace!"),
     "the five levels, highest priority first", "2"],
    ["log level", "the lowest priority that still goes out", "2"],
    ["target", "who wrote a log line; the module, unless " + k("target:") + " says otherwise", "2"],
    [k("env_logger") + ", " + k("RUST_LOG"), "a simple logger / the variable that sets its level", "2"],
    ["standard error", "the second output stream, where env_logger writes", "2"],
    [k("tracing"), "the framework for spans, context and async logging", "2"],
    ["thread, main thread", "a path of execution / the one every process starts with", "3"],
    ["parallel processing", "work on several CPU cores at the same time", "3"],
    [k("thread::spawn") + ", " + k("JoinHandle"), "start a thread / what you join it with", "3"],
    [k("join"), "wait for a thread; its result, or an error if it panicked", "3"],
    ["context switch", "a core moving from one thread to another: costly", "3"],
    ["async/await", "waiting on many things on one thread", "3"],
    ["channel", "a one-way queue between threads, one type", "4"],
    [k("Send"), "the marker trait: safe to move to another thread", "4"],
    ["bounded, unbounded", "fixed capacity, the sender blocks when full / grows without end", "4"],
    ["back pressure", "a full queue slowing down the producer", "4"],
    ["deadlock", "threads each waiting on the other forever", "4"],
    ["directed acyclic graph", "flows that never come back round in a circle", "4"],
    [k("crossbeam") + ", " + k("std::sync::mpsc"), "the better channels / std's own (one receiver)", "4"],
    [k("tx") + ", " + k("rx"), "the sending (transmit) and receiving ends", "4"],
    ["match guard", k("if") + " after a pattern: the arm only matches when it is true", "4"],
    [k("drop"), "takes a value and does nothing: it is dropped at the end", "4"],
    [k("let _ ="), "I am ignoring this value on purpose", "C"],
])

b.render(HERE / "hatch_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
