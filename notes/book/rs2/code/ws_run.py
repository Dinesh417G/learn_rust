"""Build and run the Book 24 workspace (ws/, Rust as a Service lessons 2.8-2.21: nested routers, calling other
services, status codes, IntoResponse and errors, static files, header auth, middleware, layers) offline on axum 0.8.9,
tower-http 0.6, reqwest 0.13, and save the REAL output as <name>.out next to this file.

Every server is started with ws/ as its working folder (ServeDir reads ws/web), asked by this runner (urllib, curl,
a raw socket) and stopped. Helpers come from Book 23's runner (notes/book/rs1/code/ws_run.py), which takes Book 9's.
The lock file started as Book 8's so every crate resolves from the local cache (want 0.3.2 is not cached).

Usage: python notes/book/rs2/code/ws_run.py [nest|client|status|responses|static|auth|layers ...]   (no argument: all)
"""
import pathlib
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
import importlib.util  # noqa: E402


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


sys.modules["ws_run"] = _load("f3c_run", HERE.parents[1] / "f3c" / "code" / "ws_run.py")  # Book 9's, as rs1 imports it
rs1 = _load("rs1_run", HERE.parents[1] / "rs1" / "code" / "ws_run.py")  # Book 23's runner

base = rs1.base
base.HERE = HERE
base.WS = HERE / "ws"
base.DEBUG = base.WS / "target" / "debug"
rs1.WS = base.WS
save, cargo, compile_stop = base.save, base.cargo, base.compile_stop
build, start, http, curl, raw = rs1.build, rs1.start, rs1.http, rs1.curl, rs1.raw


def printed_after(srv, n):
    return ["  (the server prints:)"] + ["  " + l for l in srv.lines[n:] if l.strip()]


# ---------------------------------------------------------------------------------------------- 6.2.12 / 6.2.13
def nest_part():
    build("nested", "nested_state", "nest_root")
    srv = start("nested")
    talk = []
    for p in ["/1", "/2", "/1/", "/", "/3"]:
        talk += http("GET", p)
    srv.stop()
    save("nest_run", ["$ cargo run --bin nested"] + talk)

    srv = start("nested_state")
    talk = []
    for p in ["/", "/1", "/1", "/2", "/"]:
        talk += http("GET", p)
    srv.stop()
    save("nest_state", ["$ cargo run --bin nested_state"] + talk)
    save("nest_root", ["$ cargo run --bin nest_root   (the service nested at \"/\")"] + base.run("nest_root", timeout=20))


# ---------------------------------------------------------------------------------------------- 6.2.14
def timed(path, n=3):
    out = []
    for _ in range(n):
        t = time.perf_counter()
        r = http("GET", path)
        out += r[:1] + [f"  {r[-1].strip()}   ({(time.perf_counter() - t) * 1000:.0f} ms)"]
    return out


def client_part():
    build("client", "client_ip")
    srv = start("client")
    talk = timed("/")
    n = len(srv.lines)
    talk += http("GET", "/inc")
    talk += printed_after(srv, n)
    printed = srv.stop()
    save("client_run", ["$ cargo run --bin client   (the server prints, start to end:)"] + ["  " + l for l in printed]
         + ["", "(asked by this runner:)"] + talk)
    srv = start("client_ip")
    talk = timed("/")
    srv.stop()
    save("client_ip", ["$ cargo run --bin client_ip   (the handler calls 127.0.0.1 instead of localhost)"] + talk)


# ---------------------------------------------------------------------------------------------- 6.2.15
def status_part():
    build("status")
    srv = start("status")
    talk = http("GET", "/") + http("GET", "/teapot")
    lines = ["", "(every byte of the 418 reply:)"] + ["  " + l for l in raw(
        b"GET /teapot HTTP/1.1\r\nHost: 127.0.0.1:3001\r\nConnection: close\r\n\r\n")]
    srv.stop()
    save("status_run", ["$ cargo run --bin status"] + talk + lines)


# ---------------------------------------------------------------------------------------------- 6.2.16
def responses_part():
    build("responses")
    srv = start("responses")
    talk = []
    for p in ["/html", "/json", "/error"]:
        talk += http("GET", p)
    seen = {}
    for p in ["/maybe", "/verbose"]:
        for _ in range(7):  # 7 calls, 0.5 s apart: the clock's second % 3 picks the answer
            sec = int(time.time())
            r = http("GET", p)
            body = r[-1].strip() if len(r) > 2 else "(empty body)"
            seen.setdefault(p, []).append(f"  second {sec} (% 3 = {sec % 3}): {r[1].split()[0]}  {body}")
            time.sleep(0.5)
    srv.stop()
    out = ["$ cargo run --bin responses"] + talk
    for p, rows in seen.items():
        out += [f"> GET {p}   (7 times, half a second apart)"] + rows
    save("responses_run", out)
    compile_stop("responses_two_types", ["build", "--bin", "two_types"], "cargo run --bin two_types", max_lines=22)


