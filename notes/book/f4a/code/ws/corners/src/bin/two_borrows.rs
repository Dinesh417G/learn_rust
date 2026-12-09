// corner: two borrows in, one out, no lifetime
fn borrow_two(i: &i32, j: &i32) -> &i32 {
    if i > j { i } else { j }
}

fn main() {
    let n = 12;
    println!("{}", borrow_two(&n, &n));
}
