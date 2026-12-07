// 3: the loose function becomes a rule (trait EvenOdd) on i32.
trait Paint {
    fn color(&self) -> String;
}
trait EvenOdd {
    fn is_even(&self) -> bool;
}
impl EvenOdd for i32 {
    fn is_even(&self) -> bool {
        *self % 2 == 0
    }
}
impl Paint for i32 {
    fn color(&self) -> String {
        if self.is_even() {       // the dot does the * for us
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
