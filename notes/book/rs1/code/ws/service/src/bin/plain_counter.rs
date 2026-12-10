// corner: "If we try to make that, say, a U32" - a plain number in the shared state
use axum::extract::State;
use axum::{response::Html, routing::get, Router};
use std::sync::Arc;

struct MyConfig {
    counter: u32,
}

#[tokio::main]
async fn main() {
    let shared_config = Arc::new(MyConfig { counter: 0 });
    let app = Router::new().route("/", get(handler)).with_state(shared_config);
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}

async fn handler(State(config): State<Arc<MyConfig>>) -> Html<String> {
    config.counter += 1;
    Html(format!("<h1>You are visitor number: {}</h1>", config.counter))
}
