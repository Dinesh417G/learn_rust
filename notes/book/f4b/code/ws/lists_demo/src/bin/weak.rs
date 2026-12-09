// 2.4.10: the circle with a Weak link back. Weak does not count as an owner.
use std::cell::RefCell;
use std::rc::{Rc, Weak};

#[derive(Debug)]
#[allow(dead_code)] // the links are only read by Debug here
enum NextNode {
    None,
    Strong(Rc<Node>),
    Weak(Weak<Node>),
}

#[derive(Debug)]
struct Node {
    value: i32,
    next: RefCell<NextNode>,
}

impl Drop for Node {
    fn drop(&mut self) {
        println!("Dropping node with value {}", self.value);
    }
}

fn main() {
    let tail = Rc::new(Node { value: 1, next: RefCell::new(NextNode::None) });
    let head = Rc::new(Node { value: 2, next: RefCell::new(NextNode::Strong(tail.clone())) });
    *tail.next.borrow_mut() = NextNode::Weak(Rc::downgrade(&head)); // back link: weak
    println!("head = {head:?}");
    println!("owners: head {} (+{} weak), tail {}", Rc::strong_count(&head), Rc::weak_count(&head), Rc::strong_count(&tail));

    // using a weak link: upgrade first, it may be gone
    let back = Rc::downgrade(&head);
    println!("upgrade while head lives: {:?}", back.upgrade().map(|n| n.value));
    drop(head);
    println!("upgrade after head is dropped: {:?}", back.upgrade().map(|n| n.value));
    println!("end of main");
}
