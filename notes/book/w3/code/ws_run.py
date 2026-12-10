"""Build and run the Book 30 code (webinar 7.3.1 1 Hour Dive into Asynchronous Rust, Herbert Wolverson, 2023-08-02,
course code ardan/Ardan-1HourAsync) and save the REAL output as <name>.out next to this file.

ws/            the course workspace, unchanged (19 programs), resolved on today's crates (tokio 1.54.1, rand 0.8.8 ...)
ws/today/join_current     tokio_join with the commented-out current_thread line switched on (as Herbert does live)
ws/today/blocking_fixed   tokio_blocking with the commented-out tokio::time::sleep switched on
ws/today/block_on_names ... the course programs with one change each, or a slide's code that is not in the repo
select_rand010/           tokio_select unchanged on rand 0.10 (what `cargo add rand` gives today): does not build
select_nopin/             slide 41 with the pin! block taken away: does not build
corners/*.rs              slide code that "won't compile" (2023), compiled alone with rustc (std only)

Usage: python notes/book/w3/code/ws_run.py [road|start|join|blocking|chan|stream|trace|today ...]   (no argument: all)
"""
import os
import pathlib
import re
import subprocess
import sys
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
    e = {k: v for k, v in os.environ.items() if k not in ("RUST_LOG", "RUST_BACKTRACE")}
    e.update(extra or {})
    return e


