// note: process::exit ends the program at once. Drop does not run.
struct Valve(&'static str);

impl Drop for Valve {
    fn drop(&mut self) {
        println!("{} closed", self.0);
    }
}

fn main() {
    let _a = Valve("valve A");
    println!("calling std::process::exit(0)");
    std::process::exit(0);
}
