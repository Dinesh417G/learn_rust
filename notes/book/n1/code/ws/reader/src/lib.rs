//! 3.1.4: ways to count the lines of a file (three from the video, two not). Each returns the count; main times them.
use std::fs::File;
use std::io::{BufRead, BufReader};

/// The naive way: the whole file into one String, then split it into lines. Never on a server.
pub fn naive(path: &str) -> usize {
    let text = std::fs::read_to_string(path).unwrap();
    text.lines().count()
}

/// A buffered reader: a chunk at a time, so the whole file never sits in memory.
pub fn buffered(path: &str) -> usize {
    let file = File::open(path).unwrap();
    let reader = BufReader::new(file);
    reader.lines().count()
}

/// Memory-mapped: the operating system shows the file as one big slice of bytes and pages it in and out itself.
pub fn mmap(path: &str) -> usize {
    let file = File::open(path).unwrap();
    // unsafe: if another program changes the file while it is mapped, the bytes change under our feet
    let mmap = unsafe { memmap2::Mmap::map(&file).unwrap() };
    let reader = BufReader::new(&mmap[..]);
    reader.lines().count()
}

/// Not in the video: the mapped bytes, every '\n' counted on one core; no String is made for any line.
pub fn mmap_count(path: &str) -> usize {
    let file = File::open(path).unwrap();
    let mmap = unsafe { memmap2::Mmap::map(&file).unwrap() };
    mmap.iter().filter(|&&b| b == b'\n').count()
}

/// Not in the video: the mapped bytes split into chunks, every core counts the '\n' in its own chunk (rayon).
pub fn mmap_parallel(path: &str) -> usize {
    use rayon::prelude::*;
    let file = File::open(path).unwrap();
    let mmap = unsafe { memmap2::Mmap::map(&file).unwrap() };
    mmap.par_chunks(1 << 20).map(|chunk| chunk.iter().filter(|&&b| b == b'\n').count()).sum()
}
