// Rule 3: when the owner goes out of scope, the value is dropped at once.
// (Drop is taught later in the bundle; here it only prints when it happens.)
struct Car {
    plate: &'static str,
}

impl Drop for Car {
    fn drop(&mut self) {
        println!("  {} scrapped", self.plate);
    }
}

fn main() {
    let a = Car { plate: "TN01" };
    {
        let b = Car { plate: "TN02" };
        println!("inner block ends, owner of {} leaves", b.plate);
    }
    println!("main ends, owner of {} leaves", a.plate);
}
