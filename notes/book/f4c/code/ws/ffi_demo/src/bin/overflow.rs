// 2.4.14: more than half of an i32: C wraps around, Rust (debug build) stops.
unsafe extern "C" {
    fn double_it(x: i32) -> i32;
}

fn main() {
    let big = std::hint::black_box(i32::MAX / 2 + 1); // 1073741824, hidden from the compiler
    println!("C:          {}", unsafe { double_it(big) });
    println!("checked:    {:?}", big.checked_mul(2));
    println!("wrapping:   {}", big.wrapping_mul(2));
    println!("plain Rust: {}", big * 2);
}
