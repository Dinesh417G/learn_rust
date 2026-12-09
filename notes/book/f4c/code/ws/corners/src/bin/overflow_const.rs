// corner: the overflow with a number the compiler can see

fn main() {
    let big = i32::MAX / 2 + 1; // 1073741824
    println!("checked:    {:?}", big.checked_mul(2));
    println!("wrapping:   {}", big.wrapping_mul(2));
    println!("plain Rust: {}", big * 2);
}
