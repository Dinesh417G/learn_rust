// A reference may never outlive the value it points at (lifetimes).
fn main() {
    let r;
    {
        let car = String::from("TN02");
        r = &car;
    }
    println!("{r}");
}
