"""Build and run the Book 10 workspace (ws/, Foundations Module 4 lessons 4.0-4.5) offline and save the REAL output
as <name>.out next to this file.

Usage: python notes/book/f4a/code/ws_run.py [unsafe|memory|drop|rc|life ...]   (no argument: all)
Addresses printed by the programs are real for that run and change every run.
"""
import os
import pathlib
import re
import subprocess
import sys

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


# ------------------------------------------------------------------------------------------------ 4.1 unsafe
def unsafe_part():
    build("unsafe_demo")
    once("unsafe_index", "unsafe_demo", "cargo run -p unsafe_demo")
    once("unsafe_get", "get", "cargo run -p unsafe_demo --bin get")
    once("unsafe_unchecked", "unchecked", "cargo run -p unsafe_demo --bin unchecked")
    compile_stop("unsafe_no_block", ["build", "-p", "corners", "--bin", "no_unsafe_block"],
                 "cargo run -p corners --bin no_unsafe_block")
    compile_stop("unsafe_fn_body", ["build", "-p", "corners", "--bin", "unsafe_fn_body"],
                 "cargo run -p corners --bin unsafe_fn_body", max_lines=9)
    cargo("clean", "-p", "safety_doc")
    compile_stop("unsafe_safety_doc", ["clippy", "-p", "safety_doc"], "cargo clippy -p safety_doc", max_lines=6)
    cargo("clean", "-p", "safety_doc_ok")
    r = cargo("clippy", "-p", "safety_doc_ok")
    warn = [l for l in r.stderr.splitlines() if l.startswith("warning")]
    save("unsafe_safety_ok", ["$ cargo clippy -p safety_doc_ok"] + (warn or ["(no warnings: clippy is happy)"]))


# ------------------------------------------------------------------------------------------------ 4.2 memory
def memory_part():
    build("memory")
    once("mem_alloc", "memory", "cargo run -p memory")
    once("mem_stack_full", "stack_full", "cargo run -p memory --bin stack_full")
    once("mem_heap_fine", "heap_fine", "cargo run -p memory --bin heap_fine")


# ------------------------------------------------------------------------------------------------ 4.3 drop
def drop_part():
    build("drop_demo")
    once("drop_life", "drop_demo", "cargo run -p drop_demo")
    once("drop_smart", "smart_pointer", "cargo run -p drop_demo --bin smart_pointer")
    once("drop_box", "boxed", "cargo run -p drop_demo --bin boxed")
    once("drop_early", "early_drop", "cargo run -p drop_demo --bin early_drop")
    once("drop_exit", "exit_skips", "cargo run -p drop_demo --bin exit_skips", show_code=True)
    once("drop_panic", "panic_drops", "cargo run -p drop_demo --bin panic_drops")
    compile_stop("drop_call", ["build", "-p", "corners", "--bin", "call_drop"], "cargo run -p corners --bin call_drop", keep_help=True)
    compile_stop("drop_moved", ["build", "-p", "corners", "--bin", "use_after_move"],
                 "cargo run -p corners --bin use_after_move", max_lines=9)


# ------------------------------------------------------------------------------------------------ 4.4 Rc / Arc
def rc_part():
    build("rc_demo")
    once("rc_count", "rc_demo", "cargo run -p rc_demo")
    once("rc_arc_threads", "arc_threads", "cargo run -p rc_demo --bin arc_threads")
    once("rc_arc_mutex", "arc_mutex", "cargo run -p rc_demo --bin arc_mutex")
    once("rc_interior", "interior", "cargo run -p rc_demo --bin interior")
    once("rc_refcell", "refcell", "cargo run -p rc_demo --bin refcell")
    once("rc_refcell_twice", "refcell_twice", "cargo run -p rc_demo --bin refcell_twice")
    compile_stop("rc_thread", ["build", "-p", "corners", "--bin", "rc_thread"], "cargo run -p corners --bin rc_thread",
                 max_lines=8)
    compile_stop("rc_arc_change", ["build", "-p", "corners", "--bin", "arc_change"],
                 "cargo run -p corners --bin arc_change", keep_help=True)
    compile_stop("rc_arc_refcell", ["build", "-p", "corners", "--bin", "arc_refcell_thread"],
                 "cargo run -p corners --bin arc_refcell_thread", keep_help=True, max_lines=9)


# ------------------------------------------------------------------------------------------------ 4.5 lifetimes
def life_part():
    build("lifetimes")
    once("life_borrow", "lifetimes", "cargo run -p lifetimes")
    once("life_cats", "cats", "cargo run -p lifetimes --bin cats")
    once("life_cats_rc", "cats_rc", "cargo run -p lifetimes --bin cats_rc")
    for name, binname, keep, mx in [("life_two_borrows", "two_borrows", True, 12),
                                    ("life_struct", "struct_no_lifetime", False, 6),
                                    ("life_cats_iter", "cats_iter", False, 6),
                                    ("life_cats_not_mut", "cats_not_mut", False, 6),
                                    ("life_cats_remove", "cats_remove", False, None),
                                    ("life_cat_dies", "cat_dies", False, None)]:
        compile_stop(name, ["build", "-p", "corners", "--bin", binname], f"cargo run -p corners --bin {binname}",
                     keep_help=keep, max_lines=mx)


PARTS = {"unsafe": unsafe_part, "memory": memory_part, "drop": drop_part, "rc": rc_part, "life": life_part}

if __name__ == "__main__":
    for part in (sys.argv[1:] or list(PARTS)):
        PARTS[part]()
