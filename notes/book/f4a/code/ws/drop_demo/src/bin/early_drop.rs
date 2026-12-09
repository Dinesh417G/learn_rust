// 2.4.4: drop on purpose before the scope ends: std::mem::drop
struct Valve(&'static str);

impl Drop for Valve {
    fn drop(&mut self) {
        println!("{} closed", self.0);
    }
}

fn main() {
    let a = Valve("valve A");
    let _b = Valve("valve B");
    drop(a); // std::mem::drop, in the prelude
    println!("end of main");
}
