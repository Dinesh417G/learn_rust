use std::fs::File;
fn main() {
    File::open("logbook.txt");     // a Result dropped on the floor
    println!("carried on");
}
