// note: the stack is small. A 2 MB array on it does not fit on this PC.
fn main() {
    println!("asking the stack for 2 MB");
    let big = [1u8; 2_000_000];
    println!("got it: {}", big[1_999_999]);
}
