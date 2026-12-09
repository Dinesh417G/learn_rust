"""Run the Book 17 examples (Ultimate Rust Best Practices, Modules 2-3) and save the REAL output as <name>.out next to
this file. Everything runs offline: crates from the local cache.

Parts:
  iter       find a row three ways, primes three ways (debug + release), the iterator toolbox, into_iter corner (2.0)
  clone      clone vs reference vs Arc on a million-line log (2.1)
  oop        the trait + Any way and the composition way; getters that fight the borrow checker (2.2)
  small      inlining and constant folding seen in the assembly (2.3)
  clever     three lat/lon libraries and a facade (2.4)
  floats     sums, money, 5000 x 0.04 mm, == and Clippy (2.5)
  platform   features, cfg per target, wasm build, what lands in the binary, the spaghetti corner (2.6)
  tanstaafl  debug vs release: compile time against run time (3.0)
  yagni      the compiler lists what nobody calls (3.1)
  domain     plain errors at a boundary; call vs thread vs localhost TCP (3.2)
  compile    -j1 vs all cores, incremental rebuild, shared target dir, the price of derive macros (3.3)

Usage: python notes/book/b4b/code/ws_run.py [part ...]   (no argument: all)
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
WS = HERE / "ws"
SCRATCH = pathlib.Path(tempfile.gettempdir()) / "book17"
BOOKS = HERE.parents[1]
TARGET = WS / "target"


def save(name, lines):
    (HERE / f"{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"{name:22} {len(lines)} lines")


SKIP = ("Compiling", "Downloaded", "Downloading", "Updating", "Locking", "Adding", "Blocking", "Fetching",
        "Checking", "Documenting", "Running", "Finished", "Packaging", "Packaged", "Verifying", "Unpacking")


def clean(line):
    line = re.sub(r"\x1b\[[0-9;]*m", "", line).replace("\\\\?\\", "")
    line = line.replace(str(SCRATCH), "<temp>").replace(str(SCRATCH).replace("\\", "/"), "<temp>")
    line = line.replace(str(WS), "ws").replace(str(BOOKS), "notes\\book").replace(str(pathlib.Path.home()), "~")
    return re.sub(r"thread '(\w+)' \(\d+\)", r"thread '\1'", line)


def run(args, cwd=WS, label=None, keep_all=False, env=None, cap=60, timed=False):
    """Run a command; return (exit code, ['$ label', lines..., '(exit code N)'], seconds)."""
    t = time.perf_counter()
    r = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       encoding="utf-8", errors="replace", env=dict(os.environ, **(env or {})))
    secs = time.perf_counter() - t
    rows = [l.rstrip() for l in r.stdout.splitlines()]
    if not keep_all:
        rows = [l for l in rows if l.strip() and not l.lstrip().startswith(SKIP)]
    rows = [clean(l) for l in rows]
    if len(rows) > cap:
        rows = rows[:cap] + [f"... ({len(rows) - cap} more lines)"]
    tail = f"(exit code {r.returncode}" + (f", {secs:.1f} s wall clock)" if timed else ")")
    return r.returncode, [f"$ {label or ' '.join(args)}"] + rows + [tail], secs


def fresh(name):
    d = SCRATCH / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return d


def rustc_corner(name, src, extra=(), edition="2024"):
    d = fresh(name)
    (d / f"{name}.rs").write_text(src, encoding="utf-8")
    rc, out, _ = run(["rustc", "--edition", edition, *extra, f"{name}.rs"], cwd=d, label=f"rustc {name}.rs", cap=40)
    return d, ["--- " + f"{name}.rs ---"] + src.strip().splitlines() + [""] + out


def cargo(*a, **kw):
    return run(["cargo", *a, "--offline"], label="cargo " + " ".join(a), **kw)


# ------------------------------------------------------------------------------------------------ 2.0
INTO_ITER = """
fn main() {
    let v = vec![1, 2];
    v.into_iter().for_each(|n| println!("{n}"));
    println!("{v:?}");
}
"""


def iter_part():
    out = cargo("run", "-q", "-p", "greetings", "--bin", "find_row")[1]
    out += [""] + cargo("run", "-q", "-p", "greetings", "--bin", "find_row", "--release")[1]
    out += [""] + cargo("run", "-q", "-p", "greetings", "--bin", "find_row", "--release")[1]
    save("iter_find", out)
    out = cargo("run", "-q", "-p", "greetings", "--bin", "primes")[1]
    out += [""] + cargo("run", "-q", "-p", "greetings", "--bin", "primes", "--release")[1]
    save("iter_primes", out)
    save("iter_chains", cargo("run", "-q", "-p", "greetings", "--bin", "chains")[1])
    save("iter_into", rustc_corner("into_iter", INTO_ITER)[1])


# ------------------------------------------------------------------------------------------------ 2.1
def clone_part():
    out = cargo("run", "-q", "-p", "depot", "--release")[1]
    out += [""] + cargo("run", "-q", "-p", "depot", "--release")[1]
    save("clone", out)


# ------------------------------------------------------------------------------------------------ 2.2
GETTERS = """
struct Employee {
    name: String,
    salary: u32,
}

