// 2.4.5: two mutable borrows of one RefCell at the same time. It compiles. It stops at run time.
use std::cell::RefCell;

fn main() {
    let data = RefCell::new("Hello".to_string());
    let mut first = data.borrow_mut();
    first.push_str(" World");
    println!("first borrow holds: {first}");
    let mut second = data.borrow_mut(); // the first one is still alive
    second.push_str("!");
    println!("never printed");
}
