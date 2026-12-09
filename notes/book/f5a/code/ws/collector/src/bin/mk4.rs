// 2.5.5 step 3: the whole queue down one TCP connection instead of one connection per reading.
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

fn send_queue(queue: &mut VecDeque<Vec<u8>>) -> Result<(), CollectorError> {
    let mut stream = std::net::TcpStream::connect(DATA_COLLECTOR_ADDRESS)
        .map_err(|_| CollectorError::UnableToConnect)?;
    while let Some(command) = queue.pop_front() {
        if stream.write_all(&command).is_err() {
            queue.push_front(command);
            return Err(CollectorError::UnableToSend);
        }
    }
    Ok(())
}

fn main() {
    let (tx, rx) = std::sync::mpsc::channel::<CollectorCommandV1>();
    let _collector_thread = std::thread::spawn(move || collect_data(tx));

    let mut data_queue = VecDeque::with_capacity(120);
    while let Ok(command) = rx.recv() {
        let encoded = shared_data::encode_v1(&command);
        data_queue.push_back(encoded);
        println!("{} waiting", data_queue.len());
        if let Err(e) = send_queue(&mut data_queue) {
            println!("{e}");
        }
    }
}
