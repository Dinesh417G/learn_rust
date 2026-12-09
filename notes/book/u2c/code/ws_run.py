"""Run the Book 20 examples (Ultimate Rust 2, lessons 2.17-2.23) and save the REAL output as <name>.out next to
this file. Everything runs offline.

Parts:
  bench     Rust's built-in benchmark on nightly (criterion is not downloaded); the stable refusals (2.17)
  tex       the testing exercise, before and after; three corners (2.18)
  log       the puzzle game with log + env_logger; without init; which stream (2.19)
  lex       the logging exercise, before and after, at three levels (2.20)
  threads   spawn/join, no join, a crashed child, two cores, the kitchen, a non-Send value (2.21)
  channels  the cafeteria twice, back pressure, a deadlock, std's mpsc, drop's source (2.22)
  thex      the threads and channels exercise, before and after; two corners (2.23)

Usage: python notes/book/u2c/code/ws_run.py [part ...]   (no argument: all)
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"
SCRATCH = pathlib.Path(tempfile.gettempdir()) / "book20"
BOOKS = HERE.parents[1]
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def save(name, lines):
    (HERE / f"{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"{name:22} {len(lines)} lines")


SKIP = ("Compiling", "Downloaded", "Downloading", "Updating", "Locking", "Adding", "Blocking", "Fetching",
        "Checking", "Documenting", "Running", "Finished", "Packaging", "Packaged", "Verifying", "Unpacking")


def clean(line):
    line = re.sub(r"\x1b\[[0-9;]*m", "", line).replace("\\\\?\\", "")
    line = line.replace(str(SCRATCH), "<temp>").replace(str(SCRATCH).replace("\\", "/"), "<temp>")
    line = line.replace(str(WS), "ws").replace(str(BOOKS), "notes\\book").replace(str(pathlib.Path.home()), "~")
    return re.sub(r"thread '(\w+)' \(\d+\)", r"thread '\1'", line)


def run(args, cwd=WS, label=None, keep_all=False, env=None, cap=80, timed=False):
    """Run a command; return (exit code, ['$ label', lines..., '(exit code N)'], seconds)."""
    t = time.perf_counter()
    r = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       encoding="utf-8", errors="replace", env=dict(os.environ, **(env or {})))
    secs = time.perf_counter() - t
    rows = [l.rstrip() for l in r.stdout.splitlines()]
    if not keep_all:
        rows = [l for l in rows if l.strip() and not l.lstrip().startswith(SKIP)]
    rows = [clean(l) for l in rows]
    if len(rows) > cap:
        rows = rows[:cap] + [f"... ({len(rows) - cap} more lines)"]
    tail = f"(exit code {r.returncode}" + (f", {secs:.1f} s wall clock)" if timed else ")")
    return r.returncode, [f"$ {label or ' '.join(args)}"] + rows + [tail], secs


def fresh(name):
    d = SCRATCH / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return d


def rustc_corner(name, src, extra=(), edition="2024", cap=40):
    d = fresh(name)
    (d / f"{name}.rs").write_text(src, encoding="utf-8")
    rc, out, _ = run(["rustc", "--edition", edition, *extra, f"{name}.rs"], cwd=d, label=f"rustc {name}.rs", cap=cap)
    if rc == 0:
        exe = d / f"{name}.exe"
        _, o2, _ = run([str(exe)], cwd=d, label=f"{name}")
        out += o2
    return d, ["--- " + f"{name}.rs ---"] + src.strip().splitlines() + [""] + out


def cargo(*a, **kw):
    return run(["cargo", *a, "--offline"], label="cargo " + " ".join(a), **kw)


def copy_crate(src, name):
    d = SCRATCH / name
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(src, d, ignore=shutil.ignore_patterns("target", "Cargo.lock"))
    return d


def shot(path, png, w=1000, h=760):
    prof = pathlib.Path(tempfile.gettempdir()) / "bookkit_edge_shot"
    subprocess.run([EDGE, "--headless", "--disable-gpu", f"--user-data-dir={prof}", "--hide-scrollbars",
                    "--blink-settings=imagesEnabled=false,preferredColorScheme=1", f"--window-size={w},{h}", "--virtual-time-budget=5000",
                    f"--screenshot={png}", pathlib.Path(path).as_uri()], capture_output=True, timeout=90)
    print(f"{png.name:22} {png.stat().st_size} bytes" if png.exists() else f"{png.name}: NO SCREENSHOT")


BUILD_NOISE = ("Compiling", "Blocking", "Locking", "Adding", "Updating", "Downloaded", "Downloading")


def test_run(args, cwd=WS, label=None, env=None, cap=120):
    """Like run(), but keeps blank lines and cargo's section lines (Running, Doc-tests)."""
    rc, out, s = run(args, cwd=cwd, label=label, keep_all=True, env=env, cap=cap)
    out = [l for l in out if not l.lstrip().startswith(BUILD_NOISE)]
    # squeeze runs of blank lines to one
    rows = []
    for l in out:
        if not l.strip() and rows and not rows[-1].strip():
            continue
        rows.append(l)
    rows = [re.sub(r"-[0-9a-f]{16}(\.exe)?", r"-<hash>\1", l) for l in rows]
    rows = [re.sub(r"finished in \d+\.\d+s", "finished in 0.00s", l) for l in rows]
    rows = [re.sub(r"Finished `(\w+)` profile \[(.*?)\] target\(s\) in [\d.]+m?s", r"Finished `\1` profile [\2] target(s) in 0.5s", l) for l in rows]
    return rc, out if False else rows, s


