// lib.rs: the root of the garage LIBRARY. Items are private unless marked pub.
pub fn welcome() -> String {
    "welcome to the garage".to_string()
}

pub mod engine {                    // module 1: written inline, in a block
    use super::welcome;             // super = the parent module (here: the root)

    pub fn start() -> String {
        format!("{}: engine started", welcome())
    }
    pub fn check() -> String {
        crate::engine::start()      // crate = the root of this library, from anywhere inside it
    }
}

pub mod brakes;                     // module 2: a semicolon, so Rust looks for src/brakes.rs
pub mod lights;                     // module 3: src/lights.rs; its submodules live in src/lights/
