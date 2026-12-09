"""Build and run the Book 15 workspace (ws/, Ultimate Rust Foundations: Next Steps, lessons 1.0-1.4) and save the
REAL output as <name>.out next to this file.

Parts:
  proto   shared_data tests + an ACK on the wire (3.1.1)
  ack     server + collector, the ACK lines (3.1.1)
  queue   collector first, server 8 s later: Book 14's binaries against today's (rows stored in SQLite)
  diet    release-profile ladder for the collector, cargo tree, panic unwind vs abort (3.1.3)
  read    four ways to count lines, small file and a 1 GB file (3.1.4)
  adapter the streaming upper-case server, fetched over HTTP; the pin corner (3.1.5)

Usage: python notes/book/n1/code/ws_run.py [part ...]   (no argument: all)
"""
import os
import pathlib
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"
DEBUG = WS / "target" / "debug"
RELEASE = WS / "target" / "release"
BOOK14 = HERE.parents[1] / "f5b" / "code" / "ws" / "target" / "debug"
SCRATCH = pathlib.Path(tempfile.gettempdir()) / "book15_files"


def save(name, lines):
    (HERE / f"{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"{name:22} {len(lines)} lines")


def cargo(*args):
    return subprocess.run(["cargo", *args, "--offline", "--color", "never"], cwd=WS, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def tidy(line):
    return re.sub(r"thread '(\w+)' \(\d+\)", r"thread '\1'", line.rstrip())


def build(*pkgs, release=False):
    args = ["build", "-q"] + (["--release"] if release else [])
    for p in pkgs:
        args += ["-p", p]
    r = cargo(*args, "--bins")
    if r.returncode:
        print(r.stderr[-3000:])
        raise SystemExit("build failed")


def compile_stop(name, args, label, max_lines=None):
    r = cargo(*args)
    out, taking = [], False
    for l in r.stderr.splitlines():
        l = l.rstrip()
        if re.match(r"^error(\[\w+\])?: ", l) and not re.match(r"^error: (aborting|could not)", l):
            if out:
                break
            taking = True
        if taking:
            if l.lstrip().startswith(("= help:", "= note:")):
                continue
            if "-->" in l:
                l = re.sub(r"--> .*[\\/]", "--> ", l)
            out.append(l)
    if max_lines and len(out) > max_lines:
        out = out[:max_lines] + ["   ... (rest of the message cut)"]
    save(name, [f"$ {label}"] + out)


class Proc:
    """A running program whose output lines are collected with the seconds since t0."""
    def __init__(self, who, exe, cwd, t0, lines, args=()):
        e = dict(os.environ)
        e.pop("RUST_BACKTRACE", None)
        self.p = subprocess.Popen([str(exe), *args], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding="utf-8", errors="replace", env=e)
        lines.append((time.time() - t0, who, f"--- {who} started ---"))

        def pump():
            for l in self.p.stdout:
                lines.append((time.time() - t0, who, tidy(l)))
        threading.Thread(target=pump, daemon=True).start()

    def kill(self):
        self.p.kill()


def fmt(lines):
    lines = sorted(lines, key=lambda x: x[0])
    return [f"{t:5.2f}s {who:9} | {l}" for t, who, l in lines if l.strip()]


def fresh_db(folder):
    """A server folder with .env, migrations and a new, migrated collection.db."""
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(WS / "server" / ".env", folder / ".env")
    shutil.copytree(WS / "server" / "migrations", folder / "migrations", dirs_exist_ok=True)
    for args in (["database", "create"], ["migrate", "run"]):
        subprocess.run(["sqlx", *args], cwd=folder, capture_output=True, text=True)


def rows(folder):
    con = sqlite3.connect(folder / "collection.db")
    n = con.execute("SELECT COUNT(*) FROM timeseries").fetchone()[0]
    con.close()
    return n


# ------------------------------------------------------------------------------------------------ 3.1.1
def proto_part():
    build("shared_data")
    r = cargo("test", "-p", "shared_data", "--lib")
    save("sd_test", ["$ cargo test -p shared_data"] +
         [l for l in r.stdout.splitlines() if l.startswith(("running", "test "))])
    r = subprocess.run([str(DEBUG / "show_ack.exe")], capture_output=True, text=True)
    save("show_ack", ["$ cargo run -p shared_data --bin show_ack"] + r.stdout.splitlines())


def ack_part():
    build("server", "collector")
    srv = pathlib.Path(tempfile.mkdtemp(prefix="server_"))
    col = pathlib.Path(tempfile.mkdtemp(prefix="collector_"))
    fresh_db(srv)
    t0, lines = time.time(), []
    server = Proc("server", DEBUG / "server.exe", srv, t0, lines)
    time.sleep(1.0)
    collector = Proc("collector", DEBUG / "collector.exe", col, t0, lines)
    time.sleep(5.6)
    collector.kill()
    time.sleep(0.4)
    server.kill()
    out = [re.sub(r"collector id \d+", "collector id (38 digits)", l) for l in fmt(lines)]
    save("ack_run", ["$ server, then the collector; about 5 s"] + out + [f"rows in timeseries: {rows(srv)}"])
    shutil.rmtree(srv, ignore_errors=True)
    shutil.rmtree(col, ignore_errors=True)


def queue_part():
    build("server", "collector")
    out = ["$ the collector starts alone; the server comes 8 s later; both stopped 6 s after that"]
    for label, bindir in (("Book 14 (no ACK)", BOOK14), ("Book 15 (ACK)", DEBUG)):
        srv = pathlib.Path(tempfile.mkdtemp(prefix="server_"))
        col = pathlib.Path(tempfile.mkdtemp(prefix="collector_"))
        fresh_db(srv)
        t0, lines = time.time(), []
        collector = Proc("collector", bindir / "collector.exe", col, t0, lines)
        time.sleep(8.0)
        server = Proc("server", bindir / "server.exe", srv, t0, lines)
        time.sleep(6.0)
        collector.kill()
        server.kill()
        time.sleep(0.4)
        log = fmt(lines)
        encoded = sum(1 for l in log if "Encoded" in l)
        received = [l for l in log if "Received" in l]
        acks = sum(1 for l in log if "Ack received" in l)
        out.append(f"--- {label}")
        out.append(f"readings made by the collector: {encoded}")
        out.append(f"reads on the server: {len(received)}, first: {received[0].split('| ')[1] if received else '-'}")
        if acks:
            out.append(f"'Ack received' lines: {acks}")
        out.append(f"rows stored in SQLite: {rows(srv)}")
        if label.startswith("Book 15"):
            save("queue_log", ["$ Book 15 binaries: the collector alone, the server 8 s later"] +
                 [re.sub(r"collector id \d+", "collector id (38 digits)", l) for l in log[:24]])
        shutil.rmtree(srv, ignore_errors=True)
        shutil.rmtree(col, ignore_errors=True)
    save("queue", out)


# ------------------------------------------------------------------------------------------------ 3.1.3
LADDER = [
    ("default release (opt-level 3)", ""),
    ("opt-level = \"s\"", 'opt-level = "s"'),
    ("opt-level = \"z\"", 'opt-level = "z"'),
    ("+ strip = true", 'opt-level = "z"\nstrip = true'),
    ("+ lto = true", 'opt-level = "z"\nstrip = true\nlto = true'),
    ("+ codegen-units = 1", 'opt-level = "z"\nstrip = true\nlto = true\ncodegen-units = 1'),
    ("+ panic = \"abort\"", 'opt-level = "z"\nstrip = true\nlto = true\ncodegen-units = 1\npanic = "abort"'),
]


def set_profile(body):
    toml = (WS / "Cargo.toml").read_text(encoding="utf-8")
    toml = toml.split("\n[profile.release]")[0].rstrip() + "\n"
    if body:
        toml += "\n[profile.release]\n" + body + "\n"
    (WS / "Cargo.toml").write_text(toml, encoding="utf-8")


def panic_run(label):
    r = subprocess.run([str(RELEASE / "panicker.exe")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       encoding="utf-8", errors="replace")  # one pipe: the lines keep the order they were written
    code = r.returncode & 0xFFFFFFFF
    body = [tidy(l) for l in r.stdout.splitlines()]
    return [f"$ panicker   ({label})"] + body + [f"(exit code {code}" + (f" = 0x{code:X})" if code > 255 else ")")]


def diet_part():
    out, prof, panics = ["$ cargo build --release -p collector, one step at a time (each step keeps the ones above)"], [], []
    try:
        for label, body in LADDER:
            set_profile(body)
            r = cargo("build", "--release", "-p", "collector", "-p", "panicker", "-p", "collector_noid")
            if r.returncode:
                print(r.stderr[-2000:]); raise SystemExit("release build failed")
            size = (RELEASE / "collector.exe").stat().st_size
            noid = (RELEASE / "collector_noid.exe").stat().st_size
            out.append(f"{label:32} {size:>9,} bytes   (without uuid {noid:>9,})")
            print(out[-1])
            if body == "" or "panic" in body:
                panics += panic_run(label.split(" (")[0])
            if body.count("\n") == 4:
                prof = ["[profile.release]"] + body.splitlines()
    finally:
        set_profile("")
    save("diet", out)
    save("diet_profile", prof)
    save("panic", panics)
    tree = []
    for crate in ("rand_chacha", "chacha20"):
        tree.append(f"$ cargo tree -p collector -e normal -i {crate}")
        r = cargo("tree", "-p", "collector", "-e", "normal", "-i", crate)
        tree += (r.stdout + r.stderr).strip().splitlines()
    tree.append("$ cargo tree -p collector -i rayon")
    r = cargo("tree", "-p", "collector", "-i", "rayon")
    tree += (r.stdout + r.stderr).strip().splitlines()
    save("diet_tree", tree)
    tools = ["$ cargo bloat --version"]
    r = subprocess.run("cargo bloat --version", shell=True, capture_output=True, text=True)
    tools += (r.stdout + r.stderr).strip().splitlines()[:2]
    tools.append("$ rustup toolchain list")
    r = subprocess.run(["rustup", "toolchain", "list"], capture_output=True, text=True)
    tools += r.stdout.strip().splitlines()
    save("diet_tools", tools)


FULL = LADDER[-1][1]
TARGET = "x86_64-pc-windows-msvc"
CORE3 = "\n\n[profile.release.package.core]\nopt-level = 3"


def run_cmd(args, label, cap=40):
    r = subprocess.run(args, cwd=WS, capture_output=True, text=True, encoding="utf-8", errors="replace")
    rows = [l.rstrip() for l in (r.stdout + r.stderr).splitlines() if l.strip() and not l.lstrip().startswith(
        ("Compiling", "Downloaded", "Downloading", "Updating", "Locking", "Adding", "Blocking", "Fetching"))]
    rows = [re.sub(r"[A-Z]:\\[^ ]*?[\\/](ws|rust-src)[\\/]", r"...\\", l) for l in rows]
    return r.returncode, [f"$ {label}"] + rows[:cap]


def nightly_part():
    """The extreme step (nightly, std rebuilt for size) and the bloat report: after the student's word to download."""
    out = []
    code, rows = run_cmd(["rustc", "+nightly", "-vV"], "rustc +nightly -vV", 3)
    out += rows
    try:
        attempts = [
            ("the video's flags", ["-Z", "build-std=std,panic_abort", "-Z", "build-std-features=panic_immediate_abort"],
             {}, FULL, False),
            ("compiler flags", ["-Z", "build-std=std,panic_abort"],
             {"RUSTFLAGS": "-Zunstable-options -Cpanic=immediate-abort"}, FULL, False),
            ("Cargo.toml", ["-Z", "build-std=std,panic_abort"], {},
             FULL.replace('panic = "abort"', 'panic = "immediate-abort"'), True),
            ("std rebuilt, panic = abort", ["-Z", "build-std=std,panic_abort"], {}, FULL, False),
            ("immediate-abort, lto off", ["-Z", "build-std=std,panic_abort"],
             {"RUSTFLAGS": "-Zunstable-options -Cpanic=immediate-abort"}, FULL.replace("\nlto = true", ""), False),
            ("std rebuilt, lto off", ["-Z", "build-std=std,panic_abort"], {}, FULL.replace("\nlto = true", ""), False),
            ("immediate-abort, core kept at opt-level 3", ["-Z", "build-std=std,panic_abort"],
             {"RUSTFLAGS": "-Zunstable-options -Cpanic=immediate-abort"}, FULL + CORE3, False),
            ("std rebuilt, panic = abort, core kept at opt-level 3", ["-Z", "build-std=std,panic_abort"], {},
             FULL + CORE3, False),
        ]
        for label, flags, env, body, feature in attempts:
            set_profile(body)
            if feature:
                toml = (WS / "Cargo.toml").read_text(encoding="utf-8")
                (WS / "Cargo.toml").write_text('cargo-features = ["panic-immediate-abort"]\n\n' + toml, encoding="utf-8")
            e = dict(os.environ, **env)
            args = ["cargo", "+nightly", "build", "--release", "-p", "collector", *flags, "--target", TARGET]
            shown = " ".join(args[1:]) + (f"   (RUSTFLAGS={env['RUSTFLAGS']})" if env else "")
            r = subprocess.run(args, cwd=WS, capture_output=True, text=True, encoding="utf-8", errors="replace", env=e)
            rows = [l.rstrip() for l in r.stderr.splitlines() if l.strip() and not l.lstrip().startswith(
                ("Compiling", "Downloaded", "Downloading", "Updating", "Locking", "Adding", "Blocking"))]
            rows = [l if len(l) < 400 else l[:200] + " ... (linker command cut)" for l in rows]
            out.append(f"# try: {label}" + ("   (profile without lto = true)" if "lto" not in body else "") + ("   (profile + [profile.release.package.core] opt-level = 3)" if "package.core" in body else "") + ('   (Cargo.toml: cargo-features = ["panic-immediate-abort"], panic = "immediate-abort")' if feature else ""))
            out.append(f"$ {shown}")
            out += rows[:14]
            if feature:
                toml = (WS / "Cargo.toml").read_text(encoding="utf-8")
                (WS / "Cargo.toml").write_text(toml.replace('cargo-features = ["panic-immediate-abort"]\n\n', ""), encoding="utf-8")
            exe = WS / "target" / TARGET / "release" / "collector.exe"
            if r.returncode == 0 and exe.exists():
                out.append(f"target/{TARGET}/release/collector.exe {exe.stat().st_size:>9,} bytes")
                pargs = ["cargo", "+nightly", "build", "--release", "-p", "panicker", *flags, "--target", TARGET]
                subprocess.run(pargs, cwd=WS, capture_output=True, text=True, encoding="utf-8", errors="replace", env=e)
                pr = subprocess.run([str(WS / "target" / TARGET / "release" / "panicker.exe")], stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
                code = pr.returncode & 0xFFFFFFFF
                out.append(f"$ panicker   (same build: {label})")
                out += [tidy(l) for l in pr.stdout.splitlines()]
                out.append(f"(exit code {code}" + (f" = 0x{code:X})" if code > 255 else ")"))
                break
        set_profile(FULL)
        save("diet_nightly", out)

        bl = []
        for label, args in (("cargo bloat --release -p collector --crates -n 12", ["--crates", "-n", "12"]),
                            ("cargo bloat --release -p collector -n 8", ["-n", "8"])):
            code, rows = run_cmd(["cargo", "bloat", "--release", "-p", "collector", *args], label, 30)
            bl += rows
        save("diet_bloat", bl)
    finally:
        set_profile("")


# ------------------------------------------------------------------------------------------------ 3.1.4
def peak_private_mb(args):
    """Run a program and return (its stdout, its peak private memory in MB) - Windows only (psapi)."""
    import ctypes
    from ctypes import wintypes

    class PMC(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
    p = subprocess.Popen(args, stdout=subprocess.PIPE, text=True)
    out = p.communicate()[0]
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    ctypes.windll.psapi.GetProcessMemoryInfo(wintypes.HANDLE(int(p._handle)), ctypes.byref(pmc), pmc.cb)
    return out.strip(), pmc.PeakPagefileUsage / 1e6


def read_part():
    build("reader")
    build("reader", release=True)
    SCRATCH.mkdir(exist_ok=True)
    small, big = SCRATCH / "war_and_peace_size.txt", SCRATCH / "big_10M_lines.txt"
    t = time.time()
    subprocess.run([str(RELEASE / "make_text.exe"), str(small), "66000", "3", "14"], check=True)
    subprocess.run([str(RELEASE / "make_text.exe"), str(big), "10000000", "8", "30"], check=True)
    made = time.time() - t
    out = ["$ make_text: two made-up text files (no download)",
           f"{small.name:24} {small.stat().st_size:>15,} bytes",
           f"{big.name:24} {big.stat().st_size:>15,} bytes   (both made in {made:.0f} s)"]
    for mode, d in (("debug", DEBUG), ("release", RELEASE)):
        out.append(f"$ cargo run {'--release ' if mode == 'release' else ''}-p reader -- {small.name}")
        r = subprocess.run([str(d / "reader.exe"), str(small)], capture_output=True, text=True)
        out += r.stdout.splitlines()
    out.append(f"$ cargo run --release -p reader -- {big.name}   (three runs)")
    for n in range(3):
        r = subprocess.run([str(RELEASE / "reader.exe"), str(big)], capture_output=True, text=True)
        out += [f"run {n + 1}  " + l for l in r.stdout.splitlines()]
    mem = [f"$ cargo run --release -p reader -- {big.name} <one way>   (one process per way; peak private memory)"]
    for way in ("read_to_string", "BufReader", "mmap + BufReader", "mmap, count", "mmap + rayon"):
        line, mb = peak_private_mb([str(RELEASE / "reader.exe"), str(big), way])
        mem.append(f"{line}   peak private memory {mb:7.1f} MB")
    save("read", out)
    save("read_mem", mem)
    small.unlink()
    big.unlink()


# ------------------------------------------------------------------------------------------------ 3.1.5
def adapter_part():
    build("adapter")
    folder = WS / "adapter"
    t0, lines = time.time(), []
    server = Proc("adapter", DEBUG / "adapter.exe", folder, t0, lines)
    time.sleep(1.5)
    out = ["$ cargo run -p adapter   (in the adapter folder)"] + [l for _, _, l in lines if "---" not in l]
    req = urllib.request.Request("http://127.0.0.1:3001/")
    with urllib.request.urlopen(req, timeout=10) as r:
        body = r.read().decode("utf-8")
        out.append("$ GET http://127.0.0.1:3001/")
        out.append(f"HTTP {r.status}")
        for h in ("content-type", "content-disposition", "transfer-encoding", "content-length"):
            out.append(f"{h}: {r.headers.get(h)}")
    out.append("")
    out += body.splitlines()
    server.kill()
    src_bytes = (folder / "Cargo.toml").stat().st_size
    out.append("")
    out.append(f"(file on disk {src_bytes} bytes, body received {len(body.encode())} bytes)")
    save("adapter", out)

    # started where there is no Cargo.toml: the 404 branch
    empty = pathlib.Path(tempfile.mkdtemp(prefix="adapter_"))
    server = Proc("adapter", DEBUG / "adapter.exe", empty, t0, lines)
    time.sleep(1.5)
    try:
        urllib.request.urlopen("http://127.0.0.1:3001/", timeout=10)
        nf = ["(no error?)"]
    except urllib.error.HTTPError as e:
        nf = [f"HTTP {e.code}", e.read().decode("utf-8")]
    server.kill()
    save("adapter_404", ["$ cargo run -p adapter   (started in an empty folder)", "$ GET http://127.0.0.1:3001/"] + nf)
    shutil.rmtree(empty, ignore_errors=True)
    compile_stop("corner_pin", ["build", "-p", "corner_pin"], "cargo build -p corner_pin   (the adapter without pin-project-lite)")
    # keep the error and the pinning advice; drop the look-alike method (collect) and the closing lines
    rows = (HERE / "corner_pin.out").read_text(encoding="utf-8").splitlines()
    keep, skip = [], False
    for l in rows:
        if l.startswith("help: there is a method"):
            skip = True
            continue
        if l.startswith("help: consider pinning"):
            skip = False
        if l.startswith(("For more information", "error: could not compile")):
            continue
        if not skip:
            keep.append(l)
    save("corner_pin", keep)
    compile_stop("corner_pin2", ["build", "-p", "corner_pin2"], "cargo build -p corner_pin2   (the suggestion typed in)")


PARTS = {"proto": proto_part, "ack": ack_part, "queue": queue_part, "diet": diet_part, "nightly": nightly_part,
         "read": read_part,
         "adapter": adapter_part}

if __name__ == "__main__":
    for part in (sys.argv[1:] or list(PARTS)):
        PARTS[part]()
