// A scope is a block { }. It can hold its own n, and it can hand back a value.
fn main() {
    let n = 5;
    {
        let n = 6;                 // lives only inside this block
        println!("inside: {n}");
    }
    println!("outside: {n}");

    let m = { 6 };                 // last line, no semicolon: falls out of the block
    println!("block gave: {m}");

    let nothing = { let _x = 1; }; // ends with a semicolon: gives the unit type ()
    println!("block with ; gave: {:?}", nothing);
}
