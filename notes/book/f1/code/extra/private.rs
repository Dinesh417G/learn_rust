// 1.6 A part in the store without pub: the shop floor cannot reach it.
mod authentication {
    fn greet_user(name: &str) -> String {
        format!("Hello {name}")
    }
}

fn main() {
    println!("{}", authentication::greet_user("Herbert"));
}
