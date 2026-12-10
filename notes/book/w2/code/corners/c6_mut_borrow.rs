// Slide "Threads & Mutable Borrowing".
fn main() {
    let mut my_data: String = String::from("Hello, World!");
    std::thread::scope(|s| {
        for _ in 0..10 {
            s.spawn(|| {
                my_data.push_str("!");
                println!("{}", my_data);
            });
        }
    });
}
