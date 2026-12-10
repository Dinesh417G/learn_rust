"""Run the Book 22 games (Ultimate Rust 2, Module 4 Road Race 5.4.x and Module 5 Car Shoot 5.5.x) and save the REAL
output as <name>.out and screenshots as shots/<name>.png next to this file.

The code lives in Book 21's workspace (notes/book/u2d/code/ws, bins road_race and car_shoot) so the 15 GB bevy build
is shared; this script reuses Book 21's helpers (cargo_build, variant, play, gray) and the robot (gamebot.py).

Parts:
  road   Road Race: hands off for 6 s (road lines, obstacles), a tilt shot while Up is held, then Up until the car
         leaves the road: Game Over; is the screen frozen afterwards; the loopback sound second by second
  shoot  Car Shoot: four quick clicks (the fourth finds no marble label), a 26 s firing run until "Cars left: 0"
  corners  the borrow the video dodged with player_x (real compiler error); the video's blooper (cars moved up)

Usage: python notes/book/u2e/code/ws_run.py [part ...]   (no argument: all)
"""
import math
import pathlib
import struct
import subprocess
import sys

from PIL import Image, ImageChops

HERE = pathlib.Path(__file__).resolve().parent
U2D = HERE.parents[1] / "u2d" / "code"
sys.path.insert(0, str(U2D))
import ws_run as base  # noqa: E402  (Book 21's runner, used as a library)

base.HERE = HERE                    # save() writes <name>.out here
base.SHOTS = HERE / "shots"         # play() saves screenshots here
SHOTS = base.SHOTS
save, cargo_build, variant, play, tail_lines = base.save, base.cargo_build, base.variant, base.play, base.tail_lines


