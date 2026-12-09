// corner: calling the drop method yourself
struct Valve(&'static str);

impl Drop for Valve {
    fn drop(&mut self) {
        println!("{} closed", self.0);
    }
}

fn main() {
    let mut a = Valve("valve A");
    a.drop();
}
