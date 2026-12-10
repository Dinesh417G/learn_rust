// Slide "Channels Aren't Just for Numbers": a command with a reply channel inside it.
// The slide uses the `oneshot` crate for the reply; it is not on this PC, so a std channel takes its place.
use std::sync::mpsc::{channel, Sender};

enum Command {
    DoubleIt { n: i32, tx: Sender<i32> },
}

fn main() {
    let (tx, rx) = channel::<Command>();
    std::thread::spawn(move || {
        while let Ok(cmd) = rx.recv() {
            match cmd {
                Command::DoubleIt { n, tx } => {
                    let answer = n * 2;
                    tx.send(answer).unwrap();
                }
            }
        }
        println!("(actor: every sender is gone, the loop ends)");
    });

    let (tx1, rx1) = channel();
    tx.send(Command::DoubleIt { n: 21, tx: tx1 }).unwrap();
    println!("{}", rx1.recv().unwrap());
    drop(tx);
    std::thread::sleep(std::time::Duration::from_millis(100));
}
