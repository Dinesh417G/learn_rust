"""Real run for the page 'cargo run --release': the same hello built debug and release, file sizes side by side. Writes cargo_size.out."""
import pathlib, subprocess, tempfile, shutil
HERE = pathlib.Path(__file__).resolve().parent
tmp = pathlib.Path(tempfile.mkdtemp())
subprocess.run(["cargo", "new", "hello", "--vcs", "none"], cwd=tmp, capture_output=True)
p = tmp / "hello"
subprocess.run(["cargo", "build"], cwd=p, capture_output=True)
subprocess.run(["cargo", "build", "--release"], cwd=p, capture_output=True)
lines = []
for prof in ("debug", "release"):
    for f in ("hello.exe", "hello.pdb"):
        x = p / "target" / prof / f
        if x.exists():
            lines.append(f"target/{prof}/{f:<10} {x.stat().st_size:>9,} bytes")
(HERE / "cargo_size.out").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
shutil.rmtree(tmp, ignore_errors=True)
