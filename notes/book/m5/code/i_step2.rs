// 2: the same rule on a plain number. Uses the given is_even function.
trait Paint {
    fn color(&self) -> String;
}
fn is_even(number: i32) -> bool {
    number % 2 == 0
}
impl Paint for i32 {
    fn color(&self) -> String {
        if is_even(*self) {       // self is &i32; * copies the number out
            "orange".to_string()
        } else {
            "purple".to_string()
        }
    }
}
fn main() {
    println!("4 is {}", 4.color());
    println!("5 is {}", 5.color());
}