def corner_crate(name, files, deps="", edition="2024"):
    """A scratch cargo package (offline) with the given files {relative path: text}."""
    d = fresh(name)
    (d / "Cargo.toml").write_text(f'[package]\nname = "{name}"\nversion = "0.1.0"\nedition = "{edition}"\n\n'
                                  f'[dependencies]\n{deps}\n\n[workspace]\n', encoding="utf-8")
    for rel, text in files.items():
        p = d / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return d


PUZZLES = str((WS / "puzzles").as_posix())


def note_file(rel, label=None):
    p = WS / rel
    return ["--- " + (label or rel) + " ---"] + p.read_text(encoding="utf-8").rstrip().splitlines()


def standalone(name, rel_dir):
    """Build-and-run helper for the walk-through packages that sit outside the workspace."""
    return WS / rel_dir


# ------------------------------------------------------------------------------------------------ 2.17 benchmarks
def part_bench():
    _, out, _ = run(["cargo", "+nightly", "bench", "--offline", "-p", "snuggle_bench"], label="cargo +nightly bench -p snuggle_bench", cap=40)
    save("bench_nightly", out)
    _, out, _ = run(["cargo", "+nightly", "bench", "--offline", "-p", "snuggle_bench"], label="cargo +nightly bench -p snuggle_bench   (again)", cap=40)
    save("bench_nightly2", out)
    _, out, _ = run(["cargo", "bench", "--offline", "-p", "snuggle_bench"], label="cargo bench -p snuggle_bench   (stable)", cap=20)
    save("bench_stable", out)
    _, out, _ = run(["cargo", "bench", "--offline", "-p", "hello"], label="cargo bench -p hello   (the course's file, no criterion here)", cap=24)
    save("bench_hello", out)
    _, out, _ = run(["rustc", "+nightly", "--version"], label="rustc +nightly --version")
    _, out2, _ = run(["rustc", "--version"], label="rustc --version")
    save("bench_versions", out + out2)


