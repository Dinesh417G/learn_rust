// 3.6 in async code it is the same: .await first, then ?
use std::path::Path;

async fn maybe_read_a_file(file: &str) -> anyhow::Result<String> {
    let text = tokio::fs::read_to_string(Path::new(file)).await?;
    Ok(text)
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    let text = maybe_read_a_file("good_users.json").await?;
    println!("read {} bytes", text.len());
    let text = maybe_read_a_file("myfile.txt").await?;
    println!("read {} bytes", text.len());
    Ok(())
}
