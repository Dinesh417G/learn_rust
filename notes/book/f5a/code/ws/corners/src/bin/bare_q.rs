// 2.5.5: a bare ? on TcpStream's error inside a function that returns our own error type.
use shared_data::DATA_COLLECTOR_ADDRESS;
use thiserror::Error;

#[derive(Debug, Error)]
pub enum CollectorError {
    #[error("Unable to connect to the server")]
    UnableToConnect,
}

fn send_command(bytes: &[u8]) -> Result<(), CollectorError> {
    let stream = std::net::TcpStream::connect(DATA_COLLECTOR_ADDRESS)?; // no map_err
    drop((stream, bytes));
    Ok(())
}

fn main() {
    let _ = send_command(&[1, 2, 3]);
}
