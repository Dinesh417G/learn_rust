use std::fs::File;
fn main() {
    let f = File::open("logbook.txt").expect("logbook must be in the cab");
    println!("{:?}", f);
}
