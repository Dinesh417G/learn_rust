"""Build and run the Book 13 workspace (ws/, Foundations Module 5 lessons 5.0-5.4) offline and save the REAL output
as <name>.out next to this file. Network runs start the real server and collector binaries on 127.0.0.1:9004 and
stamp every line with the seconds since the run started.

Usage: python notes/book/f5a/code/ws_run.py [shared|net ...]   (no argument: all)
"""
import os
import pathlib
import re
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"
DEBUG = WS / "target" / "debug"


def save(name, lines):
    (HERE / f"{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"{name:22} {len(lines)} lines")


def cargo(*args):
    return subprocess.run(["cargo", *args, "--offline", "--color", "never"], cwd=WS, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def run(exe, show_code=False, timeout=60):
    e = dict(os.environ)
    e.pop("RUST_BACKTRACE", None)
    r = subprocess.run([str(DEBUG / f"{exe}.exe")], cwd=WS, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding="utf-8", errors="replace", timeout=timeout, env=e)
    out = r.stdout.rstrip().splitlines()  # one pipe: lines keep the order the program wrote them
    out = [re.sub(r"thread 'main' \(\d+\)", "thread 'main'", l) for l in out]
    if show_code or r.returncode:
        code = r.returncode & 0xFFFFFFFF
        out.append(f"(exit code {code}" + (f" = 0x{code:X})" if code > 255 else ")"))
    return out


def once(name, exe, label, **kw):
    save(name, [f"$ {label}"] + run(exe, **kw))


def compile_stop(name, args, label, first_only=True, max_lines=None, keep_help=False):
    r = cargo(*args)
    out, taking = [], False
    for l in r.stderr.splitlines():
        l = l.rstrip()
        if re.match(r"^(error|warning)(\[\w+\])?: ", l) and not re.match(
                r"^(error: aborting|error: could not|warning: `|warning: \d+ warning|warning: .*generated \d+ warning)", l):
            if out:
                if first_only:
                    break
                out.append("")
            taking = True
        if taking:
            if l == "" or (l.lstrip().startswith("= help:") and not keep_help) or (l.lstrip().startswith("help:") and not keep_help):
                if l == "":
                    taking = False
                continue
            if "-->" in l:
                l = re.sub(r"--> .*[\\/]", "--> ", l)
            out.append(l)
    if max_lines and len(out) > max_lines:
        out = out[:max_lines] + ["   ... (rest of the message cut)"]
    save(name, [f"$ {label}"] + out)


def build(*pkgs):
    args = ["build", "-q"]
    for p in pkgs:
        args += ["-p", p]
    r = cargo(*args, "--bins")
    print(r.stderr[-800:] or f"build {pkgs} ok")


# ------------------------------------------------------------------------------------------------ 4.6 traits
def corner(name, binname, keep=False, mx=None):
    compile_stop(name, ["build", "-p", "corners", "--bin", binname], f"cargo run -p corners --bin {binname}",
                 keep_help=keep, max_lines=mx)



def tidy(line):
    return re.sub(r"thread '(\w+)' \(\d+\)", r"thread '\1'", line.rstrip())


def duo(name, label, server_at, collector_bin, collector_at, stop_at, keep=None):
    """Start the server and a collector at the given seconds, stop both at stop_at, merge their lines by time."""
    import threading
    t0 = time.time()
    lines, procs = [], []

    def start(who, exe):
        e = dict(os.environ)
        e.pop("RUST_BACKTRACE", None)
        p = subprocess.Popen([str(DEBUG / f"{exe}.exe")], cwd=WS, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, encoding="utf-8", errors="replace", env=e)
        procs.append(p)

        def pump():
            for l in p.stdout:
                lines.append((time.time() - t0, who, tidy(l)))
        threading.Thread(target=pump, daemon=True).start()

    events = sorted([(server_at, "server", "server"), (collector_at, "collector", collector_bin)])
    for at, who, exe in events:
        if at is None:
            continue
        while time.time() - t0 < at:
            time.sleep(0.02)
        lines.append((time.time() - t0, who, f"--- {who} started ---"))
        start(who, exe)
    while time.time() - t0 < stop_at:
        time.sleep(0.02)
    for p in procs:
        p.kill()
    time.sleep(0.3)
    lines.sort(key=lambda x: x[0])
    out = [f"{t:5.2f}s {who:9} | {l}" for t, who, l in lines if l.strip()]
    if keep and len(out) > keep:
        out = out[:keep] + [f"   ... ({len(out) - keep} more lines)"]
    save(name, [f"$ {label}   (run started at unix time {int(t0)})"] + out)


# ------------------------------------------------------------------------------------------------ 5.1 shared data
def shared_part():
    build("shared_data")
    r = cargo("test", "-p", "shared_data", "--lib")
    save("sd_test", ["$ cargo test -p shared_data"] + [l for l in r.stdout.splitlines() if l.startswith(("running", "test "))])
    once("sd_frame", "show_frame", "cargo run -p shared_data --bin show_frame")


# ------------------------------------------------------------------------------------------------ 5.2-5.4 network
def net_part():
    build("server", "collector")
    once("cl_mk1_alone", "mk1", "cargo run -p collector --bin mk1   (no server running)")
    duo("net_mk1", "server first, then collector mk1, stopped after 4 s", 0, "mk1", 0.8, 4.0, keep=16)
    for mk in ("mk2", "mk3", "mk4"):
        duo(f"net_{mk}", f"collector {mk} first, the server joins at 6.0 s", 6.0, mk, 0, 8.6, keep=34)


# ------------------------------------------------------------------------------------------------ 5.3-5.5 size and memory
def size_part():
    r = cargo("build", "--release", "-p", "collector", "-p", "server")
    if r.returncode:
        print(r.stdout[-2000:]); raise SystemExit("release build failed")
    rel = WS / "target" / "release"
    lines = ["$ cargo build --release -p collector -p server   (no size settings in Cargo.toml)"]
    for exe in ("mk1", "mk2", "mk3", "mk4", "server"):
        lines.append(f"{exe + '.exe':12} {(rel / (exe + '.exe')).stat().st_size:>9,} bytes")
    srv = subprocess.Popen([str(rel / "server.exe")], cwd=WS, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    col = subprocess.Popen([str(rel / "mk4.exe")], cwd=WS, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(5)
    lines.append("$ tasklist (both running 5 s, release build)")
    for name, p in (("server.exe", srv), ("mk4.exe", col)):
        t = subprocess.run(["tasklist", "/FI", f"PID eq {p.pid}", "/FO", "CSV", "/NH"], capture_output=True, text=True)
        mem = t.stdout.strip().split('","')[-1].rstrip('"')
        lines.append(f"{name:12} {mem:>9} memory in use")
    col.kill(); srv.kill()
    save("size", lines)


# ------------------------------------------------------------------------------------------------ 5.4 corners
def corners_part():
    corner("cr_bare_q", "bare_q")
    corner("cr_moved", "moved")


PARTS = {"shared": shared_part, "net": net_part, "size": size_part, "corners": corners_part}

if __name__ == "__main__":
    for part in (sys.argv[1:] or list(PARTS)):
        PARTS[part]()
