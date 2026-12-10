use std::thread;

fn main() {
    let join_handle = thread::spawn(|| println!("Hello Thread"));
    println!("Hello World");
    join_handle.join().expect("Something went horribly wrong");
}