impl Employee {
    fn name_mut(&mut self) -> &mut String { &mut self.name }
    fn salary(&self) -> &u32 { &self.salary }
}

fn main() {
    let mut e = Employee { name: "Arun".into(), salary: 100 };

    // Reaching down into the fields: two borrows of two different parts, fine.
    let n = &mut e.name;
    let s = &e.salary;
    n.push_str(" K");
    println!("{n} {s}");

    // The same through getters: the first call borrows ALL of e mutably.
    let n = e.name_mut();
    let s = e.salary();
    n.push_str("!");
    println!("{n} {s}");
}
"""


def oop_part():
    out = cargo("run", "-q", "-p", "employees")[1]
    out += [""] + rustc_corner("getters", GETTERS)[1]
    save("oop", out)


# ------------------------------------------------------------------------------------------------ 2.3
SMALL = """
fn layer_height_um(layer: u32) -> u32 {
    layer * 40
}

fn is_recoat_check(layer: u32) -> bool {
    layer % 10 == 0
}

fn main() {
    let n = std::env::args().count() as u32 * 5000; // known only when the program runs
    let checked: u32 = (1..=n).filter(|l| is_recoat_check(*l)).map(layer_height_um).sum();
    let plate = layer_height_um(5000); // every input known at compile time
    println!("{checked} {plate}");
}
"""


def small_part():
    d = fresh("small")
    (d / "small.rs").write_text(SMALL, encoding="utf-8")
    lines = ["--- small.rs ---"] + SMALL.strip().splitlines() + [""]
    for opt, name in (("0", "small_o0.s"), ("3", "small_o3.s")):
        rc, o, _ = run(["rustc", "--edition", "2024", "--emit", "asm", "-C", f"opt-level={opt}", "-o", name,
                        "small.rs"], cwd=d, label=f"rustc --emit asm -C opt-level={opt} small.rs")
        asm = (d / name).read_text(encoding="utf-8", errors="replace")
        labels = [l for l in asm.splitlines() if re.match(r"^_ZN\w+E:$", l)]
        ours = [l for l in labels if "layer_height_um" in l or "is_recoat_check" in l or "small4main" in l]
        calls = [l.strip() for l in asm.splitlines() if "call" in l and ("layer_height_um" in l or "is_recoat_check" in l)]
        lines += o[:-1] + [o[-1]]
        lines += [f"  functions defined in the assembly: {len(labels)}; ours: "
                  + (", ".join(re.sub(r"^_ZN5small\d+(\w+?)17h\w+E:$", r"\1", l) for l in ours) or "none")]
        lines += [f"  call instructions to layer_height_um / is_recoat_check: {len(calls)}"]
        folded = [l.strip() for l in asm.splitlines() if re.search(r"[$\s,]200000\b", l)]
        lines += [f"  the constant 200000 (= 5000 x 40) appears: " + (folded[0] if folded else "no")]
        lines += [f"  assembly lines: {len(asm.splitlines())}", ""]
    save("small", lines)


# ------------------------------------------------------------------------------------------------ 2.4
def clever_part():
    save("clever", cargo("run", "-q", "-p", "latlon")[1])


# ------------------------------------------------------------------------------------------------ 2.5
def floats_part():
    out = cargo("run", "-q", "-p", "floats")[1]
    out += [""] + cargo("run", "-q", "-p", "floats", "--release")[1][-6:]
    save("floats", out)
    run(["cargo", "clean", "-p", "floats", "--offline"])
    out = cargo("clippy", "-q", "-p", "floats")[1]
    run(["cargo", "clean", "-p", "floats", "--offline"])
    out += [""] + run(["cargo", "clippy", "-q", "-p", "floats", "--offline", "--", "-W", "clippy::pedantic"],
                      label="cargo clippy -p floats -- -W clippy::pedantic", cap=40)[1]
    run(["cargo", "clean", "-p", "floats", "--offline"])
    out += [""] + run(["cargo", "clippy", "-q", "-p", "floats", "--offline", "--", "-W", "clippy::float_cmp"],
                      label="cargo clippy -p floats -- -W clippy::float_cmp", cap=40)[1]
    save("floats_clippy", out)


# ------------------------------------------------------------------------------------------------ 2.6
SPAGHETTI = """
fn settings_file() -> String {
    use std::os::unix::fs::PermissionsExt;
    let mode = std::fs::metadata("/etc").map(|m| m.permissions().mode()).unwrap_or(0);
    format!("/etc/rcnc/machine.json ({mode:o})")
}

