// not in the video: make a test file of N lines of made-up words (no download needed).
// cargo run -p reader --bin make_text -- <file> <lines> <fewest words> <more words up to>
use std::io::{BufWriter, Write};

fn main() {
    let mut args = std::env::args().skip(1);
    let path = args.next().unwrap();
    let lines: usize = args.next().unwrap().parse().unwrap();
    let fewest: u64 = args.next().unwrap().parse().unwrap();
    let spread: u64 = args.next().unwrap().parse().unwrap();
    let words = ["the", "prince", "said", "and", "of", "to", "war", "peace", "Natasha", "Pierre", "was", "in",
                 "Moscow", "a", "his", "that", "with", "her", "had", "army", "Andrew", "not", "at", "on"];
    let mut seed: u64 = 0x2545_F491_4F6C_DD1D;
    let mut next = || {
        seed ^= seed << 13;
        seed ^= seed >> 7;
        seed ^= seed << 17;
        seed
    };
    let mut out = BufWriter::new(std::fs::File::create(&path).unwrap());
    for _ in 0..lines {
        let n = (fewest + next() % spread) as usize;
        let line: Vec<&str> = (0..n).map(|_| words[(next() % words.len() as u64) as usize]).collect();
        writeln!(out, "{}", line.join(" ")).unwrap();
    }
}
