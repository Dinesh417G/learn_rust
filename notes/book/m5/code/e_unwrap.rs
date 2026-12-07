use std::fs::File;
fn main() {
    let f = File::open("logbook.txt").unwrap();
    println!("{:?}", f);
}
