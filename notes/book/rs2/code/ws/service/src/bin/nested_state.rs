// 6.2.13 nested routers and state, rebuilt from the video: shared data as Extension layers at the top,
// each service's own State inside its router
use std::sync::Arc;
use std::sync::atomic::{AtomicUsize, Ordering};

use axum::extract::State;
use axum::{response::Html, routing::get, Extension, Router};

struct MyCounter {
    counter: AtomicUsize,
}

struct MyConfig {
    text: String,
}

struct MyState(i32);

#[tokio::main]
async fn main() {
    let shared_counter = Arc::new(MyCounter { counter: AtomicUsize::new(0) });
    let shared_text = Arc::new(MyConfig { text: "You are visitor number".to_string() });

    let app = Router::new()
        .nest("/1", service_one())
        .nest("/2", service_two())
        .route("/", get(handler))
        .layer(Extension(shared_counter))
        .layer(Extension(shared_text));

    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    println!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn handler(
    Extension(counter): Extension<Arc<MyCounter>>,
    Extension(config): Extension<Arc<MyConfig>>,
) -> Html<String> {
    let n = counter.counter.fetch_add(1, Ordering::Relaxed) + 1;
    Html(format!("<h1>{} {}</h1>", config.text, n))
}

fn service_one() -> Router {
    let state = Arc::new(MyState(5));
    Router::new().route("/", get(sv1_handler)).with_state(state)
}

fn service_two() -> Router {
    let state = Arc::new(MyState(2));
    Router::new().route("/", get(sv2_handler)).with_state(state)
}

async fn sv1_handler(
    Extension(counter): Extension<Arc<MyCounter>>,
    State(state): State<Arc<MyState>>,
) -> Html<String> {
    let n = counter.counter.fetch_add(1, Ordering::Relaxed) + 1;
    Html(format!("Service One, my state {}, visitor {}", state.0, n))
}

async fn sv2_handler(State(state): State<Arc<MyState>>) -> Html<String> {
    Html(format!("Service Two, my state {}", state.0))
}