fn main() {
    println!("{}", settings_file());
}
"""


def strings_in(path, words):
    data = path.read_bytes()
    return ", ".join(f"{w}: {'IN' if w.encode() in data else 'not in'}" for w in words)


WORDS = ["TEXT backend", "OPENGL backend", "WEBGL backend", "browser local storage", "AppData"]


def platform_part():
    out = cargo("run", "-q", "-p", "platform")[1]
    out += ["  " + strings_in(TARGET / "debug" / "platform.exe", WORDS)]
    out += [""] + cargo("run", "-q", "-p", "platform", "--features", "opengl")[1]
    out += ["  " + strings_in(TARGET / "debug" / "platform.exe", WORDS)]
    out += [""] + cargo("run", "-q", "-p", "platform", "--no-default-features", cap=12)[1]
    save("platform_run", out)
    out = []
    for tgt in ("x86_64-pc-windows-msvc", "x86_64-unknown-linux-gnu", "wasm32-unknown-unknown"):
        rc, o, _ = run(["rustc", "--print", "cfg", "--target", tgt], label=f"rustc --print cfg --target {tgt}")
        keep = [l for l in o[1:-1] if re.match(r'^(unix|windows|target_os|target_family|target_arch)', l)]
        out += [o[0]] + keep + [""]
    out += cargo("check", "-p", "platform", "--target", "x86_64-unknown-linux-gnu")[1]
    out += [""] + cargo("build", "-p", "platform", "--features", "opengl", "--target", "wasm32-unknown-unknown")[1]
    wasm = TARGET / "wasm32-unknown-unknown" / "debug" / "platform.wasm"
    if wasm.exists():
        out += [f"  platform.wasm: {wasm.stat().st_size:,} bytes; " + strings_in(wasm, WORDS)]
    save("platform_targets", out)
    save("platform_spaghetti", rustc_corner("spaghetti", SPAGHETTI)[1])


# ------------------------------------------------------------------------------------------------ 3.0
def tanstaafl_part():
    out = []
    fat = {"CARGO_PROFILE_RELEASE_LTO": "fat", "CARGO_PROFILE_RELEASE_CODEGEN_UNITS": "1"}
    for key, prof, flag, extra, note in (("debug", "debug", [], {}, ""), ("release", "release", ["--release"], {}, ""),
                                         ("fat", "release", ["--release"], fat, " with lto = fat, codegen-units = 1")):
        tdir = SCRATCH / f"t_{key}"
        if tdir.exists():
            shutil.rmtree(tdir)
        rc, o, secs = run(["cargo", "build", "-q", "-p", "greetings", "--bin", "primes", "--offline", *flag],
                          label=f"cargo build --bin primes {' '.join(flag)} (from clean){note}",
                          env={"CARGO_TARGET_DIR": str(tdir), **extra}, timed=True)
        out += o
        exe = tdir / prof / "primes.exe"
        rc, o, secs = run([str(exe)], label=f"target/{prof}/primes.exe", timed=True)
        out += o + [f"  file size {exe.stat().st_size:,} bytes", ""]
    save("tanstaafl", out)


# ------------------------------------------------------------------------------------------------ 3.1
YAGNI = """
fn layers_for(height_um: u32, layer_um: u32) -> u32 { height_um / layer_um }
fn layers_for_inches(h: f64, l: f64) -> u32 { (h / l) as u32 }
fn layers_for_with_shrink(h: u32, l: u32, shrink_ppm: u32) -> u32 { h * (1_000_000 + shrink_ppm) / 1_000_000 / l }
fn layers_for_async_preview(h: u32, l: u32) -> u32 { h / l }
fn layers_for_legacy_v1(h: u32, l: u32) -> u32 { h / l }
fn layers_for_legacy_v1_ex(h: u32, l: u32, _flags: u32) -> u32 { h / l }

