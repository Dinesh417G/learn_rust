// The course's crust/src/lib.rs plus one test that is not in the course (test_big): the bug Herbert describes.
extern "C" {
    fn double_it(x: i32) -> i32;
}

mod rust {
    pub fn double_it(x: i32) -> i32 {
        x * 2
    }
}

#[cfg(test)]
mod test {
    use super::{double_it, rust};

    #[test]
    fn test_double_it() {
        assert_eq!(unsafe { double_it(2) }, 4);
    }

    #[test]
    fn test_c_rust() {
        assert_eq!(unsafe { double_it(2) }, rust::double_it(2));
    }

    #[test]
    fn test_big() {
        let big = 1_500_000_000;
        assert_eq!(unsafe { double_it(big) }, rust::double_it(big));
    }
}
