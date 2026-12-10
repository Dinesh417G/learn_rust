"""Build and run the Book 25 workspace (ws/, Rust as a Service lessons 3.0-3.7 and 4.0: tracing, Tower's trace layer,
timing spans, request spans, logs to a file and to JSON, OpenTelemetry, OpenAPI) on axum 0.8.9, tower-http 0.7,
tracing-subscriber 0.3.23, tracing-appender 0.2.5, opentelemetry 0.33, utoipa 6, and save the REAL output as
<name>.out next to this file.

Every server is started with ws/ as its working folder, asked by this runner and stopped. The OpenTelemetry run sends
its spans to a Jaeger all-in-one container (jaegertracing/jaeger:2.13.0, OTLP on 4317, UI and API on 16686), which this
runner starts and removes. Helpers come from Book 23's runner, which takes Book 9's.

Usage: python notes/book/rs3/code/ws_run.py [levels|tower|timing|spans|files|otel|openapi ...]   (no argument: all)
"""
import importlib.util
import json
import os
import pathlib
import re
import socket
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


sys.modules["ws_run"] = _load("f3c_run", HERE.parents[1] / "f3c" / "code" / "ws_run.py")
rs1 = _load("rs1_run", HERE.parents[1] / "rs1" / "code" / "ws_run.py")

base = rs1.base
base.HERE = HERE
base.WS = HERE / "ws"
base.DEBUG = base.WS / "target" / "debug"
rs1.WS = base.WS
WS = base.WS
save, cargo, compile_stop, clean = base.save, base.cargo, base.compile_stop, base.clean
http, curl = rs1.http, rs1.curl
PORT = 3001
STAMP = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+Z")


class Server(base.Server):
    """base.Server with an environment and a choice of debug or release build."""

    def __init__(self, exe, env=None, release=False):
        e = dict(os.environ)
        e.pop("RUST_LOG", None)
        e.update(env or {})
        d = WS / "target" / ("release" if release else "debug")
        self.p = subprocess.Popen([str(d / f"{exe}.exe")], cwd=WS, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding="utf-8", errors="replace", env=e)
        self.lines = []
        threading.Thread(target=self._read, daemon=True).start()
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", PORT), timeout=0.2).close()
                break
            except OSError:
                if self.p.poll() is not None:
                    break
                time.sleep(0.1)


def build(*bins, release=False, pkg="service"):
    args = ["build", "-p", pkg] + [a for b in bins for a in ("--bin", b)] + (["--release"] if release else [])
    r = cargo(*args)
    if r.returncode:
        raise SystemExit(r.stderr[-3000:])


def printed(srv, title="(the server prints:)"):
    time.sleep(0.4)
    return [f"  {title}"] + ["    " + l for l in srv.lines] if srv.lines else [f"  {title}", "    (nothing)"]


# ---------------------------------------------------------------------------------------------- 3.1
def levels_part():
    build("levels")
    build("plain_levels", pkg="plain")
    out = []
    for exe, pkg in (("levels", "service"), ("plain_levels", "plain")):
        for env in ({}, {"RUST_LOG": "info"}, {"RUST_LOG": "debug"}):
            srv = Server(exe, env)
            talk = http("GET", "/")
            srv.stop()
            label = " ".join(f"{k}={v}" for k, v in env.items()) or "(RUST_LOG not set)"
            out += [f"$ cargo run -p {pkg} --bin {exe}   {label}", talk[0].strip() + "  " + talk[1].strip()]
            out += printed(srv) + [""]
    save("levels_run", out)
    r = cargo("tree", "-p", "service", "-e", "features", "-i", "tracing-subscriber")
    feats = sorted(set(re.findall(r'tracing-subscriber feature "([^"]+)"', r.stdout)))
    r2 = cargo("tree", "-p", "plain", "-e", "features", "-i", "tracing-subscriber")
    feats2 = sorted(set(re.findall(r'tracing-subscriber feature "([^"]+)"', r2.stdout)))
    save("levels_features", ["$ cargo tree -e features -i tracing-subscriber   (the features switched on)",
                             "  package service: " + ", ".join(feats), "  package plain:   " + ", ".join(feats2)])


