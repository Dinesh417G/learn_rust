// 2.5.5 step 1: our own error type; send_command returns a Result; main swallows the error and goes on.
use collector::collect_data;
use shared_data::{CollectorCommandV1, DATA_COLLECTOR_ADDRESS};
use std::io::Write;
use thiserror::Error;

#[derive(Debug, Error)]
pub enum CollectorError {
    #[error("Unable to connect to the server")]
    UnableToConnect,
    #[error("Sending the data failed")]
    UnableToSend,
}

fn send_command(command: &CollectorCommandV1) -> Result<(), CollectorError> {
    let bytes = shared_data::encode_v1(command);
    println!("Encoded {} bytes", bytes.len());
    let mut stream = std::net::TcpStream::connect(DATA_COLLECTOR_ADDRESS)
        .map_err(|_| CollectorError::UnableToConnect)?; // the inner error is dropped: keep it small
    stream.write_all(&bytes).map_err(|_| CollectorError::UnableToSend)?;
    Ok(())
}

fn main() {
    let (tx, rx) = std::sync::mpsc::channel::<CollectorCommandV1>();
    let _collector_thread = std::thread::spawn(move || collect_data(tx));
    while let Ok(command) = rx.recv() {
        let _ = send_command(&command); // failed? the reading is lost, we carry on
    }
}
