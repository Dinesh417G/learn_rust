// 6.2.9 the same counter, but each visitor keeps the number fetch_add handed out (one step, not two)
use axum::extract::State;
use axum::{response::Html, routing::get, Router};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

struct MyConfig {
    counter: AtomicUsize,
}

#[tokio::main]
async fn main() {
    let shared_config = Arc::new(MyConfig { counter: AtomicUsize::new(0) });
    let app = Router::new().route("/", get(handler)).with_state(shared_config);
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    println!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn handler(State(config): State<Arc<MyConfig>>) -> Html<String> {
    let mine = config.counter.fetch_add(1, Ordering::Relaxed) + 1;
    Html(format!("<h1>You are visitor number: {}</h1>", mine))
}
