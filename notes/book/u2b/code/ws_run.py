"""Run the Book 19 examples (Ultimate Rust 2, lessons 2.10-2.16) and save the REAL output as <name>.out next to
this file. Everything runs offline.

Parts:
  traits   Debug, Clone, Copy, Default, PartialEq/Eq, From/Into; the corners (2.10)
  tex      the traits exercise, before and after; two corners (2.11)
  errors   PuzzleError by hand and with thiserror; #[non_exhaustive] from another crate (2.12)
  handle   if let / match / unwrap_or / ?, the three crashes, anyhow with context (2.13)
  eex      the errors exercise, before and after; two corners (2.14)
  tests    unit, integration and doc tests; a failure; fail-fast; a binary test; the doc page (2.15, 2.16)

Usage: python notes/book/u2b/code/ws_run.py [part ...]   (no argument: all)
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
SCRATCH = pathlib.Path(tempfile.gettempdir()) / "book19"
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


# ------------------------------------------------------------------------------------------------ 2.10 traits
def part_traits():
    for b in ("derive", "default", "equal", "convert"):
        _, out, _ = cargo("run", "-q", "-p", "fittings", "--bin", b)
        save(f"traits_{b}", out)
    rows = []
    for name, src in [
        ("copy_no_clone", "#[derive(Copy, Debug)]\nenum PuzzleType {\n    Jigsaw,\n}\n\nfn main() {\n    println!(\"{:?}\", PuzzleType::Jigsaw);\n}\n"),
        ("eq_float", "#[derive(PartialEq, Eq)]\nstruct Piece {\n    width_mm: f64,\n}\n\nfn main() {\n    let a = Piece { width_mm: 1.5 };\n    println!(\"{}\", a == a);\n}\n"),
        ("default_enum", "#[derive(Default, Debug)]\nenum Cake {\n    Chocolate,\n    Spice,\n}\n\nfn main() {\n    println!(\"{:?}\", Cake::default());\n}\n"),
        ("default_enum_today", "#[derive(Default, Debug)]\nenum Cake {\n    #[default]\n    Chocolate,\n    Spice,\n}\n\nfn main() {\n    println!(\"{:?}\", Cake::default());\n    let _ = Cake::Spice;\n}\n"),
        ("moved_puzzle", "struct Puzzle {\n    name: String,\n}\n\nimpl From<Puzzle> for String {\n    fn from(p: Puzzle) -> Self {\n        p.name\n    }\n}\n\nfn show<T: Into<String>>(s: T) {\n    println!(\"{}\", s.into());\n}\n\nfn main() {\n    let puzzle = Puzzle { name: \"Forest Lake\".into() };\n    show(puzzle);\n    show(puzzle);\n}\n"),
    ]:
        _, out = rustc_corner(name, src)
        rows += out + [""]
    save("traits_corners", rows)


# ------------------------------------------------------------------------------------------------ 2.11 traits exercise
def part_tex():
    d = copy_crate(WS / "traits", "traits_ex")
    (d / "Cargo.toml").write_text((d / "Cargo.toml").read_text(encoding="utf-8") + "\n[workspace]\n", encoding="utf-8")
    _, out, _ = run(["cargo", "run", "-q", "--offline"], cwd=d, label="cargo run   (the exercise as handed out)", cap=30)
    save("tex_before", out)
    _, out, _ = cargo("run", "-q", "-p", "traits_done")
    save("tex_after", out)
    rows = []
    # the trailing comma after ..Default::default()
    src = ("#[derive(Debug, Default)]\nstruct Party {\n    at_restaurant: bool,\n    num_people: u8,\n}\n\n"
           "fn main() {\n    let p = Party {\n        num_people: 35,\n        ..Default::default(),\n    };\n    println!(\"{:?}\", p);\n}\n")
    _, out = rustc_corner("update_comma", src)
    rows += out + [""]
    # comparing parties before Cake is PartialEq
    src = ("enum Cake {\n    Chocolate,\n    MapleBacon,\n}\n\nstruct Party {\n    cake: Cake,\n}\n\n"
           "impl PartialEq for Party {\n    fn eq(&self, other: &Self) -> bool {\n        self.cake == other.cake\n    }\n}\n\n"
           "fn main() {\n    let a = Party { cake: Cake::MapleBacon };\n    let b = Party { cake: Cake::Chocolate };\n    println!(\"{}\", a == b);\n}\n")
    _, out = rustc_corner("cake_not_eq", src)
    rows += out
    save("tex_corners", rows)


# ------------------------------------------------------------------------------------------------ 2.12 creating errors
def part_errors():
    for b in ("manual", "derived"):
        _, out, _ = cargo("run", "-q", "-p", "faults", "--bin", b)
        save(f"errors_{b}", out)
    # #[non_exhaustive] seen from another crate
    main = ("use puzzles::PuzzleError;\n\nfn describe(e: &PuzzleError) -> &'static str {\n    match e {\n"
            "        PuzzleError::WontFit(_) => \"wont fit\",\n        PuzzleError::MissingPiece => \"missing\",\n    }\n}\n\n"
            "fn main() {\n    println!(\"{}\", describe(&PuzzleError::MissingPiece));\n}\n")
    d = corner_crate("downstream", {"src/main.rs": main}, deps=f'puzzles = {{ path = "{PUZZLES}" }}')
    _, out, _ = run(["cargo", "run", "-q", "--offline"], cwd=d, label="cargo run   (a match in ANOTHER crate, no wildcard)", cap=30)
    rows = ["--- src/main.rs ---"] + main.strip().splitlines() + [""] + out + [""]
    main2 = main.replace("        PuzzleError::MissingPiece => \"missing\",\n", "        PuzzleError::MissingPiece => \"missing\",\n        _ => \"some other puzzle error\",\n")
    (d / "src" / "main.rs").write_text(main2, encoding="utf-8")
    _, out, _ = run(["cargo", "run", "-q", "--offline"], cwd=d, label="cargo run   (with the wildcard arm)", cap=30)
    rows += out
    save("errors_nonexhaustive", rows)


# ------------------------------------------------------------------------------------------------ 2.13 handling errors
def part_handle():
    d = fresh("handle")
    cargo("build", "-q", "-p", "faults")
    exe = WS / "target" / "debug"
    _, out, _ = run([str(exe / "handle.exe")], cwd=d, label="handle   (no saved_score.txt, no poem.txt)")
    save("handle_run", out)
    rows = []
    for how in ("panic", "expect", "unwrap"):
        _, out, _ = run([str(exe / "crash.exe"), how], cwd=d, label=f"crash {how}")
        rows += out + [""]
    _, out, _ = run([str(exe / "crash.exe"), "expect"], cwd=d, label="crash expect   (RUST_BACKTRACE=1)",
                    env={"RUST_BACKTRACE": "1"}, cap=14)
    rows += out
    save("handle_crash", rows)
    # anyhow: the lecture's puzzle game, run in an empty folder, then with a puzzle.dat
    cargo("build", "-q", "-p", "puzzle_game", "--bin", "lecture")
    lec = str(exe / "lecture.exe")
    rows = []
    _, out, _ = run([lec], cwd=d, label="lecture   (no puzzle.dat here)")
    rows += out + [""]
    (d / "puzzle.dat").write_text("this is a puzzle\n", encoding="utf-8")
    _, out, _ = run([lec], cwd=d, label="lecture   (puzzle.dat present)")
    rows += out + [""]
    (d / "puzzle.dat").unlink()
    _, out, _ = run([lec], cwd=d, label="lecture   (no puzzle.dat, RUST_BACKTRACE=1)", env={"RUST_BACKTRACE": "1"}, cap=16)
    rows += out
    save("handle_anyhow", rows)


# ------------------------------------------------------------------------------------------------ 2.14 errors exercise
def part_eex():
    d = copy_crate(WS / "errors", "errors_ex")
    (d / "Cargo.toml").write_text((d / "Cargo.toml").read_text(encoding="utf-8") + "\n[workspace]\n", encoding="utf-8")
    _, out, _ = run(["cargo", "build", "--lib", "--offline"], cwd=d, label="cargo build --lib   (as handed out)", cap=24)
    save("eex_before", out)
    _, out, _ = run(["cargo", "build", "-q", "--offline", "-p", "aquarium_done", "--lib"], label="cargo build --lib   (DolphinError written)")
    _, out2, _ = cargo("run", "-q", "-p", "aquarium_done")
    save("eex_after", out + [""] + out2)
    rows = []
    done = (WS / "errors_done" / "src" / "main.rs").read_text(encoding="utf-8")
    d = copy_crate(WS / "errors_done", "errors_corner")
    (d / "Cargo.toml").write_text((d / "Cargo.toml").read_text(encoding="utf-8") + "\n[workspace]\n", encoding="utf-8")
    m = d / "src" / "main.rs"
    m.write_text(done.replace("responses.push(dolphin.flip()?);", "responses.push(dolphin.flip());"), encoding="utf-8")
    _, out, _ = run(["cargo", "build", "-q", "--offline"], cwd=d, label="cargo build   (the ? left off flip())", cap=24)
    rows += out + [""]
    m.write_text(done.replace("Result<Vec<String>>", "Result<Vec<String>"), encoding="utf-8")
    _, out, _ = run(["cargo", "build", "-q", "--offline"], cwd=d, label="cargo build   (one > missing)", cap=24)
    rows += out
    save("eex_corners", rows)


# ------------------------------------------------------------------------------------------------ 2.15 / 2.16 tests
def part_tests():
    _, out, _ = test_run(["cargo", "test", "--offline", "-p", "hello"], label="cargo test")
    save("tests_hello", out)
    _, out, _ = test_run(["cargo", "test", "--offline", "-p", "hello", "--no-run"], label="cargo test --no-run")
    save("tests_norun", out)
    _, out, _ = test_run(["cargo", "test", "--offline", "-p", "hello", "--lib", "bunny"], label="cargo test --lib bunny")
    save("tests_filter", out)
    # the failure: "four" cannot be parsed
    d = copy_crate(WS / "hello", "hello_four")
    (d / "Cargo.toml").write_text((d / "Cargo.toml").read_text(encoding="utf-8") + "\n[workspace]\n", encoding="utf-8")
    lib = d / "src" / "lib.rs"
    lib.write_text(lib.read_text(encoding="utf-8").replace('"4".parse()?', '"four".parse()?'), encoding="utf-8")
    _, out, _ = test_run(["cargo", "test", "--offline"], cwd=d, label='cargo test   ("4" changed to "four")')
    save("tests_fail", out)
    _, out, _ = test_run(["cargo", "test", "--offline", "--no-fail-fast"], cwd=d, label="cargo test --no-fail-fast")
    save("tests_nofailfast", out)
    # testing the binary from outside: std::process::Command (our addition, not in the video's code)
    d = copy_crate(WS / "hello", "hello_bin")
    (d / "Cargo.toml").write_text((d / "Cargo.toml").read_text(encoding="utf-8") + "\n[workspace]\n", encoding="utf-8")
    (d / "src" / "main.rs").write_text('fn main() {\n    println!("{} bunnies", hello::snuggle(5));\n}\n', encoding="utf-8")
    t = ('use std::process::Command;\n\n#[test]\nfn the_binary_prints_forty() {\n'
         '    let out = Command::new(env!("CARGO_BIN_EXE_hello")).output().unwrap();\n'
         '    assert!(out.status.success());\n'
         '    assert_eq!(String::from_utf8_lossy(&out.stdout), "40 bunnies\\n");\n}\n')
    (d / "tests" / "run_binary.rs").write_text(t, encoding="utf-8")
    _, out, _ = test_run(["cargo", "test", "--offline", "--test", "run_binary"], cwd=d, label="cargo test --test run_binary")
    save("tests_binary", ["--- src/main.rs ---"] + (d / "src" / "main.rs").read_text().strip().splitlines()
         + ["", "--- tests/run_binary.rs ---"] + t.strip().splitlines() + [""] + out)
    # the doc page: the hidden `# use` line does not show
    _, out, _ = cargo("doc", "-p", "hello", "--no-deps")
    page = WS / "target" / "doc" / "hello" / "fn.snuggle.html"
    shot(page, HERE / "tests_doc.png", w=900, h=560)


PARTS = {"traits": part_traits, "tex": part_tex, "errors": part_errors, "handle": part_handle, "eex": part_eex,
         "tests": part_tests}

if __name__ == "__main__":
    for p in (sys.argv[1:] or PARTS):
        print(f"--- {p}")
        PARTS[p]()
