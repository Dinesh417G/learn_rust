fn main() {
    let running: bool = true;
    let stopped = false;
    println!("{running} {stopped}");
    println!("cast: {}", running as u8 + 1);   // only after a cast to a number
}
