// A program with no threads of its own. How many threads does Windows give it?
fn main() {
    println!("pid {}", std::process::id());
    println!("cores: {:?}", std::thread::available_parallelism());
    std::thread::sleep(std::time::Duration::from_secs(3));
}
