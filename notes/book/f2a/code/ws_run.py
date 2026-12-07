"""Run the crate workspace (ws/: users = 2.10 RwLock + once_cell, dash = 2.12 DashMap) offline and save
the REAL output as ws_<name>.out.

Usage: python notes/book/f2a/code/ws_run.py
users reads names from the keyboard: the script types them with pauses and stamps each output line with
the second it arrived (the [n.n s] column is the runner's clock, not the program's output).
"""
import pathlib
import subprocess
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"


def save(name, lines):
    (HERE / f"ws_{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"ws_{name:10} {len(lines)} lines")


def build():
    r = subprocess.run(["cargo", "build", "--offline", "-q"], cwd=WS, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    print(r.stderr[-2000:] or "build ok")


def users(binary="users"):
    exe = WS / "target" / "debug" / f"{binary}.exe"
    p = subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding="utf-8", errors="replace")
    t0 = time.time()
    lines = []

    def reader():
        for l in p.stdout:
            lines.append(f"[{time.time() - t0:4.1f} s] {l.rstrip()}")
    th = threading.Thread(target=reader)
    th.start()
    for delay, name in [(1.0, "Herbert"), (3.5, "Fred"), (3.5, "q")]:
        time.sleep(delay)
        lines.append(f"[{time.time() - t0:4.1f} s] (typed {name})")
        p.stdin.write(name + "\n")
        p.stdin.flush()
    p.wait(timeout=20)
    th.join()
    label = "cargo run -p users" + ("" if binary == "users" else f" --bin {binary}")
    save("users" if binary == "users" else f"users_{binary}", [f"$ {label}"] + lines)


def dash():
    exe = WS / "target" / "debug" / "dash.exe"
    r = subprocess.run([str(exe)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    out = r.stdout.strip()
    entries = out.count(":")
    save("dash", ["$ cargo run -p dash", out[:260] + " ...", f"(one line of {len(out)} characters, {entries} entries)"])
    r = subprocess.run([str(WS / "target" / "debug" / "count.exe")], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120)
    save("count", ["$ cargo run -p dash --bin count"] + r.stdout.strip().splitlines())


if __name__ == "__main__":
    build()
    users()
    users("fixed")
    dash()
    import os
    save("cores", [f"this PC: {os.cpu_count()} logical cores (Python os.cpu_count)"])
