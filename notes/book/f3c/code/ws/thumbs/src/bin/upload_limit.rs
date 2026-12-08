// The same echo uploader with axum's request-size limit raised from 2 MB to 10 MB.
use axum::{extract::{DefaultBodyLimit, Multipart}, routing::post, Router};

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/upload", post(uploader))
        .layer(DefaultBodyLimit::max(10 * 1024 * 1024));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3000").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}

async fn uploader(mut multipart: Multipart) -> String {
    while let Some(field) = multipart.next_field().await.unwrap() {
        let name = field.name().unwrap().to_string();
        let data = field.bytes().await.unwrap();
        println!("{name} is {} bytes", data.len());
    }
    "Ok".to_string()
}
