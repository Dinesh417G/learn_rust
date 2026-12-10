"""Build and run the Book 26 workspace (ws/, Rust as a Service lessons 5.0-5.4 and 6.0-6.12: .env files, the config
crate, configuration over HTTP, clap, gRPC with tonic: hello, streaming, authentication, tracing) on today's crates
(dotenvy 0.15.7, config 0.15, clap 4.6, axum 0.8.9, reqwest 0.13, tonic 0.14, prost 0.14) and save the REAL output as
<name>.out next to this file.

Every program runs in its own folder under ws/target/runs/<name>, which this runner fills with the .env and settings
files the run needs, so a run only sees the files written for it. Servers are started, asked and stopped by this
runner. Helpers come from Book 23's runner, which takes Book 9's.

Usage: python notes/book/rs4/code/ws_run.py [envfile|config|http|clap|tonic|stream|auth|trace|speed ...]   (no argument: all)
"""
import importlib.util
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
DEBUG = base.DEBUG
RUNS = WS / "target" / "runs"
save, cargo, compile_stop, clean = base.save, base.cargo, base.compile_stop, base.clean
http, curl = rs1.http, rs1.curl


def build(pkg, *bins):
    args = ["build", "-p", pkg] + [a for b in bins for a in ("--bin", b)]
    r = cargo(*args)
    if r.returncode:
        raise SystemExit(r.stderr[-3000:])


def folder(name, files=None):
    """A fresh run folder holding exactly the given files ({file name: text})."""
    d = RUNS / name
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for f, text in (files or {}).items():
        (d / f).write_text(text, encoding="utf-8")
    return d


def show_files(d):
    out = []
    for f in sorted(d.iterdir()):
        if f.is_file():
            out += [f"  ({f.name} holds:)"] + ["    " + l for l in f.read_text(encoding="utf-8").splitlines()]
    return out or ["  (the folder is empty)"]


def env_of(extra=None):
    e = {k: v for k, v in os.environ.items() if not k.startswith("APP_") and k not in ("TESTVAR", "RUST_LOG")}
    e.update(extra or {})
    return e


def run(exe, d, env=None, args=(), timeout=60):
    r = subprocess.run([str(DEBUG / f"{exe}.exe"), *args], cwd=d, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout, env=env_of(env))
    lines = clean(r.stdout + r.stderr).rstrip().splitlines()
    return ["  " + l for l in lines] + ([f"  (exit code {r.returncode})"] if r.returncode else [])


class Proc:
    """A program left running in the background; its printed lines are collected as they come."""

    def __init__(self, exe, d=WS, env=None, args=(), wait_port=None, host="::1"):
        self.p = subprocess.Popen([str(DEBUG / f"{exe}.exe"), *args], cwd=d, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                                  env=env_of(env))
        self.lines = []
        threading.Thread(target=self._read, daemon=True).start()
        if wait_port:
            fam = socket.AF_INET6 if ":" in host else socket.AF_INET
            for _ in range(100):
                s = socket.socket(fam)
                try:
                    s.settimeout(0.2)
                    s.connect((host, wait_port))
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


# ---------------------------------------------------------------------------------------------- 6.5.2
def envfile_part():
    build("settings", "envfile", "envfile_why")
    out = []
    d = folder("env_none")
    out += ["$ cargo run --bin envfile   (no .env, TESTVAR not set)"] + run("envfile", d)
    out += ["$ TESTVAR=hello cargo run --bin envfile   (no .env)"] + run("envfile", d, {"TESTVAR": "hello"})
    d = folder("env_space", {".env": "TESTVAR=from file\n"})
    out += ["", "$ cargo run --bin envfile   (the .env line as the video says it)"] + show_files(d) + run("envfile", d)
    out += ["$ cargo run --bin envfile_why   (the same, printing what dotenv() returned)"] + [
        l.replace(str(d), ".") for l in run("envfile_why", d)]
    d = folder("env_quoted", {".env": "# the line cards for the plant\nTESTVAR=\"from file\"   # quoted\n"})
    out += ["", "$ cargo run --bin envfile_why   (the value in quotes, and a comment)"] + show_files(d) + [
        l.replace(str(d), ".") for l in run("envfile_why", d)]
    out += ["$ TESTVAR=hello cargo run --bin envfile   (the .env file AND the variable)"] + run(
        "envfile", d, {"TESTVAR": "hello"})
    sub = d / "deeper" / "still deeper"
    sub.mkdir(parents=True)
    out += ["$ cd deeper/still deeper; cargo run --bin envfile_why   (no .env here, one two folders up)"] + [
        l.replace(str(d), ".") for l in run("envfile_why", sub)]
    save("envfile_run", out)