def cargo(*args, cwd=WS):
    return subprocess.run(["cargo", *args, "--offline", "--color", "never"], cwd=cwd, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", env=env_of())


def built():
    r = cargo("build", "--workspace")
    if r.returncode:
        print(r.stderr[-3000:])
        raise SystemExit("build failed")
    return r


def errors_of(stderr, keep_help=False):
    out, taking = [], False
    for l in clean(stderr).splitlines():
        l = l.rstrip()
        if re.match(r"^(error|warning)(\[\w+\])?: ", l) and not re.match(
                r"^(error: aborting|error: could not|warning: `|warning: \d+ warning)", l):
            if out:
                out.append("")
            taking = True
        if taking:
            if l == "" or (not keep_help and l.lstrip().startswith("help:")):
                taking = False
                continue
            out.append(re.sub(r"--> .*[\\/]", "--> ", l))
    return out


def exe(name):
    return WS / "target" / "debug" / f"{name}.exe"


def run(name, cwd=WS, timeout=None, extra_env=None):
    """Run to the end, or kill after `timeout` seconds. Returns (lines, seconds, killed)."""
    t = time.perf_counter()
    p = subprocess.Popen([str(exe(name))], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace", env=env_of(extra_env))
    killed = False
    try:
        out, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        p.kill()
        out, _ = p.communicate()
        killed = True
    secs = time.perf_counter() - t
    lines = ["  " + l for l in clean(out).rstrip().splitlines()]
    if killed:
        lines.append(f"  (still running after {timeout} s; stopped by the runner)")
    elif p.returncode:
        lines.append(f"  (exit code {p.returncode})")
    return lines, secs, killed


# ---------------------------------------------------------------- road: the course on today's crates
def part_road():
    r = cargo("build", "--workspace")
    lock = (WS / "Cargo.lock").read_text(encoding="utf-8")
    vers = {n: v for n, v in re.findall(r'name = "([\w-]+)"\nversion = "([\d.]+)"', lock)}
    keep = ["tokio", "futures", "rand", "tokio-stream", "tokio-util", "tracing", "tracing-subscriber", "anyhow",
            "pin-project-lite"]
    warn = errors_of(r.stderr)
    save("road_build", ["$ cargo build --workspace   (the course's 19 programs, Cargo.toml unchanged)",
                        f"  exit code {r.returncode}, warnings: {sum(1 for l in warn if l.startswith('warning'))}",
                        "  crates picked today: " + ", ".join(f"{k} {vers[k]}" for k in keep if k in vers)])
    r = cargo("build", cwd=HERE / "select_rand010")
    save("road_rand010", ["$ cargo build   (tokio_select unchanged, rand = \"0.10\")"] + errors_of(r.stderr, True))


# ---------------------------------------------------------------- start: block_on, hello, spawn, yield, select
def part_start():
    built()
    for name in ("futures_block_on", "tokio_block_on", "hello_tokio", "tokio_stream_generator"):
        lines, _, _ = run(name)
        save(name, lines)
    out = []
    for i in (1, 2, 3):
        lines, _, _ = run("tokio_spawn")
        out.append(f"run {i}: " + " ".join(l.strip() for l in lines))
    save("tokio_spawn", out)
    out = []
    for i in (1, 2):
        lines, _, _ = run("tokio_yield")
        out.append(f"run {i}: " + " ".join(l.strip() for l in lines))
    save("tokio_yield", out)
    lines, secs, _ = run("tokio_select")
    save("tokio_select", lines + [f"  (whole run {secs:.1f} s)"])


# ---------------------------------------------------------------- join: multi-thread vs current_thread
def part_join():
    built()
    out = []
    for name, label in (("tokio_join", "#[tokio::main]  (multi-thread, the course's default)"),
                        ("join_current", "#[tokio::main(flavor = \"current_thread\")]")):
        for i in (1, 2):
            lines, _, _ = run(name)
            out += [f"{label}, run {i}:"] + lines + [""]
    save("tokio_join", out)


# ---------------------------------------------------------------- blocking: thread::sleep vs tokio sleep, spawn_blocking
def part_blocking():
    built()
    out = []
    for name, label in (("tokio_blocking", "std::thread::sleep inside async (the course's version)"),
                        ("blocking_fixed", "tokio::time::sleep(...).await (the commented-out line)")):
        lines, secs, _ = run(name)
        out += [f"{label}:"] + lines + [f"  (whole run {secs:.2f} s)", ""]
    save("tokio_blocking", out)
    lines, secs, _ = run("tokio_spawn_blocking")
    save("tokio_spawn_blocking", lines + [f"  (whole run {secs:.1f} s)"])


# ---------------------------------------------------------------- chan: channels (they run forever)
def part_chan():
    built()
    for name in ("tokio_channels", "tokio_multi_channels", "thread_to_tokio"):
        lines, _, _ = run(name, timeout=3.5)
        save(name, lines)


# ---------------------------------------------------------------- stream: streams, file stream, adapter
def part_stream():
    built()
    lines, _, _ = run("tokio_streams")
    text = "".join(l.strip() for l in lines)
    save("tokio_streams", [f"  {text[:150]}", f"  ({len(text)} characters: {text.count('.')} dots from the stream, "
                                               f"{text.count('T')} T from the ticker)"])
    lines, secs, _ = run("tokio_stream_file", cwd=WS / "tokio_stream_file")
    rows = [l.strip() for l in lines]
    tags = [m.group(1) for r in rows if (m := re.match(r"(\d):( |$)", r))]
    switches = sum(1 for a, b in zip(tags, tags[1:]) if a != b)
    runs_, cur, n = [], None, 0
    for t in tags:
        if t == cur:
            n += 1
        else:
            if cur:
                runs_.append(f"{cur} x{n}")
            cur, n = t, 1
    runs_.append(f"{cur} x{n}")
    out = ["  " + r for r in rows[:6]]
    out += [f"  ... {len(rows):,} lines in all, {secs:.1f} s",
            "  lines per reader: " + ", ".join(f"reader {k}: {tags.count(k):,}" for k in "123"),
            f"  reader changes in the output: {switches:,}",
            "  the first blocks: " + ", ".join(runs_[:8])]
    save("tokio_stream_file", out)
    lines, _, _ = run("stream_adapt", cwd=WS / "stream_adapt")
    save("stream_adapt", lines)


# ---------------------------------------------------------------- trace: tracing
def part_trace():
    built()
    for name in ("tracing_log", "tracing_json", "tracing_spans"):
        lines, _, _ = run(name)
        save(name, [re.sub(r"\d{4}-\d\d-\d\dT[\d:.]+Z", "<time>", l) for l in lines])


# ---------------------------------------------------------------- today: the slides' "won't compile", checked on today's Rust
def part_today():
    built()
    lines, _, _ = run("block_on_names")
    save("block_on_names", lines)
    lines, secs, _ = run("blocking_spawned")
    save("blocking_spawned", lines + [f"  (whole run {secs:.2f} s)"])
    lines, secs, _ = run("primes_inline")
    save("primes_inline", lines + [f"  (whole run {secs:.1f} s)"])
    for name in ("pin_select", "fib_boxed", "async_trait_now"):
        lines, _, _ = run(name)
        save(name, lines)
    r = cargo("build", cwd=HERE / "select_nopin")
    save("corner_select_nopin", ["$ cargo build   (slide 41 without pin!)"] + errors_of(r.stderr, True)[:40])
    tgt = WS / "target" / "corners"
    tgt.mkdir(parents=True, exist_ok=True)
    ver = subprocess.run(["rustc", "--version"], capture_output=True, text=True).stdout.strip()
    for src in sorted((HERE / "corners").glob("*.rs")):
        r = subprocess.run(["rustc", "--edition", "2024", "--color", "never", "-o", str(tgt / (src.stem + ".exe")),
                            src.name], cwd=HERE / "corners", capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        out = [f"$ rustc --edition 2024 {src.name}   ({ver})"]
        if r.returncode:
            out += errors_of(r.stderr, True)[:40]
        else:
            out += ["  (it builds)"] + [l for l in errors_of(r.stderr, True)][:12]
        save("corner_" + src.stem, out)


PARTS = {"road": part_road, "start": part_start, "join": part_join, "blocking": part_blocking, "chan": part_chan,
         "stream": part_stream, "trace": part_trace,
         "today": part_today}

if __name__ == "__main__":
    for p in sys.argv[1:] or PARTS:
        print(f"== {p}", flush=True)
        PARTS[p]()
