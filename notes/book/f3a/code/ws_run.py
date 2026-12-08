"""Build and run the Book 7 workspace (ws/, Foundations Module 3 lessons 3.0-3.5) offline and save the
REAL output as <name>.out next to this file.

Usage: python notes/book/f3a/code/ws_run.py
Some programs run several times (the order of async jobs changes from run to run); timed programs get a
[n.n s] column stamped by this runner's clock when each line arrived (not printed by the program).
Compiler stops come from real builds of the bins in ws/corners; paths are cut to the file name.
"""
import pathlib
import re
import subprocess
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"
EXE = WS / "target" / "debug"


def save(name, lines):
    (HERE / f"{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"{name:22} {len(lines)} lines")


def cargo(*args):
    return subprocess.run(["cargo", *args, "--offline", "--color", "never"], cwd=WS, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def run(exe):
    r = subprocess.run([str(EXE / f"{exe}.exe")], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=60)
    return (r.stdout + r.stderr).rstrip().splitlines()


def once(name, exe, label):
    save(name, [f"$ {label}"] + run(exe))


def stamped(name, exe, label):
    p = subprocess.Popen([str(EXE / f"{exe}.exe")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace")
    t0 = time.time()
    lines = []

    def reader():
        for l in p.stdout:
            lines.append(f"[{time.time() - t0:3.1f} s] {l.rstrip()}")
    th = threading.Thread(target=reader)
    th.start()
    p.wait(timeout=60)
    th.join()
    save(name, [f"$ {label}"] + lines)


def compile_stop(name, args, label, keep_notes=True, first_only=False):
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
    save(name, [f"$ {label}"] + out)
    return r


if __name__ == "__main__":
    b = cargo("build", "-q", "-p", "hello_async", "-p", "hello_tokio", "-p", "tokio_futures", "-p", "blocking", "-p", "async_tests")
    print(b.stderr[-1500:] or "build ok")

    # 3.1 Hello async/await (futures crate)
    once("hello_async", "hello_async", "cargo run -p hello_async")
    compile_stop("no_run_build", ["build", "-p", "corners", "--bin", "no_run"], "cargo run -p corners --bin no_run")
    save("no_run", ["$ (the same program, running)"] + run("no_run"))
    compile_stop("await_in_main", ["build", "-p", "corners", "--bin", "await_in_main"],
                 "cargo run -p corners --bin await_in_main")
    compile_stop("join_no_call", ["build", "-p", "corners", "--bin", "join_no_call"],
                 "cargo run -p corners --bin join_no_call", first_only=True)

    # 3.2 Getting started with Tokio
    once("builder", "builder", "cargo run -p hello_tokio --bin builder")
    once("multi", "multi", "cargo run -p hello_tokio --bin multi")
    once("hello_tokio", "hello_tokio", "cargo run -p hello_tokio")
    once("flavor", "flavor", "cargo run -p hello_tokio --bin flavor")

    # 3.3 Tokio futures: join, spawn, yield
    once("tokio_futures", "tokio_futures", "cargo run -p tokio_futures")
    runs = []
    for i in range(1, 9):
        out = run("spawn_free")
        ticks = sum(1 for l in out if l.startswith("tick"))
        runs.append(f"run {i}: {' | '.join(out[:2])}{' ...' if len(out) > 2 else ''}  ({ticks} ticks)")
    save("spawn_free", ["$ cargo run -p tokio_futures --bin spawn_free   (8 runs, first lines shown)"] + runs)
    stamped("spawn_slow", "spawn_slow", "cargo run -p tokio_futures --bin spawn_slow")
    for exe, label in [("join_noyield", "many threads, no yield"), ("join_noyield_one", "one thread, no yield"),
                       ("join_yield", "many threads, yield_now"), ("join_yield_one", "one thread, yield_now")]:
        out = run(exe)
        order = " ".join(l.split(":")[0].replace("ticker ", "") for l in out if l.startswith("ticker"))
        save(exe, [f"$ cargo run -p tokio_futures --bin {exe}   ({label})"] + out[:1]
             + [f"order of the 20 ticks, by ticker: {order}"] + out[-1:])

    # 3.4 Blocking tasks
    stamped("thread_sleep", "thread_sleep", "cargo run -p blocking --bin thread_sleep")
    stamped("tokio_sleep", "tokio_sleep", "cargo run -p blocking --bin tokio_sleep")
    stamped("spawn_blocking", "blocking", "cargo run -p blocking")

    # 3.5 Unit testing Tokio
    t = cargo("test", "-p", "async_tests")
    lines = [l for l in t.stdout.splitlines() if l.startswith(("running", "test ")) and "Doc-tests" not in l]
    save("async_tests", ["$ cargo test -p async_tests"] + lines[:6])
    compile_stop("test_await", ["test", "-p", "corners", "--bin", "test_await", "--no-run"],
                 "cargo test -p corners --bin test_await")
    compile_stop("test_typo", ["test", "-p", "corners", "--bin", "test_typo", "--no-run"],
                 "cargo test -p corners --bin test_typo")
