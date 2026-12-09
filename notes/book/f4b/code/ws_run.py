"""Build and run the Book 11 workspace (ws/, Foundations Module 4 lessons 4.6-4.9) offline and save the REAL output
as <name>.out next to this file.

Usage: python notes/book/f4a/code/ws_run.py [traits|generics|iter|lists ...]   (no argument: all)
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


# ------------------------------------------------------------------------------------------------ 4.6 traits
def corner(name, binname, keep=False, mx=None):
    compile_stop(name, ["build", "-p", "corners", "--bin", binname], f"cargo run -p corners --bin {binname}",
                 keep_help=keep, max_lines=mx)


def traits_part():
    build("traits_demo")
    once("tr_debug", "traits_demo", "cargo run -p traits_demo")
    once("tr_animals", "animals", "cargo run -p traits_demo --bin animals")
    once("tr_downcast", "downcast", "cargo run -p traits_demo --bin downcast")
    once("tr_add", "add_points", "cargo run -p traits_demo --bin add_points")
    corner("tr_missing", "missing_speak")
    corner("tr_no_debug", "no_debug", mx=7)
    corner("tr_impl_let", "impl_in_let", mx=7)
    corner("tr_dyn_no_box", "dyn_no_box", keep=True, mx=7)
    corner("tr_box_no_wrap", "box_no_wrap", mx=8)
    corner("tr_cat_only", "cat_only")


# ------------------------------------------------------------------------------------------------ 4.7 generics
def generics_part():
    build("generics_demo")
    once("gen_print", "generics_demo", "cargo run -p generics_demo")
    once("gen_angles", "angles", "cargo run -p generics_demo --bin angles")
    once("gen_bucket", "bucket", "cargo run -p generics_demo --bin bucket")
    corner("gen_one_t", "one_t_two_types", mx=8)
    corner("gen_no_tostring", "no_tostring", keep=True, mx=9)
    corner("gen_no_bound", "bucket_no_bound", mx=8)


# ------------------------------------------------------------------------------------------------ 4.8 iterators
def iter_part():
    build("iter_demo")
    once("it_four", "iter_demo", "cargo run -p iter_demo")
    once("it_counter", "counter", "cargo run -p iter_demo --bin counter")
    once("it_bucket", "bucket_iter", "cargo run -p iter_demo --bin bucket_iter")
    corner("it_into_used", "into_iter_used", mx=10)
    corner("it_len", "len_no_exact", keep=True, mx=12)


# ------------------------------------------------------------------------------------------------ 4.9 lists
def lists_part():
    build("lists_demo")
    once("ls_list", "lists_demo", "cargo run -p lists_demo")
    once("ls_cycle", "cycle", "cargo run -p lists_demo --bin cycle", show_code=True)
    once("ls_weak", "weak", "cargo run -p lists_demo --bin weak")
    out = run("cycle_print")
    text = "\n".join(out)
    body, tail = text[:-len(out[-1]) - 1], out[-1]   # everything before the exit-code line
    first = body.splitlines()[0]
    last = body.splitlines()[-1]
    save("ls_cycle_print", ["$ cargo run -p lists_demo --bin cycle_print", first[:118] + " ...",
                            f"   ... ({len(body):,} characters of the same, around and around) ...", last, tail])


PARTS = {"traits": traits_part, "generics": generics_part, "iter": iter_part, "lists": lists_part}

if __name__ == "__main__":
    for part in (sys.argv[1:] or list(PARTS)):
        PARTS[part]()