# ---------------------------------------------------------------------------------------------- 6.2.18
def static_part():
    build("static_files")
    srv = start("static_files")
    talk = []
    for p in ["/static", "/demo.html", "/demo2.html", "/", "/web/demo.html"]:
        talk += http("GET", p)
    talk += ["", "(a path that climbs out of web/, sent as raw bytes so nothing tidies it first:)"]
    talk += ["  " + l for l in raw(b"GET /../Cargo.toml HTTP/1.1\r\nHost: 127.0.0.1:3001\r\nConnection: close\r\n\r\n")]
    talk += ["  " + l for l in raw(
        b"GET /..%2FCargo.toml HTTP/1.1\r\nHost: 127.0.0.1:3001\r\nConnection: close\r\n\r\n")]
    srv.stop()
    save("static_run", ["$ cargo run --bin static_files   (folder ws/web holds demo.html)"] + talk)


# ---------------------------------------------------------------------------------------------- 6.2.19-6.2.21
def own_client(exe, label):
    """These programs call themselves 1 s after start; wait for their printed lines, then ask from outside."""
    srv = start(exe)
    time.sleep(2.5)
    printed = list(srv.lines)
    talk = []
    for hdr in ({"x-request-id": "1234"}, {"x-request-id": "bad"}, {}):
        talk += [f"  (header {hdr if hdr else 'none'})"] + http("GET", "/", headers=hdr)
    talk += http("GET", "/nothing-here", headers={"x-request-id": "1234"})
    talk += http("GET", "/nothing-here")
    srv.stop()
    save(exe, [f"$ cargo run --bin {exe}   {label}"] + ["  " + l for l in printed]
         + ["", "(then asked from outside:)"] + talk)


def auth_part():
    build("header_auth", "mw_auth", "mw_inject")
    own_client("header_auth", "(it calls itself with x-request-id: 1234; the server prints:)")
    own_client("mw_auth", "(it calls itself with 1234, then with bad; the server prints:)")
    own_client("mw_inject", "(it calls itself with 1234, then with bad; the server prints:)")
    build("mw_layer")
    own_client("mw_layer", "(.layer instead of .route_layer; it calls itself with 1234, then bad; the server prints:)")


# ---------------------------------------------------------------------------------------------- 6.2.22
def merge_part():
    build("merge", "merge_clash", "public_private")
    srv = start("merge")
    talk = http("GET", "/") + http("GET", "/other")
    srv.stop()
    save("merge_run", ["$ cargo run --bin merge"] + talk)
    save("merge_clash", ["$ cargo run --bin merge_clash   (both routers want \"/\")"] + base.run("merge_clash", timeout=20))
    srv = start("public_private")
    talk = http("GET", "/") + http("GET", "/secret") + http("GET", "/secret", headers={"x-request-id": "1234"})
    talk += http("GET", "/nothing-here")
    srv.stop()
    save("merge_public_private", ["$ cargo run --bin public_private"] + talk)


# ---------------------------------------------------------------------------------------------- 6.2.23
def curl_size(path, *enc):
    args = ["curl.exe", "-s", "-o", "NUL", "-w", "%{http_code}, %{size_download} bytes", "-D", "-"]
    if enc:
        args += ["-H", f"Accept-Encoding: {enc[0]}"]
    r = subprocess.run(args + [f"http://127.0.0.1:3001{path}"], capture_output=True, text=True)
    head = r.stdout.replace("\r", "").splitlines()
    ce = next((l for l in head if l.lower().startswith("content-encoding")), "content-encoding: (none)")
    vary = "; ".join(l for l in head if l.lower().startswith("vary"))
    return f"  Accept-Encoding: {enc[0] if enc else '(none sent)':16} -> {head[-1]:>17}   {ce}   {vary}"


def layers_part():
    build("compression", "service_builder")
    srv = start("compression")
    rows = [curl_size("/")] + [curl_size("/", e) for e in ("gzip", "deflate", "br", "zstd", "gzip, br, zstd")]
    srv.stop()
    save("layers_compression", ["$ cargo run --bin compression   (curl, one request per line)"] + rows)

    srv = start("service_builder")
    rows = [curl_size("/", "gzip")]
    rows += curl("/", "-X", "OPTIONS", "-H", "Origin: http://hmi.local", "-H", "Access-Control-Request-Method: POST")
    srv.stop()
    save("layers_service_builder", ["$ cargo run --bin service_builder"] + rows)

    build("limit", "limit_global", "stamp")
    import threading

    def six():
        done, gate, t0 = [], threading.Barrier(6), time.perf_counter()

        def one():
            gate.wait()
            http("GET", "/")
            done.append(time.perf_counter())

        ts = [threading.Thread(target=one) for _ in range(6)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        return "  " + "  ".join(f"{e:.1f}" for e in sorted(d - t0 for d in done))

    out = []
    for exe, layer in (("limit", "ConcurrencyLimitLayer::new(2)"), ("limit_global", "GlobalConcurrencyLimitLayer::new(2)")):
        srv = start(exe)
        out += [f"$ cargo run --bin {exe}   ({layer}, each answer takes 1 s)",
                "  6 requests sent at the same moment, three times; seconds until each answer arrived:"]
        out += [six() for _ in range(3)]
        srv.stop()
    save("layers_limit", out)
    srv = start("stamp")
    rows = curl("/")
    srv.stop()
    save("layers_stamp", ["$ cargo run --bin stamp"] + rows[1:])


PARTS = {"nest": nest_part, "client": client_part, "status": status_part, "responses": responses_part,
         "static": static_part, "auth": auth_part, "merge": merge_part, "layers": layers_part}

if __name__ == "__main__":
    for name in sys.argv[1:] or PARTS:
        t = time.time()
        PARTS[name]()
        print(f"-- {name} {time.time() - t:.1f} s")
