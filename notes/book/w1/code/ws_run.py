"""Build and run the Book 28 code (webinar 7.1.1 Introducing Rust into your Company Ecosystem, course code
ardan/ArdanLabs_RustInYourEnterprise) and save the REAL output as <name>.out next to this file.

ws/course_hello   the course's helloworld_webservice, unchanged, on today's axum 0.8.9 (it does not build)
ws/hello_world, hello_json, hello_db   the three web services moved to axum 0.8.9 / sqlx 0.8.6
ws/timed_client   the course's timing client, unchanged (bins plain + ip are not in the course)
ws/timed_json, tcp_server, tcp_client, crust, say_hello   the course's code, unchanged
ws/crust24, say_hello24   the same two crates with edition = "2024" (what `cargo new` writes today)

Every server listens on 127.0.0.1 only and is stopped by this runner.

Usage: python notes/book/w1/code/ws_run.py [road|hello|db|timed|json|tcp|crust|ffi|warn|py|go ...]   (no argument: all)
"""
import os
import pathlib
import re
import shutil
import socket
import subprocess
import sys
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def save(name, lines):
    (HERE / f"{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"{name:22} {len(lines)} lines", flush=True)


def clean(t):
    return ANSI.sub("", t).replace("\r", "")


def env_of(extra=None):
    e = {k: v for k, v in os.environ.items() if k not in ("RUST_LOG", "DATABASE_URL")}
    e.update(extra or {})
    return e


def cargo(*args, env=None, cwd=WS):
    return subprocess.run(["cargo", *args, "--offline", "--color", "never"], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", env=env_of(env))


def built(*args, env=None):
    r = cargo("build", *args, env=env)
    if r.returncode:
        print(r.stderr[-3000:])
        raise SystemExit(f"build failed: {args}")


def errors_of(stderr, first_only=False, max_lines=None):
    out, taking = [], False
    for l in stderr.splitlines():
        l = l.rstrip()
        if re.match(r"^(error|warning)(\[\w+\])?: ", l) and not re.match(
                r"^(error: aborting|error: could not|warning: `|warning: \d+ warning|warning: unused manifest)", l):
            if out:
                if first_only:
                    break
                out.append("")
            taking = True
        if taking:
            if l == "" or l.lstrip().startswith("help:"):
                taking = False
                continue
            l = re.sub(r"--> .*[\\/]", "--> ", l)
            out.append(l)
    if max_lines and len(out) > max_lines:
        out = out[:max_lines] + ["   ... (rest of the message cut)"]
    return out


def exe(name, profile="debug"):
    return WS / "target" / profile / f"{name}.exe"


def run(name, profile="debug", cwd=WS, env=None, timeout=600):
    t = time.perf_counter()
    r = subprocess.run([str(exe(name, profile))], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout, env=env_of(env))
    secs = time.perf_counter() - t
    lines = ["  " + l for l in clean(r.stdout + r.stderr).rstrip().splitlines()]
    if r.returncode:
        lines.append(f"  (exit code {r.returncode})")
    return lines, secs


class Server:
    """A server left running; its printed lines are collected. Waits for the port without knocking on it twice."""

    def __init__(self, name, profile="debug", cwd=WS, port=3000, knock=True):
        self.p = subprocess.Popen([str(exe(name, profile))], cwd=cwd, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                                  env=env_of())
        self.lines = []
        threading.Thread(target=self._read, daemon=True).start()
        if not knock:
            time.sleep(1.5)
            return
        for _ in range(100):
            s = socket.socket()
            try:
                s.settimeout(0.2)
                s.connect(("127.0.0.1", port))
                break
            except OSError:
                if self.p.poll() is not None:
                    break
                time.sleep(0.1)
            finally:
                s.close()

    def _read(self):
        for l in self.p.stdout:
            self.lines.append(clean(l.rstrip("\n")))

    def stop(self):
        time.sleep(0.4)
        self.p.kill()
        self.p.wait()
        return self.lines


def printed(lines, title="(the server prints:)"):
    return [f"  {title}"] + (["    " + l for l in lines] if lines else ["    (nothing)"])


def curl(path="/", port=3000):
    r = subprocess.run(["curl.exe", "-s", "-i", f"http://127.0.0.1:{port}{path}"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return [f"$ curl -i http://127.0.0.1:{port}{path}"] + ["  " + l for l in r.stdout.replace("\r", "").splitlines()]


def code_lines(path):
    rows = (WS / path).read_text(encoding="utf-8").rstrip("\n").splitlines()
    return len(rows), sum(1 for r in rows if r.strip())


# ------------------------------------------------------------------------------------------------ the road today
def road_part():
    r = cargo("build", "-p", "course_hello")
    save("road_course_hello", ["$ cargo build -p course_hello   (the course's helloworld_webservice, axum 0.8.9)"]
         + errors_of(r.stderr))
    r = cargo("build", "-p", "crust24")
    save("road_crust24", ["$ cargo build -p crust24   (the course's crust, edition = \"2024\")"]
         + errors_of(r.stderr, first_only=True))
    r = cargo("build", "-p", "say_hello24")
    save("road_say_hello24", ["$ cargo build -p say_hello24   (the course's say_hello, edition = \"2024\")"]
         + errors_of(r.stderr, first_only=True))
    rows = []
    for f, what in [("course_hello/src/main.rs", "course, axum 0.6"), ("hello_world/src/main.rs", "today, axum 0.8"),
                    ("hello_json/src/main.rs", "today, with JSON"), ("hello_db/src/main.rs", "today, with SQLite")]:
        n, full = code_lines(f)
        rows.append(f"  {f:28} {n:3} lines ({full} not blank)   {what}")
    course = pathlib.Path("D:/RustroverProjects/learn_rust/ardan/ArdanLabs_RustInYourEnterprise")
    for f in ["helloworld_webservice", "hellojson_webservice", "hellodb_webservice", "tcp_server",
              "tcp_server_client"]:
        r2 = (course / f / "src" / "main.rs").read_text(encoding="utf-8").rstrip("\n").splitlines()
        rows.append(f"  course {f + '/src/main.rs':36} {len(r2):3} lines ({sum(1 for r in r2 if r.strip())} not blank)")
    save("road_lines", ["(line count of each main.rs)"] + rows)


# ------------------------------------------------------------------------------------------------ hello + json
def hello_part():
    built("-p", "hello_world", "-p", "hello_json")
    out = ["$ cargo run -p hello_world"]
    s = Server("hello_world")
    out += curl()
    out += printed(s.stop())
    save("hello_world_run", out)
    out = ["$ cargo run -p hello_json"]
    s = Server("hello_json")
    out += curl()
    out += printed(s.stop())
    save("hello_json_run", out)


# ------------------------------------------------------------------------------------------------ hello_db
def db_part():
    d = WS / "hello_db"
    for f in ["hello_db.db", "hello_db.db-shm", "hello_db.db-wal"]:
        (d / f).unlink(missing_ok=True)
    # 1. build with no DATABASE_URL: the query_as! macro has nothing to check against
    subprocess.run(["cargo", "clean", "-p", "hello_db", "--offline"], cwd=WS, capture_output=True)
    r = cargo("build", "-p", "hello_db")
    save("db_no_url", ["$ cargo build -p hello_db   (no DATABASE_URL, no .env)"] + errors_of(r.stderr, True))
    url = {"DATABASE_URL": "sqlite:hello_db.db"}
    # 2. DATABASE_URL set, but the database file does not exist yet
    r = cargo("build", "-p", "hello_db", env=url)
    save("db_no_file", ["$ set DATABASE_URL=sqlite:hello_db.db", "$ cargo build -p hello_db   (no database file yet)"]
         + errors_of(r.stderr, True, max_lines=12))
    # 3. the README's steps: sqlx database create, sqlx migrate run, then build and run
    out = ["$ set DATABASE_URL=sqlite:hello_db.db"]
    for args in (["database", "create"], ["migrate", "run"]):
        r = subprocess.run(["sqlx", *args], cwd=d, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=env_of(url))
        out.append("$ sqlx " + " ".join(args))
        out += ["  " + l for l in clean(r.stdout + r.stderr).rstrip().splitlines()] or ["  (prints nothing)"]
    r = cargo("build", "-p", "hello_db", env=url)
    out.append("$ cargo build -p hello_db   (run from the workspace folder, ws/)")
    out += errors_of(r.stderr, True, max_lines=4) or ["  (builds)"]
    save("db_relative", out)
    absolute = {"DATABASE_URL": "sqlite:" + (d / "hello_db.db").as_posix()}
    built("-p", "hello_db", env=absolute)
    out = [f"$ set DATABASE_URL={absolute['DATABASE_URL']}", "$ cargo build -p hello_db   (now it builds)"]
    out.append("$ cargo run -p hello_db   (run from hello_db/, where hello_db.db is)")
    s = Server("hello_db", cwd=d)
    out += curl()
    out += printed(s.stop())
    save("db_run", out)
    # 4. the same program started in a folder that has no hello_db.db
    empty = WS / "target" / "runs" / "empty"
    shutil.rmtree(empty, ignore_errors=True)
    empty.mkdir(parents=True)
    lines, _ = run("hello_db", cwd=empty, timeout=30)
    save("db_elsewhere", ["$ hello_db.exe   (started in an empty folder)"] + lines)


# ------------------------------------------------------------------------------------------------ timing
def timed_part():
    url = {"DATABASE_URL": "sqlite:" + (WS / "hello_db" / "hello_db.db").as_posix()}
    built("--release", "-p", "hello_db", "-p", "hello_world", "-p", "timed_client", env=url)
    out = []
    s = Server("hello_db", "release", cwd=WS / "hello_db")
    for b, label in [("timed_client", "the course's client (localhost)"), ("ip", "same client, 127.0.0.1")]:
        lines, secs = run(b, "release")
        out += [f"$ cargo run --release -p timed_client{'' if b == 'timed_client' else ' --bin ' + b}   ({label})"]
        out += lines + [f"  (whole run: {secs:.1f} s)"]
    s.stop()
    s = Server("hello_world", "release")
    lines, secs = run("plain", "release")
    out += ["$ cargo run --release -p timed_client --bin plain   (hello_world: text, no database)"]
    out += lines + [f"  (whole run: {secs:.1f} s)"]
    s.stop()
    save("timed_release", out)
    # the debug build, as `cargo run` gives it
    built("-p", "hello_db", "-p", "timed_client", env=url)
    s = Server("hello_db", cwd=WS / "hello_db")
    lines, secs = run("ip")
    s.stop()
    save("timed_debug", ["$ cargo run -p timed_client --bin ip   (debug server, debug client)"] + lines
         + [f"  (whole run: {secs:.1f} s)"])


def json_part():
    built("-p", "timed_json")
    built("--release", "-p", "timed_json")
    out = []
    for prof in ("debug", "release"):
        lines, _ = run("timed_json", prof)
        out += [f"$ cargo run{' --release' if prof == 'release' else ''} -p timed_json"] + lines
    save("json_timing", out)


# ------------------------------------------------------------------------------------------------ tcp
def tcp_part():
    built("--release", "-p", "tcp_server", "-p", "tcp_client")
    s = Server("tcp_server", "release", knock=False)
    lines, secs = run("tcp_client", "release")
    lines2, secs2 = run("tcp_client", "release")
    srv = s.stop()
    save("tcp_run", ["$ cargo run --release -p tcp_server   (left running)",
                     "$ cargo run --release -p tcp_client"] + lines + [f"  (whole run: {secs:.1f} s)",
                     "$ cargo run --release -p tcp_client   (again)"] + lines2 + [f"  (whole run: {secs2:.1f} s)"]
         + printed(srv))


# ------------------------------------------------------------------------------------------------ crust
def crust_part():
    r = cargo("test", "-p", "crust")
    keep = [l for l in clean(r.stdout + r.stderr).splitlines()
            if re.match(r"^(running|test |test result)", l.strip())]
    save("crust_test", ["$ cargo test -p crust"] + ["  " + l for l in keep])
    out = []
    for prof in ([], ["--release"]):
        r = cargo("test", *prof, "-p", "crust_big")
        rows = [l for l in clean(r.stdout + r.stderr).splitlines()
                if re.match(r"^(test |test result|thread |  left|  right|attempt|assertion)", l.strip())
                or "overflow" in l]
        out += [f"$ cargo test {' '.join(prof) + ' ' if prof else ''}-p crust_big   (one more test: 1,500,000,000)"]
        out += ["  " + l for l in rows if "running" not in l and "0 passed; 0 failed; 0 ignored" not in l]
    save("crust_big", out)


# ------------------------------------------------------------------------------------------------ ffi (no Go here)


def ffi_part():
    built("-p", "say_hello")
    dll = WS / "target" / "debug" / "say_hello.dll"
    lib = WS / "target" / "debug" / "say_hello.lib"
    files = [f"  {p.name:18} {p.stat().st_size:>10,} bytes" for p in (lib, dll)]
    script = HERE / "call_from_python.py"
    r = subprocess.run([sys.executable, str(script), str(dll)], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    save("ffi_python", ["$ cargo build -p say_hello   (crate-type = [\"staticlib\", \"cdylib\"])"] + files
         + [f"$ python call_from_python.py target\\debug\\say_hello.dll"]
         + ["  " + l for l in clean(r.stdout + r.stderr).rstrip().splitlines()])


# ------------------------------------------------------------------------------------------------ py (PyO3, added 2026-12-10)
PY = HERE / "py"
PYTHON = r"C:\Python313\python.exe"
VENV = pathlib.Path(r"C:\Users\work\tools\pyo3-venv\Scripts")   # maturin 1.16 installed here at the student's word


def sh(args, cwd, env=None):
    r = subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=env_of({"PYO3_PYTHON": PYTHON, **(env or {})}))
    return r, clean(r.stdout + r.stderr)


def py_part():
    # 1. The course's crate unchanged: pyo3 0.18.3, built against today's Python 3.13.
    r, _ = sh(["cargo", "build", "--offline", "--color", "never"], PY / "mypylib")
    assert r.returncode == 0, r.stderr
    shutil.copy(PY / "mypylib" / "target" / "debug" / "mypylib.dll", PY / "mypylib" / "mypylib.pyd")
    _, out = sh([PYTHON, "test.py"], PY / "mypylib")
    ver = subprocess.run([PYTHON, "--version"], capture_output=True, text=True).stdout.strip()
    save("py_course", ["$ cargo build   (the course's mypylib: pyo3 0.18.3, edition 2021)", "  Finished",
                       "$ copy target\\debug\\mypylib.dll mypylib.pyd", f"$ python test.py   ({ver})"]
         + ["  " + l for l in out.rstrip().splitlines()])
    (PY / "mypylib" / "mypylib.pyd").unlink()
    # 2. The same code on today's pyo3 0.30.
    r, out = sh(["cargo", "build", "--offline", "--color", "never", "-p", "course_code"], PY / "py30")
    save("py_course_on_030", ["$ cargo build   (the same lib.rs, pyo3 = \"0.30\")"] + errors_of(r.stderr))
    # 3. Today's version (py30/mypylib_now), release, and the speed test.
    r, _ = sh(["cargo", "build", "--offline", "--color", "never", "--release", "-p", "mypylib_now"], PY / "py30")
    assert r.returncode == 0, r.stderr
    shutil.copy(PY / "py30" / "target" / "release" / "mypylib.dll", PY / "mypylib.pyd")
    _, out = sh([PYTHON, "speed.py"], PY)
    save("py_speed", ["$ python speed.py   (mypylib.pyd built from py30/mypylib_now, release)"]
         + ["  " + l for l in out.rstrip().splitlines()])
    (PY / "mypylib.pyd").unlink()
    # 4. maturin: the usual way, a wheel installed into a virtual environment.
    r, out = sh([VENV / "maturin.exe", "build", "--release", "-i", VENV / "python.exe", "--color", "never"],
                PY / "py30" / "mypylib_now")
    whl = sorted((PY / "py30" / "target" / "wheels").glob("*.whl"))[-1]
    sh([VENV / "python.exe", "-m", "pip", "install", "-q", "--no-index", "--force-reinstall", whl], PY)
    _, imp = sh([VENV / "python.exe", "-c", "import mypylib; print(mypylib.say_hello())"], pathlib.Path.home())
    mver = sh([VENV / "maturin.exe", "--version"], PY)[1].strip()
    keep = [l for l in out.splitlines() if l.startswith(("🐍", "🔗", "📦"))]
    save("py_maturin", [f"$ maturin build --release   ({mver})"]
         + ["  " + l.replace(str(PY / "py30") + "\\", "") for l in keep]
         + [f"  ({whl.name}: {whl.stat().st_size:,} bytes)", f"$ pip install {whl.name}",
            "$ python -c \"import mypylib; print(mypylib.say_hello())\""] + ["  " + l for l in imp.strip().splitlines()])


# ------------------------------------------------------------------------------------------------ go (added 2026-12-10)
GO = pathlib.Path(r"C:\Users\work\tools\go\bin\go.exe")   # go1.27.5 zip from go.dev, at the student's word
GODIR = HERE / "go"


def go_part():
    env = {"GOTOOLCHAIN": "local"}
    ver = sh([GO, "version"], GODIR, env)[1].strip()
    out = [f"$ go version", f"  {ver}", "$ go build ./rustgo   (the course's rustgo.go, cgo)"]
    out += ["  " + l.replace(str(GODIR) + "\\", "") for l in
            sh([GO, "build", "-o", "rustgo.exe", "./rustgo"], GODIR, env)[1].strip().splitlines()]
    out += ["$ set CGO_ENABLED=1 && go build ./rustgo"]
    out += ["  " + l for l in sh([GO, "build", "-o", "rustgo.exe", "./rustgo"], GODIR,
                                 {**env, "CGO_ENABLED": "1"})[1].strip().splitlines()]
    save("go_cgo", out)
    built("-p", "say_hello")
    dll = WS / "target" / "debug" / "say_hello.dll"
    r, o = sh([GO, "build", "-o", "rustgo_dll.exe", "./rustgo_dll"], GODIR, env)
    assert r.returncode == 0, o
    exe_ = GODIR / "rustgo_dll.exe"
    out = [f"$ go build ./rustgo_dll   (no cgo: the DLL loaded at run time; rustgo_dll.exe "
           f"{exe_.stat().st_size:,} bytes)", "$ rustgo_dll say_hello.dll"]
    out += ["  " + l for l in sh([exe_, dll], GODIR)[1].strip().splitlines()]
    for target, label in ((subprocess.DEVNULL, "NUL"), ("file", "a file")):
        for run_no in (1, 2):
            if target == "file":
                with open(GODIR / "avg.txt", "w") as f:
                    r = subprocess.run([str(exe_), str(dll), "avg"], cwd=GODIR, stdout=f, stderr=subprocess.PIPE,
                                       text=True, encoding="utf-8")
            else:
                r = subprocess.run([str(exe_), str(dll), "avg"], cwd=GODIR, stdout=target, stderr=subprocess.PIPE,
                                   text=True, encoding="utf-8")
            out.append(f"$ rustgo_dll say_hello.dll avg > {label}   (run {run_no})")
            out.append("  " + r.stderr.strip())
    (GODIR / "avg.txt").unlink(missing_ok=True)
    for f in ("rustgo.exe", "rustgo_dll.exe"):
        (GODIR / f).unlink(missing_ok=True)
    save("go_dll", out)


# ------------------------------------------------------------------------------------------------ warnings
def warn_part():
    r = cargo("build", "-p", "tcp_client", "-p", "tcp_server", "-p", "crust")
    keep = []
    for block in "\n".join(errors_of(r.stderr)).split("\n\n"):
        rows = block.splitlines()
        keep += rows[:1] + [l for l in rows[1:] if "-->" in l] + [""]
    save("warnings", ["$ cargo build -p tcp_server -p tcp_client -p crust   (the course's code as it is)"] + keep)


PARTS = {"road": road_part, "hello": hello_part, "db": db_part, "timed": timed_part, "json": json_part,
         "tcp": tcp_part, "crust": crust_part, "ffi": ffi_part, "warn": warn_part, "py": py_part, "go": go_part}

if __name__ == "__main__":
    for name in sys.argv[1:] or PARTS:
        PARTS[name]()
