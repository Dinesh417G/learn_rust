// Lesson 2.10: From and Into; a generic show(); first consuming, then by reference.
#[derive(Clone)]
pub struct Puzzle {
    pub num_pieces: u32,
    pub name: String,
}

// Nathan's first version: consumes the puzzle.
impl From<Puzzle> for String {
    fn from(puzzle: Puzzle) -> Self {
        puzzle.name
    }
}

// His second version: borrows it, clones only the name.
impl From<&Puzzle> for String {
    fn from(puzzle: &Puzzle) -> Self {
        puzzle.name.clone()
    }
}

pub fn show<T: Into<String>>(s: T) {
    println!("{}", s.into());
}

fn main() {
    let puzzle = Puzzle { num_pieces: 42, name: "Forest Lake".into() };

    let a = String::from(puzzle.clone()); // consuming: needs a clone to keep `puzzle`
    let b: String = puzzle.clone().into();
    println!("consuming From: {a}, consuming into: {b}");

    show(&puzzle); // by reference: no clone of the puzzle
    show(&puzzle);
    println!("puzzle still here: {} pieces", puzzle.num_pieces);

    show(puzzle); // the consuming version: `puzzle` is gone after this
    show("a &str works too");
}
