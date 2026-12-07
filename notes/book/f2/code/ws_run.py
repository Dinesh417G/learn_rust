"""Run the threads workspace (ws/) and save the REAL output of each program as ws_<name>.out.

Usage: python notes/book/f2/code/ws_run.py [crates]
Thread output order differs from run to run: the book shows one real run. Build times masked.
"""
import pathlib
import re
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"


def save(name, lines):
    (HERE / f"ws_{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"ws_{name:18} {len(lines)} lines")


def run(args, label):
    r = subprocess.run(["cargo", *args, "--offline", "-q"], cwd=WS, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    out = [f"$ {label}"] + r.stdout.rstrip().splitlines()
    out += [l for l in r.stderr.splitlines() if l.strip() and not l.lstrip().startswith(("Compiling", "Finished", "Running", "Blocking"))]
    return [re.sub(r"\d+\.\d+s$", "N.NNs", l) for l in out]


def crates():
    save("affinity", run(["run", "-p", "affinity"], "cargo run -p affinity"))
    save("tprio", run(["run", "-p", "tprio"], "cargo run -p tprio"))
    save("tprio_release", run(["run", "--release", "-p", "tprio"], "cargo run --release -p tprio"))


def main():
    save("workqueue", run(["run", "-p", "workqueue"], "cargo run -p workqueue"))
    save("workqueue1", run(["run", "-p", "workqueue", "--", "1"], "cargo run -p workqueue -- 1"))
    save("rayon_debug", run(["run", "-p", "rayon_iter"], "cargo run -p rayon_iter"))
    save("rayon_release", run(["run", "--release", "-p", "rayon_iter"], "cargo run --release -p rayon_iter"))
    save("pool", run(["run", "-p", "rayon_pool", "--bin", "rayon_pool"], "cargo run -p rayon_pool"))
    save("broadcast", run(["run", "-p", "rayon_pool", "--bin", "broadcast"], "cargo run -p rayon_pool --bin broadcast"))
    save("join", run(["run", "-p", "rayon_pool", "--bin", "join"], "cargo run -p rayon_pool --bin join"))
    r = subprocess.run(["cargo", "clippy", "--offline", "-q", "-p", "rayon_iter"], cwd=WS, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    keep = []
    for l in r.stderr.splitlines():
        if l.startswith("warning: `rayon_iter`") or l.startswith("warning: 1 warning"):
            break
        if "-->" in l:
            l = l.replace(chr(92), "/")
        keep.append(l.rstrip())
    save("clippy", ["$ cargo clippy -p rayon_iter"] + keep[:14])
    import os
    save("cores", [f"this PC: std::thread::available_parallelism() would say {os.cpu_count()} (Python os.cpu_count)"])


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["crates"]:  # only the affinity / priority programs (crates added 2026-12-07)
        crates()
    else:
        main()
        crates()
