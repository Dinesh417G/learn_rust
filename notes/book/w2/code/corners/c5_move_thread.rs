// Slide "Moving with Threads".
fn do_it(s: String) {
    println!("{s}");
}

fn main() {
    let s: String = "Hello, World!".to_string();
    std::thread::spawn(move || do_it(s));
    println!("{s}");
}
