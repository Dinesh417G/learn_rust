// corner: "when Axum matches the layers, it matches by type" - two layers of the SAME type
use axum::Extension;
use axum::{response::Html, routing::get, Router};
use std::sync::Arc;

#[tokio::main]
async fn main() {
    let books_db = Arc::new("the books database".to_string());
    let products_db = Arc::new("the products database".to_string());

    let app = Router::new()
        .route("/", get(handler))
        .layer(Extension(books_db))
        .layer(Extension(products_db));

    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    println!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn handler(Extension(db): Extension<Arc<String>>) -> Html<String> {
    Html(format!("<h1>I was handed {}</h1>", db))
}
