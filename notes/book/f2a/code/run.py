"""Compile and run every example of the Module 2 (2.0-2.15) book; save the REAL output as <name>.out.

Usage: python notes/book/f2a/code/run.py [name ...]
Like tools/book_run.py, but threads need more: edition 2024 (today's default) with a few 2021 runs to
show what changed, several runs of one program (thread order changes), release builds, a timeout for
the deadlock, and typed input with pauses. stdout and stderr are merged, so a panic message sits where
it happened. Thread ids in panic messages and timings are the machine's own; nothing is typed by hand.
"""
import pathlib
import re
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))
from book_run import trim_compiler  # noqa: E402

TMP = pathlib.Path(tempfile.mkdtemp())

# name: list of (label, edition, optimise, runs, stdin script [(delay_s, line)], timeout_s)
PLAN = {
    "th_nojoin": [("", "2024", False, 6, None, 20)],
    "th_params": [("", "2024", False, 3, None, 20)],
    "sh_footgun": [("", "2024", False, 1, None, 20)],
    "sh_footgun2021": [("edition 2021, debug", "2021", False, 3, None, 60),
                       ("edition 2021, release", "2021", True, 2, None, 60)],
    "sh_atomic": [("debug", "2024", False, 2, None, 60), ("release", "2024", True, 1, None, 60)],
    "sh_bench": [("debug", "2024", False, 1, None, 60), ("release", "2024", True, 1, None, 60)],
    "sh_deadlock": [("", "2024", False, 1, None, 3)],
    "sh_trylock_local2021": [("edition 2021", "2021", False, 1, None, 20)],
    "ch_jobs": [("", "2024", False, 1, None, 3)],
    "pk_park": [("", "2024", False, 1, [(0.5, "3"), (0.5, "7"), (0.5, "blah"), (0.5, "42"), (0.5, "q")], 20)],
}
SOURCE = {"sh_footgun2021": "sh_footgun", "sh_trylock_local2021": "sh_trylock_local"}


def clean(lines):
    out = []
    for l in lines:
        l = re.sub(r"thread '([^']+)' \(\d+\)", r"thread '\1'", l)
        if l.startswith("note: run with `RUST_BACKTRACE"):
            continue
        out.append(l.rstrip())
    return out


def run_exe(exe, script, timeout):
    p = subprocess.Popen([str(exe)], cwd=HERE, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    if script:
        for delay, line in script:
            time.sleep(delay)
            p.stdin.write(line + "\n")
            p.stdin.flush()
            print(f"      typed {line}")
    try:
        out, _ = p.communicate(timeout=timeout)
        return out.rstrip("\n").splitlines(), None
    except subprocess.TimeoutExpired:
        p.kill()
        out, _ = p.communicate()
        return out.rstrip("\n").splitlines(), f"(still running after {timeout} s: stopped from outside)"


def build(src, edition, opt):
    exe = TMP / f"{src}_{edition}_{int(opt)}.exe"
    args = ["rustc", "--edition", edition, "-A", "dead_code", "-o", str(exe), f"{src}.rs"]
    if opt:
        args.insert(1, "-O")
    c = subprocess.run(args, cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return c.returncode == 0, trim_compiler(c.stderr, f"{src}.rs"), exe


def one(name):
    src = SOURCE.get(name, name)
    out, script_echo, shown = [], [], False
    for label, edition, opt, runs, script, timeout in PLAN.get(name, [("", "2024", False, 1, None, 20)]):
        ok, msg, exe = build(src, edition, opt)
        if label:
            out.append(f"--- {label}:")
        if msg and not shown:
            out += msg
            shown = True
            if ok:
                out.append("--- runs anyway:")
        if not ok:
            continue
        for i in range(runs):
            lines, note = run_exe(exe, script, timeout)
            if runs > 1:
                out.append(f"run {i + 1}:" + ("" if lines else " (nothing)"))
                lines = ["  " + l for l in lines]
            out += lines
            if note:
                out.append(note)
        if script:
            script_echo = [l for _, l in script]
    out = clean(out)
    while out and not out[0].strip():
        out.pop(0)
    if script_echo:
        out.append("(typed: " + ", ".join(script_echo) + ")")
    (HERE / f"{name}.out").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{name:22} {len(out)} lines")


def main(names):
    names = names or sorted({p.stem for p in HERE.glob("*.rs")} | set(SOURCE))
    for n in names:
        one(n)


if __name__ == "__main__":
    main(sys.argv[1:])
