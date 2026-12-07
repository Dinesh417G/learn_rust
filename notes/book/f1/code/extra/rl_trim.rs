// 1.5 The same, with trim(): cut the Enter off the end.
fn read_line() -> String {
    let mut input = String::new();
    std::io::stdin().read_line(&mut input).expect("Stdin not working");
    input.trim().to_string()
}

fn main() {
    let input = read_line();
    println!("You typed: [{input}]");
}
