// corner: no_clone again, with axum's debug_handler macro on the handler
use axum::Extension;
use axum::{response::Html, routing::get, Router};
use std::sync::atomic::{AtomicUsize, Ordering};

struct MyCounter {
    counter: AtomicUsize,
}

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/", get(handler))
        .layer(Extension(MyCounter { counter: AtomicUsize::new(0) }));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}

#[axum::debug_handler]
async fn handler(Extension(counter): Extension<MyCounter>) -> Html<String> {
    Html(format!("<h1>{}</h1>", counter.counter.fetch_add(1, Ordering::Relaxed) + 1))
}