# ------------------------------------------------------------------------------------------------ 2.18 testing exercise
def part_tex():
    _, out, _ = test_run(["cargo", "test", "--offline", "-p", "testing"], label="cargo test   (the exercise as handed out)")
    save("tex_before", out)
    d = WS / "testing_done"
    _, out, _ = test_run(["cargo", "test", "--offline"], cwd=d, label="cargo test   (walk-through done)")
    save("tex_after", out)
    rows = []
    base = (d / "src" / "lib.rs").read_text(encoding="utf-8")
    c = copy_crate(d, "testing_corner")
    lib = c / "src" / "lib.rs"
    lib.write_text(base.replace("assert_eq!(sploosh(-100, 1, 2), 99);", "assert_eq!(sploosh(-100, 1, 2));"), encoding="utf-8")
    _, out, _ = test_run(["cargo", "test", "--offline", "--lib"], cwd=c, label="cargo test --lib   (the 99 left out)", cap=30)
    rows += out + [""]
    lib.write_text(base.replace("    #[test]\n    fn test_the_conditions", "    fn test_the_conditions"), encoding="utf-8")
    _, out, _ = test_run(["cargo", "test", "--offline", "--lib"], cwd=c, label="cargo test --lib   (#[test] forgotten on the first function)", cap=30)
    rows += out + [""]
    lib.write_text(base, encoding="utf-8")
    t = c / "tests" / "more_tests.rs"
    t.write_text(t.read_text(encoding="utf-8").replace("use testing::", "use testing_done::"), encoding="utf-8")
    _, out, _ = test_run(["cargo", "test", "--offline", "--test", "more_tests"], cwd=c,
                         label="cargo test --test more_tests   (imported by the folder's name)", cap=30)
    rows += out
    save("tex_corners", rows)


# ------------------------------------------------------------------------------------------------ 2.19 logging
def part_log():
    cargo("build", "-q", "-p", "puzzle_game")
    exe = str(WS / "target" / "debug" / "puzzle_game.exe")
    rows = []
    _, out, _ = run([exe], label="cargo run   (RUST_LOG not set)", env={"RUST_LOG": ""})
    rows += out + [""]
    _, out, _ = run([exe], label="RUST_LOG=info cargo run", env={"RUST_LOG": "info"})
    rows += out
    save("log_game", rows)
    # the same program without env_logger::init(): the plumbing with no tap
    c = copy_crate(WS / "puzzle_game", "puzzle_game_noinit")
    toml = c / "Cargo.toml"
    toml.write_text(toml.read_text(encoding="utf-8").replace('path = "../puzzles"', f'path = "{(WS / "puzzles").as_posix()}"')
                    + "\n[workspace]\n", encoding="utf-8")
    m = c / "src" / "main.rs"
    m.write_text(m.read_text(encoding="utf-8").replace("    env_logger::init();\n", ""), encoding="utf-8")
    _, out, _ = run(["cargo", "run", "-q", "--offline"], cwd=c, label="RUST_LOG=info cargo run   (env_logger::init() removed)",
                    env={"RUST_LOG": "info"}, keep_all=True)
    save("log_noinit", out)
    # stdout or stderr? env_logger writes to standard error
    r = subprocess.run([exe], env=dict(os.environ, RUST_LOG="info"), capture_output=True, text=True)
    save("log_streams", ["$ RUST_LOG=info puzzle_game   (the two streams read separately)",
                         f"standard output: {len(r.stdout.splitlines())} line(s): " + " | ".join(r.stdout.split()),
                         f"standard error : {len(r.stderr.splitlines())} line(s)"])


# ------------------------------------------------------------------------------------------------ 2.20 logging exercise
def part_lex():
    _, out, _ = run(["cargo", "run", "-q", "--offline", "-p", "frogger"], label="cargo run   (the exercise as handed out)", keep_all=True)
    save("lex_before", out)
    d = WS / "logging_done"
    run(["cargo", "build", "-q", "--offline"], cwd=d)
    exe = str(d / "target" / "debug" / "frogger.exe")
    rows = []
    for lvl in ("", "info", "trace"):
        _, out, _ = run([exe], cwd=d, label=(f"RUST_LOG={lvl} cargo run" if lvl else "cargo run"), env={"RUST_LOG": lvl})
        rows += out + [""]
    save("lex_after", rows[:-1])


