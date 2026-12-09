// Lesson 2.10: Default by hand, and struct update syntax.
const PUZZLE_PIECES: u32 = 42;

#[derive(Debug)]
pub struct Puzzle {
    pub num_pieces: u32,
    pub name: String,
}

impl Default for Puzzle {
    fn default() -> Self {
        Puzzle {
            num_pieces: PUZZLE_PIECES,
            name: "Forest Lake".to_string(),
        }
    }
}

#[derive(Debug, Default)]
pub struct Derived {
    pub num_pieces: u32,
    pub name: String,
    pub pieces_left: Vec<u32>,
}

fn main() {
    println!("{:?}", Puzzle::default());
    let big = Puzzle {
        num_pieces: 3000,
        ..Default::default()
    };
    println!("{:?}", big);
    println!("derived instead: {:?}", Derived::default());
}
