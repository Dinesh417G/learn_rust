"""Run the Book 21 examples (Ultimate Rust 2, Module 3: Rusty Engine tutorial, lessons 3.1-3.13) and save the REAL
output as <name>.out and screenshots as shots/<name>.png next to this file.

rusty_engine 7.0.0 (bevy 0.18.1) and rand 0.9 were downloaded at the student's word (2026-12-10: "okay do book 21
& 22"); the asset pack came from the rusty_engine repository (gitignored: ws/sim/assets).

Parts:
  corners   what the video's rusty_engine 5.0 code does on 7.0: run(()), Timer bool, no derive(Resource), old key
            names, WindowDescriptor, rand 0.8 calls; the game started from the wrong folder
  logic     the logic function: frames per second on this PC
  sprites   placement, rotation, scale, layers (screenshots)
  collide   the events printed; the point and the removal; colliders shown; a picture with no collider
  tutorial  the whole tutorial game driven by the robot (keyboard, mouse, text, audio, timer, should_exit)

Usage: python notes/book/u2d/code/ws_run.py [part ...]   (no argument: all)
"""
import collections
import ctypes
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gamebot  # noqa: E402

WS = HERE / "ws"
SIM = WS / "sim"
BIN = SIM / "src" / "bin"
SHOTS = HERE / "shots"
EXE = WS / "target" / "debug"
VENV_PY = r"D:/project_explore/.venv/Scripts/python.exe"
CAPTURE = HERE.parents[3] / "tools" / "lesson_capture.py"


def save(name, lines):
    (HERE / f"{name}.out").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"{name:24} {len(lines)} lines")


SKIP = ("Compiling", "Downloaded", "Downloading", "Updating", "Locking", "Adding", "Blocking", "Fetching",
        "Checking", "Running", "Finished")


def clean(line):
    line = re.sub(r"\x1b\[[0-9;]*m", "", line).replace("\\\\?\\", "")
    line = line.replace(str(WS), "ws").replace(str(pathlib.Path.home()), "~")
    line = re.sub(r"~\\\.cargo\\registry\\src\\index\.crates\.io-[0-9a-f]+\\", "<registry>\\\\", line)
    return line


