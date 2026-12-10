// 6.2.20 + 6.2.22 "make a router that has this authentication layer ... public sections ... in a different router,
// combine them": the guard on one merged router only
use axum::{
    extract::Request,
    http::{HeaderMap, StatusCode},
    middleware::{self, Next},
    response::{Html, IntoResponse},
    routing::get,
    Router,
};

#[tokio::main]
async fn main() {
    let private = Router::new()
        .route("/secret", get(|| async { Html("the secret page") }))
        .route_layer(middleware::from_fn(auth));
    let app = Router::new()
        .route("/", get(|| async { Html("the public page") }))
        .merge(private);

    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    println!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn auth(headers: HeaderMap, req: Request, next: Next) -> Result<impl IntoResponse, (StatusCode, String)> {
    if headers.get("x-request-id").and_then(|h| h.to_str().ok()) == Some("1234") {
        return Ok(next.run(req).await);
    }
    Err((StatusCode::UNAUTHORIZED, "invalid header".to_string()))
}
