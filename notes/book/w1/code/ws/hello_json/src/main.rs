use axum::{Json, Router, routing::get};
use serde::Serialize;

#[tokio::main]
async fn main() {
    let app = Router::new().route("/", get(say_hello_json));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3000").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}

#[derive(Serialize)]
struct HelloJson {
    message: String,
}

async fn say_hello_json() -> Json<HelloJson> {
    Json(HelloJson {
        message: "Hello, World!".to_string(),
    })
}
