// Lesson 2.13: the nuclear option, three ways. Run with: panic | expect | unwrap
fn main() {
    let how = std::env::args().nth(1).unwrap_or_default();
    let bad: Result<u32, std::num::ParseIntError> = "seven".parse();
    match how.as_str() {
        "panic" => panic!("The reactor is melting down!"),
        "expect" => {
            bad.expect("the dial should show a number");
        }
        _ => {
            bad.unwrap();
        }
    }
}
