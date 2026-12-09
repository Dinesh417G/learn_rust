// not in the video: the adapter without pin-project-lite. The pinned self cannot hand out its field.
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
        self.stream.poll_next(cx)
    }
}

fn main() {}
