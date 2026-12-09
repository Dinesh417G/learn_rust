"""Build and run the Book 14 workspace (ws/, Foundations Module 5 lessons 5.5-5.8) and save the REAL output as
<name>.out next to this file. The web run starts the real server (SQLite + Axum on 127.0.0.1:3000, collectors on
127.0.0.1:9004) and two real collectors, asks the API over HTTP and takes headless Edge screenshots of the pages.

Usage: python notes/book/f5b/code/ws_run.py [proto|corner|uuid|web|size ...]   (no argument: all)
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




import json
import shutil
import tempfile
import threading
import urllib.request

SERVER_DIR = WS / "server"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def tidy(line):
    return re.sub(r"thread '(\w+)' \(\d+\)", r"thread '\1'", line.rstrip())


class Proc:
    """A running program whose output lines are collected with the seconds since T0."""
    def __init__(self, who, exe, cwd, t0, lines):
        e = dict(os.environ)
        e.pop("RUST_BACKTRACE", None)
        self.p = subprocess.Popen([str(exe)], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                  encoding="utf-8", errors="replace", env=e)
        lines.append((time.time() - t0, who, f"--- {who} started ---"))

        def pump():
            for l in self.p.stdout:
                lines.append((time.time() - t0, who, tidy(l)))
        threading.Thread(target=pump, daemon=True).start()

    def kill(self):
        self.p.kill()


def get(path):
    with urllib.request.urlopen("http://127.0.0.1:3000" + path, timeout=10) as r:
        return r.read().decode("utf-8")


def shot(url, png, w=1000, h=820):
    prof = pathlib.Path(tempfile.gettempdir()) / "bookkit_edge_shot"
    subprocess.run([EDGE, "--headless", "--disable-gpu", f"--user-data-dir={prof}", "--hide-scrollbars",
                    f"--window-size={w},{h}", "--virtual-time-budget=8000", f"--screenshot={png}", url],
                   capture_output=True, timeout=90)


def fmt(lines, t0_unix=None):
    lines = sorted(lines, key=lambda x: x[0])
    return [f"{t:5.2f}s {who:11} | {l}" for t, who, l in lines if l.strip()]


# ------------------------------------------------------------------------------------------------ 2.5.9 protocol
def proto_part():
    build("shared_data", "compare")
    r = cargo("test", "-p", "shared_data", "--lib")
    save("sd_test", ["$ cargo test -p shared_data"] + [l for l in r.stdout.splitlines() if l.startswith(("running", "test "))])
    once("sd_frame", "show_frame", "cargo run -p shared_data --bin show_frame")
    once("compare", "compare", "cargo run -p compare")


def corner_part():
    compile_stop("cr_bincode3", ["build", "-p", "corner_bincode3"], "cargo build   (bincode = \"3\", what cargo add picks today)")


# ------------------------------------------------------------------------------------------------ 2.5.6 the id
def uuid_part():
    build("collector")
    d = pathlib.Path(tempfile.mkdtemp(prefix="collector_a_"))
    out = []
    for run_no in (1, 2):
        out.append(f"$ cargo run -p collector   (run {run_no} {'in an empty folder' if run_no == 1 else 'in the same folder'}; stopped after 2 s, no server)")
        p = subprocess.Popen([str(DEBUG / "collector.exe")], cwd=d, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, encoding="utf-8", errors="replace")
        time.sleep(2)
        p.kill()
        out += [tidy(l) for l in p.stdout.read().splitlines()[:1]]
        out.append(f"files in the folder: {sorted(x.name for x in d.iterdir())}")
    out.append(f"$ type uuid")
    out.append((d / "uuid").read_text())
    save("uuid", out)
    shutil.rmtree(d, ignore_errors=True)


# ------------------------------------------------------------------------------------------------ 2.5.7-2.5.8 the web run
def web_part():
    build("server", "collector")
    for f in SERVER_DIR.glob("collection.db*"):
        f.unlink()
    setup = []
    for args in (["database", "create"], ["migrate", "run"]):
        r = subprocess.run(["sqlx", *args], cwd=SERVER_DIR, capture_output=True, text=True, encoding="utf-8")
        setup += [f"$ sqlx {' '.join(args)}"] + (r.stdout + r.stderr).strip().splitlines()
    setup.append("files: " + ", ".join(sorted(f.name for f in SERVER_DIR.glob("collection.db*"))))
    save("db_setup", setup)

    t0, lines = time.time(), []
    a = pathlib.Path(tempfile.mkdtemp(prefix="collector_a_"))
    b = pathlib.Path(tempfile.mkdtemp(prefix="collector_b_"))
    server = Proc("server", DEBUG / "server.exe", SERVER_DIR, t0, lines)
    time.sleep(1.0)
    ca = Proc("collector A", DEBUG / "collector.exe", a, t0, lines)
    time.sleep(0.5)
    cb = Proc("collector B", DEBUG / "collector.exe", b, t0, lines)
    time.sleep(25)

    api = []
    cols = json.loads(get("/api/collectors"))
    api.append("$ GET /api/collectors")
    api.append(json.dumps(cols, indent=1))
    uid = (a / "uuid").read_text()
    import uuid as _uuid
    a_id = str(_uuid.UUID(int=int(uid)))
    rows = json.loads(get("/api/collector/" + a_id))
    api.append(f"$ GET /api/collector/{a_id}   ({len(rows)} rows; first 2 shown)")
    api.append(json.dumps(rows[:2], indent=1))
    alls = json.loads(get("/api/all"))
    api.append(f"$ GET /api/all   ({len(alls)} rows from both collectors)")
    html = get("/")
    api.append("$ GET /   (first 4 lines of the page)")
    api += html.splitlines()[:4]
    save("web_api", api)

    get("/api/print")  # the streamed version prints on the server's console
    time.sleep(0.5)
    shot("http://127.0.0.1:3000/", HERE / "web_index.png", 1000, 200)
    shot(f"http://127.0.0.1:3000/collector.html?uuid={a_id}", HERE / "web_collector.png", 1000, 860)
    for p in (ca, cb, server):
        p.kill()
    time.sleep(0.4)
    out = fmt(lines)
    printed = [l for l in out if "DataPoint" in l]
    first = [l for l in out if "DataPoint" not in l][:22]
    save("web_run", ["$ server, then collector A and collector B in two empty folders; about 27 s"] + first +
         ["   ...", f"$ GET /api/print   (the server prints {len(printed)} rows on its console; first 2)"] + printed[:2])
    shutil.rmtree(a, ignore_errors=True)
    shutil.rmtree(b, ignore_errors=True)


# ------------------------------------------------------------------------------------------------ size
def size_part():
    r = cargo("build", "--release", "-p", "collector", "-p", "server")
    if r.returncode:
        print(r.stderr[-2000:]); raise SystemExit("release build failed")
    rel = WS / "target" / "release"
    save("size", ["$ cargo build --release -p collector -p server"] +
         [f"{exe + '.exe':14} {(rel / (exe + '.exe')).stat().st_size:>10,} bytes" for exe in ("collector", "server")])


PARTS = {"proto": proto_part, "corner": corner_part, "uuid": uuid_part, "web": web_part, "size": size_part}

if __name__ == "__main__":
    for part in (sys.argv[1:] or list(PARTS)):
        PARTS[part]()
