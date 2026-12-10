"""Build and run the Book 23 workspace (ws/, Rust as a Service lessons 1.0 and 2.0-2.7: the minimal server, the
service stack, extractors, state and extension layers) offline on axum 0.8.9 and save the REAL output as <name>.out
next to this file.

Every server is started, asked over HTTP by this runner (a raw socket, Python's urllib, curl), and stopped.
Compile corners save the first compiler message (help: lines kept out, the fix is in the book).
Helpers (Server, http, compile_stop) come from Book 9's runner (notes/book/f3c/code/ws_run.py).

Usage: python notes/book/rs1/code/ws_run.py [hello|path|query|headers|state|layers ...]   (no argument: all)
"""
import pathlib
import socket
import subprocess
import sys
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "f3c" / "code"))
import ws_run as base  # noqa: E402  (Book 9's runner, used as a library)

base.HERE = HERE
base.WS = HERE / "ws"
base.DEBUG = base.WS / "target" / "debug"
WS = base.WS
save, cargo, compile_stop = base.save, base.cargo, base.compile_stop
PORT = 3001


def build(*bins):
    args = ["build", "-q"]
    for b in bins:
        args += ["--bin", b]
    r = cargo(*args)
    print(r.stderr[-800:] if r.returncode else f"built {' '.join(bins)}")


def start(exe):
    return base.Server(exe, WS, port=PORT)


def http(method, path, **kw):
    return base.http(method, path, port=PORT, **kw)


def raw(request: bytes):
    """Send bytes to the server exactly as given; return every byte of the reply as text lines."""
    s = socket.create_connection(("127.0.0.1", PORT), timeout=5)
    s.sendall(request)
    data = b""
    s.settimeout(1.0)
    try:
        while True:
            chunk = s.recv(4096)
            if not chunk:
                break
            data += chunk
    except socket.timeout:
        pass
    s.close()
    return data.decode("utf-8", "replace").replace("\r\n", "\\r\\n\n").splitlines()


