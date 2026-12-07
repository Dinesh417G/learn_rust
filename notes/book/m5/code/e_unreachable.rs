fn main() {
    let gear = 1;
    let word = match gear {
        _ => "fast",
        0 => "neutral",
    };
    println!("{word}");
}
