// 2.4.2: indexing a vector. Rust checks the index first.
fn main() {
    let my_vec = vec![1, 2, 3, 4, 5];
    println!("my_vec[2] = {}", my_vec[2]);
    println!("my_vec[20] = {}", my_vec[20]); // past the end: Rust stops the program
}
