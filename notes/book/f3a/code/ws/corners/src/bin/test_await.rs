// 3.5 corner: .await inside a normal #[test] function.
async fn double(n: i32) -> i32 {
    n * 2
}

fn main() {}

#[test]
fn will_not_compile() {
    assert_eq!(double(2).await, 4);
}
