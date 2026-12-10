use axum::{Extension, Json, Router, routing::get};
use serde::{Deserialize, Serialize};

#[tokio::main]
async fn main() {
    let pool = sqlx::SqlitePool::connect("sqlite:hello_db.db").await.unwrap();
    sqlx::migrate!("./migrations")
        .run(&pool)
        .await
        .expect("Unable to migrate database");

    let app = Router::new()
        .route("/", get(say_hello_json))
        .layer(Extension(pool));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3000").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}

#[derive(Serialize, Deserialize)]
struct HelloJson {
    id: i64,
    message: String,
}

async fn say_hello_json(Extension(pool): Extension<sqlx::SqlitePool>) -> Json<Vec<HelloJson>> {
    let result = sqlx::query_as!(HelloJson, "SELECT * FROM messages")
        .fetch_all(&pool)
        .await
        .unwrap();
    Json(result)
}