# ---------------------------------------------------------------------------------------------- 6.5.3
def config_part():
    build("settings", "config_minimal", "config_typed", "config_nested")
    out = []
    d = folder("cfg_none")
    out += ["$ cargo run --bin config_minimal   (no files, no variables)"] + run("config_minimal", d)
    out += ["$ TEST=test cargo run --bin config_minimal"] + run("config_minimal", d, {"TEST": "test"})
    out += ["$ APP_TEST=test cargo run --bin config_minimal"] + run("config_minimal", d, {"APP_TEST": "test"})
    out += ["$ APP_TEST=test APP_SECOND=second cargo run --bin config_minimal"] + run(
        "config_minimal", d, {"APP_TEST": "test", "APP_SECOND": "second"})
    d = folder("cfg_files", {".env": "APP_TEST=from_file\n", "settings.toml": 'test_toml = "from toml"\n'})
    out += ["", "$ cargo run --bin config_minimal   (a .env and a settings.toml)"] + show_files(d) + run(
        "config_minimal", d)
    out += ["$ APP_TEST_TOML=from_env cargo run --bin config_minimal   (the same key from a variable as well)"] + run(
        "config_minimal", d, {"APP_TEST_TOML": "from_env"})
    out += ["$ cargo run --bin config_typed   (the video's struct MyConfig)"] + run("config_typed", d)
    d2 = folder("cfg_missing", {"settings.toml": 'test_toml = "from toml"\n'})
    out += ["", "$ cargo run --bin config_typed   (settings.toml only: nothing gives `test`)"] + run(
        "config_typed", d2)
    d3 = folder("cfg_number", {"settings.toml": 'test_toml = "from toml"\ntest = 42\n'})
    out += ["", "$ cargo run --bin config_minimal   (a number in the file, read into HashMap<String, String>)"] + \
        show_files(d3) + run("config_minimal", d3)
    d4 = folder("cfg_table", {"settings.toml": 'test_toml = "from toml"\n\n[network_config]\naddress = "127.0.0.1"\n'
                                               'port = 3001\n'})
    out += ["", "$ cargo run --bin config_minimal   (a [network_config] section, read into the flat HashMap)"] + \
        show_files(d4) + run("config_minimal", d4)
    out += ["$ cargo run --bin config_nested   (the same file into MyConfig with a NetworkConfig inside)"] + run(
        "config_nested", d4)
    out += ["$ APP_NETWORK_CONFIG.PORT=80 cargo run --bin config_nested   (can a variable reach inside the section?)"] \
        + run("config_nested", d4, {"APP_NETWORK_CONFIG.PORT": "80"})
    d5 = folder("cfg_bad", {"settings.toml": 'test_toml = "from toml"\n\n[network_config]\naddress = "127.0.0.1"\n'
                                             'port = 70000\n'})
    out += ["", "$ cargo run --bin config_nested   (port = 70000 in the file)"] + run("config_nested", d5)
    d6 = folder("cfg_low", {"settings.toml": 'test_toml = "from toml"\n\n[network_config]\naddress = "127.0.0.1"\n'
                                             'port = 80\n'})
    out += ["$ cargo run --bin config_nested   (port = 80 in the file)"] + run("config_nested", d6)
    save("config_run", out)


# ---------------------------------------------------------------------------------------------- 6.5.4
def http_part():
    build("settings", "config_http")
    out = []
    for name, files, env, label in (
            ("http_plain", {}, {}, "(no files, no variables)"),
            ("http_mixed", {"settings.toml": 'test_toml = "from toml"\ntest_setting = "from toml"\n'},
             {"APP_TEST": "from_env", "APP_TEST_SETTING": "from_env"},
             "(settings.toml and two APP_ variables; one key, test_setting, comes from all three)")):
        d = folder(name, files)
        t0 = time.perf_counter()
        p = Proc("config_http", d, env)
        while time.perf_counter() - t0 < 8 and not any(l.startswith("{") for l in p.lines):
            time.sleep(0.02)
        took = time.perf_counter() - t0
        lines = p.stop()
        envs = " ".join(f"{k}={v}" for k, v in env.items())
        out += [f"$ {envs + ' ' if envs else ''}cargo run --bin config_http   {label}"]
        out += show_files(d) if files else []
        out += ["    " + l for l in lines] + [f"  (the map was printed {took:.2f} s after the start)", ""]
    save("http_run", out[:-1])


