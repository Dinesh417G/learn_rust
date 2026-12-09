// The collector: 2.5.5's queue sent down one connection, plus 2.5.6's id.
// 3.1.1: every message waits for the server's ACK before the next one goes.
use collector_noid::{collect_data, get_uuid};
use shared_data::{CollectorCommandV1, CollectorResponseV1, DATA_COLLECTOR_ADDRESS, decode_response_v1};
use std::collections::VecDeque;
use std::io::{Read, Write}; // Read: the TCP stream is now also a reader
use thiserror::Error;

#[derive(Debug, Error)]
pub enum CollectorError {
    #[error("Unable to connect to the server")]
    UnableToConnect,
    #[error("Sending the data failed")]
    UnableToSend,
    #[error("Receiving data failed")]
    UnableToReceive,
}

fn send_queue(queue: &mut VecDeque<Vec<u8>>) -> Result<(), CollectorError> {
    let mut stream = std::net::TcpStream::connect(DATA_COLLECTOR_ADDRESS)
        .map_err(|_| CollectorError::UnableToConnect)?;
    let mut buf = vec![0u8; 512]; // for the answers
    while let Some(command) = queue.pop_front() {
        if stream.write_all(&command).is_err() {
            queue.push_front(command);
            return Err(CollectorError::UnableToSend);
        }
        let bytes_read = stream.read(&mut buf).map_err(|_| CollectorError::UnableToReceive)?;
        if bytes_read == 0 {
            // 0 bytes: the server has hung up; keep the message for next time
            queue.push_front(command);
            return Err(CollectorError::UnableToReceive);
        }
        let ack = decode_response_v1(&buf[0..bytes_read]);
        if ack != CollectorResponseV1::Ack(0) {
            queue.push_front(command);
            return Err(CollectorError::UnableToReceive);
        } else {
            println!("Ack received");
        }
    }
    Ok(())
}

fn main() {
    let uuid = get_uuid();
    println!("collector id {uuid}");
    let (tx, rx) = std::sync::mpsc::channel::<CollectorCommandV1>();
    let _collector_thread = std::thread::spawn(move || collect_data(uuid, tx));

    let mut data_queue = VecDeque::with_capacity(120);
    while let Ok(command) = rx.recv() {
        let encoded = shared_data::encode_v1(&command);
        data_queue.push_back(encoded);
        println!("Encoded {} bytes, {} waiting", data_queue.back().unwrap().len(), data_queue.len());
        if let Err(e) = send_queue(&mut data_queue) {
            println!("{e}");
        }
    }
}
