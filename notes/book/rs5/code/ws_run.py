"""Build and run the Book 27 code (Rust as a Service lessons 7.0-8.3: WebSockets with axum 0.8.9 and
tokio-tungstenite 0.29, the bookstore deployed natively and in Docker) and save the REAL output as <name>.out next to
this file.

ws/            the course's wss/ws_echo, ws_client, ws_json on today's crates, plus clients that are not in the course
bookstore/     the course's no_workspace/deploy_bookstore, unchanged (its Docker build runs here, as in the video)
bookstore_today/  the same service moved onto today's crates (axum 0.8.9, config 0.15, sqlx 0.8.6), run natively

Servers are started, asked and stopped by this runner. Helpers come from Book 26's runner.
Every server here listens on 127.0.0.1 only: on Windows a program that listens on 0.0.0.0 raises the firewall dialog.

Usage: python notes/book/rs5/code/ws_run.py [echo|json|road|native|docker|design ...]   (no argument: all)
"""
import importlib.util
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


rs4 = _load("rs4_run", HERE.parents[1] / "rs4" / "code" / "ws_run.py")
base = rs4.base
base.HERE = HERE
base.WS = HERE / "ws"
base.DEBUG = base.WS / "target" / "debug"
rs4.rs1.WS = base.WS
rs4.WS, rs4.DEBUG, rs4.RUNS = base.WS, base.DEBUG, base.WS / "target" / "runs"
WS, DEBUG = base.WS, base.DEBUG
save, cargo, compile_stop, clean = base.save, base.cargo, base.compile_stop, base.clean
Proc, printed, build, folder, show_files = rs4.Proc, rs4.printed, rs4.build, rs4.folder, rs4.show_files

STORE = HERE / "bookstore"
TODAY = HERE / "bookstore_today"


def sh(args, cwd, env=None, timeout=1800):
    e = dict(os.environ)
    e.update(env or {})
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout, env=e)
    return r, clean(r.stdout + r.stderr).replace("\r", "")


