// 2.5.5 step 2: a queue. Readings wait in a VecDeque (about two minutes' worth) until the server is back.
// Each reading is encoded once, when it arrives; a failed send goes back to the front of the queue.
use collector::collect_data;
use shared_data::{CollectorCommandV1, DATA_COLLECTOR_ADDRESS};
use std::collections::VecDeque;
use std::io::Write;
use thiserror::Error;

#[derive(Debug, Error)]
pub enum CollectorError {
    #[error("Unable to connect to the server")]
    UnableToConnect,
    #[error("Sending the data failed")]
    UnableToSend,
}

fn send_command(bytes: &[u8]) -> Result<(), CollectorError> {
    let mut stream = std::net::TcpStream::connect(DATA_COLLECTOR_ADDRESS)
        .map_err(|_| CollectorError::UnableToConnect)?;
    stream.write_all(bytes).map_err(|_| CollectorError::UnableToSend)?;
    Ok(())
}

fn main() {
    let (tx, rx) = std::sync::mpsc::channel::<CollectorCommandV1>();
    let _collector_thread = std::thread::spawn(move || collect_data(tx));

    let mut send_queue = VecDeque::with_capacity(120);
    while let Ok(command) = rx.recv() {
        let encoded = shared_data::encode_v1(&command);
        println!("Encoded {} bytes, {} waiting", encoded.len(), send_queue.len());
        send_queue.push_back(encoded);

        while let Some(command) = send_queue.pop_front() {
            if send_command(&command).is_err() {
                println!("Error sending command");
                send_queue.push_front(command); // first in line next time
                break;
            }
        }
    }
}
