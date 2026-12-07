"""Compile and run every example program of a story book; save the REAL output next to it.

Usage: python tools/book_run.py notes/book/m5/code
Each <name>.rs is a complete program. Writes <name>.out: compiler errors / warnings (trimmed to
the first message, paths shortened) and the program's own output, so the book only ever shows
what the machine printed. A book page embeds the .out file; nothing is typed by hand.
"""
import pathlib
import re
import subprocess
import sys
import tempfile

KEEP = 7  # lines of a compiler message to keep


def trim_compiler(text: str, name: str) -> list[str]:
    lines = [l.rstrip() for l in text.splitlines()]
    out, taking = [], False
    for l in lines:
        if re.match(r"^(error|warning)(\[\w+\])?: ", l) and not l.startswith(("error: aborting", "warning: 1 warning", "error: could not")):
            if out:          # first compiler message only
                break
            if re.match(r"^warning: \d+ warning", l):
                continue
            taking = True
            out.append(l)
            continue
        if taking:
            if l.strip().startswith(("= help", "help:", "= note", "note:")):
                taking = False
                continue
            if l == "" or l.startswith(("For more information", "Some errors")):
                taking = False
                continue
            if len(out) < KEEP + 4:
                if "-->" in l:   # path line only: code lines keep their backslashes
                    l = l.replace(str(pathlib.Path(name).parent) + "\\", "").replace("\\", "/")
                out.append(l)
    return out


def main(folder: str) -> None:
    d = pathlib.Path(folder)
    tmp = pathlib.Path(tempfile.mkdtemp())
    for src in sorted(d.glob("*.rs")):
        exe = tmp / (src.stem + ".exe")
        c = subprocess.run(["rustc", "--edition", "2021", "-A", "dead_code", "-o", str(exe), src.name],
                           cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = trim_compiler(c.stderr, src.name)
        if c.returncode == 0:
            r = subprocess.run([str(exe)], cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
            if out:
                out.append("--- runs anyway:")
            out += r.stdout.rstrip("\n").splitlines()
            err = [l for l in r.stderr.splitlines() if not l.startswith("note: run with")]
            out += err
        while out and not out[0].strip():
            out.pop(0)
        out = [re.sub(r"thread 'main' \(\d+\)", "thread 'main'", l) for l in out]
        (d / (src.stem + ".out")).write_text("\n".join(out) + "\n", encoding="utf-8")
        print(f"{src.stem:16} {'ok ' if c.returncode == 0 else 'ERR'} {len(out)} lines")


if __name__ == "__main__":
    main(sys.argv[1])
