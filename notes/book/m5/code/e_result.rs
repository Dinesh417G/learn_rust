use std::fs::File;
fn main() {
    // Result: Ok(what you wanted) or Err(why not). No exceptions in Rust.
    let r = File::open("logbook.txt");
    println!("is_ok {}, is_err {}", r.is_ok(), r.is_err());
    if r.is_ok() {
        let _f = r.unwrap();          // safe: we checked first
        println!("opened");
    }
    match File::open("logbook.txt") { // full pattern matching
        Ok(_) => println!("logbook open"),
        Err(e) => println!("no logbook: {e}"),
    }
}
