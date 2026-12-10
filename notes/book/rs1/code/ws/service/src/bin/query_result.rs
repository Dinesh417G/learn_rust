// 6.2.7 the optional query on axum 0.8: ask for the Result instead of an Option
use std::collections::HashMap;

use axum::extract::{rejection::QueryRejection, Query};
use axum::{response::Html, routing::get, Router};

#[tokio::main]
async fn main() {
    let app = Router::new().route("/book", get(query_extract));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    println!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn query_extract(
    params: Result<Query<HashMap<String, u32>>, QueryRejection>,
) -> Html<String> {
    match params {
        Ok(Query(p)) => Html(format!("Ok: {:?}", p)),
        Err(e) => Html(format!("Err: {}", e)),
    }
}