def curl(path, *extra):
    r = subprocess.run(["curl.exe", "-s", "-i", *extra, f"http://127.0.0.1:{PORT}{path}"], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    return [f"$ curl -i {' '.join(extra) + ' ' if extra else ''}http://127.0.0.1:{PORT}{path}"] + [
        "  " + l for l in r.stdout.replace("\r", "").splitlines()]


# ---------------------------------------------------------------------------------------------- 6.2.2 / 6.2.3
def hello_part():
    build("hello")
    tree = subprocess.run(["cargo", "tree", "--offline", "-p", "service", "-e", "normal", "--prefix", "none"],
                          cwd=WS, capture_output=True, text=True).stdout.splitlines()
    names = sorted({l.split()[0] for l in tree if l.strip()})
    want = ["axum", "tokio", "hyper", "hyper-util", "tower", "tower-http", "h2", "http", "mio", "serde_json"]
    save("hello_tree", [f"$ cargo tree -p service -e normal   ({len(names)} different crates)"]
         + [f"  {w:12} {'in the build' if w in names else 'NOT in the build'}" for w in want])

    srv = start("hello")
    talk = http("GET", "/") + http("GET", "/nothing-here") + http("POST", "/", data=b"")
    # the second copy of the same server, while the first still holds port 3001
    second = base.run("hello", timeout=20)
    lifecycle = ["$ (a raw TCP connection to 127.0.0.1:3001, these bytes sent:)",
                 "  GET / HTTP/1.1\\r\\nHost: 127.0.0.1:3001\\r\\nConnection: close\\r\\n\\r\\n",
                 "(every byte that came back:)"]
    lifecycle += ["  " + l for l in raw(b"GET / HTTP/1.1\r\nHost: 127.0.0.1:3001\r\nConnection: close\r\n\r\n")]
    lifecycle += ["", "$ (the same connection, but bytes that are not HTTP:)", "  hello there\\r\\n\\r\\n",
                  "(every byte that came back:)"]
    lifecycle += ["  " + l for l in raw(b"hello there\r\n\r\n")]
    printed = srv.stop()
    save("hello_run", ["$ cargo run --bin hello   (the server prints:)"] + printed
         + ["", "(the browser's side, asked by this runner:)"] + talk)
    save("hello_port_busy", ["$ cargo run --bin hello   (a second copy, while the first one still listens)"]
         + second)
    save("hello_lifecycle", lifecycle)


# ---------------------------------------------------------------------------------------------- 6.2.5 path
def path_part():
    build("path", "path_old")
    srv = start("path")
    talk = []
    for p in ["/book/12", "/book/word", "/book/3.14", "/book/-1", "/book/4294967295", "/book/4294967296",
              "/book/", "/book/12/extra"]:
        talk += http("GET", p)
    printed = srv.stop()
    save("path_run", ["$ cargo run --bin path   (the server prints:)"] + printed + [""] + talk)
    save("path_old", ["$ cargo run --bin path_old   (route \"/book/:id\", the course's axum 0.7 spelling)"]
         + base.run("path_old", timeout=20))


# ---------------------------------------------------------------------------------------------- 6.2.6 query
def query_part():
    build("query")
    out = ["$ cargo run --bin query"]
    for round_ in (1, 2):
        srv = start("query")
        out += [f"(server start {round_})"] + http("GET", "/book?id=12&foo=bar&colour=red")
        if round_ == 1:
            out += http("GET", "/book")
            out += http("GET", "/book?id=12&id=13")
            out += http("GET", "/book?name=Arun%20Kumar&note=a+b")
        srv.stop()
    save("query_run", out)
    r = cargo("build", "-q", "--bin", "query_option")
    if r.returncode:
        compile_stop("query_option", ["build", "--bin", "query_option"], "cargo run --bin query_option")
    else:
        srv = start("query_option")
        talk = http("GET", "/book") + http("GET", "/book?id=12")
        srv.stop()
        save("query_option", ["$ cargo run --bin query_option   (it builds; asked twice:)"] + talk)
    build("query_result")
    srv = start("query_result")
    talk = http("GET", "/book") + http("GET", "/book?id=12") + http("GET", "/book?id=twelve")
    srv.stop()
    save("query_result", ["$ cargo run --bin query_result"] + talk)


# ---------------------------------------------------------------------------------------------- 6.2.7 headers
def headers_part():
    build("headers", "combo")
    srv = start("headers")
    out = ["(asked by Python's urllib:)"] + http("GET", "/book", limit=2000)
    out += ["", "(asked by curl, with one header of our own:)"] + curl("/book", "-H", "x-operator: arun")
    srv.stop()
    save("headers_run", ["$ cargo run --bin headers"] + out)
    srv = start("combo")
    talk = http("GET", "/book/7?colour=red", headers={"User-Agent": "rcnc-hmi/0.1"})
    talk += http("GET", "/book/7")
    srv.stop()
    save("headers_combo", ["$ cargo run --bin combo   (Path + Query + HeaderMap in one handler)"] + talk)


# ---------------------------------------------------------------------------------------------- 6.2.8 / 6.2.9 state
def hammer(n):
    """n requests at the same moment, one thread each; returns the visitor numbers the pages showed."""
    seen, gate = [], threading.Barrier(n)

    def one():
        gate.wait()
        body = http("GET", "/")[-1]
        seen.append(int(body.split(":")[-1].split("<")[0]))

    ts = [threading.Thread(target=one) for _ in range(n)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    return sorted(seen)


def race_report(name, n):
    nums = hammer(n)
    dup = sorted({x for x in nums if nums.count(x) > 1})
    missing = [x for x in range(1, n + 1) if x not in nums]
    return [f"  {n} requests at once: pages showed {len(set(nums))} different numbers, highest {max(nums)}",
            f"  shown more than once: {dup if dup else 'none'}",
            f"  never shown: {missing if missing else 'none'}"]


def state_part():
    build("state", "state_mut", "state_ticket")
    srv = start("state")
    talk = http("GET", "/")
    srv.stop()
    save("state_run", ["$ cargo run --bin state"] + talk)

    srv = start("state_mut")
    talk = http("GET", "/") + http("GET", "/") + http("GET", "/")
    srv.stop()
    save("state_mut_run", ["$ cargo run --bin state_mut   (three visits, one after the other)"] + talk)

    out = []
    for exe in ("state_mut", "state_ticket"):
        out.append(f"$ cargo run --bin {exe}")
        for _ in range(3):
            srv = start(exe)
            out += race_report(exe, 200)
            srv.stop()
    save("state_race", out)
    compile_stop("state_plain", ["build", "--bin", "plain_counter"], "cargo run --bin plain_counter")


# ---------------------------------------------------------------------------------------------- 6.2.10 layers
def layers_part():
    build("multi_state", "missing_layer", "same_type")
    srv = start("multi_state")
    talk = http("GET", "/") + http("GET", "/")
    srv.stop()
    save("layers_run", ["$ cargo run --bin multi_state"] + talk)

    srv = start("missing_layer")
    talk = http("GET", "/")
    printed = srv.stop()
    save("layers_missing", ["$ cargo run --bin missing_layer   (it builds; the server prints:)"] + printed
         + [""] + talk)

    srv = start("same_type")
    talk = http("GET", "/")
    srv.stop()
    save("layers_same_type", ["$ cargo run --bin same_type"] + talk)

    compile_stop("layers_no_state", ["build", "--bin", "no_state"], "cargo run --bin no_state", max_lines=24)
    compile_stop("layers_no_clone", ["build", "--bin", "no_clone"], "cargo run --bin no_clone", max_lines=24)
    compile_stop("layers_no_clone_debug", ["build", "--bin", "no_clone_debug"], "cargo run --bin no_clone_debug",
                 max_lines=24)


PARTS = {"hello": hello_part, "path": path_part, "query": query_part, "headers": headers_part,
         "state": state_part, "layers": layers_part}

if __name__ == "__main__":
    for name in sys.argv[1:] or PARTS:
        t = time.time()
        PARTS[name]()
        print(f"-- {name} {time.time() - t:.1f} s")
