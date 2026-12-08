// The video's axum 0.6 route spelling, `/:id`, in axum 0.8.
use axum::{extract::Path, routing::get, Router};

async fn get_image(Path(id): Path<i64>) -> String {
    format!("image {id}")
}

#[tokio::main]
async fn main() {
    let app: Router = Router::new().route("/image/:id", get(get_image));
    println!("router built");
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
