// Lesson 2.12, step 5b: thiserror writes Display and Error for us.
use std::error::Error as _;
use thiserror::Error;

#[derive(Debug, Error)]
#[non_exhaustive]
pub enum PuzzleError {
    #[error("Piece {0} doesn't fit!")]
    WontFit(u16),
    #[error("Missing a piece")]
    MissingPiece,
    #[error("Piece {number} is the wrong colour: {colour}")]
    WrongColour { number: u16, colour: String },
}

fn main() {
    for e in [
        PuzzleError::WontFit(7),
        PuzzleError::MissingPiece,
        PuzzleError::WrongColour { number: 12, colour: "blue".into() },
    ] {
        println!("Display: {}   Debug: {:?}   source: {:?}", e, e, e.source());
    }
}
