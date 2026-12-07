// const: outside any function, usable everywhere. SCREAMING_SNAKE_CASE, type required,
// value known at compile time, pasted in (inlined) wherever it is used.
const MAX_SPEED_KMH: u32 = 120;
const WARP_FACTOR: f64 = 9.9;

fn main() {
    println!("limit {MAX_SPEED_KMH} km/h, warp {WARP_FACTOR}");
}
