fn honk() {                       // returns nothing = returns the unit type ()
    println!("honk");
}
fn main() {
    let nothing: () = honk();     // () is both the type and its only value
    println!("{:?}", nothing);
    println!("size of () = {} bytes", std::mem::size_of::<()>());
}
