// 2.5.4: accept every collector's connection, read what it sends, decode it, print it.
use shared_data::{DATA_COLLECTOR_ADDRESS, decode_v1};
use std::net::SocketAddr;
use tokio::io::AsyncReadExt;
use tokio::net::{TcpListener, TcpStream};

pub async fn data_collector() -> anyhow::Result<()> {
    let listener = TcpListener::bind(DATA_COLLECTOR_ADDRESS).await?;
    loop {
        let (socket, address) = listener.accept().await?; // idle until a collector calls
        tokio::spawn(new_connection(socket, address));
    }
}

async fn new_connection(mut socket: TcpStream, address: SocketAddr) {
    println!("New connection from {address:?}");
    let mut buf = vec![0u8; 1024]; // a message is about 130 bytes
    loop {
        let n = socket.read(&mut buf).await.expect("failed to read data from socket");
        if n == 0 {
            println!("No data received - connection closed");
            return;
        }
        println!("Received {n} bytes");
        let received_data = decode_v1(&buf[0..n]);
        println!("Received data: {received_data:?}");
    }
}
