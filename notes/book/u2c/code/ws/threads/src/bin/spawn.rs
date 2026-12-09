// Lesson 2.21: spawn a thread, join it, get its return value.
use std::thread;

fn main() {
    let handle = thread::spawn(|| {
        println!("child: running on {:?}", thread::current().id());
        6 * 7 // whatever the closure returns comes back through join
    });
    println!("main: running on {:?}", thread::current().id());
    let answer = handle.join().unwrap();
    println!("main: the child returned {answer}");
}
