"""The Test Track and the Fairground: Book 22. Ultimate Rust 2: Intermediate Concepts (Part 5), Module 4 (Road Race,
lessons 4.1-4.2), Module 5 (Car Shoot, lessons 5.1-5.4), both module reviews and the Full Final Review.

Source: the captured videos 5.4.1, 5.4.2, 5.5.1-5.5.4 and the review PDFs 5.4.3, 5.5.5, 5.6.1 (every detail in
notes.md). Every output box and every screen picture is a real run on this PC: python notes/book/u2e/code/ws_run.py
(rusty_engine 7.0.0, bevy 0.18.1, rand 0.9; the games live in Book 21's workspace).
Build: python notes/book/u2e/book.py
"""
import html
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from bookkit import Book, arrow, box, car, svg, text  # noqa: E402

b = Book("The Test Track and the Fairground - Ultimate Rust 2, Modules 4-5", HERE / "code")
E = html.escape
PLC = "On the PLC panel"
OUT = HERE.parents[2] / "books" / "22_ultimate_rust_2_test_track_fairground.pdf"
WS = HERE.parent / "u2d" / "code" / "ws"
RR = "sim/src/bin/road_race.rs"
CS = "sim/src/bin/car_shoot.rs"


def k(s):
    return f"<code>{E(s)}</code>"