def curl(port, path, *extra, show=None):
    r = subprocess.run(["curl.exe", "-s", "-i", *extra, f"http://127.0.0.1:{port}{path}"], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    lines = r.stdout.replace("\r", "").splitlines()
    if show:
        lines = show(lines)
    shown = " ".join(e if " " not in e else f"'{e}'" for e in extra)
    return [f"$ curl -i {shown + ' ' if extra else ''}http://127.0.0.1:{port}{path}"] + ["  " + l for l in lines]


class Clocked(Proc):
    """Proc whose lines carry the runner's clock: [ 0.12 s] line."""

    def __init__(self, path, d, env=None, args=(), wait_port=None):
        self.t0 = time.perf_counter()
        self.p = subprocess.Popen([str(path), *args], cwd=d, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding="utf-8", errors="replace", env=rs4.env_of(env))
        self.lines = []
        threading.Thread(target=self._read, daemon=True).start()
        if wait_port:
            import socket
            for _ in range(100):
                s = socket.socket()
                try:
                    s.settimeout(0.2)
                    s.connect(("127.0.0.1", wait_port))
                    break
                except OSError:
                    if self.p.poll() is not None:
                        break
                    time.sleep(0.1)
                finally:
                    s.close()

    def _read(self):
        for l in self.p.stdout:
            self.lines.append(f"[{time.perf_counter() - self.t0:5.2f} s] {clean(l.rstrip())}")

    def finish(self, timeout):
        try:
            self.p.wait(timeout)
            code = self.p.returncode
        except subprocess.TimeoutExpired:
            self.p.kill()
            self.p.wait()
            code = None
        time.sleep(0.2)
        return self.lines + ([f"(stopped by the runner after {timeout} s: the program had not ended)"] if code is None
                             else [f"(exit code {code})"] if code else [])


# ---------------------------------------------------------------------------------------------- 7.1-7.2
def echo_part():
    build("ws_echo")
    build("ws_client")
    compile_stop("ws_course_client", ["build", "-p", "course_client"],
                 "cargo build -p course_client   (the course's ws_client, unchanged, on tokio-tungstenite 0.29)")
    compile_stop("ws_nofeature", ["build", "-p", "nofeature"],
                 "cargo build -p nofeature   (ws_echo with axum added as `cargo add axum`, no -F ws)", max_lines=8)

    r = cargo("clippy", "-p", "ws_echo")
    cl = clean(r.stderr).splitlines()
    i = next(i for i, l in enumerate(cl) if l.startswith("warning: redundant closure"))
    save("ws_clippy", ["$ cargo clippy -p ws_echo"] + ["  " + l for l in cl[i:i + 5]])

    srv = Clocked(DEBUG / "ws_echo.exe", WS, wait_port=3001)
    out = ["$ cargo run -p ws_echo   (left running)"]
    page = curl(3001, "/", show=lambda ls: ls[:4] + ["(... the page from echo.html)"])
    plain = curl(3001, "/ws")
    hand = curl(3001, "/ws", "--max-time", "1", "-H", "Connection: Upgrade", "-H", "Upgrade: websocket",
                "-H", "Sec-WebSocket-Version: 13", "-H", "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==")
    out += page + plain + hand
    n = len(srv.lines)
    cli = Clocked(DEBUG / "ws_client.exe", WS)
    out += ["", "$ cargo run -p ws_client   (the course's client: localhost, send Hello, print what comes)"]
    out += ["  " + l for l in cli.finish(4)]
    out += printed(srv.lines[n:], "(meanwhile the server prints:)")
    n = len(srv.lines)
    pol = Clocked(DEBUG / "polite.exe", WS)
    out += ["", "$ cargo run -p ws_client --bin polite   (127.0.0.1, one Hello, then a proper goodbye)"]
    out += ["  " + l for l in pol.finish(6)]
    time.sleep(0.5)
    out += printed(srv.lines[n:], "(meanwhile the server prints:)")
    srv.p.kill()
    srv.p.wait()
    save("ws_echo_run", out)


# ---------------------------------------------------------------------------------------------- 7.3
def json_part():
    build("ws_json")
    build("ws_client")
    r = cargo("build", "--release", "-p", "ws_json", "-p", "ws_client")
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])
    rel = WS / "target" / "release"
    out = []
    for label, folder_ in (("debug", DEBUG), ("release", rel)):
        srv = Clocked(folder_ / "ws_json.exe", WS, wait_port=3001)
        out += [f"$ cargo run {'--release ' if label == 'release' else ''}-p ws_json   (left running)",
                f"$ cargo run {'--release ' if label == 'release' else ''}-p ws_client --bin points"]
        out += ["  " + l for l in Clocked(folder_ / "points.exe", WS).finish(300)]
        out += printed(srv.lines, "(the server prints:)")
        if label == "release":
            n = len(srv.lines)
            out += ["", "$ cargo run --release -p ws_client --bin badjson   (two wrong questions)"]
            out += ["  " + l for l in Clocked(folder_ / "badjson.exe", WS).finish(10)]
            time.sleep(0.5)
            out += printed(srv.lines[n:], "(meanwhile the server prints:)")
            out += ["", "(is the server still up after that?)"] + curl(3001, "/", show=lambda ls: ls[:1])
        srv.p.kill()
        srv.p.wait()
        out += [""]
    save("ws_json_run", out)


# ---------------------------------------------------------------------------------------------- 8.1-8.2
ROAD = [
    ("the course's routes, /:id", [("src/auth/mod.rs", "{id}", ":id"), ("src/auth/mod.rs", "{token}", ":token"),
                                   ("src/bookstore/mod.rs", "{id}", ":id")]),
    ("routes fixed; auth still nests its secure routes at \"/\"", [("src/auth/mod.rs", ".merge(secure_router)",
                                                                   '.nest("/", secure_router)')]),
    ("auth fixed; main still nests the web pages at \"/\"", [("src/main.rs", ".fallback_service(static_content)",
                                                             '.nest_service("/", static_content)')]),
]


