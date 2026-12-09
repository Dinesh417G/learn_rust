// 2.4.11: the big downside: whatever lives in a bump arena never has its Drop called.
use bumpalo::Bump;

struct Loud(&'static str);

impl Drop for Loud {
    fn drop(&mut self) {
        println!("Dropping {}", self.0);
    }
}

fn main() {
    {
        let _boxed = Box::new(Loud("the boxed one"));
        let arena = Bump::new();
        let _in_arena = arena.alloc(Loud("the one in the arena"));
        println!("end of the block: the arena goes away");
    }
    println!("end of main");
}
