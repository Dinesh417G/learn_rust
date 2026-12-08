// 3.5 corner: a typo in the macro's settings (workers_threads).
async fn double(n: i32) -> i32 {
    n * 2
}

fn main() {}

#[tokio::test(flavor = "multi_thread", workers_threads = 2)]
async fn the_easy_way() {
    assert_eq!(double(2).await, 4);
}