def src(rel, keep=None, label=None):
    rows = (WS / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()
    first = 1
    if keep:
        first = keep[0]
        rows = rows[keep[0] - 1:keep[1]]
    lbl = label or f"WRITTEN ({rel.split('/')[-1]}, lines {first}-{first + len(rows) - 1})"
    return f'<div class="lbl">{E(lbl)}</div><div class="code">{E(chr(10).join(rows))}</div>'


def rows_of(name, first=None, last=None, tight=True):
    rows = b.out_text(name).splitlines()
    if first or last:
        rows = rows[(first or 1) - 1:last]
    if tight:
        rows = [r for r in rows if not re.fullmatch(r"\s*\|?\s*", r)]
    return rows


def outbox(name, label="THE MACHINE SAYS (real run)", first=None, last=None, tight=True):
    rows = rows_of(name, first, last, tight)
    return f'<div class="lbl">{E(label)}</div><div class="out">{E(chr(10).join(rows))}</div>'


def shot(name, caption, width="100%"):
    return (f'<figure style="margin:1.5mm 0; text-align:center;"><img src="code/shots/{name}.png" '
            f'style="width:{width}; filter:grayscale(1); border:1px solid #000;">'
            f'<figcaption class="small" style="margin-top:0.6mm;">{caption}</figcaption></figure>')


def shots(*pairs):
    cells = "".join(f'<td style="width:50%; vertical-align:top; padding:0 1mm;">{shot(n, c)}</td>' for n, c in pairs)
    return (f'<table style="width:100%; border-collapse:collapse; break-inside:avoid; page-break-inside:avoid;">'
            f'<tr>{cells}</tr></table>')


def panel(title, txt="", *blocks, after=""):
    s = '<div class="scene">' + (f"<h3>{E(title)}</h3>" if title else "")
    if txt:
        s += f"<p>{txt}</p>"
    s += "".join(blocks)
    if after:
        s += f"<p>{after}</p>"
    b.raw(s + "</div>")


def chap(n, title, video, story):
    b.chapter(f"The Test Track and the Fairground · Chapter {n}", title, video, story)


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
ROAD_PIX = find("road_run", r"road running\): (\d+)").group(1)
OVER_PIX = find("road_run", r"after Game Over\): (\d+)").group(1)
RMS = find("road_run", r"RMS per second from the start \(0 = silence\): ([\d ]+)").group(1).split()
RR_WIN = find("road_run", r"window '([^']+)', (\d+) x (\d+)")
CS_WIN = find("shoot_run", r"window '([^']+)', (\d+) x (\d+)")
HITS = re.findall(r"^hit (\S+) \+ (\S+)$", b.out_text("shoot_inspect"), re.M)
assert OVER_PIX == "0" and int(ROAD_PIX) > 1000 and RMS[-1] == "0"
assert "E0499" in b.out_text("corner_borrow") and "E0277" in b.out_text("corner_iter")
assert "marble labels now" not in b.out_text("shoot_inspect")
FIRST_CAR = [f"{x} + {y}" for x, y in HITS if x.startswith("car")][0]
FIRST_MARBLE = [f"{x} + {y}" for x, y in HITS if x.startswith("marble")][0]

# ============================================================================== COVER
b.cover("The Test Track and the Fairground",
        "Nathan's last week in the workshop: a test lap with barrels on the track, then a marble stall at the "
        "fair where cars roll past (Ultimate Rust 2: Intermediate Concepts, Module 4: Road Race, Module 5: Car "
        "Shoot, both reviews and the Full Final Review)",
        svg(700, 300,
            box(20, 20, 320, 190, [], r=6),
            text(180, 44, "the test track", 13, italic=True),
            car(60, 100, 0.7, ""),
            *[box(150 + 40 * i, 120, 18, 5, [], r=1) for i in range(5)],
            text(300, 175, "Health: 3", 12, mono=True),
            box(360, 20, 320, 190, [], r=6),
            text(520, 44, "the fairground stall", 13, italic=True),
            car(390, 70, 0.6, ""),
            car(540, 110, 0.6, ""),
            box(515, 175, 10, 30, [], r=1),
            *[f'<circle cx="520" cy="{y}" r="6" fill="#fff" stroke="#000" stroke-width="2"/>' for y in (155, 135)],
            arrow(20, 245, 680, 245, "the same scan, two machines", ly=236),
            text(350, 285, "every Rust tool of the course, on something you can watch", 13, italic=True)),
        "Black and white, for printing. Every box marked real run, and every screen picture, came from this PC.")

b.raw('<div class="chap"><div class="num">Before the first lesson</div><h1>How to read this story</h1>'
      "<p class=\"story\">The last of five books for Nathan Stocks' Ultimate Rust 2. Last week Arun learned every "
      "lever of the driving simulator. This week Nathan builds two whole games with them, one step of the written "
      "scenario at a time: Road Race (one video) and Car Shoot (four videos). His advice is the same both times: try "
      "the scenario page on your own first, then watch. So each game starts with a 'Your road' box: the scenario's "
      "steps, for you to try. The finished programs, as built and run on this PC, are at the back of the book. The "
      "videos used Rusty Engine 5.0 and rand 0.8; this PC runs 7.0 and rand 0.9, and every 'Today's road' box is a "
      "real difference seen here. A small robot pressed the keys and clicked the mouse inside the game window to "
      "take the pictures. It never aims.</p></div>")
b.table(["In the story", "In Rust (Rusty Engine)", PLC], [
    ["the test car's health card", k("health_amount: u8") + " in the game state", "a fault counter"],
    ["the red flag: the run is over", k("lost: bool") + " and an early " + k("return"), "a latched fault"],
    ["the painted lines rolled back to the start", "road line sprites moved left, reset to the right",
     "an indexing conveyor"],
    ["three tokens for the marble gun", k("marble_labels: Vec<String>") + ", " + k("pop") + " and " + k("push"),
     "three pallets on a loop: no pallet, no load"],
    ["sweeping up after the frame", "collect labels, remove them after the loop", "mark, then sweep"],
    ["the stall's random clock", "a one-shot " + k("Timer") + " replaced with a random one", "a TP with a random PT"],
])

# ============================================================================== CH 1  4.1 + 4.2 first half
chap(1, "The test track", "videos 5.4.1 Common Setup (1:54) · 5.4.2 Road Race (14:32), first half",
     "'Two games this week,' said Nathan. 'The first is a test lap. Your car stays on the left, the track rolls "
     "past, and you steer up and down around barrels. Five knocks and the run is over. Off the edge of the track and "
     "it is over at once.'")
your_road("Road Race, before you watch", [
    "Common setup: a new project, " + k("rusty_engine") + " in Cargo.toml, the asset pack, the skeleton, one "
    + k("cargo run --release") + " until the grey window opens.",
    "A game state with " + k("health_amount: u8") + " and " + k("lost: bool") + "; start at 5 and false.",
    "The car " + k("player1") + ": RacingCarBlue, x -500, layer 10, collision on. Music: WhimsicalPopsicle at 0.2.",
    "Up and Down move it at 250 pixels a second and tilt it by 0.15 times the direction; past y 360 or -360 the "
    "health is 0.",
    "Ten road lines (RacingBarrierWhite, scale 0.1, 150 apart from -600) running left at 400; past -675 add 1500.",
    "Chapter 2 has the rest: barrels, health text, the lose condition. The finished program is at the back."])
panel("The same start for every game (4.1)",
      "Every scenario on the Rusty Engine repository begins with the same common setup, so it has its own short "
      "video: the dependency (\"the current version is 5.0, use a newer one if there is\"), the asset pack by the "
      "curl command, the skeleton logic pasted into main.rs, a wait for rust-analyzer, and one " + k("cargo run "
      "--release") + " so every dependency is compiled once. Skip a step and it fails now, not halfway through the "
      "game. The blank grey window means: ready.")
today("Rusty Engine 7.0.0 today, and the skeleton's state needs " + k("#[derive(Resource)]") + " (Book 21, "
      "chapters 1 and 2). This book's two games share Book 21's workshop, so the six-minute first build was not "
      "repeated.")
panel("The card and the car",
      "The health is a " + k("u8") + ": five knocks, never negative. " + k("lost") + " says the run is over. The car "
      "goes in 'game setup goes here': " + k("add_sprite") + " hands back a mutable reference, so the fields are set "
      "straight away. Layer 10 keeps it above everything else, which goes on lower layers.",
      src(RR, (8, 24)))
panel("The pedals: a direction, then a move",
      "Every frame starts from " + k("direction = 0.0") + ": Up adds one, Down takes one away, both together cancel. "
      "The compiler sees later that it meets " + k("f32") + " values and makes it an " + k("f32") + ". The move is "
      "direction times speed times the frame's time, so it is smooth at any frame rate. The tilt is a small angle "
      "times the direction. And the edge of the track is a limit: past 360 either way, the health goes to 0.",
      src(RR, (64, 79)))
b.raw(shots(("rr_start", "the start: the car on the left at x -500, road lines across the middle"),
            ("rr_tilt", "Up held: the car leans by 0.15 radians while it climbs")))
panel("An endless road from ten lines",
      "Ten small white barriers, 150 pixels apart, are the painted lines. Every frame, " + k("values_mut()") + " walks "
      "the sprites (\"in some random order\") and moves each line left at 400 pixels a second. Alone they would drift "
      "off for ever; so a line that passes -675 jumps 1500 to the right, off screen, and comes round again.",
      src(RR, (26, 31)), src(RR, (81, 88)),
      after=f"Two pictures taken 0.2 seconds apart while the road ran: {ROAD_PIX} pixels had changed.")
plc("The logic function is the scan; " + k("direction") + " is the jog command built from two buttons; the edge "
    "check is a software limit switch that trips a fault. The road lines are an indexing conveyor: a carrier that "
    "leaves the end is put back at the start.")

# ============================================================================== CH 2  4.2 second half
chap(2, "Barrels on the track", "video 5.4.2 Road Race (14:32), second half · Module 4 review (5.4.3)",
     "'A road with nothing on it is a screensaver,' said Nathan. 'Now the barrels. They come at random heights, "
     "they knock the health down, and when it reaches zero the music stops.'")
panel("Random numbers and three obstacles",
      "The " + k("rand") + " crate makes the barrels land in different places each time; its prelude is another fair "
      "use of the star. The three presets sit in a vector so the placement code is written once; add more (even "
      "the same one twice) by adding to the vector. Each one starts somewhere between 800 and 1600, far off the "
      "right side, at a height between -300 and 300.",
      src(RR, (33, 45)),
      after="In the same loop as the road lines they move left at the road's speed, and only past -800 do they jump "
            "back to a new random place (\"it could be a really large sprite\"). Nathan copy-pasted the random "
            "lines: \"I really should put this in a function, but this is quick and dirty.\"")
b.raw(outbox("corner_iter", "TODAY'S ROAD: THE LOOP AS THE VIDEO DESCRIBES IT, iter() (real run)", 2, 16))
today("Nathan describes \"an iterator over immutable references\": " + k(".iter().enumerate()") + ". On 7.0 "
      + k("add_sprite") + " will not take a " + k("&SpritePreset") + " and the compiler offers the fix itself: "
      + k("*preset") + ". The scenario's code today says " + k(".into_iter()") + ", which hands out the presets "
      "themselves. And rand 0.9 spells the call " + k("rand::rng().random_range(800.0..1600.0)") + ".")
panel("The health card",
      "A text in the top right corner, " + k("Health: 5") + ". Collisions are handled at the bottom of the logic: "
      "get the text, then " + k("drain") + " the events (\"easier if we own them\"). A barrel touching a barrel, or "
      "any End event, is skipped with " + k("continue") + ". What is left is a knock on the car: if there is health "
      "left, take one, rewrite the text, play Impact3.",
      src(RR, (98, 110)))
panel("The red flag",
      "At zero the next knock does nothing (only above zero counts), so the end of the run is its own rule. At the "
      "very top of the logic: if the run is lost, return at once. At the very bottom: if the health is 0, set "
      + k("lost") + ", put up a 128-point Game Over, stop the music (\"no more music for you\") and play the sad "
      "Jingle3. Nathan tested all three ways to lose: five knocks, off the top, off the bottom.",
      src(RR, (58, 62)), src(RR, (112, 118)))
b.raw(shots(("rr_long_09", "hands off, 9 s: Health 2; an obstacle coming"),
            ("rr_long_24", "hands off, 24 s: Health 0, Game Over, the barrel still touching")))
b.raw(shot("_health_strip", "the health card cut from a picture every 3 seconds, nobody touching the keys: "
                            "4, 4, 2, 1, 1 / 1, 1, 0, 0, 0 / 0, 0, 0, 0, 0", "80%"))
b.p("A car that never moves still loses: it sits at y 0 and the barrels arrive at random heights. On this PC it "
    "lasted between 21 and 24 seconds.")
b.raw(shots(("rr_over", "Up held 2.5 s: off the top, Game Over; the card still says Health: 5"),
            ("rr_over_later", "the same screen 1.5 s later")))
b.raw(outbox("road_run", "THE ROBOT'S SECOND RUN: DRIVE OFF THE TOP (real run)"))
b.p(f"Three things the pictures and the speaker showed. The window is called '{RR_WIN.group(1)}': this game sets "
    f"no title. After Game Over {OVER_PIX} pixels changed in 1.5 seconds: the early {k('return')} freezes the "
    "whole picture, barrels and road lines included. The PC's own speaker output, second by second: "
    f"{' '.join(RMS)}: the music, a jump where the Jingle plays, then silence. And the card says "
    f"{k('Health: 5')} under the Game Over: driving off the edge sets the number to 0, but only a knock rewrites "
    "the text. A small bug, left in by the video; the fix is one line in the edge check.")
your_road("Nathan's challenges", [
    "Make the card say 0 when the car leaves the track.",
    "A second player on W and S (\"all of its own trickiness\").",
    "Power-ups or hazards: more presets in the vector, and a new kind of event."])
panel("The Module 4 review, read for you",
      "Two pages of the study guide: the common setup (the skeleton and the release pre-build) and the Road Race "
      "(a u8 health, a bool lost, road lines with format! labels, endless scrolling by resetting, random obstacles, "
      "filtered collisions, the early return). Nothing beyond the video. The Module 4 quiz was not opened: it is "
      "yours.")
plc("The health is a down-counter of faults and " + k("lost") + " is the latched fault bit. The early return is "
    "the sequence step that does nothing while the fault is set, so every output holds its last value: the frozen "
    "screen. Stopping the music on the fault is stopping the drives. The card that still says 5 is an HMI tag "
    "written only in one branch: write it where the value changes, in every branch.")

# ============================================================================== CH 3  5.1-5.2
chap(3, "The fairground stall", "videos 5.5.1 Car Shoot pt. 1 (9:49) · 5.5.2 Car Shoot pt. 2 (11:14)",
     "The second game was a stall at the fair. 'A marble gun at the bottom,' said Nathan, 'and cars rolling across "
     "the top. You aim with the mouse and click. But only three marbles in the air at once: no spraying.'")
your_road("Car Shoot, before you watch", [
    "Common setup, plus " + k("rand") + " for random numbers.",
    "A game state: " + k("marble_labels: Vec<String>") + " (marble1, marble2, marble3), " + k("cars_left: i32")
    + " = 25, " + k("spawn_timer: Timer") + " = 0 seconds, once.",
    "Window title Car Shoot; music Classy8Bit at 0.1.",
    "The gun " + k("player") + ": RacingBarrierRed, turned UP, scale 0.5, y -325, layer 10. A text "
    + k("Cars left: 25") + " at (540, -320).",
    "The gun follows the mouse on x. A left click takes a label (if any) and fires a RollingBallBlue from the gun's "
    "x at y -275, layer 5, collision on, sound Impact2 at 0.4.",
    "Chapters 4 and 5 have the rest. The finished program is at the back."])
panel("The skeleton and the logbook",
      "A new project, rusty_engine 5 and rand 0.8 in the video, the asset pack, both preludes. Then the logbook: "
      "the marble labels, the cars still to come, and the spawn timer. The labels must be " + k("String") + "s, "
      "not slices: " + k(".to_string()") + " works, " + k(".into()") + " is shorter because the type is known. "
      "Every label starts with " + k("marble") + " on purpose: " + k("starts_with") + " will tell what kind of "
      "thing a sprite is. The timer is not repeating: each time it runs out it is replaced by a new one with a "
      "random time.",
      src(CS, (5, 20)))
b.p("\"In more recent versions of Rust you can " + k("cargo run -r") + "\": the short form of " + k("--release")
    + ". It works on this PC's cargo.")
panel("The name plate, the radio and the gun",
      "How do you know what " + k("window_settings") + " wants? The IDE's pop-up, or the API docs: the Game struct, "
      "the method, its signature. The IDE filled in every field; Nathan kept the title and let "
      + k("..Default::default()") + " do the rest. The music is at 0.1 \"because the music is loud\". The gun is a "
      "barrier picture (\"really more orange, we'll call it red\"), turned UP with the prelude's direction "
      "constant, half size, pushed a little off the bottom, on top of the marbles.",
      src(CS, (22, 40)))
today("The video's " + k("WindowDescriptor { title: ... }") + " is " + k("Window { title: ... }") + " today "
      "(E0422 in Book 21), and the timer is " + k("Timer::from_seconds(0.0, TimerMode::Once)") + ". The window "
      f"opened as '{CS_WIN.group(1)}', {CS_WIN.group(2)} x {CS_WIN.group(3)}.")
panel("The gun follows the mouse",
      k("location()") + " is an " + k("Option") + ": " + k("None") + " when the pointer is outside the window. "
      + k("if let Some(location)") + " \"feels a little backwards, but the pattern always goes on the left\". "
      "Then one line copies the gun's x out: an " + k("f32") + " is " + k("Copy") + ", \"so when we start getting "
      "references to something else we'll still have this clear\".",
      src(CS, (46, 52)),
      after="Outside the window the gun stops; back inside, it follows. The text sits on a very high layer by "
            "itself (a text's layer can be set by hand).")
panel("Three tokens for three marbles",
      k("pop()") + " takes the last label off the vector and hands back an " + k("Option") + ": " + k("None") + " when "
      "the vector is empty. That is the whole limit: as many marbles on screen as labels in the vector; when a marble "
      "is gone, its label goes back. And why can " + k("marble.translation.x") + " be changed when " + k("marble")
      + " is not " + k("mut") + "? Because it is a mutable reference: the name cannot point elsewhere, the fields "
      "can be changed through it.",
      src(CS, (54, 64)))
b.raw(shots(("cs_start", "the stall at 1.5 s: two cars on their way, the gun in the middle"),
            ("cs_four_clicks", "four quick clicks: three marbles in the air, the fourth click found no label")))
panel("Why the gun's x was copied first",
      "\"While we're borrowing mutably through the engine's sprites, we can't borrow a second time.\" Without the "
      "copy, the marble line reads the gun straight through " + k("player") + ", which still borrows the engine "
      "while " + k("engine.add_sprite") + " wants it too:",
      outbox("corner_borrow", "THE MARBLE READS player.translation.x (real run)", 2, 12))
b.p("Nathan calls it one of the drawbacks of the project's design: every so often you save out a value first. "
    "Here it was one " + k("f32") + ".")
plc("The three labels are three pallets on a closed loop: a station may only load when a pallet is waiting, and the "
    "pallet comes back when the part leaves. The copied x is the PLC habit of copying a tag into a local at the "
    "start of the network, so the rest of the network does not hold the shared one.")

# ============================================================================== CH 4  5.3
chap(4, "Sweeping up", "video 5.5.3 Car Shoot pt. 3 (10:27)",
     "Arun fired three marbles and they flew off the top and kept going for ever. The gun stayed empty. 'Nobody "
     "swept up,' said the Old Mechanic.")
panel("The marbles fly",
      "Constants always need a type: " + k("MARBLE_SPEED: f32 = 600.0") + ", logical pixels a second. "
      + k("iter_mut()") + " on the sprites gives the label as a shared reference (you cannot change the key: "
      "\"exactly what we want\") and the sprite as a mutable one. The cars' line was added in chapter 5.",
      src(CS, (66, 76)))
panel("Mark first, sweep after",
      "A hash map cannot be changed while you are looping through it. So: walk it once with " + k("values()")
      + " (only looking), write down the labels of every sprite past the top (y 400) or the right side (x 750), "
      "then remove them in a second loop. \"Fun fact: the sprite itself has a copy of the label inside\", so the "
      "values are enough; but the label must stay in the sprite, so it is cloned. The second loop consumes the "
      "list (never needed again); " + k("remove") + " only borrows the label, so a marble's label can still go back "
      "on the vector.",
      src(CS, (78, 90)),
      after="Now three marbles fly, leave the top, and the gun fires again. It cannot leave the sides: outside the "
            "window the mouse has no position. \"A natural bound. I like it.\"")
b.raw(shot("cs_back", "1.5 s after the four clicks: the marbles are gone, their labels back in the vector; "
                      "Cars left: 19", "70%"))
panel("The stall's random clock",
      k("tick(engine.delta)") + " hands back the timer itself, so " + k("just_finished()") + " chains on. When it "
      "runs out, first a new one-shot timer with a random time from 0.1 to 1.5 seconds; then, if cars are left, "
      "count one down, rewrite the text, and build a unique label from the count.",
      src(CS, (92, 100)))
today("rand 0.8's " + k("thread_rng().gen_range(0.1..1.5)") + " is " + k("rand::rng().random_range(0.1..1.5)")
      + " in rand 0.9, and the timer's " + k("false") + " is " + k("TimerMode::Once") + ".")
plc("Mark, then sweep: never delete rows from a table while a FOR loop runs over it; flag them, then delete them in "
    "a second pass. The random clock is a pulse timer whose preset is rewritten each time it fires.")

# ============================================================================== CH 5  5.4
chap(5, "Cars across the stall", "video 5.5.4 Car Shoot pt. 4 (9:40) · Module 5 review (5.5.5)",
     "'Five colours of car,' said Nathan, 'picked at random, at random heights. And when a marble meets a car, both "
     "go.'")
panel("A random car",
      "Five presets in a vector, with " + k("use SpritePreset::*;") + " inside this " + k("if") + " only: \"one of the "
      "three times it is idiomatic to use a star\". " + k("choose") + " comes from the rand prelude through a trait "
      "and needs a mutable reference to a random generator; it gives an " + k("Option") + " (None only for an empty "
      "vector), so " + k("unwrap") + "; and " + k("clone") + ", because the sprite needs its own preset. The car "
      "starts at x -740, off the left, somewhere in the top two thirds.",
      src(CS, (101, 113)))
today("rand 0.8's " + k("choose(&mut thread_rng())") + " is " + k("choose(&mut rand::rng())") + " in 0.9.")
panel("The blooper",
      "The car line was copied from the marble line, with " + k("CAR_SPEED") + " 250 (slower than marbles) and the "
      "prefix " + k("car") + " (\"this is why I use prefixes even though labels must be unique\"). The counter went "
      "down and not one car appeared. \"Oh, we're moving them upwards instead of to the right.\"",
      shot("cs_blooper", "the blooper on this PC: 5 seconds in, Cars left: 17, an empty stall", "70%"),
      after="Cars spawned at x -740 climbing at 250 pixels a second never enter the window (its left edge is "
            "x -640) and leave by the top, where the sweep removes them. With " + k("x") + " instead of " + k("y")
            + ": random cars, random heights, random gaps, some overlapping (\"that's OK\").")
panel("Marble meets car",
      "Only Begin events count, and only when exactly one label starts with " + k("marble") + ": marble with "
      "marble, or car with car, is skipped. Nothing else has collision on (not even the gun), so the other one is a "
      "car. The pair is a tuple struct and cannot be looped over, so its two strings go into a small array; both "
      "sprites are removed, and a marble's label goes back on the vector. Then a low-ish Confirmation1.",
      src(CS, (117, 132)))
b.raw(shots(("cs_run1", "the robot firing blind: Cars left 12"), ("cs_run2", "Cars left 3")))
b.raw(shots(("cs_run3", "Cars left 0: the last car leaving"), ("cs_end", "and then: an empty stall, for ever")))
b.raw(outbox("shoot_inspect", "AN INSPECTOR'S COPY: THE SAME GAME + 2 println! LINES, THE SAME ROBOT (real run)"))
b.p(f"The robot never aims, and still hit {len(HITS)} of 25 cars. The pair does not come in a fixed order: "
    f"{k(FIRST_MARBLE)} and {k(FIRST_CAR)} in one run. That is why the test is " + k("one_starts_with")
    + " and not \"is the first label a marble\". The second " + k("println!") + " fires if the vector ever holds more "
    "than three labels, which can only happen when a label comes back twice (a marble touching two cars in the same "
    "frame). It never fired in this run. And the game has no end: after the last car the stall stays open until someone closes the window.")
your_road("Nathan's ideas", [
    "A score: count the hits in the game state and show them next to Cars left.",
    "An end state: when Cars left is 0 and no car is on the road, show the score in big letters.",
    "Make a marble touching two cars at once give its label back only once."])
panel("The Module 5 review, read for you",
      "One page: the marble labels as a token pool, the gun following the mouse's x (an " + k("Option<Vec2>") + "), "
      "the collect-then-remove cleanup, the non-repeating timer replaced with a random one, " + k("choose()")
      + " from the rand prelude, " + k("one_starts_with") + " to keep only marble-and-car. One slip: it spells the "
      "game \"Carshute\". The Module 5 quiz was not opened: it is yours.")
plc("The event pair is two rising edges in the same scan: which one the list holds first is not decided, so the "
    "logic must not depend on the order. The blooper is an axis wired to the wrong drive: the machine counts its "
    "parts and moves them, but out of sight. Check the mapping before you check the logic.")

# ============================================================================== FINAL REVIEW SIDE PAGE
b.raw('<div class="chap"><div class="num">Side page</div><h1>The Full Final Review, read for you</h1>'
      "<p class=\"story\">The last item before the exam is the whole Ultimate Rust 2 study guide in one file, 40 "
      "pages. There is nothing in it that is not already in Books 18 to 22. Where each part of it lives:</p></div>")
b.table(["Study guide pages", "What", "Book"], [
    ["1-24", "Module 1 (intro) and Module 2: idiomatic code, docs, publishing, closures and iterators, common traits, "
             "errors, tests, benchmarks, logging, threads and channels", "18, 19, 20"],
    ["25-37", "Module 3: the Rusty Engine tutorial, one page per lesson", "21 (its side page)"],
    ["38-39", "Module 4: common setup, Road Race", "22, chapters 1-2"],
    ["40", "Module 5: Car Shoot", "22, chapters 3-5"],
])
b.p("The Ultimate Rust 2 final exam was not opened: it is yours.")

# ============================================================================== THE FINISHED PROGRAMS
b.raw('<div class="chap"><div class="num">At the back of the book</div><h1>The finished programs</h1>'
      "<p class=\"story\">The walk-throughs' answers: both games exactly as they were built and run for this book, "
      "on Rusty Engine 7.0 and rand 0.9. Try the 'Your road' boxes first.</p></div>")
b.raw('<style>.listing .code { font-size: 8.2pt; line-height: 1.2; break-inside: auto; }</style><div class="listing">'
      + src(RR, None, "ROAD RACE (road_race.rs, 119 lines)") + src(CS, None, "CAR SHOOT (car_shoot.rs, 133 lines)")
      + "</div>")

# ============================================================================== EPILOGUE
b.raw('<div class="chap"><div class="num">End of the fifth week</div><h1>What Arun keeps</h1>'
      "<p class=\"story\">Arun closed the stall's window by hand: the game would have stayed open all night. 'That is "
      "the course,' said Nathan. 'Polish them, fix the little bugs, make them more fun.' The Old Mechanic had "
      "already drawn two new pictures on the back of a job slip: a recoater blade and a laser spot.</p></div>")
b.table(["rcnc, stage S4: the digital twin", "From this week"], [
    ["Road Race reskinned as the recoater sweep: the powder stripes run under the blade like the road lines", "1"],
    ["the blade's travel limits as the edge check: past the end the sweep faults (the health card, written in "
     "every branch)", "1, 2"],
    ["a latched " + k("fault") + " flag and an early return: the twin freezes on a fault, like the Game Over screen",
     "2"],
    ["Car Shoot reskinned as the laser: scan targets cross the plate, the laser spot fires up to 3 pulses (the label "
     "pool)", "3"],
    ["collect then remove for every target that is done or out of the field", "4"],
    ["a hit test that does not care about the pair's order: " + k("one_starts_with"), "5"],
])
b.wisdom("Try it yourself first, copy a value out before you borrow again, sweep after the loop, and never trust "
         "the order of a pair.")

# ============================================================================== WORD GARAGE
b.raw('<div class="chap"><div class="num">The word garage</div><h1>Every new word of the week</h1></div>')
b.raw("<style>table.t:last-of-type { break-inside: auto; } table.t tr { break-inside: avoid; }</style>")
b.table(["Word", "In one line", "Ch"], [
    ["game scenario", "a written step-by-step game on the Rusty Engine repository", "1"],
    ["common setup", "the same first steps for every scenario", "1"],
    ["skeleton", "the empty game: state, main, logic function", "1"],
    [k("values_mut()") + ", " + k("values()"), "a hash map's values, mutable / shared, in no fixed order", "1, 4"],
    [k("iter_mut()"), "a hash map's (key, value) pairs, the value mutable", "4"],
    [k("enumerate()"), "an iterator adapter that adds the index", "2"],
    [k("iter()") + ", " + k("into_iter()"), "an iterator of references / of the items themselves", "2"],
    [k("drain(..)"), "takes every item out of a vector, owned", "2"],
    [k("continue"), "skip to the next turn of the loop", "2"],
    ["early return", k("return") + " at the top of a function to do nothing", "2"],
    [k("stop_music()"), "the audio manager stops the looping track", "2"],
    [k("Option") + ", " + k("if let Some(x)"), "maybe a value / run the block only if there is one", "3"],
    [k("pop()") + ", " + k("push()"), "take the last item off a vector / put one on the end", "3"],
    ["token pool", "a fixed set of labels that limits how many things exist at once", "3"],
    [k("Copy"), "a type copied, not moved, when assigned (" + k("f32") + ")", "3"],
    ["E0499", "cannot borrow as mutable more than once at a time", "3"],
    ["mutable reference vs " + k("let mut"), "change the thing pointed to / point to another thing", "3"],
    [k("clone()"), "an owned copy, when the original must stay", "4, 5"],
    [k("just_finished()"), "the timer ran out in this frame", "4"],
    [k("choose()"), "rand's pick of one random item from an iterator", "5"],
    [k("use Enum::*") + " in a block", "the variants without the enum's name, only in that block", "5"],
    ["tuple struct", "a struct whose fields are numbered: " + k(".0") + ", " + k(".1"), "5"],
    [k("one_starts_with") + ", " + k("either_contains"), "exactly one label starts with / either label contains",
     "2, 5"],
])

b.render(HERE / "test_track_fairground_story.html", OUT, pathlib.Path(tempfile.gettempdir()) / "bookkit_edge")