# ------------------------------------------------------------------------------------------------ 2.21 multithreading
def part_threads():
    for b in ("spawn", "no_join", "crashed_dad"):
        _, out, _ = cargo("run", "-q", "-p", "threads", "--bin", b)
        save(f"threads_{b}", out)
    _, out, _ = cargo("run", "-q", "--release", "-p", "threads", "--bin", "two_cores")
    save("threads_two_cores", out)
    cargo("build", "-q", "-p", "kitchen")
    _, out, _ = run([str(WS / "target" / "debug" / "kitchen.exe")], label="RUST_LOG=info cargo run   (kitchen)",
                    env={"RUST_LOG": "info"}, timed=True)
    save("threads_kitchen", out)
    src = ("use std::rc::Rc;\nuse std::thread;\n\nfn main() {\n    let recipe = Rc::new(String::from(\"spaghetti\"));\n"
           "    let handle = thread::spawn(move || println!(\"cooking {recipe}\"));\n    handle.join().unwrap();\n}\n")
    _, out = rustc_corner("not_send", src)
    save("threads_not_send", out)


# ------------------------------------------------------------------------------------------------ 2.22 channels
def part_channels():
    cargo("build", "-q", "-p", "cafeteria")
    exe = str(WS / "target" / "debug" / "cafeteria.exe")
    rows = []
    for n in (1, 2):
        _, out, _ = run([exe], label=f"cargo run   (cafeteria, run {n})")
        rows += out + [""]
    save("chan_cafeteria", rows[:-1])
    for b in ("bounded", "deadlock", "std_mpsc"):
        _, out, _ = cargo("run", "-q", "-p", "channels", "--bin", b, timed=(b == "deadlock"))
        save(f"chan_{b}", out)
    src = ("use std::sync::mpsc;\n\nfn main() {\n    let (tx, rx) = mpsc::channel::<&str>();\n    let rx2 = rx.clone();\n"
           "    drop((tx, rx2));\n}\n")
    _, out = rustc_corner("mpsc_clone", src)
    save("chan_mpsc_clone", out)
    core = pathlib.Path(subprocess.run(["rustc", "--print", "sysroot"], capture_output=True, text=True).stdout.strip())
    mem = core / "lib" / "rustlib" / "src" / "rust" / "library" / "core" / "src" / "mem" / "mod.rs"
    rows = mem.read_text(encoding="utf-8").splitlines()
    i = next(n for n, l in enumerate(rows) if l.startswith("pub const fn drop<T>"))
    j = next(n for n, l in enumerate(rows) if "/// This function is not magic" in l)
    save("chan_drop_source", ["--- library/core/src/mem/mod.rs (this PC's Rust source) ---"]
         + [f"{n + 1:>4} | {rows[n]}" for n in range(j, j + 5)] + ["     ..."]
         + [f"{n + 1:>4} | {rows[n]}" for n in range(i - 4, i + 5)])


# ------------------------------------------------------------------------------------------------ 2.23 threads exercise
def part_thex():
    _, out, _ = cargo("run", "-q", "-p", "threads_channels")
    save("thex_before", out)
    d = WS / "threads_channels_done"
    run(["cargo", "build", "-q", "--offline"], cwd=d)
    _, out, _ = run(["cargo", "run", "-q", "--offline"], cwd=d, label="cargo run   (walk-through done)")
    save("thex_after", out)
    base = (d / "src" / "main.rs").read_text(encoding="utf-8")
    c = copy_crate(d, "thex_corner")
    m = c / "src" / "main.rs"
    m.write_text(base.replace("sleep_ms(1000);", "sleep_ms(0);"), encoding="utf-8")
    _, out, _ = run(["cargo", "run", "-q", "--offline"], cwd=c, label="cargo run   (step 4 before the change: Thread A sleeps 0)")
    rows = out + [""]
    m.write_text(base.replace("let _ = handle_a.join();", "handle_a.join();"), encoding="utf-8")
    _, out, _ = run(["cargo", "build", "--offline"], cwd=c, label="cargo build   (handle_a.join(); with nothing done to its Result)", cap=24)
    rows += out
    save("thex_corners", rows)


PARTS = {"bench": part_bench, "tex": part_tex, "log": part_log, "lex": part_lex, "threads": part_threads,
         "channels": part_channels, "thex": part_thex}

if __name__ == "__main__":
    for p in (sys.argv[1:] or PARTS):
        print(f"--- {p}")
        PARTS[p]()
