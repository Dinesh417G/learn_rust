fn main() {
    let a = 1.5;            // f64 by default
    let b: f32 = 0.1;       // 32 bits
    let c = 3.0_f32;        // or a suffix on the literal
    let d = 5_u8;           // suffixes work on integers too
    println!("{a} {b} {c} {d}");
    println!("f32 0.1 + 0.2 = {}", 0.1_f32 + 0.2_f32);
    println!("f64 0.1 + 0.2 = {}", 0.1_f64 + 0.2_f64);
}
