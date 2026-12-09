// note: the same 2 MB on the heap (a Vec) is no problem.
fn main() {
    let big = vec![1u8; 2_000_000];
    println!("heap holds {} bytes, last one is {}", big.len(), big[1_999_999]);
}