# ---------------------------------------------------------------------------------------------- 3.2
def tower_part():
    build("tower_trace")
    srv = Server("tower_trace", {"RUST_LOG": "debug"})
    talk = http("GET", "/") + http("GET", "/favicon.ico")
    srv.stop()
    save("tower_run", ["$ RUST_LOG=debug cargo run --bin tower_trace", "  (asked: GET /, then GET /favicon.ico)"]
         + printed(srv))
    srv = Server("tower_trace", {"RUST_LOG": "info"})
    http("GET", "/")
    srv.stop()
    save("tower_info", ["$ RUST_LOG=info cargo run --bin tower_trace   (GET /)"] + printed(srv))


# ---------------------------------------------------------------------------------------------- 3.3
def timing_part():
    build("timing")
    build("timing", release=True)
    out = []
    for rel in (False, True):
        srv = Server("timing", release=rel)
        for _ in range(5):
            http("GET", "/")
            time.sleep(0.2)
        srv.stop()
        out += [f"$ cargo run {'--release ' if rel else ''}--bin timing   (GET / five times)"] + printed(srv) + [""]
    save("timing_run", out)


# ---------------------------------------------------------------------------------------------- 3.4
def spans_part():
    build("axum_spans")
    srv = Server("axum_spans")
    http("GET", "/")
    http("GET", "/favicon.ico")
    srv.stop()
    save("spans_run", ["$ cargo run --bin axum_spans   (asked: GET /, then GET /favicon.ico)"] + printed(srv))


# ---------------------------------------------------------------------------------------------- 3.5 / 3.6
def show_logdir():
    out = []
    d = WS / "test.log"
    for f in sorted(d.iterdir()):
        raw = f.read_bytes().decode("utf-8", "replace")
        out += [f"  test.log/{f.name}   ({f.stat().st_size} bytes):"]
        out += ["    " + l.replace("\x1b", "\\x1b") for l in raw.splitlines()]
    return out


def files_part():
    import shutil
    build("to_file", "to_json")
    for exe, name in (("to_file", "files_run"), ("to_json", "json_run")):
        shutil.rmtree(WS / "test.log", ignore_errors=True)
        lines = base.run(exe, cwd=WS)
        save(name, [f"$ cargo run --bin {exe}", "  (the terminal shows:)"] + (["    " + l for l in lines] or ["    (nothing)"])
             + ["", "$ dir test.log"] + show_logdir())
    shutil.rmtree(WS / "test.log", ignore_errors=True)


# ---------------------------------------------------------------------------------------------- 3.7
def jaeger(path):
    with urllib.request.urlopen(f"http://127.0.0.1:16686{path}", timeout=10) as r:
        return json.loads(r.read())


