// 3.6 corner, the real one: a number-parse error and a file error in one function.
// The error slot says io::Error, and nobody taught ? how to turn a ParseIntError into one.
fn read_count() -> Result<i32, std::io::Error> {
    let raw_text = std::fs::read_to_string("count.txt")?;
    let count: i32 = raw_text.trim().parse()?;
    Ok(count)
}

fn main() {
    let _ = read_count();
}