# ---------------------------------------------------------------------------------------------- 6.5.5
def clap_part():
    build("settings", "config_clap")
    d = folder("clap")
    out = []
    for args in ((), ("--help",), ("--version",), ("serve", "--help")):
        out += [f"$ cargo run --bin config_clap -- {' '.join(args)}".rstrip(" -")] + run("config_clap", d, args=args)
        out.append("")
    for args in (("serve", "-p", "70000"), ("serve", "--port", "abc"), ("srve",), ("serve", "--prot", "3002")):
        out += [f"$ cargo run --bin config_clap -- {' '.join(args)}"] + run("config_clap", d, args=args) + [""]
    for args, port, host in ((("serve",), 3001, "127.0.0.1"), (("serve", "-a", "0.0.0.0", "-p", "3002"), 3002,
                                                                "127.0.0.1")):
        p = Proc("config_clap", d, args=args, wait_port=port, host=host)
        talk = base.http("GET", "/", port=port)
        lines = p.stop()
        out += [f"$ cargo run --bin config_clap -- {' '.join(args)}"] + printed(lines) + talk + [""]
    save("clap_run", out[:-1])


# ---------------------------------------------------------------------------------------------- 6.6.2-6.6.5
def pair(pkg, client="client", port=50051, server_env=None, wait=0.0):
    """Start <pkg>-server, run <pkg>-<client> once, stop the server; return (client lines, server lines)."""
    srv = Proc(f"{pkg}-server", WS, server_env, wait_port=port)
    time.sleep(wait)
    talk = run(f"{pkg}-{client}", WS)
    return talk, srv.stop()


def tonic_part():
    compile_stop("tonic_course", ["build", "-p", "course_tonic"],
                 "cargo build   (the course's hello_tonic, with the versions cargo add picks today)")
    build("hello_tonic")
    talk, srv = pair("hello_tonic")
    save("tonic_run", ["$ cargo run --bin hello_tonic-server   (left running)", "$ cargo run --bin hello_tonic-client",
                       "  (the client prints:)"] + ["  " + l for l in talk] + [""] + printed(srv))
    save("tonic_noserver", ["$ cargo run --bin hello_tonic-client   (no server running)"] + run(
        "hello_tonic-client", WS))
    srv = Proc("hello_tonic-server", WS, wait_port=50051)
    knocks = []
    for host, fam in (("::1", socket.AF_INET6), ("127.0.0.1", socket.AF_INET)):
        s = socket.socket(fam)
        s.settimeout(3)
        t0 = time.perf_counter()
        try:
            s.connect((host, 50051))
            res = "connected"
        except OSError as e:
            res = f"refused ({e.__class__.__name__})"
        knocks.append(f"  {host:>9} port 50051 -> {res}   ({(time.perf_counter() - t0) * 1000:.0f} ms)")
        s.close()
    srv.stop()
    save("tonic_ipv4", ["$ cargo run --bin hello_tonic-server   (binds [::1]:50051; this runner knocks on both "
                        "loopback addresses)"] + knocks)
    r = cargo("clippy", "-p", "hello_tonic", "--bin", "hello_tonic-server")
    lines, take = [], False
    for l in r.stderr.splitlines():
        if l.startswith("warning: useless conversion"):
            take = True
        if take:
            if not l.strip():
                break
            lines.append(re.sub(r"--> .*[\\/]", "--> ", l.rstrip()))
    save("tonic_clippy", ["$ cargo clippy --bin hello_tonic-server"] + (lines or ["  (no warning)"]))
    save("tonic_wire", ["$ cargo run --bin hello_tonic-wire"] + run("hello_tonic-wire", WS))
    gen = sorted((WS / "target" / "debug" / "build").glob("hello_tonic-*/out/hello.rs"))[-1]
    text = gen.read_text(encoding="utf-8").splitlines()
    first = text.index(next(l for l in text if l.startswith("pub struct HelloRequest")))
    save("tonic_generated", [f"(target/debug/build/hello_tonic-.../out/hello.rs: {len(text)} lines written by "
                             f"tonic-prost-build from a {len((WS / 'hello_tonic' / 'proto' / 'hello.proto').read_text().splitlines())}-line hello.proto; "
                             f"the first message:)"] + text[first - 3:first + 4]
         + [f"(line {next(i for i, l in enumerate(text, 1) if 'pub trait Greeter' in l) - 1}: "
            f"{text[next(i for i, l in enumerate(text) if 'pub trait Greeter' in l) - 1].strip()}, the line above "
            f"the server's trait)"]
         + [f"(lines with 'pub trait Greeter': {sum('pub trait Greeter' in l for l in text)}, "
            f"'pub struct GreeterClient': {sum('pub struct GreeterClient' in l for l in text)}, "
            f"'pub struct GreeterServer': {sum('pub struct GreeterServer' in l for l in text)})"])

    def crates(*extra):
        r = cargo("tree", "-p", "hello_tonic", "--prefix", "none", *extra)
        return len({l.replace(" (*)", "").strip() for l in r.stdout.splitlines() if l.strip()})
    pv = subprocess.run(["protoc", "--version"], capture_output=True, text=True).stdout.strip()
    save("tonic_deps", ["$ protoc --version", f"  {pv}",
                        "$ cargo tree -p hello_tonic   (different crates, counted)",
                        f"  everything: {crates()}   in the program itself: {crates('-e', 'normal')}   "
                        f"only for building (the code generator): {crates() - crates('-e', 'normal')}"])