def road_part():
    """Rebuild the service with the course's lines put back one at a time: each one stops the program at start-up."""
    out = []
    root = TODAY / "target" / "road"
    for i, (label, swaps) in enumerate(ROAD):
        d = root / f"step{i}"
        shutil.rmtree(d, ignore_errors=True)
        shutil.copytree(TODAY / "src", d / "src")
        shutil.copy(TODAY / "Cargo.toml", d)
        shutil.copy(TODAY / "Cargo.lock", d)
        for f, new, old in [s for _, ss in ROAD[i:] for s in ss]:   # this step's course lines and every later one
            p = d / f
            p.write_text(p.read_text(encoding="utf-8").replace(new, old), encoding="utf-8")
        r, text = sh(["cargo", "build", "--offline", "--color", "never"], d,
                     {"CARGO_TARGET_DIR": str(root / "build")})
        if r.returncode:
            raise SystemExit(text[-2000:])
        run_d = root / f"run{i}"
        shutil.rmtree(run_d, ignore_errors=True)
        shutil.copytree(TODAY / "static_html", run_d / "static_html")
        shutil.copy(TODAY / ".env", run_d)
        p = Clocked(root / "build" / "debug" / "deploy_bookstore.exe", run_d, {"APP_LISTEN_ADDRESS": "127.0.0.1"})
        lines = p.finish(10)
        out += [f"$ cargo run   ({label})"] + ["  " + l for l in lines if l.strip() and "RUST_BACKTRACE" not in l]
        out += [""]
    save("road_run", out)


def http(port, method, path, body=None, token=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None)
    if body is not None:
        req.add_header("Content-Type", "application/json")
    if token is not None:
        req.add_header("Token", token)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            status, text = r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        status, text = e.code, e.read().decode()
    shown = f"{method} {path}" + (f"   Token: {token}" if token is not None else "") + (
        f"   body {json.dumps(body)}" if body is not None else "")
    return status, text, [f"> {shown}", f"  {status} {text if len(text) < 400 else text[:400] + ' ...'}"]


def api_tour(port):
    out = []
    _, _, l = http(port, "GET", "/api/v1/books")
    out += l
    _, text, l = http(port, "POST", "/api/v1/auth/login", {"username": "admin", "password": "wrong"})
    out += l
    _, text, l = http(port, "POST", "/api/v1/auth/login", {"username": "admin", "password": "admin"})
    out += l
    token = json.loads(text)["Success"]["token"]
    out += http(port, "GET", "/api/v1/auth/users")[2]
    out += http(port, "GET", "/api/v1/auth/users", token=token)[2]
    out += http(port, "GET", "/api/v1/auth/users", token="nonsense")[2]
    out += ["", "(the book desk asks the auth desk for every token it is shown:)"]
    out += http(port, "POST", "/api/v1/books/add", {"id": 0, "title": "Rust as a Service", "author": "Ardan Labs"})[2]
    out += http(port, "POST", "/api/v1/books/add", {"id": 0, "title": "The Settings Binder", "author": "anyone"},
                token="nonsense")[2]
    out += books(port)
    out += ["", "(the address the book desk asks: http://localhost:<port>/api/auth/is_token_valid/<token>)"]
    st, _, _ = http(port, "GET", "/api/auth/is_token_valid/nonsense")
    st2, _, _ = http(port, "GET", f"/api/auth/is_token_valid/{token}")
    st3, _, _ = http(port, "GET", f"/api/v1/auth/is_token_valid/{token}")
    st4, _, _ = http(port, "GET", "/api/v1/auth/is_token_valid/nonsense")
    out += [f"> GET /api/auth/is_token_valid/nonsense      {st}",
            f"> GET /api/auth/is_token_valid/<real token>  {st2}",
            f"> GET /api/v1/auth/is_token_valid/<real token>  {st3}   (the address the auth desk really has)",
            f"> GET /api/v1/auth/is_token_valid/nonsense      {st4}"]
    return out, token


