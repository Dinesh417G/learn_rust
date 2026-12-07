// Graphemes: what a reader calls one letter. Needs the unicode-segmentation crate.
use unicode_segmentation::UnicodeSegmentation;

fn main() {
    let town = "சென்னை"; // Chennai
    println!("bytes     {}", town.len());
    println!("chars     {}", town.chars().count());
    let letters: Vec<&str> = town.graphemes(true).collect();
    print!("graphemes {} ->", letters.len());
    for g in &letters {
        print!(" [{g}]");
    }
    println!();
}
