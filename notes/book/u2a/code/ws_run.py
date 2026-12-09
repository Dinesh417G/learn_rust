"""Run the Book 18 examples (Ultimate Rust 2, Modules 1-2 part 1) and save the REAL output as <name>.out next to
this file. Everything runs offline.

Parts:
  fmt        cargo fmt on the idiomatic exercise; the lesson's messy struct and enum; blank lines (2.1, 2.2)
  clippy     the idiomatic exercise: Clippy's warnings, the cleaned answer, the challenge hint (2.2)
  lints      the four kinds of Clippy warning; allow attribute; how many lints today (2.1)
  docs       cargo doc on the docs exercise, the answer, private items, the puzzles library; screenshots (2.3, 2.4)
  publish    the package list and a publish dry run (2.5)
  iter       chain, lazy, the three flavours, drain; the corners (2.7)
  closures   borrow, move, clone, Fn / FnMut / FnOnce; the corners (2.8)
  ex         the closures & iterators exercise, before and after (2.9)

Usage: python notes/book/u2a/code/ws_run.py [part ...]   (no argument: all)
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
SCRATCH = pathlib.Path(tempfile.gettempdir()) / "book18"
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


# ------------------------------------------------------------------------------------------------ 2.1 / 2.2 fmt
MESSY = """struct Cat{name:String,age:u8}
enum Mood
{
Happy,
        Grumpy,
  Sleepy
}



