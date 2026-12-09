"""Build and run the Book 12 workspace (ws/, Foundations Module 4 lessons 4.10-4.13) offline and save the REAL output
as <name>.out next to this file.

Usage: python notes/book/f4c/code/ws_run.py [arena|packing|bytes|ffi ...]   (no argument: all)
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


# ------------------------------------------------------------------------------------------------ 4.10 arenas
def arena_part():
    build("arena_demo")
    once("ar_bump", "arena_demo", "cargo run -p arena_demo")
    once("ar_no_drop", "no_drop", "cargo run -p arena_demo --bin no_drop")
    once("ar_slab", "slab", "cargo run -p arena_demo --bin slab")


# ------------------------------------------------------------------------------------------------ 4.11 packing
def packing_part():
    build("packing_demo")
    once("pk_sizes", "packing_demo", "cargo run -p packing_demo")
    once("pk_reorder", "reorder", "cargo run -p packing_demo --bin reorder")
    corner("pk_packed_ref", "packed_ref", mx=9)
    corner("pk_no_mangle", "no_mangle_plain", keep=True, mx=9)
    deps = WS / "target" / "debug" / "deps"
    for old in deps.glob("names*.s"):
        old.unlink()
    time.sleep(1.5)  # a fresh mtime, or cargo thinks the bin is up to date and emits nothing
    (WS / "packing_demo" / "src" / "bin" / "names.rs").touch()
    r = subprocess.run(["cargo", "rustc", "-q", "--offline", "-p", "packing_demo", "--bin", "names", "--", "--emit=asm"],
                       cwd=WS, capture_output=True, text=True, encoding="utf-8", errors="replace")
    asm = next(deps.glob("names*.s"))
    labels = [l for l in asm.read_text(encoding="utf-8", errors="replace").splitlines()
              if re.match(r"^(_ZN5names9say_hello\w*|say_hello_c):", l)]
    save("pk_names", ["$ cargo rustc -p packing_demo --bin names -- --emit=asm   (then: the labels in names.s)"]
         + (labels or [r.stderr[-400:]]) + ["$ cargo run -p packing_demo --bin names"] + run("names"))


# ------------------------------------------------------------------------------------------------ 4.12 bytes
def bytes_part():
    build("bytes_demo")
    once("by_bytemuck", "bytes_demo", "cargo run -p bytes_demo")
    once("by_protocol", "protocol", "cargo run -p bytes_demo --bin protocol")
    corner("by_no_debug", "no_debug_print", keep=True, mx=10)
    for f in ("data.bin", "bytes.bin"):
        (WS / f).unlink(missing_ok=True)


# ------------------------------------------------------------------------------------------------ 4.13 FFI + leaks
def ffi_part():
    build("ffi_demo")
    once("ff_both_ways", "ffi_demo", "cargo run -p ffi_demo")
    once("ff_overflow", "overflow", "cargo run -p ffi_demo --bin overflow")
    once("ff_leak", "leak", "cargo run -p ffi_demo --bin leak")
    r = cargo("test", "-p", "ffi_demo", "--bin", "ffi_demo")
    lines = [l for l in r.stdout.splitlines() if l.startswith(("running", "test "))]
    save("ff_test", ["$ cargo test -p ffi_demo --bin ffi_demo"] + lines)
    r = cargo("build", "-p", "rust_c")
    lib = DEBUG / "rust_c.lib"
    save("ff_staticlib", ["$ cargo build -p rust_c", f"target/debug/rust_c.lib  {lib.stat().st_size:,} bytes" if lib.exists() else r.stderr[-300:]])
    corner("ff_extern_plain", "extern_plain", keep=True, mx=10)
    corner("ff_call_no_unsafe", "call_no_unsafe", mx=8)
    corner("ff_overflow_const", "overflow_const", mx=8)


PARTS = {"arena": arena_part, "packing": packing_part, "bytes": bytes_part, "ffi": ffi_part}

if __name__ == "__main__":
    for part in (sys.argv[1:] or list(PARTS)):
        PARTS[part]()
