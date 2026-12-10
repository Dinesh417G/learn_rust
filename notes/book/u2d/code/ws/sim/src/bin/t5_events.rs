// 5.3.7 Colliders, first step: print every collision event the engine produces.
use rusty_engine::prelude::*;

#[derive(Resource)]
struct GameState {
    current_score: u32,
}

fn main() {
    let mut game = Game::new();

    let player = game.add_sprite("player", SpritePreset::RacingCarBlue);
    player.translation = Vec2::new(0.0, 0.0);
    player.collision = true;

    let car1 = game.add_sprite("car1", SpritePreset::RacingCarYellow);
    car1.translation = Vec2::new(300.0, 0.0);
    car1.collision = true;

    game.add_logic(game_logic);
    game.run(GameState { current_score: 0 });
}

fn game_logic(engine: &mut Engine, _game_state: &mut GameState) {
    // handle collisions
    for event in engine.collision_events.drain(..) {
        println!("{:#?}", event);
    }

    // move the player right at a steady speed
    let player = engine.sprites.get_mut("player").unwrap();
    player.translation.x += 100.0 * engine.delta_f32;
}
