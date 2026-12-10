// corner: the State handler of 6.2.8, but .with_state(...) forgotten
use axum::extract::State;
use axum::{response::Html, routing::get, Router};
use std::sync::Arc;

struct MyConfig {
    config_string: String,
}

#[tokio::main]
async fn main() {
    let _shared_config = Arc::new(MyConfig { config_string: "My Config String".to_string() });
    let app = Router::new().route("/", get(handler));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}

async fn handler(State(config): State<Arc<MyConfig>>) -> Html<String> {
    Html(format!("<h1>{}</h1>", config.config_string))
}
