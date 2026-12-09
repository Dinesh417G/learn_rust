// Lesson 2.13: handle it or return it.
use std::fs::File;
use std::io::{self, Read};

fn load_score() -> Result<u32, io::Error> {
    let mut s = String::new();
    File::open("saved_score.txt")?.read_to_string(&mut s)?;
    Ok(s.trim().parse().unwrap_or(0))
}

// The long way: a match per call.
fn poem_long() -> Result<String, io::Error> {
    let file = match File::open("poem.txt") {
        Ok(f) => f,
        Err(e) => return Err(e),
    };
    let mut text = String::new();
    let mut file = file;
    match file.read_to_string(&mut text) {
        Ok(_) => {}
        Err(e) => return Err(e),
    }
    Ok(text)
}

// The same with the question mark (try) operator.
fn poem() -> Result<String, io::Error> {
    let mut text = String::new();
    File::open("poem.txt")?.read_to_string(&mut text)?;
    Ok(text)
}

fn main() {
    // if let: we care about the error, not the value
    if let Err(e) = load_score() {
        println!("warning: could not load the score: {}", e);
    }

    // match: a default value on error, same type on both arms
    let score = match load_score() {
        Ok(s) => s,
        Err(_) => 0,
    };
    println!("score with match: {}", score);

    // Result's helper method does the same
    println!("score with unwrap_or: {}", load_score().unwrap_or(0));

    println!("poem_long: {:?}", poem_long().map_err(|e| e.kind()));
    println!("poem with ?: {:?}", poem().map_err(|e| e.kind()));
}
