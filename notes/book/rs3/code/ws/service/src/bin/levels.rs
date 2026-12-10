// levels.rs: lesson 3.1 as in the video: the minimal server, the handler emits one event at each level
use axum::{response::Html, routing::get, Router};
use tracing::{debug, error, info, warn};

#[tokio::main]
async fn main() {
    // Setup default tracing
    tracing_subscriber::fmt::init();
    info!("Starting server");

    let app = Router::new().route("/", get(handler));

    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001")
        .await
        .unwrap();

    info!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn handler() -> Html<&'static str> {
    error!("Serving Hello World");
    warn!("Serving Hello World");
    info!("Serving Hello World");
    debug!("Serving Hello World");
    Html("<h1>Hello, World!</h1>")
}
