// corner: one letter T for two parameters, called with two different types
fn print_two<T: ToString>(x: T, y: T) {
    println!("{} and {}", x.to_string(), y.to_string());
}

fn main() {
    print_two("Hello", 5);
}
