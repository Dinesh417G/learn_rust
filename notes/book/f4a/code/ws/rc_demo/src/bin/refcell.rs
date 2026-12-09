// 2.4.5: no threads, no Mutex: RefCell. The borrow check moves to run time.
use std::cell::RefCell;
use std::rc::Rc;

struct MyData {
    data: RefCell<String>,
}

fn move_data(data: Rc<MyData>) {
    let mut d = data.data.borrow_mut();
    d.push_str(" World");
}

fn main() {
    let shared = Rc::new(MyData { data: RefCell::new("Hello".to_string()) });
    move_data(shared.clone());
    let d = shared.data.borrow();
    println!("{d}");
}