# ---------------------------------------------------------------------------------------------- 6.6.6-6.6.8
def stream_part():
    build("tonic_stream")
    talk, srv = pair("tonic_stream", port=10000)
    save("stream_run", ["$ cargo run --bin tonic_stream-server   (left running)",
                        "$ cargo run --bin tonic_stream-client", "  (the client prints:)"]
         + ["  " + l for l in talk] + [""] + printed(srv))
    p = Proc("tonic_stream-server", WS, wait_port=10000)
    talk = run("tonic_stream-quitter", WS)
    time.sleep(0.5)
    again = run("tonic_stream-client", WS)
    srv = p.stop()
    save("stream_quit", ["$ cargo run --bin tonic_stream-server   (left running)",
                         "$ cargo run --bin tonic_stream-quitter   (asks for 1000 squares, reads 3, hangs up)",
                         "  (the client prints:)"] + ["  " + l for l in talk]
         + ["$ cargo run --bin tonic_stream-client   (straight after, the ordinary client)",
            f"  ({sum('RESULT=' in l for l in again)} RESULT lines, the same as before)", ""] + printed(
        [re.sub(r"Request \{ metadata: .*", "Request { ... }", l) for l in srv][:6]
        + [f"(and {sum('Got a request' in l for l in srv) - 1} more 'Got a request' lines)"]))


# ---------------------------------------------------------------------------------------------- 6.6.10
def auth_part():
    build("tonic_auth")
    srv = Proc("tonic_auth-server", WS, wait_port=50051)
    good = run("tonic_auth-client", WS)
    none = run("tonic_auth-notoken", WS)
    bad = run("tonic_auth-badclient", WS)
    hello = run("hello_tonic-client", WS)
    lines = srv.stop()
    save("auth_run", ["$ cargo run --bin tonic_auth-server   (left running)",
                      "$ cargo run --bin tonic_auth-client   (token: Bearer some-secret-token)"] + good
         + ["", "$ cargo run --bin tonic_auth-notoken   (the insert line taken out, as at the end of the video)"]
         + none
         + ["", "$ cargo run --bin tonic_auth-badclient   (token: Bearer wrong-token)"] + bad
         + ["", "$ cargo run --bin hello_tonic-client   (no token at all, and the proto's package is hello, "
                "not tonic_auth)"] + hello + [""] + printed(lines))


# ---------------------------------------------------------------------------------------------- 6.6.11
def trace_part():
    build("tonic_tracing")
    # no knock on the port first: this server logs every connection, and the knock would show up as one
    srv = Proc("tonic_tracing-server", WS)
    time.sleep(2.0)
    talk = run("tonic_tracing-client", WS)
    reg = re.compile(r"C:\\Users\\[^\\]+\\\.cargo\\registry\\src\\index\.crates\.io-[0-9a-f]+\\")
    lines = [reg.sub(lambda m: "<registry>\\", l) for l in srv.stop()]
    save("trace_run", ["$ cargo run --bin tonic_tracing-server   (left running)",
                       "$ cargo run --bin tonic_tracing-client", "  (the client prints:)"]
         + ["  " + l for l in talk] + [""] + printed(lines))


# ---------------------------------------------------------------------------------------------- 6.6.5 / 6.6.12
def speed_part():
    r = cargo("build", "--release", "-p", "speed")
    if r.returncode:
        raise SystemExit(r.stderr[-3000:])
    out = []
    for i in range(3):
        p = subprocess.run([str(WS / "target" / "release" / "speed.exe")], cwd=WS, capture_output=True, text=True,
                           encoding="utf-8", timeout=120)
        lines = p.stdout.rstrip().splitlines()
        out += [f"$ cargo run --release -p speed   (run {i + 1} of 3)"] + ["  " + l for l in
                                                                          (lines if i == 0 else lines[1:])] + [""]
    save("speed_run", out[:-1])


PARTS = {"envfile": envfile_part, "config": config_part, "http": http_part, "clap": clap_part, "tonic": tonic_part,
         "stream": stream_part, "auth": auth_part, "trace": trace_part, "speed": speed_part}

if __name__ == "__main__":
    for name in sys.argv[1:] or PARTS:
        t = time.time()
        PARTS[name]()
        print(f"-- {name} {time.time() - t:.1f} s")