def otel_part():
    compile_stop("otel_course", ["build", "-p", "service", "--bin", "otel"],
                 "cargo run --bin otel   (the course's otel_minimal on opentelemetry 0.33)", first_only=False,
                 max_lines=40)
    build("otel_today")
    subprocess.run(["docker", "rm", "-f", "jaeger"], capture_output=True)
    subprocess.run(["docker", "run", "-d", "--name", "jaeger", "-p", "16686:16686", "-p", "4317:4317",
                    "jaegertracing/jaeger:2.13.0"], capture_output=True, check=True)
    for _ in range(60):
        try:
            jaeger("/api/services")
            break
        except Exception:
            time.sleep(1)
    srv = Server("otel_today")
    talk = []
    for _ in range(3):
        talk += http("GET", "/")
    time.sleep(7)  # the batch exporter sends every 5 s
    srv.stop()
    time.sleep(2)
    services = jaeger("/api/services")["data"]
    traces = jaeger("/api/traces?service=hello_world&limit=20")["data"]
    out = ["$ docker run -d --name jaeger -p 16686:16686 -p 4317:4317 jaegertracing/jaeger:2.13.0",
           "$ cargo run --bin otel_today   (GET / three times)", talk[0].strip() + "  " + talk[1].strip(),
           "", "(Jaeger's API afterwards)", f"  services: {', '.join(sorted(services))}",
           f"  traces for hello_world: {len(traces)}"]
    for t in traces[:1]:
        spans = sorted(t["spans"], key=lambda s: s["startTime"])
        out.append(f"  one trace, id {t['traceID'][:8]}..., {len(spans)} spans:")
        for s in spans:
            tags = {g["key"]: g["value"] for g in s["tags"]}
            keep = {k: v for k, v in tags.items() if k in ("method", "uri", "request_id", "code.file.path",
                                                             "code.line.number", "code.filepath", "code.lineno",
                                                             "busy_ns", "idle_ns", "level")}
            out.append(f"    {s['operationName']:9} {s['duration']:>6} us   " + ", ".join(f"{k}={v}" for k, v in keep.items()))
            for lg in s.get("logs", []):
                f = {g["key"]: g["value"] for g in lg["fields"]}
                out.append(f"      event: {f.get('event', f)}  level={f.get('level', '?')}")
    save("otel_run", out)

    # the video's load test (he used the Go tool ali at 500-5000 requests a second): 2000 requests from 50 threads
    from concurrent.futures import ThreadPoolExecutor
    srv = Server("otel_today")
    def one(_):
        t = time.perf_counter()
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/", timeout=10) as r:
            r.read()
            code = r.status
        return code, (time.perf_counter() - t) * 1000
    t0 = time.perf_counter()
    with ThreadPoolExecutor(50) as ex:
        res = list(ex.map(one, range(2000)))
    wall = time.perf_counter() - t0
    time.sleep(8)
    srv.stop()
    time.sleep(3)
    ms = sorted(m for _, m in res)
    codes = sorted(set(c for c, _ in res))
    got = jaeger("/api/traces?service=hello_world&limit=5000&lookback=1h")["data"]
    durs = sorted(s["duration"] for t in got for s in t["spans"] if s["operationName"] == "request")
    q = lambda xs, f: xs[min(len(xs) - 1, int(len(xs) * f))]
    save("otel_load", ["$ (2000 GET / from 50 threads at once, timed by this runner)",
                       f"  {len(res)} answers in {wall:.1f} s = {len(res) / wall:.0f} a second, status codes: {codes}",
                       f"  round trip seen by the client: median {q(ms, .5):.1f} ms, 90% {q(ms, .9):.1f} ms, worst {ms[-1]:.1f} ms",
                       f"  Jaeger afterwards: {len(got)} traces for hello_world (3 from the first run + this load)",
                       f"  'request' span seen by the server: median {q(durs, .5)} us, 90% {q(durs, .9)} us, worst {durs[-1]} us"])
    subprocess.run(["docker", "rm", "-f", "jaeger"], capture_output=True)

    # and with no collector at all
    srv = Server("otel_today")
    talk = http("GET", "/") + http("GET", "/")
    time.sleep(7)
    srv.stop()
    save("otel_nocollector", ["$ docker rm -f jaeger; cargo run --bin otel_today   (nobody listens on 4317; GET / twice)"]
         + [talk[0].strip() + "  " + talk[1].strip(), talk[3].strip() + "  " + talk[4].strip()] + printed(srv))


# ---------------------------------------------------------------------------------------------- 4.0
def openapi_part():
    build("openapi")
    srv = Server("openapi")
    talk = http("GET", "/")
    with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api-docs/openapi.json") as r:
        doc = json.loads(r.read())
    pages = []
    for p in ("/swagger-ui", "/swagger-ui/", "/redoc"):
        rr = subprocess.run(["curl.exe", "-s", "-o", "NUL", "-w", "%{http_code} %{content_type} %{size_download} bytes"
                             " -> %{redirect_url}", f"http://127.0.0.1:{PORT}{p}"], capture_output=True, text=True)
        pages.append(f"  GET {p:13} {rr.stdout.replace(' -> ', '') if rr.stdout.endswith('-> ') else rr.stdout}")
    srv.stop()
    save("openapi_run", ["$ cargo run --bin openapi"] + talk + ["", "> GET /api-docs/openapi.json   (pretty-printed)"]
         + ["  " + l for l in json.dumps(doc, indent=2).splitlines()] + ["", "(the two documentation pages)"] + pages)

    build("openapi_fixed")
    srv = Server("openapi_fixed")
    talk = http("GET", "/")
    with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api-docs/openapi.json") as r:
        doc = json.loads(r.read())
    srv.stop()
    resp = doc["paths"]["/"]["get"]["responses"]["200"]["content"]["application/json"]
    save("openapi_fixed", ["$ cargo run --bin openapi_fixed   (second field hello_again, body = HelloWorld)"] + talk
         + ["", "> GET /api-docs/openapi.json   (the 200 reply and the HelloWorld schema)"]
         + ["  " + l for l in json.dumps({"200 content": resp, "HelloWorld": doc["components"]["schemas"]["HelloWorld"]},
                                         indent=2).splitlines()])


PARTS = {"levels": levels_part, "tower": tower_part, "timing": timing_part, "spans": spans_part, "files": files_part,
         "otel": otel_part, "openapi": openapi_part}

if __name__ == "__main__":
    for name in sys.argv[1:] or PARTS:
        t = time.time()
        PARTS[name]()
        print(f"-- {name} {time.time() - t:.1f} s")
