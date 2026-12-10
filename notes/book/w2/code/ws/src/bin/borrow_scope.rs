// Slide "Threads & Borrowing".
fn main() {
    let my_data: String = String::from("Hello, World!");
    std::thread::scope(|s| {
        for _ in 0..10 {
            s.spawn(|| {
                println!("{}", my_data);
            });
        }
    });
}
