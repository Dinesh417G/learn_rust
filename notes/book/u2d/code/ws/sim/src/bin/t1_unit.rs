// 5.3.3 Engine initialization, exactly as the video types it (rusty_engine 5.0).
use rusty_engine::prelude::*;

fn main() {
    let mut game = Game::new();

    // game setup goes here

    game.run(());
}
