// 2.5.4 + 2.5.7: accept every collector's connection, decode what it sends, store it in SQLite.
// 3.1.1: once a reading is stored, answer with an ACK down the same socket.
use shared_data::{CollectorCommandV1, CollectorResponseV1, DATA_COLLECTOR_ADDRESS, decode_v1, encode_response_v1};
use sqlx::{Pool, Sqlite};
use std::net::SocketAddr;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

pub async fn data_collector(cnn: Pool<Sqlite>) -> anyhow::Result<()> {
    let listener = TcpListener::bind(DATA_COLLECTOR_ADDRESS).await?;
    loop {
        let (socket, address) = listener.accept().await?;
        tokio::spawn(new_connection(socket, address, cnn.clone())); // every connection gets its own handle
    }
}

async fn new_connection(mut socket: TcpStream, address: SocketAddr, cnn: Pool<Sqlite>) {
    println!("New connection from {address:?}");
    let mut buf = vec![0u8; 1024];
    loop {
        let n = socket.read(&mut buf).await.expect("failed to read data from socket");
        if n == 0 {
            println!("No data received - connection closed");
            return;
        }
        println!("Received {n} bytes");
        let received_data = decode_v1(&buf[0..n]);
        match received_data {
            (
                timestamp,
                CollectorCommandV1::SubmitData { collector_id, total_memory, used_memory, average_cpu_usage },
            ) => {
                let collector_id = uuid::Uuid::from_u128(collector_id).to_string(); // a readable id for the table
                let result = sqlx::query(
                    "INSERT INTO timeseries (collector_id, received, total_memory, used_memory, average_cpu)
                     VALUES ($1, $2, $3, $4, $5)",
                )
                .bind(collector_id)
                .bind(timestamp)
                .bind(total_memory as i64)
                .bind(used_memory as i64)
                .bind(average_cpu_usage)
                .execute(&cnn)
                .await;
                if let Err(e) = result {
                    println!("Error inserting data: {e:?}");
                } else {
                    // received, decoded, stored: all is well, say so
                    let ack = CollectorResponseV1::Ack(0); // 0 for now: one day the message's number
                    let bytes = encode_response_v1(ack);
                    socket.write_all(&bytes).await.unwrap();
                }
            }
        }
    }
}