def books(port):
    status, text, _ = http(port, "GET", "/api/v1/books")
    b = json.loads(text)
    return [f"> GET /api/v1/books", f"  {status} ({len(b)} books; the last one: {json.dumps(b[-1])})"]


def load(port, path, connections=1000, seconds=5):
    exe = WS / "target" / "release" / "loadtest.exe"
    r = subprocess.run([str(exe), f"http://127.0.0.1:{port}{path}", str(connections), str(seconds)],
                       capture_output=True, text=True, timeout=seconds + 120)
    return [f"$ loadtest http://127.0.0.1:{port}{path} {connections} {seconds}"] + [
        "  " + l for l in (r.stdout + r.stderr).strip().splitlines()]


def unique(lines):
    seen, out = set(), []
    for l in lines:
        if l.strip() and l not in seen:
            seen.add(l)
            out.append(l)
    return out


def hop(port, token, n=20):
    """The auth desk checks a token itself; the book desk phones the auth desk first. n calls of each, one at a time."""
    def avg(fn):
        t = time.perf_counter()
        for _ in range(n):
            fn()
        return (time.perf_counter() - t) / n * 1000
    own = avg(lambda: http(port, "GET", "/api/v1/auth/users", token=token))
    phone = avg(lambda: http(port, "POST", "/api/v1/books/add", {"id": 0, "title": "Hop test", "author": "runner"},
                             token=token))
    return [f"(one call at a time, {n} of each, the runner's clock:)",
            f"  GET /api/v1/auth/users with a token   (auth desk checks it in its own database)  {own:7.2f} ms a call",
            f"  POST /api/v1/books/add with a token   (book desk phones http://localhost first)  {phone:7.2f} ms a call"]


def memory_kb(pid):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", f"(Get-Process -Id {pid}).WorkingSet64"],
                       capture_output=True, text=True)
    return int(r.stdout.strip()) // 1024


def native_part():
    r, text = sh(["cargo", "build", "--release", "--offline", "--color", "never"], TODAY)
    if r.returncode:
        raise SystemExit(text[-2000:])
    exe = TODAY / "target" / "release" / "deploy_bookstore.exe"
    d = WS / "target" / "runs" / "native_deploy"   # no .env in any folder above this one (dotenvy looks upwards)
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    shutil.copy(exe, d)
    shutil.copytree(TODAY / "static_html", d / "static_html")
    files = sorted(p for p in d.rglob("*") if p.is_file())
    out = ["$ cargo build --release   (bookstore_today)",
           "(the deploy folder: the program and the static_html folder, nothing else)"]
    out += [f"  {str(p.relative_to(d)).replace(os.sep, '/'):32} {p.stat().st_size:>10,} bytes" for p in files]
    out += ["", "$ ./deploy_bookstore   (in the deploy folder, nothing set)"]
    out += ["  " + l for l in Clocked(d / "deploy_bookstore.exe", d).finish(10)]
    env = {"APP_LISTEN_ADDRESS": "127.0.0.1", "APP_LISTEN_PORT": "3001", "APP_STATIC_CONTENT": "static_html",
           "AUTH_DB_FILENAME": "auth.db", "BOOKSTORE_DB_FILENAME": "bookstore.db"}
    out += ["", "$ " + " ".join(f"{k}={v}" for k, v in env.items()) + " ./deploy_bookstore"]
    t0 = time.perf_counter()
    srv = Clocked(d / "deploy_bookstore.exe", d, env, wait_port=3001)
    up = time.perf_counter() - t0
    tour, token = api_tour(3001)
    mem = memory_kb(srv.p.pid)
    out += ["  " + l for l in tour]
    out += [f"(answering {up:.2f} s after start; memory in use {mem:,} KB)"]
    out += [""] + load(3001, "/") + load(3001, "/api/v1/books")
    out += [f"(memory in use after the load: {memory_kb(srv.p.pid):,} KB)"]
    out += [""] + hop(3001, token)
    out += printed(srv.lines, "(the server prints:)")
    srv.p.kill()
    srv.p.wait()
    out += ["", "(the deploy folder afterwards)"]
    out += [f"  {str(p.relative_to(d)).replace(os.sep, '/'):32} {p.stat().st_size:>10,} bytes" for p in
            sorted(d.iterdir()) if p.is_file()]
    save("native_run", out)


