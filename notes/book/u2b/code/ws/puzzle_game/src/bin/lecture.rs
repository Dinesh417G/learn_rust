// Lesson 2.13 as shown in the lecture: every error passed out of main, with context.
use anyhow::{Context, Result};
use puzzles::Puzzle;
use std::fs::File;

fn get_puzzle(filename: &str) -> Result<Puzzle> {
    let fh = File::open(filename)
        .with_context(|| format!("couldn't open the puzzle file {}", filename))?;
    let puzzle = Puzzle::from_file(fh).context("couldn't convert data into a puzzle")?;
    Ok(puzzle)
}

fn main() -> Result<()> {
    let puzzle = get_puzzle("puzzle.dat").context("Couldn't get the first puzzle")?;
    println!("Playing puzzle: {}", puzzle.name);
    Ok(())
}
