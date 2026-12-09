// 3.1.4: time each way of counting lines on the file given as the first argument.
use std::time::Instant;

fn main() {
    let path = std::env::args().nth(1).expect("give a file name");
    let ways: [(&str, fn(&str) -> usize); 5] = [
        ("read_to_string", reader::naive),
        ("BufReader", reader::buffered),
        ("mmap + BufReader", reader::mmap),
        ("mmap, count bytes", reader::mmap_count),
        ("mmap + rayon", reader::mmap_parallel),
    ];
    let only: Vec<String> = std::env::args().skip(2).collect();
    for (name, way) in ways {
        if !only.is_empty() && !only.iter().any(|o| name.starts_with(o.as_str())) {
            continue;
        }
        let start = Instant::now();
        let lines = way(&path);
        println!("{name:18} {lines:>10} lines in {:>6} ms", start.elapsed().as_millis());
    }
}
