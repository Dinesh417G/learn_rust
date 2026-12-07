mod engine {
    fn start() -> String {          // no pub: private to the module
        "engine started".to_string()
    }
}
fn main() {
    println!("{}", engine::start());
}