fn main(){let c=Cat{name:String::from("Frodo"),age:3};
let m=Mood::Sleepy;
match m{Mood::Happy=>println!("{} purrs",c.name),Mood::Grumpy=>println!("{} hisses",c.name),Mood::Sleepy=>println!("{} ({}) naps",c.name,c.age)}}
"""


def part_fmt():
    out = []
    d = copy_crate(WS / "idiomatic", "fmt_idiomatic")
    src = (d / "src" / "main.rs").read_text(encoding="utf-8").splitlines()
    out += ["--- idiomatic/src/main.rs before (lines 12-23) ---"] + src[11:23]
    _, o, _ = run(["cargo", "fmt"], cwd=d, label="cargo fmt")
    out += [""] + o
    after = (d / "src" / "main.rs").read_text(encoding="utf-8").splitlines()
    out += ["--- after cargo fmt (from line 12) ---"] + after[11:]
    save("fmt_idiomatic", out)

    out = []
    d = fresh("fmt_cat")
    (d / "Cargo.toml").write_text('[package]\nname = "fmt_cat"\nversion = "0.1.0"\nedition = "2024"\n', encoding="utf-8")
    (d / "src").mkdir()
    (d / "src" / "main.rs").write_text(MESSY, encoding="utf-8")
    out += ["--- src/main.rs before ---"] + MESSY.rstrip("\n").splitlines()
    _, o, _ = run(["cargo", "fmt"], cwd=d, label="cargo fmt")
    out += [""] + o
    out += ["--- after cargo fmt ---"] + (d / "src" / "main.rs").read_text(encoding="utf-8").rstrip("\n").splitlines()
    _, o, _ = run(["cargo", "run", "--offline", "-q"], cwd=d, label="cargo run -q")
    out += [""] + o
    # rustfmt does not check that the code compiles
    (d / "src" / "main.rs").write_text("fn main(){let x:i32=\"five\";println!(\"{}\",x)}\n", encoding="utf-8")
    out += ["", "--- src/main.rs (does not compile) ---", (d / "src" / "main.rs").read_text(encoding="utf-8").rstrip()]
    _, o, _ = run(["cargo", "fmt"], cwd=d, label="cargo fmt")
    out += o + ["--- after cargo fmt ---"] + (d / "src" / "main.rs").read_text(encoding="utf-8").rstrip("\n").splitlines()
    _, o, _ = run(["cargo", "build", "--offline", "-q"], cwd=d, label="cargo build -q", cap=12)
    out += o
    save("fmt_cat", out)


# ------------------------------------------------------------------------------------------------ 2.2 clippy
def part_clippy():
    out = []
    d = copy_crate(WS / "idiomatic", "clippy_idiomatic")
    run(["cargo", "fmt"], cwd=d)
    _, o, _ = run(["cargo", "clippy", "--offline"], cwd=d, label="cargo clippy   (after cargo fmt)", cap=140)
    out += o
    save("clippy_idiomatic", out)
    warn = [l for l in o if l.startswith(("warning", "error"))]
    save("clippy_idiomatic_heads", warn)

    _, o, _ = cargo("clippy", "-p", "idiomatic_done")
    out = o
    _, o, _ = cargo("run", "-q", "-p", "idiomatic_done")
    out += [""] + o
    _, o, _ = cargo("test", "-q", "-p", "idiomatic_done")
    out += [""] + o
    _, o, _ = cargo("clippy", "--all-targets", "-p", "idiomatic_done", cap=30)
    out += [""] + o
    save("clippy_done", out)


# ------------------------------------------------------------------------------------------------ 2.1 lints
def part_lints():
    _, o, _ = cargo("clippy", "-p", "lints", cap=160)
    save("lints_clippy", o)
    _, o, _ = cargo("run", "-q", "-p", "lints")
    save("lints_run", o)
    _, o, _ = run(["cargo", "clippy", "--offline", "-p", "lints", "--", "-W", "clippy::nursery"],
                  label="cargo clippy -p lints -- -W clippy::nursery", cap=200)
    extra = [l for l in o if l.startswith(("warning", "error")) or "clippy::" in l]
    save("lints_nursery", o[:1] + extra + o[-1:])
    _, o, _ = run(["cargo", "clippy", "--offline", "-p", "lints", "--", "-W", "clippy::needless_collect"],
                  label="cargo clippy -p lints -- -W clippy::needless_collect", cap=200)
    i = next(k for k, l in enumerate(o) if l.startswith("warning: avoid using"))
    save("lints_collect", o[:1] + o[i:i + 8])
    # how many lints today
    r = subprocess.run(["clippy-driver", "-W", "help"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    rows = re.findall(r"^\s*clippy::([a-z0-9-]+)\s+(allow|warn|deny|forbid)\s", r.stdout, re.M)
    lints = dict(rows)
    on = [n for n, lv in lints.items() if lv in ("warn", "deny")]
    deny = [n for n, lv in lints.items() if lv == "deny"]
    groups = re.findall(r"^\s*clippy::(correctness|suspicious|style|complexity|perf|pedantic|restriction|nursery|"
                        r"cargo)\s+(\S.*)$", r.stdout, re.M)
    v = subprocess.run(["cargo", "clippy", "--version"], capture_output=True, text=True).stdout.strip()
    lines = [f"$ cargo clippy --version", v, "$ clippy-driver -W help   (count of the clippy:: lint rows)",
             f"{len(lints)} Clippy lints listed",
             f"{len(on)} of them on by default (warn or deny); {len(deny)} deny (an error)",
             f"{len(lints) - len(on)} allow by default (pedantic, restriction, nursery, cargo groups)", "groups:"]
    for g, members in groups:
        lines.append(f"  clippy::{g}: {len(members.split(','))} lints")
    save("lints_count", lines)


# ------------------------------------------------------------------------------------------------ 2.3 / 2.4 docs
def part_docs():
    out = []
    for p in ("docs", "docs_done", "puzzles"):
        _, o, _ = cargo("doc", "--no-deps", "-p", p, cap=30)
        out += o + [""]
    save("docs_build", out)
    doc = WS / "target" / "doc"
    shot(doc / "docs" / "index.html", HERE / "docs_before.png", h=520)
    shot(doc / "docs" / "struct.Pumpkin.html", HERE / "docs_before_struct.png", h=560)
    shot(doc / "docs_done" / "index.html", HERE / "docs_index.png", h=600)
    shot(doc / "docs_done" / "struct.Pumpkin.html", HERE / "docs_struct.png", h=900)
    shot(doc / "docs_done" / "constant.BURNT_ORANGE.html", HERE / "docs_const.png", h=420)
    shot(doc / "puzzles" / "constant.PUZZLE_PIECES.html", HERE / "docs_puzzle.png", h=520)
    shot(doc / "puzzles" / "struct.Puzzle.html", HERE / "docs_puzzle_struct.png", h=900)
    files = sorted(p.name for p in (doc / "docs_done").iterdir())
    save("docs_files", ["$ dir target/doc/docs_done"] + files)
    # the challenge: private items
    _, o, _ = cargo("doc", "--no-deps", "-p", "docs_done", "--document-private-items", cap=30)
    has = (doc / "docs_done" / "enum.PrivateEnum.html").exists()
    save("docs_private", o + [f"target/doc/docs_done/enum.PrivateEnum.html exists: {has}"])
    shot(doc / "docs_done" / "index.html", HERE / "docs_private.png", h=640)
    # corners: square brackets from a pasted page, a broken intra-doc link, a header first
    d = fresh("doc_corner")
    (d / "Cargo.toml").write_text('[package]\nname = "doc_corner"\nversion = "0.1.0"\nedition = "2024"\n',
                                  encoding="utf-8")
    (d / "src").mkdir()
    lib = ("//! A pumpkin is a squash.[1] Cooks love it.[2]\n\n"
           "/// # History\n///\n/// Big orange thing, see [Pumpkins].\npub struct Pumpkin;\n")
    (d / "src" / "lib.rs").write_text(lib, encoding="utf-8")
    _, o, _ = run(["cargo", "doc", "--no-deps", "--offline"], cwd=d, label="cargo doc --no-deps", cap=40)
    save("docs_corner", ["--- src/lib.rs ---"] + lib.rstrip().splitlines() + [""] + o)
    shot(d / "target" / "doc" / "doc_corner" / "index.html", HERE / "docs_corner.png", h=520)


# ------------------------------------------------------------------------------------------------ 2.5 publish
def part_publish():
    d = copy_crate(WS / "docs_done", "pumpkin_patch_demo")
    toml = d / "Cargo.toml"
    toml.write_text("""[package]
