// 3.1.5: a web server that streams a file to the browser and changes it on the way: every line in capitals.
// The chain: file -> tokio BufReader -> LinesStream (one line per poll) -> ToUpper (our adapter) -> Axum body.
use axum::{Router, body::Body, http::StatusCode, http::header, response::IntoResponse, routing::get};
use pin_project_lite::pin_project;
use std::pin::Pin;
use std::task::{Context, Poll};
use tokio::fs::File;
use tokio::io::{AsyncBufReadExt, BufReader};
use tokio_stream::Stream;
use tokio_stream::wrappers::LinesStream;

#[tokio::main]
async fn main() {
    let app = Router::new().route("/", get(handler));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:3001").await.unwrap();
    println!("listening on http://127.0.0.1:3001");
    axum::serve(listener, app).await.unwrap();
}

async fn handler() -> impl IntoResponse {
    // no file: 404, not a crash
    let file = match File::open("Cargo.toml").await {
        Ok(file) => file,
        Err(err) => return Err((StatusCode::NOT_FOUND, format!("File not found: {err}"))),
    };
    let reader = BufReader::new(file); // tokio's BufReader: reads a few KB at a time, not a byte at a time
    let lines = LinesStream::new(reader.lines()); // emits one String per line
    let upper = ToUpper::new(lines); // our adapter
    let body = Body::from_stream(upper); // axum 0.8: Body::from_stream (axum 0.6 had StreamBody)
    let headers = [
        (header::CONTENT_TYPE, "text/toml; charset=utf-8"),
        (header::CONTENT_DISPOSITION, "attachment; filename=\"Cargo.toml\""),
    ];
    Ok((headers, body))
}

pin_project! {
    /// The adapter: a stream of lines in, a stream of capital lines out.
    struct ToUpper {
        #[pin]
        stream: LinesStream<BufReader<File>>, // hard-coded for the example; could be generic
    }
}

impl ToUpper {
    fn new(stream: LinesStream<BufReader<File>>) -> Self {
        Self { stream }
    }
}

impl Stream for ToUpper {
    type Item = std::io::Result<String>; // like an iterator: what one poll hands out

    fn poll_next(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Option<Self::Item>> {
        // project(): the macro's safe way from Pin<&mut ToUpper> to Pin<&mut the inner stream>
        self.project()
            .stream
            .poll_next(cx)
            .map(|line| line.map(|line| line.map(|text| text.to_uppercase() + "\n")))
    }
}
