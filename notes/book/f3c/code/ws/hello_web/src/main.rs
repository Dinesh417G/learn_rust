// 3.15: Axum: a router, handlers that return text, HTML, a file and JSON, and a POST route.
// Written for axum 0.8 (the video used 0.6: axum::Server is gone, axum::serve takes a TcpListener).
use axum::{
    Router,
    response::Html,
    routing::{get, post},
};
use serde::Serialize;
use std::net::SocketAddr;

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/", get(say_hello_file))
        .route("/text", get(say_hello_text))
        .route("/html", get(say_hello_html))
        .route("/included", get(say_hello_html_included))
        .route("/json", get(say_hello_json))
        .route("/post", post(say_hello_post));

    let addr = SocketAddr::from(([127, 0, 0, 1], 3000));
    let listener = tokio::net::TcpListener::bind(addr).await.unwrap();
    println!("listening on http://{addr}");
    axum::serve(listener, app).await.unwrap();
}

async fn say_hello_text() -> &'static str {
    "Hello, world!"
}

async fn say_hello_html() -> Html<&'static str> {
    Html("<h1>Hello, world!</h1>")
}

async fn say_hello_html_included() -> Html<&'static str> {
    const HTML: &str = include_str!("hello.html"); // baked into the program when it compiles
    Html(HTML)
}

async fn say_hello_file() -> Html<String> {
    let path = std::path::Path::new("src/hello.html"); // read from disk on every request
    let content = tokio::fs::read_to_string(path).await.unwrap();
    Html(content)
}

#[derive(Serialize)]
struct HelloJson {
    message: String,
}

async fn say_hello_json() -> axum::Json<HelloJson> {
    axum::Json(HelloJson {
        message: "Hello, World!".to_string(),
    })
}

async fn say_hello_post() -> &'static str {
    "Hello, POST!"
}