name = "pumpkin_patch_demo"
version = "0.1.0"
edition = "2021"
description = "Big orange things (a dry-run demo, never published)"
homepage = "https://example.com/pumpkin_patch_demo"
repository = "https://example.com/pumpkin_patch_demo"
readme = "README.md"
keywords = ["pumpkin", "docs", "demo"]
categories = ["game-engines"]
license = "MIT OR Apache-2.0"

[dependencies]
""", encoding="utf-8")
    (d / "README.md").write_text("# pumpkin_patch_demo\n\nBig orange things.\n", encoding="utf-8")
    out = ["--- Cargo.toml ---"] + toml.read_text(encoding="utf-8").rstrip().splitlines() + [""]
    _, o, _ = run(["cargo", "package", "--list", "--allow-dirty", "--offline"], cwd=d,
                  label="cargo package --list --allow-dirty", keep_all=True)
    out += o + [""]
    _, o, _ = run(["cargo", "publish", "--dry-run", "--allow-dirty", "--offline"], cwd=d,
                  label="cargo publish --dry-run --allow-dirty", keep_all=True, cap=40)
    out += o + [""]
    _, o, _ = run(["cargo", "package", "--allow-dirty", "--offline"], cwd=d,
                  label="cargo package --allow-dirty", keep_all=True, cap=40)
    out += o
    save("publish_dry", out)
    # keywords: more than five
    t = toml.read_text(encoding="utf-8").replace('keywords = ["pumpkin", "docs", "demo"]',
                                                 'keywords = ["a", "b", "c", "d", "e", "f"]')
    toml.write_text(t, encoding="utf-8")
    _, o, _ = run(["cargo", "package", "--allow-dirty", "--offline"], cwd=d,
                  label="cargo package --allow-dirty   (six keywords)", keep_all=True, cap=40)
    save("publish_keywords", o)
    # the uncommitted-changes check: a git repo, one commit, one change
    t = toml.read_text(encoding="utf-8").replace('keywords = ["a", "b", "c", "d", "e", "f"]',
                                                 'keywords = ["pumpkin", "docs", "demo"]')
    toml.write_text(t, encoding="utf-8")
    env = {"GIT_AUTHOR_NAME": "demo", "GIT_AUTHOR_EMAIL": "demo@example.com", "GIT_COMMITTER_NAME": "demo",
           "GIT_COMMITTER_EMAIL": "demo@example.com"}
    for a in (["git", "init", "-q"], ["git", "add", "-A"], ["git", "commit", "-q", "-m", "first"]):
        run(a, cwd=d, env=env)
    lib = d / "src" / "lib.rs"
    lib.write_text(lib.read_text(encoding="utf-8") + "\n/// A new line nobody committed.\npub const SEEDS: i32 = 500;\n",
                   encoding="utf-8")
    _, o, _ = run(["cargo", "package", "--offline"], cwd=d, label="cargo package   (git repo, src/lib.rs changed)",
                  keep_all=True, cap=20)
    save("publish_dirty", o)


# ------------------------------------------------------------------------------------------------ 2.7 iterators
SUM_CORNER = """
fn total() -> impl std::fmt::Display {
    let v = vec![6, 7, 8];
    v.into_iter().map(|x| x * 3).sum()
}

