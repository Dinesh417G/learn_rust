# Book 21 notes: Ultimate Rust 2, Module 3 (Rusty Engine tutorial), lessons 3.1-3.13 + Module 3 review

Source: captures `ardan/capture/5.3.1` ... `5.3.13` (2026-12-10, 1.75x, all clean on the first take), review PDF
5.3.14 (`ardan/capture/5.3.14/README.txt`). Quiz 5.3.15 not opened. Real runs: `code/ws_run.py` (rusty_engine
7.0.0 = bevy 0.18.1, rand 0.9, downloaded at the student's word 2026-12-10 "okay do book 21 & 22"; asset pack from
the rusty_engine repository, gitignored). Screenshots by `code/gamebot.py` (it clicks and presses keys only when the
game window is in front).

The video was recorded on rusty_engine 5.0 (5.3.5: "since the last video I was ill for several weeks ... I released
rusty engine 5.0.0"). Today: 7.0.0 (2026-02-08). Every "(note: ...)" below is a real difference seen on this PC.

## 3.1 Project overview (1:55)
- The projects section has two parts, both on Rusty Engine: an open-source game engine Nathan wrote as a
  simplification layer around Bevy, a real Rust game engine. He sponsors Bevy, contributes to it, uses it for his
  own indie games. Try Bevy once you know Rust.
- Rusty Engine's purpose: a simple Rust interface, so you play with Rust without the engine getting in the way.
- Part 1 (Module 3): the tutorial of the features. You may skip the videos and read the tutorial online; the written
  tutorial is always up to date: if something in a video has changed, check the page (and leave a comment).
- Part 2 (Modules 4-5): full game prototype scenarios. Try the scenario from the repository pages first, then watch.
  Afterwards try the other scenarios on your own. "And it's fun!"

## 3.2 Configuration (2:54)
- `cargo new tutorial`, add the `rusty_engine` dependency in Cargo.toml.
- Always `cargo run --release` for best performance. Trick from the written tutorial: copy a `[profile.dev]` section
  that makes the dev profile equal to release, then plain `cargo run` is just as fast. He still types `--release`
  in every video so nobody thinks he runs debug.
- The first `cargo run` compiles all dependencies (his laptop fans "going crazy").
- The asset pack is needed too. Three ways: the recommended `curl ... | tar` command from the tutorial (any POSIX
  system: macOS, Linux, WSL); clone the repository and copy `assets/`; download the zip and drag `assets/` over.
- What is in it: audio (music = looping, sound effects = short, play once), fonts (a monospace and a regular),
  sprites in two packs: racing and rolling ball. Your own assets work too.
- (note: today `rusty_engine = "7.0.0"`, bevy 0.18.1. The tutorial's dev profile: opt-level 3, debug false,
  debug-assertions false, overflow-checks false, incremental false, codegen-units 16. This book's workspace used the
  smaller form `[profile.dev.package."*"] opt-level = 3`: only the dependencies optimised. First build on this PC:
  328 crates, 6 min 11 s. Asset pack: 6.5 MB, 76 files.)
- (note: the game must be started from the folder that holds `assets/`: from anywhere else it prints
  `FATAL: Could not find assets directory` and exits with code 1 (corner_no_assets). And Bevy itself loads pictures
  from the project folder only when `cargo run` tells it where that is (CARGO_MANIFEST_DIR); an .exe started by hand
  showed an empty grey window until the robot set that variable.)

## 3.3 Engine initialization (1:04)
- `use rusty_engine::prelude::*;` A prelude is one of the three times an asterisk in `use` is idiomatic.
- `let mut game = Game::new();` mutable: the game keeps state.
- Game setup goes between new and run (later lessons).
- `game.run(())`: run needs a game state; for now an empty tuple.
- A blank window. Quit with Escape or the window's close control.
- (note: on 7.0 `game.run(())` does not build: `E0277: () is not a Resource`, three times, with a list of every type
  that is a Resource. Since 6.0 the state must be a struct with `#[derive(Resource)]`, even an empty one.)
- Review PDF slip: "RustyEngine::prelude::*" (the crate is `rusty_engine`) and "even an empty tuple".

## 3.4 Game state (2:41)
- Somewhere to store data that is not part of the engine but must live longer than one frame: your game state
  struct. Anything can go in it.
- Examples: player attributes (name, colour, health, energy, money, inventory); game attributes (score, who is
  winning, day or night, whose turn); timers (animation, spawning); collections of sprite labels (obstacles,
  enemies); collections of text labels; anything else that must persist across frames.
- Name it anything; there is only ever one game state type, so call it `GameState`.
- His example: `high_score: u32`, `current_score: u32`, `enemy_labels: Vec<String>`, `spawn_timer: Timer`.
- `game.run` needs an initial value: build one, or a `new` function, or implement `Default` ("practise some of the
  skills we've been learning"). Explicit zeros and `Vec::new()` even though their defaults are the same; the timer's
  default is zero, which is not wanted: one second.
- (note: the video's `Timer::from_seconds(1.0, false)` is `E0308 expected TimerMode, found bool` today: use
  `TimerMode::Once` / `TimerMode::Repeating` (rusty_engine 6.0). Without `#[derive(Resource)]`: `E0277 GameState
  is not a Resource ... consider annotating GameState with #[derive(Resource)]`.)

## 3.5 Game logic function (2:12)
- Side note: he was ill for several weeks and released rusty_engine 5.0.0; updates Cargo.toml to 5.0.
- A game is divided into frames: one run through your logic produces a new picture. Usually about 60 frames a second.
  Rusty Engine runs your logic function once each frame.
- `fn game_logic(engine: &mut Engine, game_state: &mut GameState)`: any name; first parameter always a mutable
  reference to the engine, second always a mutable reference to your game state (or the unit type if you have none).
- `game.add_logic(game_logic)` in main. Several logic functions are allowed; they run in the order added;
  they talk to each other through the game state.
- Demo: `current_score += 1` and a println each frame: "about 60 of them per second".
- (note: on this PC exactly 50 a second, four whole seconds in a row: [50, 50, 50, 50]. The screen runs at 1920 x
  1080 at 50 Hz and the engine waits for each screen refresh. The unit type `()` is no longer allowed.)

## 3.6 Sprites (6:45)
- A sprite = a 2D image + its transform (translation, rotation, scale) + its collider + metadata. All graphics are
  sprites; what they mean in the game (player, obstacle, background) is up to you.
- Sprites are created through the engine; the `Game` struct has pass-through methods for every engine method, so
  in main you call them on `game`, in the logic function on `engine`.
- `game.add_sprite("player", SpritePreset::RacingCarBlue)`: every sprite has a label (to find it later); the picture
  is a `SpritePreset` (anything in the asset pack) or a path to an image under assets/. Returns a mutable reference.
- Translation: a `Vec2` of x and y. (0, 0) is the centre; +x right, +y up; 1.0 = one logical pixel; `f32` because
  high-DPI screens have several physical pixels per logical pixel. Default window 1280 x 720 if the screen is big
  enough. (200, 100) = top-right quarter; (200, -300) = low on the right. Coordinates are the sprite's centre.
- Rotation in radians; sprites face right at 0; pi/2 = up, pi = left, 2 pi = full turn. `std::f32::consts::FRAC_PI_2`.
  The prelude has `UP DOWN LEFT RIGHT`, `NORTH SOUTH EAST WEST`, `NORTH_WEST`, `SOUTH_WEST` ... (SOUTH_WEST =
  down and left, like a map).
- Scale: 1.0 = 100 %; 3.0 = three times (you see the pixels); 0.1 = barely visible.
- Layer: default 0.0; decides what is drawn on top. Two sprites on the same layer: non-deterministic (could change
  on another run or other hardware). Player 1.0 over a temporary red car at 0.0 = guaranteed; temporary at 1.1 =
  red car on top. Highest layer about 999.
- (note: all ten pictures re-shot on this PC, shots/sprite_*.png. In the same-layer shot the blue car came out on top,
  as in the video; that is luck, not a rule.)

## 3.7 Colliders (10:04)
- When two sprites with collision enabled begin or end overlapping, a collision event is produced. Collision is off
  by default: set `collision = true`, on BOTH sprites, or nothing happens.
- The collision example: a sprite follows the mouse, a sound plays on overlap; press C to see the colliders (white
  lines). All presets have colliders.
- Demo: a yellow car at x 300, the player moves right: `engine.sprites.get_mut("player").unwrap()` (the sprites
  are a HashMap; unwrap is fine, we know it is there), `translation.x += 100.0 * engine.delta_f32` for smooth movement.
- `for event in engine.collision_events.drain(..)`: print `{:#?}`: two events. A `CollisionEvent` has `state`
  (`CollisionState::Begin` or `End`) and `pair` (a `CollisionPair`, a tuple of the two labels; the order is
  non-deterministic).
- On Begin: score += 1. `event.pair.one_starts_with("player")`: true if exactly one label starts with that text.
  Put both labels in an array, loop, remove the one that is not "player": `engine.sprites.remove(&label)`.
- `engine.show_colliders = true` draws them (he set it in the logic function, "just being lazy").
- Colliders are convex polygons in a file with the same name and path as the image, extension `.collider`; loaded
  automatically. Presets already have them.
- Your own picture needs its own collider: the `collider` example program (`cargo install rusty_engine --example
  collider`, then `collider assets/<image>`): zoom with number keys, click points clockwise, it must be convex
  (a concave shape is refused), Delete starts over, Shift-click replaces the last point, W writes the file. He wishes
  it rounded to half pixels.
- His own `cuteferris.png` (Ferris the crab, Rust's mascot), placed straight in assets/. `add_sprite`'s second
  parameter is anything that implements `Into<PathBuf>`. Without a collider: overlap, no events, no white outline.
- (note: run here with a copy of the blue barrel picture as "my own image": the engine printed `warning: could not
  find collider file assets\my_barrel.collider -- consider creating one with the collider example.` and the car
  drove through without an event. With the barrel's collider copied next to it: `Current score: 1`. The collider
  editor was not run: it needs a second full Bevy build and hand clicking. The 5.2.1 changelog says the editor now
  snaps to half pixels, as Nathan wished. In this run the pair came out as ("player", "car1").)

## 3.8 Keyboard input (3:24)
- The engine handles keyboard and mouse. Keyboard state = a snapshot of which keys are pressed at the start of each
  frame; best for movement. Keyboard events (every keystroke, e.g. typing text) are in the written tutorial.
- Signpost comments split the logic into sections.
- `engine.keyboard_state.pressed(KeyCode::Up)`; `KeyCode` comes from Bevy. A magic number becomes `const
  MOVEMENT_SPEED: f32`.
- `pressed_any(&[KeyCode::Up, KeyCode::W])`: true if any is pressed (rustfmt spreads it vertically). Copy for down
  (S, minus), right (D, x), left (A).
- (note: `KeyCode::Up` and `KeyCode::W` are gone: `E0599 no variant ... named Up` / `W`. Today `ArrowUp`, `KeyW`
  (rusty_engine 7.0, Bevy 0.18).)

## 3.9 Mouse input (2:51)
- Mouse state (usual) and mouse events (written tutorial).
- He comments out unused fields; `enemy_labels` becomes `ferris_index`: a number put in each label so labels stay
  unique.
- `engine.mouse_state.just_pressed(MouseButton::Left)`, then `if let Some(mouse_location) =
  engine.mouse_state.location()`: an `Option<Vec2>` because the mouse may be outside the window.
- The sprite code moves down: `format!("ferris{}", game_state.ferris_index)`, then `ferris_index += 1`;
  `engine.add_sprite` in the logic function; translation = the mouse location. Four Ferrises, drive over, four
  points on the console.
- (note: the Ferris picture is not in the asset pack; this book's runs use the red rolling ball preset.)

## 3.10 Text (4:45)
- Text is like a sprite: translation, rotation, scale, layer, same world coordinates; but a string value + font +
  font size instead of image + collider.
- `current_score` renamed `score`; `high_score` uncommented.
- `game.add_text("score", "Score: 0")` at (520, 320); `"high_score"` at (-520, 320). Same labels as the variable
  names ("a big fan of naming things the same").
- Dynamic: println becomes `format!`; `engine.texts.get_mut("score").unwrap()`; set `.value`. High score only when
  the score beats it.
- If he kept this code he would make a `Score` struct holding the template, with a method that takes `&mut Text`.
- Reset: `R` sets the score to 0 and the text to "Score: 0".
- (note: the robot run: four clicks, drive right 4.2 s: Score 4, High Score 4; R: Score 0, High Score 4.)

## 3.11 Audio (3:27)
- One looping music track and many concurrent sound effects. Presets included; your own files in OGG, MP3, FLAC,
  WAV. Everything through the audio manager inside the engine (also on `game` in main).
- `play_music(MusicPreset::..., volume)`: preset or path under assets/; volume 0.0 silent to 1.0 full. The default
  is very loud: 0.2, then quieter, and another track. `stop_music`, or play a different one.
- Sound effects: at least a dozen at once (hardware dependent), fire and forget, each in its own channel, stop at
  the end; no way to stop one. `play_sfx(SfxPreset::Minimize2, ...)`, then Minimize1 ("I like that sound").
- (note: the PC's loopback heard the tutorial's music in the first 6 s: RMS about 810 (0 = silence).)

## 3.12 Timer (3:07)
- Rusty Engine re-exports Bevy's `Timer`. Cheap: create and throw away freely.
- `Timer::from_seconds(2.0, true)`: seconds, repeating. A spawn timer every two seconds.
- Must be ticked: `tick(engine.delta)`; not ticked = paused. `tick` returns a reference: chain `.finished()` (ever) or
  `.just_finished()` (this frame).
- `rand` added; `use rand::prelude::*`; x in -550..550, y in -325..325 (wider than tall). A new Ferris every two
  seconds at a random place: "the beginning of a game" (face the direction of travel, win, reset, high score...).
- (note: `true` -> `TimerMode::Repeating`. rand 0.9: `thread_rng()` is not in the prelude any more (`E0425 cannot
  find function thread_rng`); today `rand::rng().random_range(-550.0..550.0)`.)
- Review PDF slip: "rand::thread_rng().gen_range()".

## 3.13 Engine & Game structs (6:36)
- `engine.should_exit = true`: clean exit at the end of the frame. Escape and the close control already work; Q is
  added with `just_pressed`.
- `engine.window_dimensions`: a Vec2, width and height in logical pixels; the edges are at half of it. Text placed
  every frame relative to the edges (x = width/2 - 100, y = height/2 - 50, then tweaked); moving a sprite or text is
  cheap. High score: the same with x negated.
- `engine.time_since_startup_f64`: seconds since start. Put it through cos or sin, scale, add: a periodic
  wobble. Offset = cos(t) x 10, then x 5 (smaller), then t x 2 and t x 3 (faster); convert to f32.
- The `Game` struct exposes every engine field, plus `window_settings` with a Bevy `WindowDescriptor`: title, width,
  height, `..Default::default()` (struct update syntax). The title must be a `String`. Very wide and short, then
  back to the default size with the title kept.
- (note: `WindowDescriptor` is `E0422 cannot find struct` today: since 6.0 it is `Window`; the size is
  `resolution: WindowResolution::new(800, 200)` with u32s since 7.0. The robot pressed Q: the game ended by itself
  with exit code 0 after 12.5 s; window title "Tutorial!".)
- Review PDF slip: "WindowDescriptor".

## Review PDF 5.3.14 (13 pages, Study Guide pages 25-37)
One page per lesson: a summary, key takeaways, key concepts. Same points as above. Slips: the crate name, the empty
tuple, `rand::thread_rng().gen_range()`, the audio manager "accessed via the Game struct" (it lives in the engine;
the game passes it through), `WindowDescriptor`.
