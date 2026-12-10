// 6.2.23 ConcurrencyLimitLayer with a small limit and a slow handler, to see the limit work
use std::time::Duration;

use axum::{response::Html, routing::get, Router};
use tower::limit::ConcurrencyLimitLayer;

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/", get(slow))
        .layer(ConcurrencyLimitLayer::new(2));

    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    println!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn slow() -> Html<&'static str> {
    tokio::time::sleep(Duration::from_secs(1)).await; // a job that takes one second
    Html("done")
}
