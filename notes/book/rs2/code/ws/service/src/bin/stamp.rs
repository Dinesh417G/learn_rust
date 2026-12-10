// 6.2.23 "if you need to write [a layer for the response], it's exactly the same ... replace request with response":
// middleware that lets the handler run, then stamps the reply on its way out
use axum::{
    extract::Request,
    http::HeaderValue,
    middleware::{self, Next},
    response::{Html, Response},
    routing::get,
    Router,
};

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/", get(|| async { Html("<h1>Hello, World!</h1>") }))
        .layer(middleware::from_fn(stamp));

    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    println!("listening on {}", listener.local_addr().unwrap());
    axum::serve(listener, app).await.unwrap();
}

async fn stamp(req: Request, next: Next) -> Response {
    let mut response = next.run(req).await; // the handler (and every inner layer) runs here
    response.headers_mut().insert("x-served-by", HeaderValue::from_static("rcnc-counter-1"));
    response
}
