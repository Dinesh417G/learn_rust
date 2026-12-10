// Slide "Channel Safety": no senders left -> recv errors; receiver gone -> send errors.
use std::sync::mpsc::channel;

fn main() {
    let (tx, rx) = channel::<i32>();
    let worker = std::thread::spawn(move || {
        for n in 1..=3 {
            tx.send(n).unwrap();
        }
        // tx is dropped here, at the end of the thread
    });
    worker.join().unwrap();
    for _ in 0..4 {
        println!("recv: {:?}", rx.recv());
    }

    let (tx, rx) = channel::<i32>();
    drop(rx);
    println!("send after the receiver left: {:?}", tx.send(7));
}
