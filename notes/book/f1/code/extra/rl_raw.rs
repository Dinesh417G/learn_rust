// 1.5 Read one line from the keyboard and show exactly what arrived.
fn read_line() -> String {
    let mut input = String::new();
    std::io::stdin().read_line(&mut input).expect("Stdin not working");
    input
}

fn main() {
    let input = read_line();
    println!("You typed: [{input}]");
}
