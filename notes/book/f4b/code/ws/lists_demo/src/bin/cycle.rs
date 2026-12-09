// 2.4.10: close the list into a circle. No print. Watch what is (not) dropped.
use std::cell::RefCell;
use std::rc::Rc;

#[derive(Debug)]
struct Node {
    value: i32,
    next: RefCell<Option<Rc<Node>>>,
}

impl Drop for Node {
    fn drop(&mut self) {
        println!("Dropping node with value {}", self.value);
    }
}

fn main() {
    let tail = Rc::new(Node { value: 1, next: RefCell::new(None) });
    let head = Rc::new(Node { value: 2, next: RefCell::new(Some(tail.clone())) });
    *tail.next.borrow_mut() = Some(head.clone()); // the tail now points back at the head
    println!("owners: head {}, tail {}", Rc::strong_count(&head), Rc::strong_count(&tail));
    println!("end of main");
}