def rms_per_second(wav):
    b = pathlib.Path(wav).read_bytes()[44:]
    s = struct.unpack("<%dh" % (len(b) // 2), b[: len(b) // 2 * 2])
    step = 48000 * 2  # 48 kHz stereo
    return [round(math.sqrt(sum(x * x for x in s[i:i + step]) / max(1, len(s[i:i + step]))))
            for i in range(0, len(s) - step + 1, step)]


def same(a, b):
    """Number of pixels that differ between two screenshots (0 = identical)."""
    d = ImageChops.difference(Image.open(SHOTS / f"{a}.png"), Image.open(SHOTS / f"{b}.png"))
    return sum(1 for p in d.get_flattened_data() if p > 8)


# ---------------------------------------------------------------------------------------------- road
def road():
    code, rows = cargo_build("road_race")
    save("road_build", rows)
    script = [("wait", 1.5), ("shot", "rr_start"), ("wait", 1.0), ("shot", "rr_road_a"), ("wait", 0.2),
              ("shot", "rr_road_b"), ("wait", 3.0), ("shot", "rr_hands_off"),
              ("keydown", "up"), ("wait", 0.5), ("shot", "rr_tilt"), ("wait", 2.0), ("keyup", "up"),
              ("wait", 1.0), ("shot", "rr_over"), ("wait", 1.5), ("shot", "rr_over_later"), ("wait", 3.0)]
    rec = subprocess.Popen([base.VENV_PY, str(base.CAPTURE), "record", str(SHOTS / "_audio"), "13", "noscreen"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    r = play("road_race", script)
    rec.wait()
    out = ["$ cargo run --bin road_race   (the robot: hands off 5.7 s, then Up held 2.5 s, then hands off)"]
    out += r["game"] or ["(nothing printed on the console: health and Game Over are on the screen)"]
    out += tail_lines(r)
    out.append(f"pixels that changed between rr_road_a and rr_road_b (0.2 s apart, road running): "
               f"{same('rr_road_a', 'rr_road_b')}")
    out.append(f"pixels that changed between rr_over and rr_over_later (1.5 s apart, after Game Over): "
               f"{same('rr_over', 'rr_over_later')}")
    out.append("loopback sound, RMS per second from the start (0 = silence): "
               + " ".join(str(x) for x in rms_per_second(SHOTS / "_audio" / "audio.wav")))
    save("road_run", out)
    import shutil
    shutil.rmtree(SHOTS / "_audio", ignore_errors=True)


def road_long():
    """Hands off for 45 s: the car sits at y 0 and the obstacles come at random heights; a shot every 3 s."""
    script = [("wait", 1.0)]
    for k in range(15):
        script += [("wait", 3.0), ("shot", f"rr_long_{(k + 1) * 3:02d}")]
    r = play("road_race", script)
    # the health text, cut from every shot, side by side (read by eye in the book's check)
    crops = [Image.open(SHOTS / f"rr_long_{(k + 1) * 3:02d}.png").crop((780, 0, 960, 50)) for k in range(15)]
    sheet = Image.new("L", (180 * 5, 50 * 3), 255)
    for i, c in enumerate(crops):
        sheet.paste(c, ((i % 5) * 180, (i // 5) * 50))
    sheet.save(SHOTS / "_health_strip.png")
    out = ["$ cargo run --bin road_race   (the robot: hands off for 46 s, a screenshot every 3 s)"]
    out += r["game"] or ["(nothing printed on the console)"]
    out += tail_lines(r)
    save("road_long", out)


# ---------------------------------------------------------------------------------------------- shoot
def shoot_script(prefix):
    script = [("wait", 1.5), ("shot", "cs_start"), ("move", -200, 0), ("wait", 0.2)]
    script += [("click", -200, 0)] * 4
    script += [("shot", "cs_four_clicks"), ("wait", 1.5), ("shot", "cs_back")]
    xs = [-450, -300, -150, 0, 150, 300, 450, 300, 150, 0, -150, -300]
    for k in range(4):
        for x in xs:
            script += [("click", x, 0), ("wait", 0.25)]
        script.append(("shot", f"cs_run{k + 1}"))
    script += [("wait", 4.0), ("shot", "cs_end")]
    return [(st[0], prefix + st[1][3:]) if st[0] == "shot" else st for st in script]


def shoot():
    code, rows = cargo_build("car_shoot")
    save("shoot_build", rows)
    r = play("car_shoot", shoot_script("cs_"))
    out = ["$ cargo run --bin car_shoot   (the robot: 4 quick clicks at x -200, then 48 clicks over the road)"]
    out += r["game"] or ["(nothing printed on the console: the count is on the screen)"]
    out += tail_lines(r)
    save("shoot_run", out)


# ---------------------------------------------------------------------------------------------- corners
def corners():
    variant("car_shoot", "v_borrow", [("marble.translation.x = player_x;",
                                       "marble.translation.x = player.translation.x;")])
    code, rows = cargo_build("v_borrow", keep_help=True)
    save("corner_borrow", ["(car_shoot with player_x removed: the marble reads player.translation.x)"] + rows)
    (base.BIN / "v_borrow.rs").unlink()

    variant("car_shoot", "v_up", [("sprite.translation.x += CAR_SPEED * engine.delta_f32;",
                                   "sprite.translation.y += CAR_SPEED * engine.delta_f32;")])
    code, rows = cargo_build("v_up")
    r = play("v_up", [("wait", 5.0), ("shot", "cs_blooper")])
    save("corner_up", ["(the video's blooper: cars moved up instead of right; 5 s, no clicks)"]
         + (r["game"] or []) + tail_lines(r))
    (base.BIN / "v_up.rs").unlink()

    variant("road_race", "v_iter", [("obstacle_presets.into_iter().enumerate()", "obstacle_presets.iter().enumerate()")])
    code, rows = cargo_build("v_iter")
    save("corner_iter", ["(the video's obstacle loop: iter() hands out &SpritePreset)"] + rows)
    (base.BIN / "v_iter.rs").unlink()


def inspect():
    """car_shoot with two println! lines: every hit, and the marble label list whenever it holds more than 3."""
    variant("car_shoot", "v_count", [
        ("        for label in [event.pair.0, event.pair.1] {",
         '        println!("hit {} + {}", event.pair.0, event.pair.1);\n'
         "        for label in [event.pair.0, event.pair.1] {"),
        ("        engine.audio_manager.play_sfx(SfxPreset::Confirmation1, 0.2);\n",
         "        engine.audio_manager.play_sfx(SfxPreset::Confirmation1, 0.2);\n"
         "        if game_state.marble_labels.len() > 3 {\n"
         '            println!("marble labels now: {:?}", game_state.marble_labels);\n'
         "        }\n")])
    code, rows = cargo_build("v_count")
    r = play("v_count", shoot_script("ci_"))
    out = ["$ cargo run --bin v_count   (car_shoot + 2 println! lines; the same robot as the shoot run)"]
    out += r["game"] or ["(no hits printed)"]
    out += tail_lines(r)
    save("shoot_inspect", out)
    (base.BIN / "v_count.rs").unlink()


PARTS = {"road": road, "road_long": road_long, "shoot": shoot, "corners": corners, "inspect": inspect}

if __name__ == "__main__":
    SHOTS.mkdir(parents=True, exist_ok=True)
    for part in sys.argv[1:] or PARTS:
        PARTS[part]()
