// Lesson 2.12, step 5: Debug, Display and Error by hand, in that order.
use std::error::Error;
use std::fmt::{Display, Formatter};

#[derive(Debug)] // #5: Debug
#[non_exhaustive] // #4: non-exhaustive
pub enum PuzzleError {
    // #1: an enum
    WontFit(u16), // #2: grouped in as few enums as makes sense
    MissingPiece, // #3: only our own errors
}

// #5: Display
impl Display for PuzzleError {
    fn fmt(&self, f: &mut Formatter) -> std::fmt::Result {
        use PuzzleError::*;
        match self {
            MissingPiece => write!(f, "Missing a piece"),
            WontFit(n) => write!(f, "Piece {} doesn't fit!", n),
        }
    }
}

// #5: Error (nothing required)
impl Error for PuzzleError {}

fn main() {
    for e in [PuzzleError::WontFit(7), PuzzleError::MissingPiece] {
        println!("Display: {}   Debug: {:?}", e, e);
    }
    let boxed: Box<dyn Error> = Box::new(PuzzleError::WontFit(3));
    println!("as Box<dyn Error>: {}", boxed);
}
