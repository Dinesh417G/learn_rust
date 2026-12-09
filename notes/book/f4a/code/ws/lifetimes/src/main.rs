// 2.4.6: one borrow in, one borrow out: Rust works the lifetime out alone.
// Two borrows in, one out: we say which one with 'a.
fn borrow(i: &i32) -> &i32 {
    i
}

fn borrow_two<'a>(i: &'a i32, j: &'a i32) -> &'a i32 {
    if i > j { i } else { j }
}

fn main() {
    let n: i32 = 12;
    let m: i32 = 15;
    println!("borrow: {}", borrow(&n));
    println!("borrow_two: {}", borrow_two(&n, &m));
}
