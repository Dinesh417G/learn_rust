// 6.2.7 "you can combine as many of these as you want": path + query + headers in one handler
use std::collections::HashMap;

use axum::extract::{Path, Query};
use axum::http::header::HeaderMap;
use axum::{response::Html, routing::get, Router};

#[tokio::main]
async fn main() {
    let app = Router::new().route("/book/{id}", get(all_three));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    println!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn all_three(
    headers: HeaderMap,
    Path(id): Path<u32>,
    Query(params): Query<HashMap<String, String>>,
) -> Html<String> {
    Html(format!(
        "book {id}, query {params:?}, user-agent {:?}",
        headers.get("user-agent")
    ))
}
