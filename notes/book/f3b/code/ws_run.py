"""Build and run the Book 8 workspace (ws/, Foundations Module 3 lessons 3.6-3.12) offline and save the
REAL output as <name>.out next to this file.

Usage: python notes/book/f3b/code/ws_run.py
Timed programs get a [n.n s] column stamped by this runner's clock when each line arrived (not printed by
the program). Programs that loop forever (the echo server, the channel loops) are stopped by this runner
after a few seconds, like Ctrl+C. Compiler stops come from real builds of the bins in ws/corners; paths are
cut to the file name. ws/big_book.txt is a made-up 3 MB text (the video used a book from the internet); it is
generated here and not kept in git.
"""
import pathlib
import random
import re
import subprocess
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"
DEBUG = WS / "target" / "debug"
RELEASE = WS / "target" / "release"


def save(name, lines):
    (HERE / f"{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"{name:22} {len(lines)} lines")


def cargo(*args):
    return subprocess.run(["cargo", *args, "--offline", "--color", "never"], cwd=WS, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def run(exe, cwd=WS, folder=DEBUG, timeout=60):
    r = subprocess.run([str(folder / f"{exe}.exe")], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout)
    return (r.stdout + r.stderr).rstrip().splitlines()


def once(name, exe, label, cwd=WS, folder=DEBUG):
    save(name, [f"$ {label}"] + run(exe, cwd, folder))


def stamped(name, exe, label, stop_after=None, cwd=WS):
    p = subprocess.Popen([str(DEBUG / f"{exe}.exe")], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding="utf-8", errors="replace")
    t0 = time.time()
    lines = []

    def reader():
        for l in p.stdout:
            lines.append(f"[{time.time() - t0:3.1f} s] {l.rstrip()}")
    th = threading.Thread(target=reader)
    th.start()
    if stop_after:
        try:
            p.wait(timeout=stop_after)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            th.join()
            lines.append(f"[{time.time() - t0:3.1f} s] (stopped here with Ctrl+C: it never ends by itself)")
    else:
        p.wait(timeout=60)
    th.join()
    save(name, [f"$ {label}"] + lines)


def compile_stop(name, args, label, keep_notes=True, first_only=False, max_lines=None):
    r = cargo(*args)
    out, taking = [], False
    for l in r.stderr.splitlines():
        l = l.rstrip()
        if re.match(r"^(error|warning)(\[\w+\])?: ", l) and not re.match(
                r"^(error: aborting|error: could not|warning: `|warning: \d+ warning)", l):
            if out:
                if first_only:
                    break
                out.append("")
            taking = True
        if taking:
            if l == "":
                taking = False
                continue
            if l.lstrip().startswith("help:") or (not keep_notes and l.lstrip().startswith("= note")):
                taking = False
                continue
            if "-->" in l:
                l = re.sub(r"--> .*[\\/]", "--> ", l)
            out.append(l)
    if max_lines and len(out) > max_lines:
        out = out[:max_lines] + ["   ... (rest of the message cut)"]
    save(name, [f"$ {label}"] + out)
    return r


def big_book():
    """About 3 MB of made-up text with blank lines between paragraphs, the same every time (seed 42)."""
    path = WS / "big_book.txt"
    rnd = random.Random(42)
    words = ("the old mechanic opened yard gate and the trucks came in one by one with dust on their "
             "wheels while the radio in bay two played a song about the road to rustpur").split()
    out = []
    while len(out) < 80000:
        for _ in range(rnd.randint(3, 9)):
            out.append(" ".join(rnd.choice(words) for _ in range(rnd.randint(6, 12))))
        out.append("")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    text = path.read_text(encoding="utf-8")
    full = sum(1 for l in text.splitlines() if l.strip())
    save("big_book", [f"big_book.txt: {path.stat().st_size / 1e6:.1f} MB, {len(text.splitlines())} lines, "
                      f"{full} not empty"])


if __name__ == "__main__":
    b = cargo("build", "-q", "--workspace", "--exclude", "corners", "--bins")
    print(b.stderr[-1500:] or "build ok")
    r = cargo("build", "-q", "--release", "-p", "fileio", "--bins")
    print(r.stderr[-800:] or "release build ok")
    E = WS / "errors"
    F = WS / "fileio"

    # 3.6 Handling errors (each program runs inside ws/errors, where the json files are)
    once("open", "open", "cargo run --bin open", E)
    once("kind", "kind", "cargo run --bin kind", E)
    once("question", "question", "cargo run --bin question", E)
    once("two_errors", "two_errors", "cargo run --bin two_errors", E)
    compile_stop("two_errors_parse", ["build", "-p", "corners", "--bin", "two_errors_parse"],
                 "cargo run -p corners --bin two_errors_parse", keep_notes=False)
    once("generic", "generic", "cargo run --bin generic", E)
    once("with_anyhow", "with_anyhow", "cargo run --bin with_anyhow", E)
    once("with_thiserror", "with_thiserror", "cargo run --bin with_thiserror", E)
    once("async_errors", "async_errors", "cargo run --bin async_errors", E)

    # 3.7 File I/O (run inside ws/fileio, so ../big_book.txt is ws/big_book.txt)
    big_book()
    for exe, label in [("sync_lines", "sync_lines"), ("fake_async", "fake_async"), ("fileio", "fileio"),
                       ("six", "six")]:
        once(exe, exe, f"cargo run --bin {label}" if exe != "fileio" else "cargo run", F)
        once(exe + "_release", exe, (f"cargo run --release --bin {label}" if exe != "fileio"
                                     else "cargo run --release"), F, RELEASE)

    # 3.8 Network I/O
    stamped("echo", "net", "cargo run -p net", stop_after=3.6)
    once("weather_text", "weather_text", "cargo run -p weather --bin weather_text")
    once("weather", "weather", "cargo run -p weather")

    # 3.9 Async channels
    stamped("thread_channel", "thread_channel", "cargo run -p channels --bin thread_channel", stop_after=3.6)
    stamped("channels", "channels", "cargo run -p channels", stop_after=3.6)
    once("broadcast", "broadcast", "cargo run -p channels --bin broadcast")

    # 3.10 Shared state
    once("shared", "shared", "cargo run -p shared")
    compile_stop("unwrap_lock", ["build", "-p", "corners", "--bin", "unwrap_lock"],
                 "cargo run -p corners --bin unwrap_lock", keep_notes=False, first_only=True)
    compile_stop("std_across_await", ["build", "-p", "corners", "--bin", "std_across_await"],
                 "cargo run -p corners --bin std_across_await", keep_notes=False, first_only=True, max_lines=19)

    # 3.11 Selecting futures
    stamped("timeout", "timeout", "cargo run -p select --bin timeout")
    stamped("cancel", "cancel", "cargo run -p select --bin cancel")
    firsts = []
    for i in range(1, 11):
        out = run("cancel")
        firsts.append(f"run {i:2}: {out[0]}")
    save("cancel_order", ["$ cargo run -p select --bin cancel   (10 runs, first line of each)"] + firsts)
    stamped("select", "select", "cargo run -p select")
    procs = [subprocess.Popen([str(DEBUG / "select.exe")], cwd=WS, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, encoding="utf-8", errors="replace") for _ in range(8)]
    ends = []
    for i, pr in enumerate(procs, 1):
        out = pr.communicate(timeout=60)[0]
        panic = "all branches are disabled" in out
        ends.append(f"run {i}: {out.count('Received')} messages, "
                    + ("then PANIC: all branches are disabled and there is no else branch" if panic else "then quiet end"))
    save("select_runs", ["$ cargo run -p select   (8 runs side by side, how each one ended)"] + ends)
    stamped("select_else", "select_else", "cargo run -p select --bin select_else")

    # 3.12 Pinning
    once("fib_sync", "fib_sync", "cargo run -p pinning --bin fib_sync")
    compile_stop("fib_async", ["build", "-p", "corners", "--bin", "fib_async"], "cargo run -p corners --bin fib_async")
    once("fib_boxfuture", "fib_boxfuture", "cargo run -p pinning --bin fib_boxfuture")
    once("fib_boxpin", "fib_boxpin", "cargo run -p pinning --bin fib_boxpin")
    compile_stop("unpinned", ["build", "-p", "corners", "--bin", "unpinned"], "cargo run -p corners --bin unpinned",
                 keep_notes=False)
    once("pin_macro", "pin_macro", "cargo run -p pinning --bin pin_macro")
    once("pinning", "pinning", "cargo run -p pinning")