fn main() {
    println!("{}", total());
}
"""
GONE_CORNER = """
fn main() {
    let v = vec![6, 7, 8];
    for num in v {
        println!("{}", num);
    }
    println!("{:?}", v);
}
"""
COLLECT_CORNER = """
fn main() {
    let v = vec![6, 7, 8];
    let all = v.into_iter().map(|x| x * 3).collect();
    println!("{:?}", all);
}
"""


def part_iter():
    for b in ("chain", "lazy", "flavours"):
        _, o, _ = cargo("run", "-q", "-p", "iterators", "--bin", b, cap=40)
        save(f"iter_{b}", o)
    out = []
    for name, src in (("gone", GONE_CORNER), ("sum_infer", SUM_CORNER), ("collect_infer", COLLECT_CORNER)):
        _, o = rustc_corner(name, src, cap=44)
        out += o + [""]
    save("iter_corners", out)


# ------------------------------------------------------------------------------------------------ 2.8 closures
OUTLIVE = """
fn make_printer() -> impl Fn() {
    let s = String::from("strawberry");
    || println!("{}", s)
}

fn main() {
    let f = make_printer();
    f();
}
"""
MOVED = """
fn main() {
    let s = String::from("strawberry");
    let f = move || println!("{}", s);
    f();
    println!("{}", s);
}
"""


def part_closures():
    for b in ("capture", "traits"):
        _, o, _ = cargo("run", "-q", "-p", "closures", "--bin", b, cap=40)
        save(f"closures_{b}", o)
    out = []
    for name, src in (("outlive", OUTLIVE), ("moved", MOVED)):
        _, o = rustc_corner(name, src, cap=26)
        out += o + [""]
    save("closures_corners", out)


# ------------------------------------------------------------------------------------------------ 2.9 exercise
def part_ex():
    _, o, _ = cargo("run", "-q", "-p", "closures_iterators")
    save("ex_before", o)
    _, o, _ = cargo("run", "-q", "-p", "closures_iterators_done")
    save("ex_after", o)
    _, o, _ = cargo("clippy", "-p", "closures_iterators_done", cap=30)
    save("ex_clippy", o)


PARTS = {"fmt": part_fmt, "clippy": part_clippy, "lints": part_lints, "docs": part_docs, "publish": part_publish,
         "iter": part_iter, "closures": part_closures, "ex": part_ex}

if __name__ == "__main__":
    SCRATCH.mkdir(exist_ok=True)
    for p in sys.argv[1:] or PARTS:
        PARTS[p]()
