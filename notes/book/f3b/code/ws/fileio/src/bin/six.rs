// 3.7 six readers at once: each one awaits between lines, so they all move together.
use tokio::fs::File;
use tokio::io::{AsyncBufReadExt, BufReader};

async fn async_line_count(id: u32, filename: &str) -> anyhow::Result<usize> {
    let now = std::time::Instant::now();
    let mut line_count = 0;
    let mut lines = BufReader::new(File::open(filename).await?).lines();
    while let Some(line) = lines.next_line().await? {
        if !line.trim().is_empty() {
            line_count += 1;
        }
    }
    println!("reader {id}: {line_count} lines in {:.3} seconds", now.elapsed().as_secs_f32());
    Ok(line_count)
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let now = std::time::Instant::now();
    let f = "../big_book.txt";
    let _ = tokio::join!(
        async_line_count(1, f),
        async_line_count(2, f),
        async_line_count(3, f),
        async_line_count(4, f),
        async_line_count(5, f),
        async_line_count(6, f),
    );
    println!("all six in {:.3} seconds", now.elapsed().as_secs_f32());
    Ok(())
}
