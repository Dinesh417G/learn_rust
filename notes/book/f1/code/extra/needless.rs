// 1.2 Clippy, the friendly inspector, reads code that already compiles.
fn double(n: i32) -> i32 {
    return n * 2;
}

fn main() {
    let x = 5;
    if x == true as i32 {
        println!("one");
    }
    println!("{}", double(x));
}