fn main() {
    println!("{} layers", layers_for(200_000, 40));
}
"""


def yagni_part():
    save("yagni", rustc_corner("yagni", YAGNI)[1])


# ------------------------------------------------------------------------------------------------ 3.2
def domain_part():
    out = cargo("run", "-q", "-p", "domain", "--release")[1]
    out += [""] + cargo("run", "-q", "-p", "domain", "--release")[1][-4:]
    save("domain", out)


# ------------------------------------------------------------------------------------------------ 3.3
PLAIN = "pub struct Reading{} {{ pub id: u32, pub value: f64, pub label: String }}\n"
DERIVED = ("#[derive(serde::Serialize, serde::Deserialize, Debug, Clone, PartialEq)]\n"
           "pub struct Reading{} {{ pub id: u32, pub value: f64, pub label: String }}\n")


def make_crate(d, name, deps, body):
    d.mkdir(parents=True, exist_ok=True)
    (d / "src").mkdir(exist_ok=True)
    (d / "Cargo.toml").write_text(f'[package]\nname = "{name}"\nversion = "0.1.0"\nedition = "2024"\n\n'
                                  f'[dependencies]\n{deps}', encoding="utf-8")
    (d / "src" / "lib.rs").write_text(body, encoding="utf-8")
    shutil.copy(WS / "Cargo.lock", d / "Cargo.lock")


def compile_part():
    out = []
    # 1. one core against all cores
    for jobs in (["-j", "1"], []):
        tdir = SCRATCH / ("c_j1" if jobs else "c_all")
        if tdir.exists():
            shutil.rmtree(tdir)
        rc, o, s = run(["cargo", "build", "-q", "-p", "floats", "--offline", *jobs],
                       label=f"cargo build -p floats {' '.join(jobs)} (from clean, {os.cpu_count()} logical cores)",
                       env={"CARGO_TARGET_DIR": str(tdir)}, timed=True)
        out += o
    out += [""]
    # 2. incremental: nothing changed, then one file touched
    run(["cargo", "build", "-q", "-p", "domain", "--offline"])
    rc, o, s = run(["cargo", "build", "-p", "domain", "--offline"], label="cargo build -p domain (nothing changed)",
                   keep_all=True, timed=True)
    out += o
    main_rs = WS / "domain" / "src" / "main.rs"
    main_rs.write_text(main_rs.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    rc, o, s = run(["cargo", "build", "-p", "domain", "--offline"], label="cargo build -p domain (main.rs touched)",
                   keep_all=True, timed=True)
    main_rs.write_text(main_rs.read_text(encoding="utf-8").rstrip("\n") + "\n", encoding="utf-8")
    out += o + [""]
    save("compile_jobs", out)

    # 3. a shared target dir: the second project reuses the first one's rust_decimal
    out = []
    shared = SCRATCH / "shared_target"
    if shared.exists():
        shutil.rmtree(shared)
    for proj in ("shop_a", "shop_b"):
        d = SCRATCH / proj
        if d.exists():
            shutil.rmtree(d)
        make_crate(d, proj, 'rust_decimal = "1"\n', "pub fn total() -> rust_decimal::Decimal { "
                   "rust_decimal::Decimal::new(1999, 2) }\n")
        rc, o, s = run(["cargo", "build", "--offline"], cwd=d, keep_all=True, timed=True,
                       label=f"cargo build   (in {proj}, CARGO_TARGET_DIR=<temp>\\shared_target)",
                       env={"CARGO_TARGET_DIR": str(shared)})
        out += [o[0]] + [l for l in o[1:-1] if l.strip().startswith(("Compiling", "Finished"))] + [o[-1], ""]
    save("compile_shared", out)

    # 4. the price of derive macros: 400 plain structs against 400 with serde derives
    out = []
    for name, deps, tmpl in (("plain_structs", "", PLAIN),
                             ("derived_structs", 'serde = { version = "1", features = ["derive"] }\n', DERIVED)):
        d = SCRATCH / name
        if d.exists():
            shutil.rmtree(d)
        make_crate(d, name, deps, "".join(tmpl.format(i) for i in range(400)))
        rc, o, s = run(["cargo", "build", "-q", "--offline"], cwd=d, label=f"cargo build (from clean) {name}",
                       timed=True)
        out += o
        (d / "src" / "lib.rs").write_text((d / "src" / "lib.rs").read_text() + "\n", encoding="utf-8")
        rc, o, s = run(["cargo", "build", "-q", "--offline"], cwd=d, label=f"cargo build (lib.rs touched) {name}",
                       timed=True)
        out += o + [""]
    save("compile_macros", out)


PARTS = {"iter": iter_part, "clone": clone_part, "oop": oop_part, "small": small_part, "clever": clever_part,
         "floats": floats_part, "platform": platform_part, "tanstaafl": tanstaafl_part, "yagni": yagni_part,
         "domain": domain_part, "compile": compile_part}

if __name__ == "__main__":
    SCRATCH.mkdir(exist_ok=True)
    for p in sys.argv[1:] or PARTS:
        PARTS[p]()
