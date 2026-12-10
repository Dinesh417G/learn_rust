"""Build and run the Book 29 code (webinar 7.2.1 Fearless Concurrency with Rust, Herbert Wolverson, 2024-08-27).
There is no course repo for this webinar: every program is typed from the slides (grabbed from the video) and
saved as <name>.out next to this file with its REAL output.

ws/src/bin/*.rs   the slide programs that build (package `crew`, edition 2024, rayon/dashmap/crossbeam/parking_lot)
corners/*.rs      the slide programs that must NOT build, compiled one by one with rustc (std only)
cpp/hello8.cpp    the slide's C++ program, built with MSVC cl.exe (Build Tools 2022)

Usage: python notes/book/w2/code/ws_run.py [road|hello|count|own|locks|arc|free|chan|heavy ...]   (no argument: all)
"""
import os
import pathlib
import re
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"
CORNERS = HERE / "corners"
CPP = HERE / "cpp"
ANSI = re.compile(r"\x1b\[[0-9;]*m")
VCVARS = r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"


def save(name, lines):
    (HERE / f"{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"{name:22} {len(lines)} lines", flush=True)


def clean(t):
    return ANSI.sub("", t).replace("\r", "")


def env_of(extra=None):
    e = {k: v for k, v in os.environ.items() if k not in ("RUST_LOG", "RUST_BACKTRACE")}
    e.update(extra or {})
    return e


def cargo(*args, cwd=WS):
    return subprocess.run(["cargo", *args, "--offline", "--color", "never"], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", env=env_of())


def built():
    for p in ([], ["--release"]):
        r = cargo("build", *p)
        if r.returncode:
            print(r.stderr[-3000:])
            raise SystemExit("build failed")
    return r


def errors_of(stderr, keep_help=False, max_lines=None):
    out, taking = [], False
    for l in clean(stderr).splitlines():
        l = l.rstrip()
        if re.match(r"^(error|warning)(\[\w+\])?: ", l) and not re.match(
                r"^(error: aborting|error: could not|warning: `|warning: \d+ warning)", l):
            if out:
                out.append("")
            taking = True
        if taking:
            if l == "" or (not keep_help and l.lstrip().startswith("help:")):
                taking = False
                continue
            l = re.sub(r"--> .*[\\/]", "--> ", l)
            out.append(l)
    if max_lines and len(out) > max_lines:
        out = out[:max_lines] + ["   ... (rest of the message cut)"]
    return out


def exe(name, profile="debug"):
    return WS / "target" / profile / f"{name}.exe"


def run(name, profile="debug", timeout=600, stdout_file=None):
    t = time.perf_counter()
    if stdout_file:
        with open(stdout_file, "w", encoding="utf-8") as f:
            r = subprocess.run([str(exe(name, profile))], cwd=WS, stdout=f, stderr=subprocess.PIPE, text=True,
                               encoding="utf-8", errors="replace", timeout=timeout, env=env_of())
        text = r.stderr
    else:
        r = subprocess.run([str(exe(name, profile))], cwd=WS, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, encoding="utf-8", errors="replace", timeout=timeout, env=env_of())
        text = r.stdout
    secs = time.perf_counter() - t
    lines = ["  " + l for l in clean(text).rstrip().splitlines()]
    if r.returncode:
        lines.append(f"  (exit code {r.returncode} = 0x{r.returncode & 0xFFFFFFFF:08X})")
    return lines, secs


def runs(name, profile, n, header):
    out = []
    for i in range(1, n + 1):
        lines, _ = run(name, profile)
        out += [f"{header} run {i}:".strip()] + lines
    return out


# ---------------------------------------------------------------- road: C++, the corners, the editor's hints
def part_road():
    # The C++ slide: build with cl.exe, run 20 times, count the runs with a torn line.
    bat = CPP / "build.bat"
    bat.write_text(f'@call "{VCVARS}" >nul\r\n@cl /nologo /EHsc /O2 hello8.cpp /Fe:hello8.exe\r\n', encoding="ascii")
    r = subprocess.run(["cmd", "/c", str(bat)], cwd=CPP, capture_output=True, text=True, errors="replace")
    vbat = CPP / "ver.bat"
    vbat.write_text(f'@call "{VCVARS}" >nul\r\n@echo MSVC %VCToolsVersion%\r\n', encoding="ascii")
    ver = subprocess.run(["cmd", "/c", str(vbat)], cwd=CPP, capture_output=True, text=True,
                         errors="replace").stdout.strip()
    vbat.unlink()
    out = ["$ cl /nologo /EHsc /O2 hello8.cpp", "  " + (r.stdout.strip() or "(built)"), f"  ({ver})", ""]
    good = re.compile(r"^Hello World\d$")
    torn, shown = 0, 0
    for i in range(1, 21):
        p = subprocess.run([str(CPP / "hello8.exe")], cwd=CPP, capture_output=True, text=True)
        lines = p.stdout.replace("\r", "").rstrip("\n").split("\n")
        bad = len(lines) != 8 or not all(good.match(l) for l in lines)
        torn += bad
        if bad and shown < 2:
            shown += 1
            out += [f"run {i} (torn):"] + ["  " + l for l in lines] + [""]
    out.append(f"runs with a torn or merged line: {torn} of 20")
    save("cpp_hello8", out)
    for f in ("hello8.exe", "hello8.obj", "build.bat"):
        (CPP / f).unlink(missing_ok=True)

    # The Rust version of the same program, 20 runs.
    built()
    good_r = re.compile(r"^Hello World\d$")
    torn, orders = 0, []
    for i in range(20):
        p = subprocess.run([str(exe("hello8"))], cwd=WS, capture_output=True, text=True)
        lines = p.stdout.replace("\r", "").rstrip("\n").split("\n")
        torn += len(lines) != 8 or not all(good_r.match(l) for l in lines)
        orders.append("".join(l[-1] for l in lines))
    out = ["Rust, 8 threads, 20 runs:", f"  runs with a torn line: {torn} of 20",
           f"  order of the digits, first 6 runs: {' '.join(orders[:6])}",
           f"  different orders seen in 20 runs: {len(set(orders))}"]
    save("rust_hello8", out)

    # The corners: each slide program that must not build, compiled alone.
    tgt = WS / "target" / "corners"
    tgt.mkdir(parents=True, exist_ok=True)
    for src in sorted(CORNERS.glob("*.rs")):
        r = subprocess.run(["rustc", "--edition", "2024", "--color", "never", "-o", str(tgt / (src.stem + ".exe")),
                            src.name], cwd=CORNERS, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        lines = [f"$ rustc --edition 2024 {src.name}"]
        lines += errors_of(r.stderr, keep_help=True, max_lines=40) if r.returncode else ["  (it builds)"]
        save("corner_" + src.stem, lines)


# ---------------------------------------------------------------- hello: order, the race
def part_hello():
    built()
    first = {"Hello World": 0, "Hello Thread": 0}
    for _ in range(200):
        p = subprocess.run([str(exe("hello_thread"))], cwd=WS, capture_output=True, text=True)
        first[p.stdout.splitlines()[0]] += 1
    lines, _ = run("hello_thread")
    save("hello_thread", ["one run:"] + lines + ["", "which line came first, 200 runs:"] +
         [f"  {k:13} {v}" for k, v in first.items()])
    save("race_unsafe", runs("race_unsafe", "debug", 5, "debug") + runs("race_unsafe", "release", 3, "release"))


# ---------------------------------------------------------------- count: four ways to count to 8,000,000
def part_count():
    built()
    lines, _ = run("count_static")
    save("count_static", lines)
    out = []
    for name in ("count_return", "count_scope", "count_rayon"):
        for prof in ("debug", "release"):
            for i in (1, 2):
                lines, _ = run(name, prof)
                out.append(f"{name:13} {prof:7} run {i}: " + " ".join(l.strip() for l in lines))
    save("count_timing", out)


# ---------------------------------------------------------------- own: move, drop, borrow, mutex, poison, deadlock
def part_own():
    built()
    for name in ("drop_move", "borrow_scope", "mutex", "poison", "poison_pl", "poison_recover", "deadlock_try"):
        lines, _ = run(name)
        save(name, lines)
    # The deadlock: it builds, it runs, it never ends. Killed after 3 s.
    p = subprocess.Popen([str(exe("deadlock"))], cwd=WS, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True)
    try:
        p.wait(timeout=3)
        status = f"(ended by itself, exit code {p.returncode})"
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait()
        status = "(still waiting after 3 s; killed by the runner)"
    text = p.stdout.read()
    save("deadlock", ["  " + l for l in text.replace("\r", "").rstrip().splitlines()] + [f"  {status}"])
    r = cargo("build", "--bin", "poison")
    r = cargo("check", "--bin", "poison")
    save("poison_warning", errors_of(r.stderr, keep_help=True) or ["(no warning)"])


# ---------------------------------------------------------------- locks: RwLock, interior mutability
def part_locks():
    built()
    lines, _ = run("rw_vs_mutex", "release")
    save("rw_vs_mutex", lines)
    for name in ("rwlock", "complex_thing", "multipart"):
        lines, _ = run(name)
        save(name, lines)


# ---------------------------------------------------------------- arc
def part_arc():
    built()
    lines, _ = run("arc_drop")
    save("arc_drop", lines)
    lines, _ = run("arc_clone_cost", "release")
    save("arc_clone_cost", lines)


# ---------------------------------------------------------------- free: lock-free structures
def part_free():
    built()
    lines, _ = run("lockfree")
    save("lockfree", lines)


# ---------------------------------------------------------------- chan: channels
def part_chan():
    built()
    save("channel_demo", runs("channel_demo", "debug", 3, ""))
    for name in ("actor", "channel_close", "select", "bounded"):
        lines, _ = run(name)
        save(name, lines)


# ---------------------------------------------------------------- heavy: timings and counts
def part_heavy():
    built()
    lines, _ = run("par_sort", "release")
    save("par_sort", lines)
    lines, _ = run("many_threads", "release")
    save("many_threads", lines)
    sink = HERE / "stdout_lock.txt"
    out = []
    for i in (1, 2):
        lines, _ = run("stdout_lock", "release", stdout_file=sink)
        out += [f"run {i} (stdout to a file):"] + lines
    n = sum(1 for _ in open(sink, encoding="utf-8"))
    out.append(f"lines in the file: {n:,}")
    sink.unlink()
    save("stdout_lock", out)
    # Threads Windows gives a program that spawns none.
    out = []
    for prof in ("debug", "release"):
        p = subprocess.Popen([str(exe("thread_count", prof))], cwd=WS, stdout=subprocess.PIPE, text=True)
        first = p.stdout.readline().strip()
        second = p.stdout.readline().strip()
        time.sleep(1.0)
        pid = first.split()[1]
        cnt = subprocess.run(["powershell", "-NoProfile", "-Command", f"(Get-Process -Id {pid}).Threads.Count"],
                             capture_output=True, text=True).stdout.strip()
        p.wait()
        out += [f"{prof}: {first}, {second}", f"  threads Windows counts in it: {cnt}"]
    save("thread_count", out)


PARTS = {"road": part_road, "hello": part_hello, "count": part_count, "own": part_own, "locks": part_locks,
         "arc": part_arc, "free": part_free, "chan": part_chan, "heavy": part_heavy}

if __name__ == "__main__":
    for p in sys.argv[1:] or PARTS:
        print(f"== {p}", flush=True)
        PARTS[p]()
