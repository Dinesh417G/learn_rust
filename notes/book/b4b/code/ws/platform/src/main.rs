mod backend;
mod paths;

use backend::{Backend, Renderer};

fn main() {
    let r = Renderer;
    println!("renderer: {}", r.name());
    println!("{}", r.draw_layer(3));
    println!("settings: {}", paths::settings_file());
}
