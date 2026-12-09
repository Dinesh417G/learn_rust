// not in the video: corner_pin with the compiler's own suggestion typed in.
use std::pin::Pin;
use std::task::{Context, Poll};
use tokio::fs::File;
use tokio::io::BufReader;
use tokio_stream::Stream;
use tokio_stream::wrappers::LinesStream;

struct ToUpper {
    stream: LinesStream<BufReader<File>>,
}

impl Stream for ToUpper {
    type Item = std::io::Result<String>;

    fn poll_next(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Option<Self::Item>> {
        let mut pinned = std::pin::pin!(self.stream); // the compiler's suggestion
        pinned.as_mut().poll_next(cx)
    }
}

fn main() {}
