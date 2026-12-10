// 6.2.7 end: "wrap it in an option" - the query made optional, as the video showed
use std::collections::HashMap;

use axum::{response::Html, routing::get, Router};
use axum::extract::Query;

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/book", get(query_extract));

    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001")
        .await
        .unwrap();

    println!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn query_extract(
    params: Option<Query<HashMap<String, String>>>,
) -> Html<String>
{
    match params {
        Some(Query(p)) => Html(format!("Some: {:?}", p)),
        None => Html("None".to_string()),
    }
}
