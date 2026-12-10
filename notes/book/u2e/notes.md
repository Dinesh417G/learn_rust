# Book 22 notes: Ultimate Rust 2, Module 4 (Road Race) + Module 5 (Car Shoot) + the full final review

Source: captures `ardan/capture/5.4.1`, `5.4.2`, `5.5.1` ... `5.5.4` (2026-12-10, 1.75x, all clean on the first take;
transcript times are capture times: x 1.75 for the player's clock). Review PDFs 5.4.3 and 5.5.5 and the Full Final
Review 5.6.1 read (`ardan/capture/<id>/README.txt`). Quizzes 5.4.4, 5.5.6 and the Final Exam 5.6.2 not opened (the
student's). Real runs: `code/ws_run.py` (parts road, road_long, shoot, corners, inspect). The two games live in Book
21's workspace (`notes/book/u2d/code/ws/sim/src/bin/road_race.rs`, `car_shoot.rs`) so the bevy build is shared;
rusty_engine 7.0.0 (bevy 0.18.1) and rand 0.9, downloaded at the student's word 2026-12-10 ("okay do book 21 & 22").
Screenshots by Book 21's robot `gamebot.py` (keys and clicks only while the game window is in front); it got
`keydown`/`keyup` steps for this book so a picture can be taken while a key is held.

Every "(note: ...)" below is a real difference seen on this PC.

## 4.1 Common setup (1:54)
- Every game scenario starts the same way, so it has its own video. Scenarios: Rusty Engine repository, documentation
  section, "game scenarios" link, then the "common setup" section.
- Steps: new project; add `rusty_engine` to Cargo.toml ("the current version is 5.0, use the newer one if there
  is"); download the asset pack (he copies the `curl` command from the asset pack page); paste the skeleton logic
  every game needs into main.rs; wait for rust-analyzer (he can tell by his custom colour scheme); `cargo run
  --release` once: the dependencies compile once, and a skipped step fails now, not later.
- The blank grey Rusty Engine window = ready to start the prototype.
- (note: 7.0.0 today; the skeleton's state needs `#[derive(Resource)]` (Book 21, ch 1-2). This book's two games share
  Book 21's workspace: no second 6-minute first build.)

## 4.2 Road Race (14:32)
- Try it on your own first: the easiest prototype, and the scenario page holds all the code you need.
- Game state: `health_amount: u8` (5 hits before you lose) and `lost: bool`; run with 5 and false. It still
  builds and still gives a blank window.
- Player sprite in "game setup goes here": label `player1`, preset `RacingCarBlue`; `add_sprite` returns a mutable
  reference, kept in `player1`. `translation.x = -500.0` (near the left edge), `layer = 10.0` (above the other
  sprites, which go on lower layers), `collision = true`.
- Music: `game.audio_manager.play_music(MusicPreset::WhimsicalPopsicle, 0.2)`. Run: music plays, the car sits on
  the left facing right.
- Game logic (once per frame): `let mut direction = 0.0;` (the compiler works out f32 from its use later). Up
  pressed: `+= 1.0`; Down pressed: `-= 1.0`.
- Move: `get_mut("player1")` from the sprites hash map; `translation.y += direction * PLAYER_SPEED *
  engine.delta_f32` (delta keeps it smooth). `const PLAYER_SPEED: f32 = 250.0;` pixels per second.
- Tilt: `rotation = direction * 0.15` (a small angle times direction): the car leans the way it moves.
- Bounds: y below -360 or above 360: `health_amount = 0`. Off the edge = you lose. Tried: up goes up, down goes
  down, tilts the right way.
- Road lines so it looks like a road: in main after the music, `for i in 0..10`, `add_sprite(format!("roadline{}",
  i), SpritePreset::RacingBarrierWhite)`, `scale = 0.1`, `translation.x = -600.0 + 150.0 * i as f32`.
- `const ROAD_SPEED: f32 = 400.0;`. In the logic: `for sprite in engine.sprites.values_mut()` ("iterates over mutable
  references to each of the values in some random order"); label starts with `roadline`: `translation.x -=
  ROAD_SPEED * engine.delta_f32`. Alone they drift off forever; so when one is past -675, `+= 1500.0`: it reappears
  off the right side and the road looks endless.
- Obstacles need random numbers: add `rand` to the dependencies, `use rand::prelude::*;` ("one of those times where
  it's OK to use the asterisk").
- A vector of presets so the placement code is written once: `RacingBarrelBlue`, `RacingBarrelRed`,
  `RacingConeStraight` (add more, even duplicates, by adding to the vector). Loop "over the presets using an iterator
  over immutable references" with the `enumerate` adapter: `i` the index, `preset` a reference. `add_sprite(
  format!("obstacle{}", i), preset)`, layer 5 (above the road lines), collision true, x from the thread RNG in
  800..1600 (way off the right), y in -300..300 (never off the top or bottom).
- Move them in the same loop as the road lines: label starts with `obstacle`, same speed, recycle only past -800
  ("it could be a really large sprite") to a new random x and y: copy-pasted ("I really should put this in a function,
  but this is quick and dirty").
- Run: obstacles come in at random places; feels like a real game; hitting one does nothing yet.
- Health text in main: `add_text("health_message", "Health: 5")`, top right (550, 320).
- Collisions at the bottom of the logic: `get_mut` the health text (unwrap: we know it is there); `for event in
  engine.collision_events.drain(..)` ("easier if we own the events"); skip with `continue` when the pair does not
  contain `player1` (obstacle against obstacle) or the state is End. Then: if health is above 0, minus 1, rewrite
  the text, `play_sfx(SfxPreset::Impact3, 0.5)`. Run: 4, then 3 ("it's working, it's working").
- At 0 the next hit does nothing (only above zero), so the lose condition is separate: at the very top of the
  logic `if game_state.lost { return; }`; at the very bottom, if health is 0: `lost = true`, a text labelled
  `game over` saying `Game Over`, `font_size = 128.0`, `stop_music()` ("no more music for you"),
  `play_sfx(SfxPreset::Jingle3, 0.5)` (a sad sound). Run: last hit, big sign, sound. Off the top: Game Over; off the
  bottom: Game Over.
- Challenges on the scenario page: a second player ("all of its own trickiness"), power-ups or hazards, polish. More
  scenarios in the repository's scenarios README. If you go on to real engines like Bevy: "see you out in the
  community".
- (note: rand 0.9: `thread_rng().gen_range(800.0..1600.0)` is `rand::rng().random_range(800.0..1600.0)`; keys
  `KeyCode::ArrowUp` / `ArrowDown` (Book 21 corners).)
- (note: the loop as the video describes it, `obstacle_presets.iter().enumerate()`, hands out `&SpritePreset`, and on
  7.0 `add_sprite` refuses it: E0277 `&SpritePreset: Into<PathBuf>` is not satisfied, with the help line "consider
  dereferencing here: *preset" (corner_iter). The scenario's own code today writes `into_iter()`.)
- (note, real run road_run: the window title is the default "Rusty Engine" (this game sets none), 1280 x 720. Two
  screenshots 0.2 s apart while the road runs: 7,336 pixels differ. With Up held the car leans (rr_tilt). Up held
  2.5 s: the car leaves the top, Game Over. Two screenshots 1.5 s apart after Game Over: 0 pixels differ: the early
  `return` freezes the whole picture. The sign shows `Health: 5` next to `Game Over`: driving off the edge sets the
  number to 0 but only a collision rewrites the text.)
- (note, real run road_run, the PC's loopback sound per second: 444 989 630 747 734 648 957 531 1296 1677 12 0: music,
  a louder jump (the Jingle over the end of the music), then silence: `stop_music` works.)
- (note, real run road_long: nobody touches the keys. The car stays at y 0 and the obstacles come at random
  heights: Health 4 at 3 s, 2 at 9 s, 1 at 12 s ... 21 s, 0 and Game Over by 24 s, the barrel still touching the
  car.)

## Module 4 review (5.4.3, PDF, 2 pages: study guide pages 38-39)
- 4.1 common setup (skeleton, the release pre-build); 4.2 Road Race (u8 health, bool lost, road lines with format!
  labels, endless scrolling by resetting, random obstacles, filtered collisions, early return when lost). Nothing
  beyond the video. Quiz 5.4.4 not opened.

## 5.1 Car Shoot part 1 (9:49)
- Repository, documentation, game scenarios: the common part, then the list. Pause and try the car shoot scenario
  yourself first.
- New project `car_shoot` (he uses VS Code, any editor works). Dependencies: rusty_engine 5 and rand 0.8. Asset
  pack by the curl command. `use rusty_engine::prelude::*;` and `use rand::prelude::*;` (he comments rand out until
  it is used: rust-analyzer had not caught up yet).
- Skeleton: `struct GameState`, `let mut game = Game::new();` ("needs to be mutable"), setup, `game.run(game_state)`,
  `fn game_logic(engine: &mut Engine, game_state: &mut GameState)`, `add_logic`. `cargo run --release` ("always
  release so we get the highest performance"): an empty window titled Rusty Engine. That is the common setup.
- Step 1, the game state: `marble_labels: Vec<String>` (up to three marbles from the marble gun), `cars_left: i32`
  (how many cars are about to spawn), `spawn_timer: Timer` (when to spawn).
- The instance: `vec!` literal of `"marble1".into()`, `"marble2".into()`, `"marble3".into()` (a String, not a
  string slice: `to_string` works, `into` is shorter because the type is known). The `marble` prefix is on purpose:
  `starts_with` tells what kind of thing a label is. `cars_left: 25` (higher or lower as you like: how many cars cross
  "that sort of carnival background"). `spawn_timer: Timer::from_seconds(0.0, false)`: not repeating, because it gets
  replaced by a new random timer each time it goes off.
- "In more recent versions of Rust, I think 1.60 and above, you can `cargo run -r`", a short option for release.
- Window title (optional): `game.window_settings(WindowDescriptor { title: "Car Shoot".into(), ..Default::default()
  })`. How to know the type: the IDE pop-up, or the API docs (Game struct, window_settings, its signature). The IDE
  filled every field; he kept only title.
- Music: `play_music(MusicPreset::Classy8Bit, 0.1)` ("because the music is loud"). Signposts (comments) as the code
  grows.
- The player: a rectangle as the marble gun's barrel, `add_sprite("player", SpritePreset::RacingBarrierRed)` ("really
  more orange, we'll call it red"), in the middle of the screen.
- (note: on 7.0 the window is `Window { title: "Car Shoot".into(), ..Default::default() }` (WindowDescriptor: E0422,
  Book 21 ch 7); the timer `Timer::from_seconds(0.0, TimerMode::Once)`; the state `#[derive(Resource)]`. The
  real window was titled "Car Shoot", 1280 x 720. `cargo run -r` works on this PC's cargo.)

## 5.2 Car Shoot part 2 (11:14)
- Player set-up: `rotation = UP` (the prelude has constants for the directions), `scale = 0.5` (a little carnival
  gun barrel pointing up), `translation.y = -325.0` (a bit off the bottom), `layer = 10.0` (above the marbles).
- Text `add_text("cars left", format!("Cars left: {}", game_state.cars_left))`, `translation = Vec2::new(540.0,
  -320.0)`: the whole translation at once (the centre is 0,0). Run: "Cars left: 25", nothing happens yet.
- Logic 1: the barrel follows the mouse on x. `engine.sprites.get_mut("player").unwrap()` (hard-coded label, so
  unwrap). `engine.mouse_state.location()` returns an Option: `if let Some(location) = ...` ("feels a little
  backwards, but the pattern always goes on the left side"), then `player.translation.x = location.x`.
- `let player_x = player.translation.x;` for later: an f32 is Copy, so this copies it out, "so that when we start
  getting references to something else we'll still have this clear".
- Run: when the mouse leaves the window the barrel stops (None); back in, it follows. Text sits on a very high layer
  (you can set a text's layer by hand).
- Logic 2: shooting. `if engine.mouse_state.just_pressed(MouseButton::Left)` (the IDE shows the argument's type).
  `if let Some(label) = game_state.marble_labels.pop()`: pop gives an Option, None when the vector is empty. Other ways
  work (check the length, then remove by index), this one is elegant. Point: no spamming: only as many marbles on
  screen as labels in the vector; when a marble leaves the screen its sprite is removed and its label goes back.
- The marble: `engine.add_sprite(label, SpritePreset::RollingBallBlue)` (never construct a sprite by hand).
  `marble.translation.x = ...`: why can it change when `marble` is not `mut`? Because it is a mutable reference; the
  variable cannot point elsewhere, but the field access works through the reference. To make it refer to another
  marble you would need `let mut`.
- `marble.translation.x = player_x`: "this is why we saved that player X up above: while we're borrowing mutably
  through the engine's sprites we can't borrow a second time. That's one of the drawbacks"; every once in a while
  you save out intermediate values.
- `translation.y = -275.0` (measured: under the end of the barrel), `layer = 5.0` (under the barrel),
  `collision = true` (marbles must hit cars). `play_sfx(SfxPreset::Impact2, 0.4)`.
- Run: click, a marble under the barrel; again, again; then nothing: the labels are exhausted: three on screen at a
  time works.
- (note, real run corner_borrow: writing `player.translation.x` straight into the marble line gives E0499 "cannot
  borrow `*engine` as mutable more than once at a time": first borrow at the `get_mut("player")` line, second at
  `engine.add_sprite`, first used later at the marble line; plus a warning that `player_x` is unused.)
- (note, real run shoot_run: four quick clicks at x -200 (about 0.3 s apart): three marbles in a column, the fourth
  click found no label (cs_four_clicks).)

## 5.3 Car Shoot part 3 (10:27)
- Step 3, move marbles up: `const MARBLE_SPEED: f32 = 600.0;` ("constants always need a type"), logical pixels per
  second. `for (label, sprite) in engine.sprites.iter_mut()`: the label is a shared reference (you cannot change the
  keys, "exactly what we want"), the sprite mutable. Starts with `marble`: `translation.y += MARBLE_SPEED *
  engine.delta_f32`. Run: they fly; after three they fly up forever and you can never fire again.
- Step 4, clean up whatever went off the top or the right side (cars will go left to right, so both at once). You
  cannot change a hash map while looping through it: collect the labels into a `Vec<String>`, then remove after the
  loop.
- "Fun fact: the sprite itself has a copy of the label inside", so `for sprite in engine.sprites.values()` (values =
  shared, values_mut = mutable: here we only look). `labels_to_delete` must be `mut`. If `translation.y > 400.0` (off
  the top) or `translation.x > 750.0` (off the right): `labels_to_delete.push(sprite.label.clone())` (cannot take the
  label: it must stay in the sprite). He said "off the right" for the y test, then corrected himself.
- `for label in labels_to_delete` (consuming the vector: never needed again): `engine.sprites.remove(&label)` (takes a
  reference); if it starts with `marble`, push it back onto `game_state.marble_labels`: ready to shoot again. Run: fire
  three, fire again once they leave the top. The barrel cannot leave the sides: the mouse outside gives no
  coordinates, a natural bound.
- Step 5, spawn a car when the timer just finished: `if game_state.spawn_timer.tick(engine.delta).just_finished()`
  (tick returns a reference to the timer, so the calls chain). First: a new timer with a random time:
  `Timer::from_seconds(thread_rng().gen_range(0.1..1.5), false)` (a literal range), not repeating, replaced each time.
- If `cars_left > 0`: decrement; update the text (`engine.texts.get_mut("cars left")`, value `format!("Cars left:
  {}", ...)`); label `format!("car{}", game_state.cars_left)` (cars_left makes it unique). Which preset: a random
  one of all the car presets (continued in part 4).
- (note: rand 0.9: `rand::rng().random_range(0.1..1.5)`, `TimerMode::Once`.)

## 5.4 Car Shoot part 4 (9:40)
- `let car_choices = vec![...]` of every racing car preset; first `use SpritePreset::*;` inside the `if` only, so he
  need not type `SpritePreset::` five times: "one of the three times it is idiomatic to use a star". Then
  `RacingCarBlack, RacingCarBlue, RacingCarGreen, RacingCarRed, RacingCarYellow`.
- Random choice: `car_choices.iter().choose(&mut thread_rng()).unwrap().clone()`: an iterator of shared references;
  `choose` comes from the rand prelude through a trait and needs a mutable reference to an RNG; unwrap (None only if
  the vector were empty); clone, because the sprite needs ownership.
- `car.translation.x = -740.0` (off the left); y random in -100..325 (the top two thirds, not in a straight line);
  `collision = true`.
- Move the cars: copy the marble loop's line, `const CAR_SPEED: f32 = 250.0` (slower than marbles), label starts with
  `car` ("this is why I use prefixes even though labels must be unique"). Cleanup and the counter already exist.
- Blooper: the counter goes down and no car appears: "Oh, we're moving them upwards instead of to the right". Fixed
  (x, not y): random cars at random heights at random intervals, some overlap ("that's OK"). When the cars run out,
  it runs out.
- Step 7, collisions: only Begin matters. `for event in engine.collision_events.drain(..)` (drain gives ownership);
  `if event.state.is_end() { continue; }`; `if !event.pair.one_starts_with("marble") { continue; }`: exactly one
  label starts with marble, otherwise it is marble-marble or car-car; nothing else has collision on, so the other
  one is a car.
- `for label in [event.pair.0, event.pair.1]`: the pair is a tuple struct ("looks like a tuple") you cannot iterate
  natively, so the two strings go into a little array; that moves them out of the pair (fine: not needed after).
  `engine.sprites.remove(&label)` (only a reference, so the label is still ours); if it starts with `marble`, push it
  back onto `marble_labels`. Both annihilate each other. Sound: `play_sfx(SfxPreset::Confirmation1, ...)` at "a
  low-ish" volume. "It's working."
- Ideas: a score, an end state telling the score; the challenges at the end of the scenario page. "Polish it up, fix
  little bugs, add new behaviour, make it more fun." The end of the course: "I know that I've had a lot of fun".
- (note: rand 0.9: `car_choices.iter().choose(&mut rand::rng())`; the player sprite never has collision on, so
  marbles pass the barrel.)
- (note, real run corner_up: the blooper on this PC: 5 s, the counter at 17, an empty screen: cars spawned at x -740
  climb at 250 px/s and leave the top without ever entering the window (its left edge is x -640).)
- (note, real run shoot_run: the robot moves the mouse along x and clicks 48 times over 26 s without aiming. Cars
  left: 23 at 1.5 s, 19, 12, 3, 0. After the last car the game goes on with an empty road: there is no end state;
  the robot stopped it, exit code 1.)
- (note, real run shoot_inspect: a copy with two `println!` lines: 13 hits of 25 cars. The pair's order is not
  fixed: `marble3 + car23` and `car22 + marble1` in one run: that is why `one_starts_with` exists. The label list
  never grew past 3 in that run.)

## Module 5 review (5.5.5, PDF, 1 page: study guide page 40)
- 5.1-5.4 Car Shoot: marble labels as a token pool, the barrel following mouse x (Option<Vec2>), cleanup by collecting
  labels then removing, cars spawned by a non-repeating timer replaced with a random one, `choose()` from the rand
  prelude, `one_starts_with` to filter collisions. Slip: spelled "Carshute". Quiz 5.5.6 not opened.

## Full Final Review (5.6.1, PDF)
- The whole Ultimate Rust 2 study guide, 40 pages: 1-24 Modules 1-2 (Books 18-20), 25-37 Module 3 (Book 21's side
  page), 38-39 Module 4, 40 Module 5. Nothing new. The Final Exam 5.6.2 not opened (the student's).

## Facts for the twin (rcnc S4)
- Road Race reskin = the recoater sweep: road lines moving left = the powder stripes under a sweeping blade; health =
  a fault counter; driving off = a soft limit trip.
- Car Shoot reskin = the laser spot hits scan targets: marble labels = a pool of 3 laser pulses; cars = scan targets
  crossing; one_starts_with = the event pair order is not fixed.
