// 5.5.1-5.5.4 Car Shoot: the video's walk-through on rusty_engine 7.0 and rand 0.9.
use rand::prelude::*;
use rusty_engine::prelude::*;

#[derive(Resource)]
struct GameState {
    marble_labels: Vec<String>,
    cars_left: i32,
    spawn_timer: Timer,
}

fn main() {
    let mut game = Game::new();

    // initial game state
    let game_state = GameState {
        marble_labels: vec!["marble1".into(), "marble2".into(), "marble3".into()],
        cars_left: 25,
        spawn_timer: Timer::from_seconds(0.0, TimerMode::Once),
    };

    // set the title of the window
    game.window_settings(Window {
        title: "Car Shoot".into(),
        ..Default::default()
    });

    // start the music
    game.audio_manager.play_music(MusicPreset::Classy8Bit, 0.1);

    // create the player (the gun barrel)
    let player = game.add_sprite("player", SpritePreset::RacingBarrierRed);
    player.rotation = UP;
    player.scale = 0.5;
    player.translation.y = -325.0;
    player.layer = 10.0;

    // cars left text
    let cars_left = game.add_text("cars left", format!("Cars left: {}", game_state.cars_left));
    cars_left.translation = Vec2::new(540.0, -320.0);

    game.add_logic(game_logic);
    game.run(game_state);
}

fn game_logic(engine: &mut Engine, game_state: &mut GameState) {
    // the gun barrel follows the mouse on the x axis
    let player = engine.sprites.get_mut("player").unwrap();
    if let Some(location) = engine.mouse_state.location() {
        player.translation.x = location.x;
    }
    let player_x = player.translation.x;

    // shoot a marble if there is a label left for one
    if engine.mouse_state.just_pressed(MouseButton::Left) {
        if let Some(label) = game_state.marble_labels.pop() {
            let marble = engine.add_sprite(label, SpritePreset::RollingBallBlue);
            marble.translation.x = player_x;
            marble.translation.y = -275.0;
            marble.layer = 5.0;
            marble.collision = true;
            engine.audio_manager.play_sfx(SfxPreset::Impact2, 0.4);
        }
    }

    // move the marbles and the cars
    const MARBLE_SPEED: f32 = 600.0;
    const CAR_SPEED: f32 = 250.0;
    for (label, sprite) in engine.sprites.iter_mut() {
        if label.starts_with("marble") {
            sprite.translation.y += MARBLE_SPEED * engine.delta_f32;
        }
        if label.starts_with("car") {
            sprite.translation.x += CAR_SPEED * engine.delta_f32;
        }
    }

    // clean up sprites which have gone off the top or the right of the screen
    let mut labels_to_delete: Vec<String> = Vec::new();
    for sprite in engine.sprites.values() {
        if sprite.translation.y > 400.0 || sprite.translation.x > 750.0 {
            labels_to_delete.push(sprite.label.clone());
        }
    }
    for label in labels_to_delete {
        engine.sprites.remove(&label);
        if label.starts_with("marble") {
            game_state.marble_labels.push(label);
        }
    }

    // spawn a car when the timer runs out, then set a new random timer
    if game_state.spawn_timer.tick(engine.delta).just_finished() {
        game_state.spawn_timer =
            Timer::from_seconds(rand::rng().random_range(0.1..1.5), TimerMode::Once);
        if game_state.cars_left > 0 {
            game_state.cars_left -= 1;
            let text = engine.texts.get_mut("cars left").unwrap();
            text.value = format!("Cars left: {}", game_state.cars_left);
            let label = format!("car{}", game_state.cars_left);
            use SpritePreset::*;
            let car_choices = vec![
                RacingCarBlack,
                RacingCarBlue,
                RacingCarGreen,
                RacingCarRed,
                RacingCarYellow,
            ];
            let sprite_preset = car_choices.iter().choose(&mut rand::rng()).unwrap().clone();
            let car = engine.add_sprite(label, sprite_preset);
            car.translation.x = -740.0;
            car.translation.y = rand::rng().random_range(-100.0..325.0);
            car.collision = true;
        }
    }

    // handle collisions: a marble and a car destroy each other
    for event in engine.collision_events.drain(..) {
        if event.state.is_end() {
            continue;
        }
        if !event.pair.one_starts_with("marble") {
            continue;
        }
        for label in [event.pair.0, event.pair.1] {
            engine.sprites.remove(&label);
            if label.starts_with("marble") {
                game_state.marble_labels.push(label);
            }
        }
        engine.audio_manager.play_sfx(SfxPreset::Confirmation1, 0.2);
    }
}
