use std::sync::mpsc;

fn main() {
    let (tx, rx) = mpsc::channel::<u32>();
    let tx2 = tx.clone(); // many senders: fine
    let rx2 = rx.clone(); // a second receiver?
    tx2.send(1).unwrap();
    println!("{:?} {:?}", rx.recv(), rx2.recv());
}
