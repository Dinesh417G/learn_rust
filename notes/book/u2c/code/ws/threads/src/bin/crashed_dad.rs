// Lesson 2.21: the kitchen's error branch, reached the only way it can be: the child crashes.
use std::thread;

fn cook_spaghetti() -> bool {
    panic!("the pot boiled over");
}

fn main() {
    let handle = thread::spawn(cook_spaghetti);
    let result = handle.join();
    println!("join returned an error: {}", result.is_err());
    if result.unwrap_or(false) {
        println!("Spaghetti time! Yum!");
    } else {
        println!("Dad messed up the spaghetti. Order pizza instead?");
    }
}
