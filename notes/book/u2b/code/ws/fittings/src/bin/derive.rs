// Lesson 2.10: Debug, pretty Debug, Clone, and Copy on a tiny enum.
#[derive(Clone, Debug)]
pub struct Puzzle {
    pub num_pieces: u32,
    pub name: String,
}

#[derive(Clone, Copy, Debug)]
pub enum PuzzleType {
    Jigsaw,
}

fn take(t: PuzzleType) -> PuzzleType {
    t
}

fn main() {
    let puzzle = Puzzle { num_pieces: 500, name: "Forest Lake".to_string() };
    println!("{:?}", puzzle);
    println!("{:#?}", puzzle);
    let twin = puzzle.clone();
    println!("clone: {} pieces, {}", twin.num_pieces, twin.name);

    let kind = PuzzleType::Jigsaw;
    let other = take(kind); // copied, not moved
    println!("still have {:?} and {:?}", kind, other);
}
