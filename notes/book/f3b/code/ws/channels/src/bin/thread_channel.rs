// 3.9 async code sends into a normal thread through a normal (std) channel.
use std::sync::mpsc;
use std::time::Duration;

enum Command {
    Print(String),
}

#[tokio::main]
async fn main() {
    let (tx, rx) = mpsc::channel::<Command>();

    std::thread::spawn(move || {
        // a real OS thread, outside Tokio: it sleeps until a command arrives
        while let Ok(command) = rx.recv() {
            match command {
                Command::Print(s) => println!("{s}"),
            }
        }
    });

    let mut counter = 0;
    loop {
        tokio::time::sleep(Duration::from_secs(1)).await; // sleeping the Tokio way
        tx.send(Command::Print(format!("Hello {counter}"))).unwrap(); // sending never blocks
        counter += 1;
    }
}
