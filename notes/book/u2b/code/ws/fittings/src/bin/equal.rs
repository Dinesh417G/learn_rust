// Lesson 2.10: PartialEq by hand (case-insensitive name), Eq as a marker, NaN, a HashMap key.
use std::collections::HashMap;

pub struct Puzzle {
    pub num_pieces: u32,
    pub name: String,
}

impl PartialEq for Puzzle {
    fn eq(&self, other: &Self) -> bool {
        (self.num_pieces == other.num_pieces)
            && (self.name.to_lowercase() == other.name.to_lowercase())
    }
}

#[derive(PartialEq, Eq, Hash, Debug)]
pub struct Key {
    pub num_pieces: u32,
    pub name: String,
}

fn main() {
    let a = Puzzle { num_pieces: 42, name: "Forest Lake".into() };
    let b = Puzzle { num_pieces: 42, name: "FOREST LAKE".into() };
    println!("a == b (partial, ignores case): {}", a == b);

    let nan = f64::NAN;
    println!("NaN == NaN: {}  (so f64 is PartialEq but not Eq)", nan == nan);

    let mut shelf = HashMap::new();
    shelf.insert(Key { num_pieces: 42, name: "Forest Lake".into() }, "shelf 3");
    println!("{:?}", shelf);
}
