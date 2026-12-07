"""Run the garage package (module system chapter) and save its tree and real output."""
import pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent
g = HERE / "garage"
r = subprocess.run(["cargo", "run", "--offline", "-q"], cwd=g, capture_output=True, text=True)
(HERE / "garage_run.out").write_text(r.stdout + r.stderr, encoding="utf-8")
tree = sorted(str(p.relative_to(g)).replace("\\", "/") for p in g.rglob("*")
              if "target" not in p.parts and p.is_file() and p.name != "Cargo.lock")
(HERE / "garage_tree.out").write_text("garage/\n" + "\n".join("  " + t for t in tree) + "\n", encoding="utf-8")
print("ok")
