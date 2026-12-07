"""Run the gate-register workspace (ws/) and save the REAL output of every scene as ws_<name>.out.

Usage: python notes/book/f1/code/ws_run.py
Builds ws/ offline, then runs the built programs in a fresh folder ws/run/ (so users.json starts
missing, as on day one). Typed input is shown after a '> ' marker under the prompt that asked for
it: stdin is piped, so the terminal echo does not exist; nothing else is added. Times are masked.
"""
import json
import pathlib
import re
import shutil
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"
RUN = WS / "run"
EXE = WS / "target" / "debug"


def save(name, lines):
    (HERE / f"ws_{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"ws_{name:20} {len(lines)} lines")


def mask(text):
    return re.sub(r"\d+\.\d+s", "N.NNs", text)


def cargo(*args):
    r = subprocess.run(["cargo", *args, "--offline"], cwd=WS, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return mask(r.stdout + r.stderr)


def login(*typed):
    """Run the gate guard with the typed lines; echo each one under its prompt."""
    r = subprocess.run([str(EXE / "login.exe")], cwd=RUN, input="\n".join(typed) + "\n",
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    out, it = [], iter(typed)
    for line in r.stdout.splitlines():
        out.append(line)
        if line.startswith("Enter your"):
            out.append("> " + next(it, ""))
    return out


def desk(*args):
    r = subprocess.run([str(EXE / "login_manager.exe"), *args], cwd=RUN, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    return ("$ login_manager " + " ".join(args)).rstrip(), (r.stdout + r.stderr).rstrip().splitlines()


def register():
    """users.json as stored (one line), laid out one user per line for the page."""
    raw = (RUN / "users.json").read_text(encoding="utf-8")
    data = json.loads(raw)
    lines = [f"(users.json: {len(raw)} characters on one line)"]
    for key in sorted(data):
        u = data[key]
        lines.append(f'"{key}": {{ username: "{u["username"]}", role: {u["role"]},')
        lines.append(f'         password: "{u["password"][:24]}..." }}')
    return lines


def scenes(*runs):
    out = []
    for cmd, lines in runs:
        out.append(cmd)
        out += lines
        out.append("")
    return out


def extra(name, typed=None, clippy=False):
    """Build one single-file program from extra/ (rustc, or clippy-driver) and run it."""
    src = HERE / "extra" / f"{name}.rs"
    exe = RUN.parent / "target" / f"{name}.exe"
    tool = "clippy-driver" if clippy else "rustc"
    c = subprocess.run([tool, "--edition", "2021", "-o", str(exe), src.name], cwd=src.parent,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = []
    for l in c.stderr.splitlines():
        if l.startswith(("warning: 1 warning", "warning: 2 warnings", "For more information")):
            continue
        if "-->" in l:
            l = l.replace(chr(92), "/")
        out.append(l.rstrip())
    if c.returncode == 0 and typed is not None:
        r = subprocess.run([str(exe)], input=typed, capture_output=True, text=True, encoding="utf-8")
        out += r.stdout.rstrip(chr(10)).splitlines()
    while out and not out[-1]:
        out.pop()
    return out


def main():
    build = cargo("build")
    if "error" in build:
        print(build)
        raise SystemExit("build failed")
    test = cargo("test")
    save("test", [l for l in test.splitlines() if l.startswith(("running", "test ", "test result"))
                  and "0 tests" not in l and "ok. 0 passed" not in l])

    shutil.rmtree(RUN, ignore_errors=True)
    RUN.mkdir()

    ver = []
    for cmd in (["rustup", "--version"], ["rustc", "--version"], ["cargo", "--version"], ["cargo", "clippy", "--version"]):
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        ver += ["$ " + " ".join(cmd)] + [l for l in r.stdout.splitlines() if l.strip()]
    save("versions", ver)
    shutil.rmtree(WS / "variables", ignore_errors=True)
    toml = (WS / "Cargo.toml").read_text(encoding="utf-8")
    r = subprocess.run(["cargo", "new", "--vcs", "none", "variables"], cwd=WS, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    shutil.rmtree(WS / "variables", ignore_errors=True)
    after = (WS / "Cargo.toml").read_text(encoding="utf-8")
    (WS / "Cargo.toml").write_text(toml, encoding="utf-8")       # put the workspace back
    save("new_member", ["$ cargo new variables"] + [l.rstrip().replace(str(WS), "ws") for l in r.stderr.splitlines()
                                                     if "see more" not in l and l.strip()]
         + ["", "ws/Cargo.toml afterwards:"] + after.rstrip().splitlines())
    save("rl_raw", ["> hello"] + extra("rl_raw", "hello" + chr(10)))
    save("rl_trim", ["> hello"] + extra("rl_trim", "hello" + chr(10)))
    save("clippy", extra("needless", clippy=True)[:24])
    save("private", extra("private")[:9])
    r = subprocess.run(["cargo", "run", "-p", "authentication", "--offline"], cwd=WS, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    save("run_lib", ["$ cargo run -p authentication"] + [l for l in r.stderr.splitlines() if l.startswith("error")])

    # Day one: no register on the shelf yet.
    save("gate_first", [f"users.json there before? {(RUN / 'users.json').exists()}"]
         + login("admin", "password")
         + [f"users.json there after?  {(RUN / 'users.json').exists()}"])
    save("register", register())
    save("gate_three", login("herbert", "password", "Bob", "wrong", "bob", "passwrd"))
    save("gate_bob", login("Bob", "password"))

    # The old clear-text register (stage 1.12) meets the fingerprint check (stage 1.13).
    clear = {"admin": {"username": "admin", "password": "password", "role": "Admin"},
             "bob": {"username": "bob", "password": "password", "role": "User"}}
    (RUN / "users.json").write_text(json.dumps(clear), encoding="utf-8")
    save("gate_cleartext", login("admin", "password", "admin", "password", "admin", "password"))
    (RUN / "users.json").unlink()
    login("admin", "password")          # writes a fresh, hashed register

    save("desk_none", scenes(desk()))
    save("desk_help", scenes(desk("--help")))
    save("desk_add_help", scenes(desk("add", "--help")))
    save("desk_list", scenes(desk("list")))
    save("desk_add", scenes(desk("add", "fred", "password"), desk("add", "fred2", "password", "--admin"),
                            desk("add", "fred2", "password", "--admin", "true"), desk("list")))
    bob_before = json.loads((RUN / "users.json").read_text(encoding="utf-8"))["bob"]["password"]
    save("desk_delete", scenes(desk("delete", "fred2"), desk("delete", "nobody"), desk("list")))
    save("desk_passwd", scenes(desk("change-password", "bob", "parsword"))
         + [f"bob before: {bob_before[:32]}...",
            f"bob after:  {json.loads((RUN / 'users.json').read_text(encoding='utf-8'))['bob']['password'][:32]}..."])
    save("gate_newword", login("bob", "password", "bob", "parsword"))
    save("desk_typo", scenes(desk("lst"), desk("add", "carl")))


if __name__ == "__main__":
    main()
