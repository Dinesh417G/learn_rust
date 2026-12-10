// 5.3.6 Sprites: label, picture, translation, rotation, scale, layer.
use rusty_engine::prelude::*;

#[derive(Resource)]
struct GameState {
    current_score: u32,
}

fn main() {
    let mut game = Game::new();

    let player = game.add_sprite("player", SpritePreset::RacingCarBlue);
    player.translation = Vec2::new(0.0, 0.0);
    player.rotation = 0.0;
    player.scale = 1.0;
    player.layer = 0.0;

    game.add_logic(game_logic);
    game.run(GameState { current_score: 0 });
}

fn game_logic(_engine: &mut Engine, _game_state: &mut GameState) {}
