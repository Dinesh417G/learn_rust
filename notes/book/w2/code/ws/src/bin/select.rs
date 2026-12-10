// crossbeam select! over a busy channel and a sparse one, then try_recv and recv_timeout.
use crossbeam::channel::{select, unbounded};
use std::time::Duration;

fn main() {
    // Five rounds: 1000 position messages wait in `busy`, one E-STOP waits in `sparse`.
    for round in 1..=5 {
        let (busy_tx, busy) = unbounded::<u32>();
        let (sparse_tx, sparse) = unbounded::<&str>();
        for i in 0..1000 {
            busy_tx.send(i).unwrap();
        }
        sparse_tx.send("E-STOP").unwrap();
        let mut taken = 0;
        loop {
            select! {
                recv(busy) -> _ => taken += 1,
                recv(sparse) -> m => { println!("round {round}: {} read after {taken} busy messages", m.unwrap()); break; }
            }
        }
    }

    let (quit_tx, quit) = unbounded::<()>();
    println!("try_recv on an empty quit channel: {:?}", quit.try_recv());
    quit_tx.send(()).unwrap();
    println!("try_recv after a quit was sent:    {:?}", quit.try_recv());
    let (_keep, slow) = unbounded::<u32>();
    println!("recv_timeout 200 ms, nothing sent: {:?}", slow.recv_timeout(Duration::from_millis(200)));
}
