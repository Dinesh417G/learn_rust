// 6.2.15 a handler that returns only a status code (course: rest_service/status_codes)
use axum::{routing::get, Router, http::StatusCode};

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/", get(handler))
        .route("/teapot", get(teapot));

    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001")
        .await
        .unwrap();

    println!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn handler() -> StatusCode {
    StatusCode::SERVICE_UNAVAILABLE
}

// "including I'm a teapot ... it's in the HTTP standard if you want to use it"
async fn teapot() -> StatusCode {
    StatusCode::IM_A_TEAPOT
}