# ---------------------------------------------------------------------------------------------- 8.3
def docker_part():
    out = []
    dockerfile = STORE / "Dockerfile"
    if b"\r\n" in dockerfile.read_bytes():
        # git on Windows (core.autocrlf=true) checked the course's Dockerfile out with CRLF line ends
        r, text = sh(["docker", "compose", "build", "--progress", "plain"], STORE)
        keep = [l for l in text.splitlines() if re.search(r"\[build 6/6\]|illegal option|^#\d+ ERROR", l)]
        save("docker_crlf", ["$ file Dockerfile", "  Dockerfile: Unicode text, UTF-8 text, with CRLF line terminators",
                             "$ docker compose build   (exit code %d)" % r.returncode]
             + ["  " + (l if len(l) < 160 else l[:157] + "...") for l in keep])
        dockerfile.write_bytes(dockerfile.read_bytes().replace(b"\r\n", b"\n"))
        out += ["$ dos2unix Dockerfile   (the runner turns every CRLF into LF)"]
    t0 = time.perf_counter()
    r, text = sh(["docker", "compose", "build", "--progress", "plain"], STORE)
    build_s = time.perf_counter() - t0
    (HERE / "docker_build.log").write_text(text, encoding="utf-8")
    if r.returncode:
        save("docker_run", ["$ docker compose build   (FAILED)"] + ["  " + l for l in text.splitlines()[-40:]])
        return
    keep = [l for l in text.splitlines() if re.search(
        r"FROM |Compiling deploy_bookstore|Finished|exporting to image|naming to|Image bookstore", l)]
    build_out = out + [f"$ docker compose build   ({build_s:.0f} s; whole log in docker_build.log, a few lines here)"]
    build_out += ["  " + (l if len(l) < 120 else l[:117] + "...") for l in unique(keep)]
    _, imgs = sh(["docker", "images", "--format", "{{.Repository}}:{{.Tag}}  {{.Size}}"], STORE)
    build_out += ["", "$ docker images"] + ["  " + l for l in imgs.splitlines() if l.startswith("bookstore")]
    if any("Compiling deploy_bookstore" in l for l in keep):   # a cached rebuild keeps the first build's record
        save("docker_build", build_out)
    out = []
    sh(["docker", "compose", "down", "-v"], STORE)   # start from an empty volume: the five books of the migration
    t0 = time.perf_counter()
    r, text = sh(["docker", "compose", "up", "-d"], STORE)
    out += ["$ docker compose up -d"] + ["  " + l.strip() for l in unique(text.splitlines())]
    import socket
    for _ in range(100):
        try:
            socket.create_connection(("127.0.0.1", 3002), timeout=0.3).close()
            status, _, _ = http(3002, "GET", "/api/v1/books")
            if status == 200:
                break
        except OSError:
            pass
        time.sleep(0.2)
    out += [f"(answering {time.perf_counter() - t0:.1f} s after `up`)"]
    tour, token = api_tour(3002)
    out += ["  " + l for l in tour]
    _, stats = sh(["docker", "stats", "--no-stream", "--format", "{{.Name}}  CPU {{.CPUPerc}}  memory {{.MemUsage}}"],
                  STORE)
    out += ["", "$ docker stats --no-stream"] + ["  " + l for l in stats.splitlines() if "bookstore" in l]
    out += [""] + load(3002, "/") + load(3002, "/api/v1/books")
    _, stats = sh(["docker", "stats", "--no-stream", "--format", "{{.Name}}  CPU {{.CPUPerc}}  memory {{.MemUsage}}"],
                  STORE)
    out += ["$ docker stats --no-stream   (after the load)"] + ["  " + l for l in stats.splitlines() if "bookstore" in l]
    out += [""] + hop(3002, token)
    _, logs = sh(["docker", "compose", "logs", "--no-color"], STORE)
    ll = logs.splitlines()
    out += ["", "$ docker compose logs"] + ["  " + l for l in ll[:3]] + (
        [f"  (... {len(ll) - 3} more lines like the last one)"] if len(ll) > 3 else [])
    _, ls = sh(["docker", "compose", "exec", "server", "ls", "-l", "/db", "/bin/server"], STORE)
    out += ["", "$ docker compose exec server ls -l /db /bin/server"] + ["  " + l for l in ls.splitlines()]
    _, down = sh(["docker", "compose", "down"], STORE)
    out += ["", "$ docker compose down"] + ["  " + l.strip() for l in unique(down.splitlines())]
    sh(["docker", "compose", "up", "-d"], STORE)
    for _ in range(100):
        try:
            if http(3002, "GET", "/api/v1/books")[0] == 200:
                break
        except OSError:
            pass
        time.sleep(0.2)
    out += ["$ docker compose up -d   (again: a new container, the same volume)"] + ["  " + l for l in books(3002)]
    _, down = sh(["docker", "compose", "down"], STORE)
    out += ["$ docker compose down"]
    save("docker_run", out)


