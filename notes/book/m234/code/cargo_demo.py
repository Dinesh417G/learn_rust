"""Real cargo session for the Cargo chapter: runs in a temp folder, writes cargo_*.out here."""
import pathlib, re, shutil, subprocess, tempfile
HERE = pathlib.Path(__file__).resolve().parent
tmp = pathlib.Path(tempfile.mkdtemp())

def run(name, args, cwd):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    txt = (r.stderr + r.stdout).replace(str(tmp), "~").replace("\\", "/")
    txt = re.sub(r"in \d+\.\d+s", "in 0.XXs", txt)
    (HERE / f"cargo_{name}.out").write_text(txt.strip() + "\n", encoding="utf-8")

run("new", ["cargo", "new", "hello"], tmp)
p = tmp / "hello"
files = sorted(str(f.relative_to(p)).replace("\\", "/") for f in p.rglob("*") if ".git" + "/" not in str(f.relative_to(p)).replace("\\", "/") + "/" or f.name == ".gitignore")
(HERE / "cargo_tree.out").write_text("\n".join(f for f in files if not f.startswith(".git/") and f != ".git") + "\n", encoding="utf-8")
(HERE / "cargo_toml.out").write_text((p / "Cargo.toml").read_text(), encoding="utf-8")
(HERE / "cargo_main.out").write_text((p / "src" / "main.rs").read_text(), encoding="utf-8")
(HERE / "cargo_gitignore.out").write_text((p / ".gitignore").read_text(), encoding="utf-8")
run("run1", ["cargo", "run"], p)
run("run2", ["cargo", "run"], p)
run("release", ["cargo", "run", "--release"], p)
run("build", ["cargo", "build"], p)
run("clean", ["cargo", "clean"], p)
run("add", ["cargo", "add", "rand", "--offline"], p)
deps = (p / "Cargo.toml").read_text().split("[dependencies]")[-1]
(HERE / "cargo_deps.out").write_text("[dependencies]" + deps, encoding="utf-8")
shutil.rmtree(tmp, ignore_errors=True)
print("ok")
