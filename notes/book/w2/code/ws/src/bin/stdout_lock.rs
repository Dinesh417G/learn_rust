// "Rust locks stdout for the whole println!": the cost, 8 threads x 50,000 lines.
use std::io::Write;
use std::time::Instant;

fn main() {
    const LINES: u32 = 50_000;
    let t = Instant::now();
    std::thread::scope(|s| {
        for n in 0..8 {
            s.spawn(move || {
                for i in 0..LINES {
                    println!("thread {n} line {i}");
                }
            });
        }
    });
    let each = t.elapsed();
    let t = Instant::now();
    std::thread::scope(|s| {
        for n in 0..8 {
            s.spawn(move || {
                let mut out = std::io::stdout().lock();
                for i in 0..LINES {
                    writeln!(out, "thread {n} line {i}").unwrap();
                }
            });
        }
    });
    let once = t.elapsed();
    eprintln!("println! (locks every line):   {} ms", each.as_millis());
    eprintln!("stdout().lock() once a thread: {} ms", once.as_millis());
}
