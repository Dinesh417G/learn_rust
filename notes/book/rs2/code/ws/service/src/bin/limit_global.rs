// 6.2.23 the same slow handler behind GlobalConcurrencyLimitLayer (one count shared by every copy of the layer)
use std::time::Duration;

use axum::{response::Html, routing::get, Router};
use tower::limit::GlobalConcurrencyLimitLayer;

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/", get(slow))
        .layer(GlobalConcurrencyLimitLayer::new(2));

    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    println!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn slow() -> Html<&'static str> {
    tokio::time::sleep(Duration::from_secs(1)).await; // a job that takes one second
    Html("done")
}
