// 3.16 corner: the multipart form first, the injected pool second.
use axum::{extract::Multipart, routing::post, Extension, Router};

async fn uploader(mut multipart: Multipart, Extension(pool): Extension<sqlx::SqlitePool>) -> String {
    let _ = (&mut multipart, pool);
    "Ok".to_string()
}

fn main() {
    let _app: Router = Router::new().route("/upload", post(uploader));
}
