// 2.4.14: the surprise: leaking memory is safe Rust. No unsafe anywhere in this file.
struct Loud(&'static str);

impl Drop for Loud {
    fn drop(&mut self) {
        println!("Dropping {}", self.0);
    }
}

fn main() {
    let _kept = Loud("the normal one");
    std::mem::forget(Loud("the forgotten one")); // never dropped, never freed
    let forever: &'static mut Loud = Box::leak(Box::new(Loud("the leaked box")));
    forever.0 = "the leaked box, changed"; // a 'static reference, good till the program ends
    println!("end of main");
}
