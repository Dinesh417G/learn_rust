// 2.5.3: the collection daemon Mk 1 (collect_data is in src/lib.rs). A thread reads CPU and memory once a second and puts each reading into a
// channel; main takes them out and sends each one to the server over TCP: fire and forget.
use shared_data::{CollectorCommandV1, DATA_COLLECTOR_ADDRESS};
use std::io::Write;
use collector::collect_data;

fn send_command(command: CollectorCommandV1) {
    let bytes = shared_data::encode_v1(&command);
    println!("Encoded {} bytes", bytes.len());
    let mut stream = std::net::TcpStream::connect(DATA_COLLECTOR_ADDRESS).unwrap();
    stream.write_all(&bytes).unwrap();
}

fn main() {
    let (tx, rx) = std::sync::mpsc::channel::<CollectorCommandV1>();

    // the collector thread: readings in
    let _collector_thread = std::thread::spawn(move || {
        collect_data(tx);
    });

    // main: readings out, one TCP connection each
    while let Ok(command) = rx.recv() {
        send_command(command);
    }
}
