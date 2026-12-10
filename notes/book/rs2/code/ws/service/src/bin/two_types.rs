// 6.2.16 corner: "I'm just going to choose some unreachable code": two different response types
// from one function that only promises `impl IntoResponse`
use axum::{response::{Html, IntoResponse}, routing::get, Router, Json};

#[tokio::main]
async fn main() {
    let app = Router::new().route("/", get(handler));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}

async fn handler() -> impl IntoResponse {
    if 1 == 2 {
        Html("<h1>Never happens</h1>")
    } else {
        Json(42)
    }
}
