// corner: get_unchecked without an unsafe block
fn main() {
    let my_vec = vec![1, 2, 3, 4, 5];
    let value = my_vec.get_unchecked(2);
    println!("{value}");
}
