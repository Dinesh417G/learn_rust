use std::sync::mpsc;

type Job = Box<dyn FnOnce() + Send + 'static>;

fn hi_there() {
    println!("Hi there!");
}

fn main() {
    let (tx, rx) = mpsc::channel::<Job>();
    let handle = std::thread::spawn(move || {
        while let Ok(job) = rx.recv() {
            job();
        }
    });

    let job1 = || println!("Hello from the thread!");
    let job2 = || {
        for i in 0..10 {
            println!("{i}");
        }
    };

    tx.send(Box::new(job1)).unwrap();
    tx.send(Box::new(job2)).unwrap();
    tx.send(Box::new(hi_there)).unwrap();
    tx.send(Box::new(|| println!("I'm in the box!"))).unwrap();
    drop(tx); // nothing refers to the channel any more
    handle.join().unwrap();
    println!("worker finished");
}