# ---------------------------------------------------------------------------------------------- 9.4
def design_part():
    """The video's trick #![warn(missing_docs)]: on the program as it is, then with the auth desk made a library."""
    d = TODAY / "target" / "docs_check"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for f in ("Cargo.toml", "Cargo.lock"):
        shutil.copy(TODAY / f, d)
    shutil.copytree(TODAY / "src", d / "src")
    main = d / "src" / "main.rs"
    main.write_text("#![warn(missing_docs)]\n" + main.read_text(encoding="utf-8"), encoding="utf-8")
    env = {"CARGO_TARGET_DIR": str(TODAY / "target" / "road" / "build")}

    def check(*args):
        _, text = sh(["cargo", "check", "--offline", "--color", "never", *args], d, env)
        ls = text.splitlines()
        out = []
        for i, l in enumerate(ls):
            if l.startswith("warning: missing documentation"):
                where = next((x.strip().replace("--> ", "") for x in ls[i + 1:i + 3] if "-->" in x), "")
                code = next((x.split("|", 1)[1].strip().removeprefix("/ ") for x in ls[i + 1:i + 6] if re.match(r"\s*\d+\s*\|", x)), "")
                out.append(f"  {l[9:]:42} {where:30} {code}")
        return out
    out = ["$ cargo check   (#![warn(missing_docs)] on top of main.rs, the program as it is)"] + check()
    main.write_text(main.read_text(encoding="utf-8").replace("#![warn(missing_docs)]\n", ""), encoding="utf-8")
    (d / "src" / "lib.rs").write_text("#![warn(missing_docs)]\n//! The auth desk, taken out as a library of its own.\n"
                                      "pub mod auth;\n", encoding="utf-8")
    out += ["", "$ cargo check --lib   (the auth desk as a library: src/lib.rs = the doc line + `pub mod auth;`)"]
    out += check("--lib")
    m = d / "src" / "auth" / "mod.rs"
    m.write_text(m.read_text(encoding="utf-8").replace("pub mod auth_layers;", "pub(crate) mod auth_layers;"),
                 encoding="utf-8")
    _, text = sh(["cargo", "check", "--offline", "--color", "never", "--lib"], d, env)
    out += ["", "$ cargo check --lib   (the same, with `pub(crate) mod auth_layers;`)"] + check("--lib")
    out += ["  (other warnings:)"] + ["  " + l[9:] for l in text.splitlines()
                                       if l.startswith("warning:") and "missing documentation" not in l
                                       and "generated" not in l]
    save("design_docs", out)


PARTS = {"echo": echo_part, "json": json_part, "road": road_part, "native": native_part, "docker": docker_part,
         "design": design_part}

if __name__ == "__main__":
    for name in sys.argv[1:] or PARTS:
        PARTS[name]()