def cargo_build(bin_name, cap=60, keep_help=True):
    r = subprocess.run(["cargo", "build", "-p", "sim", "--bin", bin_name], cwd=WS, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    rows = [clean(l.rstrip()) for l in r.stdout.splitlines() if l.strip() and not l.lstrip().startswith(SKIP)]
    if not keep_help:
        rows = [l for l in rows if not l.lstrip().startswith(("= help", "help:"))]
    if len(rows) > cap:
        rows = rows[:cap] + [f"... ({len(rows) - cap} more lines)"]
    return r.returncode, [f"$ cargo run --bin {bin_name}"] + rows + [f"(exit code {r.returncode})"]


def variant(base, new_name, swaps):
    """Write src/bin/<new_name>.rs = base with each (old, new) swapped once; returns the path."""
    src = (BIN / f"{base}.rs").read_text(encoding="utf-8")
    for old, new in swaps:
        assert src.count(old) == 1, (base, old)
        src = src.replace(old, new)
    p = BIN / f"{new_name}.rs"
    p.write_text(src, encoding="utf-8")
    return p


def gray(png, width=None):
    im = Image.open(png).convert("L")
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(png, optimize=True)


def play(bin_name, script, run_after=0.0):
    env = {"CARGO_MANIFEST_DIR": str(SIM), "BEVY_ASSET_ROOT": str(SIM)}  # what cargo run sets: bevy finds assets/
    r = gamebot.play(EXE / f"{bin_name}.exe", script, SHOTS, cwd=SIM, env=env, run_after=run_after)
    for step in script:
        if step[0] == "shot" and (SHOTS / f"{step[1]}.png").exists():
            gray(SHOTS / f"{step[1]}.png", 960)
    r["game"] = [clean(l) for _, l in r["lines"] if "INFO" not in l and "WARN" not in l]
    r["info"] = [clean(l) for _, l in r["lines"] if "INFO" in l or "WARN" in l]
    return r


def tail_lines(r):
    rows = []
    if r["notes"]:
        rows += [f"(robot: {n})" for n in r["notes"]]
    rows.append(f"(window '{r['title']}', {r['size'][0]} x {r['size'][1]} pixels; exit code {r['code']}, "
                f"{r['secs']:.1f} s)")
    return rows


# ---------------------------------------------------------------------------------------------- corners
def corners():
    code, rows = cargo_build("t1_unit", keep_help=False)
    save("corner_unit", ["(the video's 5.3.3 main: game.run(()))"] + rows)

    variant("t2_state", "v_timer_bool", [("Timer::from_seconds(1.0, TimerMode::Once)",
                                          "Timer::from_seconds(1.0, false)")])
    code, rows = cargo_build("v_timer_bool")
    save("corner_timer_bool", ["(5.3.4 as the video types it: Timer::from_seconds(1.0, false))"] + rows)
    (BIN / "v_timer_bool.rs").unlink()

    variant("t2_state", "v_no_resource", [("#[derive(Resource)]\n", "")])
    code, rows = cargo_build("v_no_resource", cap=24)
    save("corner_no_resource", ["(5.3.4 without the #[derive(Resource)] line the video never needed)"] + rows)
    (BIN / "v_no_resource.rs").unlink()

    variant("tutorial", "v_old_keys", [("&[KeyCode::ArrowUp, KeyCode::KeyW]", "&[KeyCode::Up, KeyCode::W]")])
    code, rows = cargo_build("v_old_keys", keep_help=True)
    save("corner_old_keys", ["(5.3.8's key names from rusty_engine 5.0: KeyCode::Up, KeyCode::W)"] + rows)
    (BIN / "v_old_keys.rs").unlink()

    variant("tutorial", "v_window_descriptor", [(
        'Window {\n        title: "Tutorial!".to_string(),',
        'WindowDescriptor {\n        title: "Tutorial!".to_string(),\n        width: 1280.0,\n        height: 720.0,')])
    code, rows = cargo_build("v_window_descriptor", cap=20)
    save("corner_window_descriptor", ["(5.3.13 as the video types it: WindowDescriptor with width and height)"]
         + rows)
    (BIN / "v_window_descriptor.rs").unlink()

    variant("tutorial", "v_old_rand", [
        ("rand::rng().random_range(-550.0..550.0)", "thread_rng().gen_range(-550.0..550.0)"),
        ("rand::rng().random_range(-325.0..325.0)", "thread_rng().gen_range(-325.0..325.0)")])
    code, rows = cargo_build("v_old_rand", cap=30)
    save("corner_old_rand", ["(5.3.12's rand 0.8 calls on rand 0.9: thread_rng().gen_range(..))"] + rows)
    (BIN / "v_old_rand.rs").unlink()

    # the game started from the workspace folder instead of the folder that holds assets/
    r = subprocess.run([str(EXE / "t3_logic.exe")], cwd=WS, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding="utf-8", errors="replace", timeout=30)
    save("corner_no_assets", ["$ cd ws && target\\debug\\t3_logic.exe      (no assets folder here)"]
         + [clean(l) for l in r.stdout.splitlines() if l.strip()] + [f"(exit code {r.returncode})"])


# ------------------------------------------------------------------------------------------------ logic
def logic():
    code, rows = cargo_build("t3_logic")
    r = play("t3_logic", [("wait", 4.5), ("shot", "logic_blank")])
    stamps = [t for t, l in r["lines"] if l.startswith("Current score")]
    per = collections.Counter(int(t - stamps[0]) for t in stamps) if stamps else {}
    full = [per[s] for s in sorted(per)][1:-1]
    game = r["game"]
    out = rows[-4:-1] + ["$ cargo run --bin t3_logic       (window open 4.5 s, then stopped)"] + game[:3] + ["..."]
    out += game[-2:] + tail_lines(r)
    out += [f"frames in each whole second: {full}"]
    dm = display_mode()
    out += [f"this screen: {dm[0]} x {dm[1]} at {dm[2]} Hz"]
    save("logic_frames", out)
    save("logic_info", ["(the engine's own log lines at start-up, first 6)"] + r["info"][:6])


def display_mode():
    import ctypes.wintypes as wt

    class DM(ctypes.Structure):
        _fields_ = [("n", ctypes.c_wchar * 32), ("a", wt.WORD * 4), ("b", wt.DWORD), ("c", ctypes.c_byte * 16),
                    ("d", wt.SHORT * 5), ("e", ctypes.c_wchar * 32), ("f", wt.WORD), ("bpp", wt.DWORD),
                    ("w", wt.DWORD), ("h", wt.DWORD), ("fl", wt.DWORD), ("hz", wt.DWORD)]
    d = DM()
    d.a[2] = ctypes.sizeof(DM)
    ctypes.windll.user32.EnumDisplaySettingsW(None, -1, ctypes.byref(d))
    return d.w, d.h, d.hz


# ---------------------------------------------------------------------------------------------- sprites
SPRITE_SHOTS = [
    ("sprite_centre", []),
    ("sprite_200_100", [("Vec2::new(0.0, 0.0)", "Vec2::new(200.0, 100.0)")]),
    ("sprite_200_m300", [("Vec2::new(0.0, 0.0)", "Vec2::new(200.0, -300.0)")]),
    ("sprite_pi_halves", [("player.rotation = 0.0;", "player.rotation = std::f32::consts::FRAC_PI_2;")]),
    ("sprite_south_west", [("player.rotation = 0.0;", "player.rotation = SOUTH_WEST;")]),
    ("sprite_scale_3", [("player.scale = 1.0;", "player.scale = 3.0;")]),
    ("sprite_scale_01", [("player.scale = 1.0;", "player.scale = 0.1;")]),
]
TEMP = ('    player.layer = 0.0;\n',
        '    player.layer = {p};\n\n'
        '    let temporary = game.add_sprite("temporary", SpritePreset::RacingCarRed);\n'
        '    temporary.translation = Vec2::new(30.0, 0.0);\n'
        '    temporary.layer = {t};\n')
LAYER_SHOTS = [("sprite_layers_00_00", "0.0", "0.0"), ("sprite_layers_10_00", "1.0", "0.0"),
               ("sprite_layers_10_11", "1.0", "1.1")]


def sprites():
    out = []
    jobs = [(n, s) for n, s in SPRITE_SHOTS]
    jobs += [(n, [(TEMP[0], TEMP[1].format(p=p, t=t))]) for n, p, t in LAYER_SHOTS]
    for name, swaps in jobs:
        variant("t4_sprite", "v_sprite", swaps)
        code, rows = cargo_build("v_sprite")
        r = play("v_sprite", [("wait", 3.0), ("shot", name)])
        out.append(f"{name}: {', '.join(n for _, n in swaps) or 'as written'}  ->  shots/{name}.png "
                   f"(build exit {code}, robot notes {r['notes'] or 'none'})")
    (BIN / "v_sprite.rs").unlink()
    save("sprites", out)


# ---------------------------------------------------------------------------------------------- collide
def collide():
    cargo_build("t5_events")
    r = play("t5_events", [("wait", 1.0), ("shot", "collide_start"), ("wait", 4.0)])
    save("collide_events", ["$ cargo run --bin t5_events       (window open 5 s)"] + r["game"] + tail_lines(r))

    cargo_build("t6_collide")
    r = play("t6_collide", [("wait", 1.5), ("shot", "collide_before"), ("wait", 3.0), ("shot", "collide_after"),
                            ("wait", 1.0)])
    save("collide_remove", ["$ cargo run --bin t6_collide      (window open 5.5 s)"] + r["game"] + tail_lines(r))

    variant("t6_collide", "v_show", [("engine.show_colliders = false;", "engine.show_colliders = true;")])
    cargo_build("v_show")
    play("v_show", [("wait", 1.5), ("shot", "collide_show")])
    (BIN / "v_show.rs").unlink()

    # our own picture with no collider file: a copy of the blue barrel
    assets = SIM / "assets"
    shutil.copy(assets / "sprite/racing/barrel_blue.png", assets / "my_barrel.png")
    for f in ("my_barrel.collider",):
        (assets / f).unlink(missing_ok=True)
    variant("t6_collide", "v_own", [('SpritePreset::RacingCarYellow', '"my_barrel.png"'),
                                    ("engine.show_colliders = false;", "engine.show_colliders = true;")])
    cargo_build("v_own")
    r = play("v_own", [("wait", 3.4), ("shot", "collide_own_none"), ("wait", 2.0)])
    out = ["$ cargo run --bin v_own    (car1 = \"my_barrel.png\", no my_barrel.collider next to it; 5.4 s)"]
    out += r["game"] or ["(nothing printed: the car drove through the barrel, no collision event)"]
    out += tail_lines(r)
    # give it a collider file: the barrel's own collider, copied next to the picture
    shutil.copy(assets / "sprite/racing/barrel_blue.collider", assets / "my_barrel.collider")
    r = play("v_own", [("wait", 1.5), ("shot", "collide_own_with"), ("wait", 3.9)])
    out += ["", "$ copy sprite\\racing\\barrel_blue.collider  assets\\my_barrel.collider",
            "$ cargo run --bin v_own    (same program, the picture now has a collider file)"]
    out += r["game"] + tail_lines(r)
    save("collide_own", out)
    save("collider_file", ["$ type assets\\sprite\\racing\\barrel_blue.collider"]
         + (assets / "sprite/racing/barrel_blue.collider").read_text().splitlines())
    (BIN / "v_own.rs").unlink()


# --------------------------------------------------------------------------------------------- tutorial
def tutorial():
    code, rows = cargo_build("tutorial")
    # 4 clicks on a row to the right of the car; then drive right over them; R resets; Q quits
    script = [("wait", 2.0), ("shot", "tut_start")]
    script += [("click", x, 0) for x in (120, 200, 280, 360)]
    script += [("wait", 0.3), ("shot", "tut_clicked"), ("hold", "right", 4.2), ("wait", 0.3),
               ("shot", "tut_collected"), ("tap", "r"), ("wait", 0.4), ("shot", "tut_reset"),
               ("hold", "up", 1.5), ("hold", "left", 1.0), ("wait", 0.3), ("shot", "tut_moved"),
               ("tap", "q")]
    rec = subprocess.Popen([VENV_PY, str(CAPTURE), "record", str(SHOTS / "_audio"), "6", "noscreen"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    r = play("tutorial", script, run_after=5.0)
    rec.wait()
    out = ["$ cargo run --bin tutorial   (the robot: 4 clicks, hold Right 4.2 s, R, Up 1.5 s, Left 1 s, Q)"]
    out += r["game"] or ["(nothing printed on the console: the score is on the screen now)"]
    out += tail_lines(r)
    out += [f"sound heard by the PC's loopback in the first 6 s: RMS {wav_rms(SHOTS / '_audio' / 'audio.wav')}"
            " (0 = silence)"]
    save("tutorial_run", out)
    shutil.rmtree(SHOTS / "_audio", ignore_errors=True)
    save("tutorial_build", rows)


def wav_rms(path):
    import math
    import struct
    b = pathlib.Path(path).read_bytes()[44:]
    s = struct.unpack("<%dh" % (len(b) // 2), b[: len(b) // 2 * 2])
    return round(math.sqrt(sum(x * x for x in s) / max(1, len(s))), 1)


PARTS = {"corners": corners, "logic": logic, "sprites": sprites, "collide": collide, "tutorial": tutorial}

if __name__ == "__main__":
    SHOTS.mkdir(exist_ok=True)
    for part in sys.argv[1:] or PARTS:
        PARTS[part]()
