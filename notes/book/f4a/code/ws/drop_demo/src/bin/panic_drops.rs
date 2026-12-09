// note: a panic still runs Drop while the stack unwinds.
struct Valve(&'static str);

impl Drop for Valve {
    fn drop(&mut self) {
        println!("{} closed", self.0);
    }
}

fn main() {
    let _a = Valve("valve A");
    panic!("pressure too high");
}
