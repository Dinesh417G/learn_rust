// 3.7 really async: Tokio's File, BufReader and lines() give a stream; each next_line is awaited.
use tokio::fs::File;
use tokio::io::{AsyncBufReadExt, BufReader};

async fn async_line_count(filename: String) -> anyhow::Result<usize> {
    println!("Reading {filename}...");
    let now = std::time::Instant::now();
    let mut line_count = 0;

    let file = File::open(filename).await?; // opening is now an awaited job
    let reader = BufReader::new(file); // no await: it only connects the two
    let mut lines = reader.lines(); // a stream, not an iterator

    while let Some(line) = lines.next_line().await? {
        if !line.trim().is_empty() {
            line_count += 1;
        }
    }

    println!("Read {line_count} lines in {:.3} seconds", now.elapsed().as_secs_f32());
    Ok(line_count)
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let now = std::time::Instant::now();
    let (c1, c2) = tokio::join!(
        async_line_count("../big_book.txt".to_string()),
        async_line_count("../big_book.txt".to_string())
    );
    println!("Total lines: {}", c1? + c2?);
    println!("In {:.3} seconds", now.elapsed().as_secs_f32());
    Ok(())
}
