"""The Driving Simulator: Book 21. Ultimate Rust 2: Intermediate Concepts (Part 5), Module 3 lessons 3.1-3.13 (the
Rusty Engine tutorial) plus the Module 3 review PDF.

Source: the captured videos 5.3.1-5.3.13 and the review PDF 5.3.14 (every detail in notes.md). Every output box and
every screenshot is a real run on this PC: python notes/book/u2d/code/ws_run.py (rusty_engine 7.0.0, bevy 0.18.1).
Build: python notes/book/u2d/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, car, cross, svg, text, tick  # noqa: E402

b = Book("The Driving Simulator - Ultimate Rust 2, Module 3", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "21_ultimate_rust_2_driving_simulator.pdf"
BIN = "sim/src/bin/"


def k(s):
    return f"<code>{E(s)}</code>"


def src(rel, keep=None, label=None):
    rows = (HERE / "code" / "ws" / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    if keep:
        rows = rows[keep[0] - 1:keep[1]]
    return f'<div class="lbl">{E(label or f"WRITTEN ({rel})")}</div><div class="code">{E(chr(10).join(rows))}</div>'


def code(txt, label="WRITTEN"):
    return f'<div class="lbl">{E(label)}</div><div class="code">{E(txt.strip(chr(10)))}</div>'


def rows_of(name, first=None, last=None, tight=True):
    rows = b.out_text(name).splitlines()
    if first or last:
        rows = rows[(first or 1) - 1:last]
    if tight:
        rows = [r for r in rows if not re.fullmatch(r"\s*\|?\s*", r)]
    return rows


def outbox(name, label="THE MACHINE SAYS (real run)", first=None, last=None, tight=True, extra=None):
    rows = rows_of(name, first, last, tight) + (extra or [])
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


def shot(name, caption, width="100%"):
    return (f'<figure style="margin:1.5mm 0; text-align:center;"><img src="code/shots/{name}.png" '
            f'style="width:{width}; filter:grayscale(1); border:1px solid #000;">'
            f'<figcaption class="small" style="margin-top:0.6mm;">{caption}</figcaption></figure>')


def shots(*pairs):
    cells = "".join(f'<td style="width:50%; vertical-align:top; padding:0 1mm;">{shot(n, c)}</td>' for n, c in pairs)
    return f'<table style="width:100%; border-collapse:collapse;"><tr>{cells}</tr></table>'


def panel(title, txt="", *blocks, after=""):
    s = '<div class="scene">' + (f"<h3>{E(title)}</h3>" if title else "")
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Driving Simulator · Chapter {n}", title, video, story)


def plc(s):
    b.raw(f'<div class="scene"><h3>{PLC}</h3><p>{s}</p></div>')


def today(s):
    b.raw(f'<div class="road"><b>Today\'s road</b><p class="small" style="margin:0.5mm 0 0 0;">{s}</p></div>')


def your_road(title, steps):
    li = "".join(f"<li>{s}</li>" for s in steps)
    b.raw(f'<div class="road"><b>Your road: {E(title)}</b><ol style="margin:1mm 0 1mm 0;">{li}</ol></div>')


def find(name, pat):
    m = re.search(pat, b.out_text(name))
    if not m:
        raise SystemExit(f"{name}: no match for {pat!r}")
    return m


# ---- facts from the real runs ---------------------------------------------------------------------------------
FRAMES = find("logic_frames", r"frames in each whole second: \[([\d, ]+)\]").group(1)
HZ = find("logic_frames", r"at (\d+) Hz").group(1)
RMS = find("tutorial_run", r"RMS ([\d.]+)").group(1)
TUT = find("tutorial_run", r"window '([^']+)', (\d+) x (\d+) pixels; exit code (\d+), ([\d.]+) s")
assert "E0277" in b.out_text("corner_unit") and "E0308" in b.out_text("corner_timer_bool")
assert "E0599" in b.out_text("corner_old_keys") and "E0422" in b.out_text("corner_window_descriptor")
assert "E0425" in b.out_text("corner_old_rand") and "FATAL" in b.out_text("corner_no_assets")
assert "Current score: 1" in b.out_text("collide_remove") and "could not find collider" in b.out_text("collide_own")
assert b.out_text("collide_events").count("CollisionEvent") == 2

# ============================================================================== COVER
b.cover("The Driving Simulator",
        "Nathan's fourth week in the workshop: a simulator in the shed, cut-outs on the screen, bumpers that "
        "feel a touch, pedals, a pointer, a dashboard, a radio and an egg timer (Ultimate Rust 2: Intermediate "
        "Concepts, Module 3: the Rusty Engine tutorial, lessons 3.1 to 3.13, and the Module 3 review)",
        svg(700, 300,
            box(20, 20, 300, 200, [], r=6),
            text(170, 44, "the simulator screen", 13, italic=True),
            car(110, 100, 0.8, ""),
            box(350, 20, 160, 44, ["1 the shed", "set-up, start"], size=11, bold_first=True),
            box(520, 20, 160, 44, ["2 the logbook", "game state, frames"], size=11, bold_first=True),
            box(350, 74, 160, 44, ["3 cut-outs", "sprites"], size=11, bold_first=True),
            box(520, 74, 160, 44, ["4 the bumper", "colliders"], size=11, bold_first=True),
            box(350, 128, 160, 44, ["5 pedals, pointer", "keyboard, mouse"], size=11, bold_first=True),
            box(520, 128, 160, 44, ["6 dashboard, radio", "text, audio, timer"], size=11, bold_first=True),
            box(350, 182, 330, 38, ["7 the key and the window: engine + game"], size=11, bold_first=True),
            arrow(20, 250, 680, 250, "50 pictures a second, your logic runs before each one", ly=240),
            text(350, 290, "a game is a PLC scan you can watch", 13, italic=True)),
        "Black and white, for printing. Every box marked real run, and every screen picture, came from this PC.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The fourth of five books for Nathan Stocks' Ultimate Rust 2. This week there is no new "
      "Rust rule: Nathan hands Arun a driving simulator, his own small game engine called Rusty Engine, and every "
      "Rust tool from the last three books gets used on something you can see. The videos were made on Rusty "
      "Engine 5.0; this PC runs 7.0 on top of Bevy 0.18. Every program in this book was built and run here, and a "
      "small robot pressed the keys and clicked the mouse inside the game window to take the screen pictures. "
      "Where the video's code no longer builds, a 'Today's road' box shows the real refusal and the new "
      "spelling.</p></div>")
b.table(["In the story", "In Rust (Rusty Engine)", PLC], [
    ["the simulator in the shed", "the " + k("Game") + " and its window", "the HMI runtime"],
    ["the logbook kept between pictures", k("GameState") + " (" + k("#[derive(Resource)]") + ")",
     "retained variables in a global variable list"],
    ["one picture of the film", "a frame; your logic function runs once per frame", "one PLC scan"],
    ["a cardboard cut-out on the screen", "a sprite: label, picture, position, turn, size, layer",
     "a graphic object on an HMI screen"],
    ["the bumper outline", "a collider; " + k("collision = true"), "a proximity sensor's field"],
    ["the pedals' snapshot", k("engine.keyboard_state"), "the input image read at the start of the scan"],
    ["the dashboard display", "a text: " + k("engine.texts"), "a numeric display tag"],
    ["the egg timer", k("Timer") + ", ticked with " + k("engine.delta"), "a TON timer"],
])

# ============================================================================== CH 1  3.1-3.3
chap(1, "The simulator in the shed", "videos 5.3.1 Project Overview (1:55) · 5.3.2 Configuration (2:54) · "
     "5.3.3 Engine Initialization (1:04)",
     "Behind the workshop stood a shed with a driving simulator. 'I built this one myself,' said Nathan, 'on top of "
     "a real engine called Bevy. Bevy is a full racing car. Mine is the driving-school car: fewer levers, so you can "
     "think about your Rust and not about the machine.'")
b.raw(svg(700, 140,
          box(20, 30, 150, 60, ["Bevy", "the real engine"], size=12, bold_first=True),
          arrow(170, 60, 250, 60, "wrapped by"),
          box(250, 30, 170, 60, ["Rusty Engine", "simple levers"], size=12, bold_first=True),
          arrow(420, 60, 500, 60, "used by"),
          box(500, 30, 180, 60, ["your game", "main.rs"], size=12, bold_first=True),
          text(350, 125, "the written tutorial online is always newer than the videos", 12, italic=True)))
panel("Two parts this week and next",
      "Part one (this book) walks through every lever of the simulator, one lesson each. Part two (the next "
      "book) builds two whole games. Nathan's advice: try each game from its scenario page on your own first, then "
      "watch him do it. 'And if a video says something the simulator no longer does, trust the written tutorial, "
      "it is always up to date.' That advice matters here: his videos are two versions behind.")
panel("Setting up the shed",
      "A new project with " + k("cargo new tutorial") + ", the engine as a dependency, and always "
      + k("cargo run --release") + ": a game needs full speed. The tutorial has a trick: copy a "
      + k("[profile.dev]") + " section that makes the normal build as fast as the release build, and plain "
      + k("cargo run") + " is enough. The first build compiles everything; his laptop fans roared.",
      code('[dependencies]\nrusty_engine = "7.0.0"\n\n[profile.dev]\nopt-level = 3\ndebug = false\n'
           'debug-assertions = false\noverflow-checks = false\nincremental = false\ncodegen-units = 16',
           "Cargo.toml (the tutorial's version today)"),
      after="On this PC the first build compiled 328 crates in 6 minutes 11 seconds. This book's workshop used the "
            "smaller form " + k('[profile.dev.package."*"] opt-level = 3') + ": only the engine is built "
            "fast, your own code stays quick to rebuild.")
panel("The asset pack: the scenery box",
      "The engine needs its pictures and sounds, the asset pack, in a folder called " + k("assets") + " next to "
      "Cargo.toml. Three ways to get it: the one-line " + k("curl ... | tar") + " command from the tutorial (any "
      "Unix-like shell, also WSL), clone the engine's repository and copy the folder, or download the zip and drag "
      "the folder over. Inside: music (loops) and sound effects (play once), two fonts, and two sprite packs, racing "
      "and rolling ball. Your own pictures and sounds work too. Here it was 76 files, 6.5 MB, fetched with the "
      "same curl command from Git Bash.")
b.raw(outbox("corner_no_assets", "STARTED FROM THE WRONG FOLDER (real run)"))
b.p("The simulator looks for " + k("assets") + " in the folder you start it from. Start it anywhere else and it "
    "stops before the window opens. A second trap, found while taking this book's pictures: Bevy itself only finds "
    "the pictures when " + k("cargo run") + " tells it where the project is. An .exe started by hand showed an "
    "empty grey window until that was set.")
panel("Starting the engine",
      "Three lines. The prelude brings in everything (one of the few times a " + k("*") + " in a " + k("use")
      + " is good style). The game is " + k("mut") + " because it keeps state. Set-up goes between " + k("new")
      + " and " + k("run") + ". " + k("run") + " needs a game state; Nathan passed an empty tuple for now.",
      src(BIN + "t1_unit.rs", (2, 9), "WRITTEN (the video's main.rs)"))
b.raw(outbox("corner_unit", "TODAY'S ROAD: RUSTY ENGINE 7 SAYS (real run, first lines)", 2, 9))
today("Since Rusty Engine 6.0 the empty tuple is refused: the game state must be a struct marked "
      + k("#[derive(Resource)]") + ", even an empty one (" + k("struct GameState {}") + "). The compiler printed "
      "the same error three times and then listed every type in Bevy that is a Resource: "
      + str(b.out_text("corner_unit").count("\n")) + " lines in all. Once fixed, the window opens: grey, empty, "
      "1280 x 720, and Escape or the close button ends it.")
plc("The engine is the runtime and the asset pack is the HMI project's picture library. If you copy the HMI "
    "project but not its picture folder, the panel starts but shows nothing: the same grey window.")

# ============================================================================== CH 2  3.4-3.5
chap(2, "The logbook and the film", "videos 5.3.4 Game State (2:41) · 5.3.5 Game Logic Function (2:12)",
     "'The simulator forgets everything between pictures,' said Nathan. 'If you want to remember the score, the "
     "fuel, whose turn it is, you write it in your own logbook. There is only one logbook per game, so call it "
     "GameState.'")
b.raw(svg(700, 150,
          box(20, 20, 200, 110, ["GameState", "high_score", "current_score", "enemy_labels", "spawn_timer"],
              size=12, bold_first=True),
          arrow(220, 75, 300, 75, "&mut"),
          box(300, 40, 170, 70, ["game_logic", "once per frame"], size=12, bold_first=True),
          arrow(470, 75, 550, 75, "draws"),
          box(550, 40, 130, 70, ["frame", "one picture"], size=12, bold_first=True)))
panel("What goes in the logbook",
      "Anything the engine does not keep and you need for longer than one picture: player things (name, colour, "
      "health, energy, money, inventory), game things (score, who is winning, day or night, whose turn), timers for "
      "animation or spawning, lists of sprite labels (obstacles, enemies), lists of text labels.",
      src(BIN + "t2_state.rs", (4, 21)),
      after="Nathan implemented " + k("Default") + " to practise the course's skills, and wrote the zeros out on "
            "purpose. Only the timer needed a real value: one second, not zero.")
b.raw(outbox("corner_timer_bool", "TODAY'S ROAD: THE VIDEO'S TIMER LINE (real run)", 3, 11))
today("The video wrote " + k("Timer::from_seconds(1.0, false)") + ". Bevy's timer now takes a " + k("TimerMode")
      + ": " + k("TimerMode::Once") + " or " + k("TimerMode::Repeating") + ". And without the "
      + k("#[derive(Resource)]") + " line the compiler itself suggests it: "
      + k("consider annotating `GameState` with `#[derive(Resource)]`") + ".")
panel("The film: one picture at a time",
      "A game is a film. Each picture is a frame. Before each frame the engine calls your logic function with the "
      "engine and your logbook, both " + k("&mut") + ". Register it with " + k("game.add_logic") + "; several "
      "are allowed, they run in the order you added them and talk only through the logbook.",
      src(BIN + "t3_logic.rs", (23, 35)))
b.raw(outbox("logic_frames", "THE MACHINE SAYS (real run, window open 4.5 s)", 4))
b.p(f"Nathan said 'about 60 a second'. This PC counted exactly {FRAMES.split(',')[0]} in every whole second: "
    f"[{FRAMES}]. The screen here runs at {HZ} Hz, and the engine waits for each screen refresh before it draws the "
    "next picture: the count follows the screen, not the program. That is why movement is always "
    "multiplied by the frame's time (chapter 4), never by a fixed step.")
plc("The logic function is the PLC's cyclic task, and the frame rate is its scan time; the GameState is the retained "
    "data block. A PLC programmer already writes code that runs top to bottom, every cycle, and keeps its memory in "
    "variables outside the cycle.")

# ============================================================================== CH 3  3.6
chap(3, "Cut-outs on the screen", "video 5.3.6 Sprites (6:45)",
     "Arun looked at the screen. 'Everything on it is a cardboard cut-out,' said the Old Mechanic. 'Each has a name "
     "tag, a picture, a place, a turn, a size and a shelf it stands on. Move the tag, and the cut-out moves.'")
panel("Making a cut-out",
      "A sprite is a picture plus where it is (translation), which way it faces (rotation), how big it is (scale), "
      "its bumper outline (collider) and a few more fields. " + k("add_sprite") + " takes a unique label and a "
      "picture: a " + k("SpritePreset") + " from the asset pack, or a path to your own image. It hands back a "
      + k("&mut Sprite") + " to set the rest. The " + k("Game") + " passes every engine method through, so in "
      + k("main") + " you call it on " + k("game") + ", in the logic function on " + k("engine") + ".",
      src(BIN + "t4_sprite.rs", (12, 16)))
b.raw(svg(700, 190,
          box(200, 10, 300, 170, [], r=4),
          arrow(350, 95, 490, 95, "+x"), arrow(350, 95, 350, 20, "+y", lx=365, ly=30),
          text(350, 112, "(0, 0)", 12), text(560, 70, "1.0 = one logical pixel", 12, anchor="start"),
          text(560, 90, "window 1280 x 720", 12, anchor="start"),
          text(560, 110, "the sprite's centre is", 12, anchor="start"),
          text(560, 128, "its position", 12, anchor="start"),
          text(100, 70, "rotation 0 = facing right", 12), text(100, 90, "pi/2 = UP, pi = LEFT", 12),
          text(100, 110, "SOUTH_WEST = down-left", 12)))
b.raw(shots(("sprite_centre", "(0, 0): the middle of the window"),
            ("sprite_200_100", "(200, 100): right and up")))
b.raw(shots(("sprite_200_m300", "(200, -300): right and low"),
            ("sprite_pi_halves", "rotation = FRAC_PI_2: facing up")))
b.raw(shots(("sprite_south_west", "rotation = SOUTH_WEST"),
            ("sprite_scale_3", "scale = 3.0: you can see the pixels")))
b.p("Rotation is in radians and every picture starts facing right. Half a pi turns it up, a whole pi turns it "
    "left, two pi brings it back. The prelude has names for the directions: " + k("UP DOWN LEFT RIGHT") + ", the "
    "compass " + k("NORTH SOUTH EAST WEST") + " and the corners like " + k("SOUTH_WEST") + ". Scale 1.0 is the "
    "picture's own size; 0.1 makes it a speck.")
panel("Which cut-out stands in front: layers",
      "Every sprite stands on layer 0.0 unless told otherwise; the higher layer is drawn on top. Nathan put a red "
      "car 30 pixels to the right of the blue one to show it.",
      shots(("sprite_layers_00_00", "both on 0.0: blue happened to win"),
            ("sprite_layers_10_11", "blue 1.0, red 1.1: red on top, always")),
      after="On the same layer the order is not decided: it may change on the next run or on another computer. "
            "Blue won here and in the video, but that is luck. Blue 1.0 over red 0.0 is guaranteed (shot "
            "sprite_layers_10_00 in the code folder). The highest layer is about 999.")
your_road("A parking lot", [
    "Put four cars in the four corners of the window, each turned to face the middle.",
    "Use only the direction names from the prelude for the turns.",
    "Put a fifth car exactly on top of one of them and make sure it is always the one you see."])

# ============================================================================== CH 4  3.7
chap(4, "The bumper outline", "video 5.3.7 Colliders (10:04)",
     "'Cut-outs pass straight through each other,' said Nathan, 'unless both have a bumper. Give them bumpers, and "
     "the simulator tells you the moment they touch and the moment they part.'")
b.raw(svg(700, 140,
          car(40, 50, 0.8, "player"), arrow(150, 75, 360, 75, "100 px a second x delta"),
          car(380, 50, 0.8, "car1"),
          box(520, 20, 170, 46, ["Begin", "the bumpers touch"], size=12, bold_first=True),
          box(520, 76, 170, 46, ["End", "they part again"], size=12, bold_first=True)))
panel("Bumpers on, and drive",
      "Collision is off by default. It must be on for BOTH sprites. The player is fetched from the engine's "
      + k("sprites") + " HashMap by its label (an " + k("unwrap") + " is fine: we put it there) and moved "
      "right by a speed times " + k("engine.delta_f32") + ", the seconds since the last frame, so it moves the same "
      "on a 50 Hz and a 144 Hz screen.",
      src(BIN + "t5_events.rs", (24, 33)))
b.raw(shots(("collide_start", "the player at (0, 0), car1 at (300, 0)"),
            ("collide_after", "after the Begin: car1 removed, the player drives on")))
b.raw(outbox("collide_events", "THE MACHINE SAYS: EVERY EVENT PRINTED (real run, 5 s)", 2, 15))
b.p("Two events: the touch (" + k("Begin") + ") and the parting (" + k("End") + "). Each has a state and a pair, "
    "the two labels. The order inside the pair is not promised; here " + k('"player"') + " came first both times, "
    "as it did for Nathan.")
panel("Score a point and take the other one off the road",
      "Only Begin counts, and only when the player is one of the two. " + k('one_starts_with("player")')
      + " is true when exactly one label starts with that text. Since nobody knows which side of the pair the "
      "player is on, both labels go in an array and the one that is not the player is removed.",
      src(BIN + "t6_collide.rs", (27, 38)))
b.raw(outbox("collide_remove", "THE MACHINE SAYS (real run)", 2, 2))
panel("Seeing the bumpers",
      k("engine.show_colliders = true") + " draws every collider as a thin line (Nathan set it in the logic "
      "function, 'just being lazy'). A collider is a convex polygon kept in a file next to the picture, same name, "
      "ending " + k(".collider") + ". The engine loads it by itself. Every preset already has one.",
      shot("collide_show", "show_colliders = true: the bumper outlines drawn round both cars", "70%"))
b.raw(outbox("collider_file", "THE BLUE BARREL'S COLLIDER FILE (first lines)", 1, 8))
panel("Your own picture has no bumper",
      "Nathan dropped his own picture of Ferris the crab into the assets folder: it overlapped the car and nothing "
      "happened, no outline, no event. He made a collider with the engine's " + k("collider") + " example program: "
      "zoom with the number keys, click points clockwise, it must stay convex (a dent is refused), Delete starts "
      "again, Shift-click moves the last point, W writes the file. Here a copy of the blue barrel picture played "
      "his Ferris.",
      outbox("collide_own", "THE MACHINE SAYS (real run, before and after the file)"))
today("Rusty Engine now warns you by name when a picture has no collider file. The collider editor was not run "
      "here: it is a second full Bevy build and needs hand clicking. Copying the barrel's own collider next to the "
      "picture proved the rule instead: same program, and the point is scored. The editor now snaps to half "
      "pixels, which Nathan said he wished it did.")
plc("A collider is the sensing field of a proximity sensor, and the events are its rising and falling edges, R_TRIG "
    "and F_TRIG. A sensor with no field configured never switches, however close the part comes.")

# ============================================================================== CH 5  3.8-3.9
chap(5, "Pedals and a pointer", "videos 5.3.8 Keyboard Input (3:24) · 5.3.9 Mouse Input (2:51)",
     "'At the start of every picture the simulator writes down which pedals are pressed,' said Nathan. 'That "
     "snapshot is what you steer with. For typing a name you would want every keystroke, but for driving the "
     "snapshot is right.'")
panel("The snapshot of the keys",
      k("engine.keyboard_state") + " holds which keys are down at the start of the frame. " + k("pressed")
      + " asks about one key, " + k("pressed_any") + " about a list, so the arrows and W A S D both work. The "
      "magic number became a " + k("const") + ". (Keyboard events, every single keystroke, are in the written "
      "tutorial.)",
      src(BIN + "tutorial.rs", (84, 92), "WRITTEN (sim/src/bin/tutorial.rs: up; down, right, left the same)"))
b.raw(outbox("corner_old_keys", "TODAY'S ROAD: THE VIDEO'S KEY NAMES (real run)", 2, 5))
today(k("KeyCode") + " comes from Bevy, and Bevy renamed its keys: " + k("Up") + " is now " + k("ArrowUp")
      + ", " + k("W") + " is " + k("KeyW") + ", " + k("Key1") + " is " + k("Digit1") + " (Rusty Engine 7.0).")
panel("The pointer",
      "Mouse state works the same way. " + k("just_pressed(MouseButton::Left)") + " is true only in the frame of the "
      "click. Where the click was is an " + k("Option<Vec2>") + ": the pointer may be outside the window, and then "
      "there is no location. Each new sprite needs a unique label, so a number in the logbook, "
      + k("ferris_index") + ", goes into each label and counts up.",
      src(BIN + "tutorial.rs", (112, 121)))
b.raw(shots(("tut_start", "the start: car in the middle, both scores 0"),
            ("tut_clicked", "after four clicks on a row: four new sprites")))
b.p("The robot clicked at x = 120, 200, 280 and 360 and four balls appeared exactly there (Nathan's own Ferris "
    "picture is not in the asset pack, so the red ball plays Ferris). One more ball came from the egg timer of "
    "chapter 6. Then the robot held the right arrow for 4.2 seconds:")
b.raw(shot("tut_collected", "after driving right: Score 4, High Score 4, the four balls collected", "70%"))
plc("Keyboard state is the input image: the PLC copies all inputs at the start of the scan and the program reads that "
    "copy. " + k("just_pressed") + " is a rising-edge contact, and the Option is a sensor with a health bit: "
    "check that the value is valid before you use it.")

# ============================================================================== CH 6  3.10-3.12
chap(6, "The dashboard, the radio and the egg timer",
     "videos 5.3.10 Text (4:45) · 5.3.11 Audio (3:27) · 5.3.12 Timer (3:07)",
     "'A driver wants to see the score, hear the road and know when the next thing happens,' said Nathan. "
     "'Three small levers: text, sound and a timer.'")
panel("The dashboard: text",
      "Text is a cut-out made of letters: the same place, turn, size and layer, the same coordinates, but a string, "
      "a font and a font size instead of a picture and a collider. " + k("add_text") + " takes a unique label and "
      "the words. Nathan likes the labels named like the variables. To change it later, fetch it with "
      + k("engine.texts.get_mut") + " and set " + k(".value") + ", built with " + k("format!") + ".",
      src(BIN + "tutorial.rs", (63, 82)),
      after="The high score only changes when the score beats it. If this were code to keep, Nathan would make a "
            + k("Score") + " struct that holds the template and a method that writes it into a text, instead of "
            "repeating the template. R resets the score:")
b.raw(shot("tut_reset", "after R: Score 0, High Score stays 4", "70%"))
panel("The radio and the horn: audio",
      "One music track that loops, and many sound effects at once (at least a dozen, depending on the machine). "
      "Everything goes through " + k("audio_manager") + ". " + k("play_music") + " takes a preset or a file path "
      "and a volume from 0.0 to 1.0; the default is very loud, so Nathan went down to 0.2 and lower. "
      + k("stop_music") + " stops it, or play another. Sound effects are fire and forget: once started they cannot "
      "be stopped. Your own files may be OGG, MP3, FLAC or WAV.",
      code("game.audio_manager.play_music(MusicPreset::Classy8Bit, 0.1);       // in main\n"
           "engine.audio_manager.play_sfx(SfxPreset::Minimize1, 0.3);         // on every point",
           "WRITTEN (sim/src/bin/tutorial.rs, lines 32 and 80)"),
      after=f"Paper cannot play music, so the PC listened instead: its sound loopback recorded the first 6 seconds of "
            f"the run, average level (RMS) {RMS}, where 0 is silence. The radio works.")
panel("The egg timer",
      "Bevy's " + k("Timer") + ", cheap enough to make and throw away freely, lives in the logbook. It only counts "
      "when you tick it with the frame's time, " + k("engine.delta") + "; an unticked timer is paused. "
      + k("tick") + " hands the timer back, so " + k(".just_finished()") + " (finished in this frame) or "
      + k(".finished()") + " (ever) can follow. A repeating two-second timer drops a new ball at a random place: "
      "x from -550 to 550, y from -325 to 325, because the window is wider than tall.",
      src(BIN + "tutorial.rs", (123, 131)))
b.raw(outbox("corner_old_rand", "TODAY'S ROAD: THE VIDEO'S RANDOM NUMBERS (real run)", 2, 5))
today("The video's " + k("Timer::from_seconds(2.0, true)") + " is " + k("TimerMode::Repeating") + " now. rand "
      "0.9 took " + k("thread_rng") + " out of its prelude and renamed " + k("gen_range") + ": today it is "
      + k("rand::rng().random_range(-550.0..550.0)") + ".")
your_road("The car faces where it drives", [
    "Nathan's own idea at the end of 3.12: turn the car to face the way it moves.",
    "Set the rotation inside each of the four key blocks, with the prelude's direction names.",
    "Then try two keys at once (up and right): which name fits?"])
plc("Text is a display tag with a format string; the egg timer is a TON whose IN is always true and whose ET only "
    "advances when the task runs it, exactly like an unticked timer standing still.")

# ============================================================================== CH 7  3.13
chap(7, "The key and the window", "video 5.3.13 Engine & Game Structs (6:36)",
     "'Three more things on the engine,' said Nathan, 'and one on the game. The ignition key, the size of the "
     "window, and the clock since you started. And on the game, the window's own name plate.'")
panel("The ignition key: should_exit",
      "Escape and the close button already end the game. " + k("engine.should_exit = true") + " ends it cleanly "
      "at the end of the frame, from your own code: Nathan put it on Q.",
      src(BIN + "tutorial.rs", (49, 52)))
panel("Text that sticks to the edges: window_dimensions",
      k("engine.window_dimensions") + " is the window's width and height in logical pixels, so the edges are at "
      "plus and minus half of them. Set every frame (moving text is cheap), the score keeps its corner however the "
      "window is resized. The high score is the same with x turned negative.",
      src(BIN + "tutorial.rs", (54, 61)))
panel("A gentle wobble: time_since_startup_f64",
      "The seconds since start, as an " + k("f64") + ". Through a cosine it swings between -1 and 1; times 5 makes it "
      "5 pixels each way; time times 3 makes it swing faster. Nathan tried 10 and 2 first and tuned by eye. Turned "
      "into an " + k("f32") + " and added to the score's height, the score floats up and down.")
panel("The window's name plate: window_settings",
      "Only the " + k("Game") + " has this one: set once in " + k("main") + ", with struct update syntax "
      + k("..Default::default()") + " for every field you leave alone. The title must be a " + k("String") + ".",
      src(BIN + "tutorial.rs", (27, 30)))
b.raw(outbox("corner_window_descriptor", "TODAY'S ROAD: THE VIDEO'S WINDOW SETTINGS (real run)", 2, 5))
today(k("WindowDescriptor") + " is Bevy's " + k("Window") + " today (Rusty Engine 6.0), and the size is "
      + k("resolution: WindowResolution::new(800, 200)") + " with whole numbers (7.0).")
b.raw(shot("tut_moved", "the last picture before Q: up 1.5 s, left 1 s; another ball from the timer", "70%"))
b.raw(outbox("tutorial_run", "THE WHOLE TUTORIAL GAME, DRIVEN BY THE ROBOT (real run)"))
b.p(f"The window was called '{TUT.group(1)}', {TUT.group(2)} x {TUT.group(3)} pixels. When the robot pressed Q the "
    f"game closed by itself with exit code {TUT.group(4)} after {TUT.group(5)} seconds. The earlier test programs "
    "show exit code 1 only because the robot pulled their plug.")
plc("should_exit is a controlled stop: finish the cycle, then halt, instead of cutting the power. The window "
    "dimensions are the HMI's screen resolution: a good screen places its tags relative to the edges.")

# ============================================================================== REVIEW SIDE PAGE
b.raw('<div class="chap"><div class="num">Side page</div><h1>The Module 3 review, read for you</h1>'
      "<p class=\"story\">Thirteen pages of the course's study guide, one per lesson: a summary, the key take-aways "
      "and the key words. Everything on them is in the chapters above. Five slips, checked against this PC:</p></div>")
b.table(["The review says", "This PC says", "Ch"], [
    ["RustyEngine::prelude::*", k("rusty_engine::prelude::*") + " (the crate's real name)", "1"],
    ["game.run(game_state) ... even an empty tuple", "E0277: () is not a Resource (since 6.0)", "1"],
    ["the audio manager is accessed via the Game struct", "it lives in the engine; the game only passes it through",
     "6"],
    ["rand::thread_rng().gen_range()", "rand 0.9: " + k("rand::rng().random_range()"), "6"],
    ["Window Descriptor", k("Window") + " (since 6.0)", "7"],
])
b.p("The Module 3 quiz was not opened: it is yours.")

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the fourth week</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">Arun drove the simulator until the balls ran out. 'That was every lever,' said Nathan. "
      "'Next week we build two real games with them: a road race and a shooting gallery. Try them on your own "
      "first.'</p></div>")
b.table(["rcnc, stage S4: the digital twin", "From today"], [
    ["the twin window: " + k("Game::new") + ", a " + k("TwinState") + " logbook, one logic function per frame", "1, 2"],
    ["the build plate, the recoater and the laser spot as sprites; the plate drops 0.04 mm a layer", "3"],
    ["the recoater blade's collider: a Begin with the powder edge is the sweep's end", "4"],
    ["jog keys with " + k("pressed_any") + " (arrows and W A S D), always times " + k("delta_f32"), "5"],
    ["the position readout, the layer counter and the O₂ figure as texts at the window's edges", "6, 7"],
    ["the alarm beep as a sound effect; the layer timer as a " + k("Timer"), "6"],
])
b.wisdom("Keep your memory in the logbook, move by the frame's time, give both cars a bumper, and trust the "
         "written tutorial over an old video.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the week</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["game engine", "a library that opens a window, draws pictures and reads input for a game", "1"],
    ["Bevy", "the real Rust game engine under Rusty Engine", "1"],
    ["Rusty Engine", "Nathan's simple engine for learning Rust", "1"],
    ["asset pack", "the pictures, sounds and fonts the engine expects in " + k("assets/"), "1"],
    [k("--release") + ", profile", "the fast build / the settings of a kind of build", "1"],
    ["prelude", "one " + k("use ...::prelude::*") + " that brings in the usual names", "1"],
    ["game state", "your own struct that lives across frames", "2"],
    [k("Resource") + ", " + k("#[derive(Resource)]"), "Bevy's mark for a value kept for the whole game", "2"],
    ["frame", "one picture; your logic runs once before each", "2"],
    ["frame rate, Hz", "pictures per second / the screen's refreshes per second", "2"],
    ["game logic function", k("fn(&mut Engine, &mut GameState)") + ", registered with " + k("add_logic"), "2"],
    ["sprite", "a picture with a place, a turn, a size, a layer and a collider", "3"],
    ["label", "the unique name you find a sprite or text by", "3"],
    ["translation, " + k("Vec2"), "the position: x and y in logical pixels", "3"],
    ["logical pixel", "a screen point; a high-DPI screen has several real pixels per one", "3"],
    ["radian", "the unit of turning: pi is half a turn", "3"],
    ["scale", "the size factor, 1.0 = the picture's own size", "3"],
    ["layer", "the drawing order; higher is on top", "3"],
    ["non-deterministic", "not decided: may differ from run to run", "3"],
    ["collider", "a sprite's invisible convex outline for touching", "4"],
    ["convex", "with no dents: every straight line between two inside points stays inside", "4"],
    ["collision event", "Begin or End, and the pair of labels", "4"],
    [k("delta") + ", " + k("delta_f32"), "the time since the last frame", "4"],
    ["keyboard state", "the snapshot of pressed keys at the start of a frame", "5"],
    [k("KeyCode") + ", " + k("MouseButton"), "the names of the keys and the buttons", "5"],
    [k("just_pressed"), "pressed in this very frame (a rising edge)", "5"],
    ["text", "a string drawn like a sprite", "6"],
    ["music, sound effect", "one looping track / short sounds, fire and forget", "6"],
    [k("Timer") + ", " + k("TimerMode"), "Bevy's countdown / Once or Repeating", "6"],
    [k("tick") + ", " + k("just_finished"), "advance the timer / it ran out in this frame", "6"],
    [k("should_exit"), "end the game cleanly at the end of the frame", "7"],
    [k("window_dimensions"), "the window's width and height", "7"],
    [k("time_since_startup_f64"), "seconds since the game started", "7"],
    ["struct update syntax", k("..Default::default()") + ": every other field from the default", "7"],
])

b.render(HERE / "driving_simulator_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
