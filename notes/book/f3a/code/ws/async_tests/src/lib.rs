// 3.5 testing async code: the test needs a yard (a runtime) too.
pub async fn double(n: i32) -> i32 {
    n * 2
}

#[cfg(test)]
mod test {
    use super::*; // everything from the file above (the parent module)

    #[test]
    fn simple_test() {
        assert_eq!(2 + 2, 4);
    }

    #[test]
    fn the_hard_way() {
        let rt = tokio::runtime::Builder::new_current_thread()
            .enable_all()
            .build()
            .unwrap();
        assert_eq!(rt.block_on(double(2)), 4);
    }

    #[tokio::test]
    async fn the_easy_way() {
        assert_eq!(double(2).await, 4);
    }

    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn the_easy_way_two_workers() {
        assert_eq!(double(2).await, 4);
    }
}
