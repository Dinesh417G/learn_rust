use std::sync::Mutex;

fn main() {
    let my_shared = Mutex::new(0);

    let lock = my_shared.lock().unwrap();
    println!("first lock taken");
    let lock = my_shared.lock().unwrap();
    println!("second lock taken");
}
